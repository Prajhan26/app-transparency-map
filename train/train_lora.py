#!/usr/bin/env python3
"""LoRA for HobbyLM-1B: read one privacy-policy sentence + one topic, answer
YES / NO / NOT_MENTIONED with one word.

Runs on a CUDA GPU (also CPU for a tiny smoke test). UNTESTED on GPU when written:
the autoresearch agent should fix anything that breaks and log the change.

  # baseline (no training) on the exam
  python train/train_lora.py --eval-only --out runs/baseline
  # train, then evaluate on practice + exam
  python train/train_lora.py --out runs/r16_lr2e-4 --rank 16 --lr 2e-4 --epochs 3

Data:
  train/train.jsonl, train/practice.jsonl  <- built by build_dataset.py from HUMAN-written sentences
  train/exam.jsonl                         <- real policy sentences; EVALUATION ONLY, never trained on
"""
import argparse, json, os, re, subprocess, sys, time
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

HERE = Path(__file__).resolve().parent
BASE = "harims95/hobbylm-1B-instruct"

QUESTIONS = {
    "location": "collect or access the user's location",
    "contacts": "collect or access the contacts stored on the user's phone (address book)",
    "sms": "read or collect the SMS text messages on the user's phone",
    "call_logs": "collect the user's call log or call history",
    "installed_apps": "collect information about other apps installed on the user's phone",
    "photos_files": "access photos, media or files stored on the user's phone",
    "mic_camera": "access the user's microphone or camera",
    "notifications": "read the notifications shown on the user's phone",
    "device_ids": "collect device identifiers such as advertising ID, IMEI or device ID",
    "financial": "collect financial information such as bank, card, income or credit details",
    "usage": "track how the user uses the app or browses",
    "shared_partners": "share user data with partners, advertisers or other third parties",
    "kept_after_delete": "keep user data after the user deletes their account",
}
PROMPT = ("Read the sentence from an app's privacy policy and answer with one word.\n\n"
          "Question: Does this sentence say the app may {q}?\n"
          "Sentence: \"{s}\"\n\n"
          "Answer YES if it says the app may do this, NO if it says the app does not, "
          "NOT_MENTIONED if it is not about this. One word only.")
ANSWERS = ["YES", "NO", "NOT_MENTIONED"]


def load_jsonl(p):
    return [json.loads(l) for l in open(p)] if Path(p).exists() else []


def prompt_ids(tok, row):
    msgs = [{"role": "user", "content": PROMPT.format(q=QUESTIONS[row["data_type"]], s=row["sentence"])}]
    return tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=True)


def encode(tok, row):
    p = prompt_ids(tok, row)
    a = tok.encode(row["answer"], add_special_tokens=False) + [tok.eos_token_id]
    return {"input_ids": p + a, "labels": [-100] * len(p) + a}  # loss on the answer only


@torch.no_grad()
def predict(model, tok, rows, device, bs=16):
    model.eval()
    preds = []
    for i in range(0, len(rows), bs):
        batch = [prompt_ids(tok, r) for r in rows[i:i + bs]]
        L = max(map(len, batch))
        ids = torch.full((len(batch), L), tok.pad_token_id or tok.eos_token_id)
        att = torch.zeros((len(batch), L), dtype=torch.long)
        for j, b in enumerate(batch):  # left-pad for generation
            ids[j, L - len(b):] = torch.tensor(b); att[j, L - len(b):] = 1
        out = model.generate(input_ids=ids.to(device), attention_mask=att.to(device),
                             max_new_tokens=6, do_sample=False,
                             pad_token_id=tok.pad_token_id or tok.eos_token_id)
        for j in range(len(batch)):
            text = tok.decode(out[j, L:], skip_special_tokens=True).strip().upper().replace(" ", "_")
            preds.append(next((a for a in ("NOT_MENTIONED", "YES", "NO") if text.startswith(a)), "INVALID"))
    return preds


def evaluate(model, tok, device, name, rows, outdir):
    if not rows:
        return None
    preds = predict(model, tok, rows, device)
    path = outdir / f"pred_{name}.jsonl"
    with open(path, "w") as f:
        for r, p in zip(rows, preds):
            f.write(json.dumps({**r, "pred": p}) + "\n")
    res = subprocess.run([sys.executable, str(HERE / "score.py"), str(path)], capture_output=True, text=True)
    score = json.loads(res.stdout)
    print(name, score, flush=True)
    return score


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--eval-only", action="store_true")
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--targets", default="q_proj,k_proj,v_proj,o_proj")
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--max-minutes", type=float, default=20)
    a = ap.parse_args()

    outdir = HERE / a.out; outdir.mkdir(parents=True, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    tok = AutoTokenizer.from_pretrained(BASE, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(BASE, trust_remote_code=True, torch_dtype=dtype).to(device)

    train, practice, exam = (load_jsonl(HERE / f) for f in ("train.jsonl", "practice.jsonl", "exam.jsonl"))
    t0 = time.time()
    if not a.eval_only:
        from peft import LoraConfig, get_peft_model
        model = get_peft_model(model, LoraConfig(r=a.rank, lora_alpha=a.alpha, lora_dropout=a.dropout,
                                                 target_modules=a.targets.split(","), task_type="CAUSAL_LM"))
        model.print_trainable_parameters()
        data = [encode(tok, r) for r in train]
        opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr)
        steps = a.epochs * ((len(data) + a.batch - 1) // a.batch)
        sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 20) * max(0.0, 1 - s / steps))
        model.train(); step = 0
        for ep in range(a.epochs):
            g = torch.Generator().manual_seed(ep)
            order = torch.randperm(len(data), generator=g).tolist()
            for i in range(0, len(order), a.batch):
                b = [data[k] for k in order[i:i + a.batch]]
                L = max(len(x["input_ids"]) for x in b)
                pad = tok.pad_token_id or tok.eos_token_id
                ids = torch.tensor([x["input_ids"] + [pad] * (L - len(x["input_ids"])) for x in b]).to(device)
                lab = torch.tensor([x["labels"] + [-100] * (L - len(x["labels"])) for x in b]).to(device)
                att = (torch.arange(L)[None, :] < torch.tensor([len(x["input_ids"]) for x in b])[:, None]).long().to(device)
                loss = model(input_ids=ids, attention_mask=att, labels=lab).loss
                loss.backward(); opt.step(); sched.step(); opt.zero_grad(); step += 1
                if step % 20 == 0:
                    print(f"epoch {ep} step {step}/{steps} loss {loss.item():.4f}", flush=True)
                if (time.time() - t0) / 60 > a.max_minutes:
                    print("time cap reached", flush=True); break
        model.save_pretrained(outdir / "adapter")

    summary = {"config": vars(a), "minutes": round((time.time() - t0) / 60, 2),
               "practice": evaluate(model, tok, device, "practice", practice, outdir),
               "exam": evaluate(model, tok, device, "exam", exam, outdir)}
    (outdir / "summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
