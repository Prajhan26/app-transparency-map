#!/usr/bin/env python3
"""Split all policies into sentences, embed them with HobbyLM-Embed, and pick a balanced
set of sentences for people to label (data/seed_sheet.csv).

Also writes data/sentences.jsonl (every sentence, with its top-2 data types and margin) and
data/embeddings.npy, reused by later pipeline steps.

The suggested_type column is only a hint for the reviewer. It is never used as a label.
"""
import csv, json, re, random
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
POLICIES = DATA / "policies"
MODEL_ID = "harims95/hobbylm-embed-140m"

NEG = re.compile(r"\b(not|never|no|don't|do not|does not|doesn't|won't|will not|without)\b", re.I)
random.seed(42)


def split_sentences(text):
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"(?<=[.!?;])\s+(?=[A-Z(\"'“])", line)
        for p in parts:
            p = p.strip(" -•*\t")
            n = len(p.split())
            if 6 <= n <= 90:
                out.append(p)
    return out


def main():
    from sentence_transformers import SentenceTransformer
    probes = yaml.safe_load((ROOT / "pipeline" / "probes.yaml").read_text())
    types = list(probes)

    rows = []
    for txt in sorted(POLICIES.glob("*.txt")):
        pkg = txt.stem
        sents = split_sentences(txt.read_text())
        for i, s in enumerate(sents):
            rows.append({"package": pkg, "idx": i, "sentence": s,
                         "prev": sents[i - 1] if i else "",
                         "next": sents[i + 1] if i + 1 < len(sents) else ""})
    print(f"{len(rows)} sentences from {len(set(r['package'] for r in rows))} policies")

    model = SentenceTransformer(MODEL_ID, trust_remote_code=True, revision="21736fa88688e1a71b51c3db491113234ef93029")
    E = model.encode([r["sentence"] for r in rows], batch_size=64,
                     normalize_embeddings=True, show_progress_bar=True)
    cents = []
    for t in types:
        pe = model.encode(probes[t], normalize_embeddings=True)
        c = pe.mean(0)
        cents.append(c / np.linalg.norm(c))
    C = np.stack(cents)
    S = E @ C.T
    order = np.argsort(-S, axis=1)

    np.save(DATA / "embeddings.npy", E)
    with (DATA / "sentences.jsonl").open("w") as f:
        for r, s, o in zip(rows, S, order):
            r["top1"], r["top2"] = types[o[0]], types[o[1]]
            r["score1"], r["score2"] = float(s[o[0]]), float(s[o[1]])
            r["margin"] = r["score1"] - r["score2"]
            r["negation"] = bool(NEG.search(r["sentence"]))
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Pick a balanced set per data type: clear candidates, borderline ones, and negations.
    picked, seen = [], set()

    def take(cands, n, per_app=2):
        count = {}
        got = 0
        for r in cands:
            key = (r["package"], r["idx"])
            if key in seen or count.get(r["package"], 0) >= per_app:
                continue
            seen.add(key); count[r["package"]] = count.get(r["package"], 0) + 1
            picked.append(r); got += 1
            if got >= n:
                break

    for t in types:
        mine = [r for r in rows if r["top1"] == t]
        take(sorted(mine, key=lambda r: -r["score1"]), 10)                      # strongest
        take(sorted(mine, key=lambda r: r["margin"]), 6)                        # borderline
        take(sorted([r for r in mine if r["negation"]], key=lambda r: -r["score1"]), 4)  # denials
    rest = [r for r in rows if (r["package"], r["idx"]) not in seen]
    take(random.sample(rest, min(len(rest), 400)), 30, per_app=2)              # background
    random.shuffle(picked)

    header = ["id", "package", "sentence", "context", "suggested_type",
              "grok_type", "grok_answer", "final_type", "final_answer"]
    with (DATA / "seed_sheet.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        for r in picked:
            ctx = " ".join(x for x in (r["prev"], "[[" + r["sentence"] + "]]", r["next"]) if x)
            w.writerow([f"{r['package']}:{r['idx']}", r["package"], r["sentence"], ctx,
                        r["top1"], "", "", "", ""])
    by_type = {}
    for r in picked:
        by_type[r["top1"]] = by_type.get(r["top1"], 0) + 1
    print(f"seed_sheet.csv: {len(picked)} rows")
    print("by suggested type:", json.dumps(by_type))
    print("with negation words:", sum(r["negation"] for r in picked))


if __name__ == "__main__":
    main()
