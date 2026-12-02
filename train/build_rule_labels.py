#!/usr/bin/env python3
"""Training data for the HobbyLM-1B LoRA with NO human or AI labelling:
real privacy-policy sentences (written by the companies) + labels from fixed, readable rules.

- train.jsonl / practice.jsonl: sentences from the NEXT-70 apps only (practice = 15% of those apps, by app)
- exam.jsonl (rebuilt, evaluation only): sentences from the FIRST-30 apps where two independent readers agreed
  (Grok+Claude, or Claude+Codex in the sweep). Never trained on. Different apps from training.
"""
import csv, json, random, re
from collections import Counter, defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
random.seed(7)

TOPIC = {  # words that put a sentence "on topic"
 "location": r"\blocation\b|\bgps\b|geo-?location", "contacts": r"\bcontacts\b|address book|phone ?book|contact list",
 "sms": r"\bsms\b|text messages?", "call_logs": r"call logs?|call history", "installed_apps": r"installed app|installed applic|other app(lication)?s on|apps installed",
 "photos_files": r"\bphotos?\b|gallery|\bmedia files?\b|files (stored|on your)", "mic_camera": r"\bcamera\b|microphone",
 "notifications": r"notification", "device_ids": r"device id|identifier|\bimei\b|advertising id",
 "financial": r"bank account|card details|credit (card|score|report|information)|income|salary",
 "usage": r"usage data|browsing|how you use|in-app activity|pages? (you )?view",
 "shared_partners": r"\bshare\b|\bdisclose\b|third[- ]part(y|ies)|advertis", "kept_after_delete": r"(retain|keep|store)\w*.{0,60}(after|following).{0,30}(delet|clos|terminat)",
}
NEG = r"\b(do not|does not|don't|doesn't|will not|won't|shall not|never|neither|nor|not)\b.{0,50}\b(collect|access|read|store|share|sell|disclose|use|monitor|track)\w*|\b(not|never) (be )?(collected|accessed|read|stored|shared|sold|disclosed)\b|\bno [a-z ]{0,30}(is|are) (collected|accessed|read|stored)"
ACT = r"\b(we|our|the (app|application|platform|company))\b.{0,80}\b(collect|access|read|obtain|gather|record|monitor|store|use|process|receive|share|disclose|transfer|retain|keep)\w*|\b(collected|accessed|obtained|gathered|recorded|monitored|stored|shared|disclosed)\b"
SEND = r"\b(send|sent|sending|deliver|notify|receive)\w*\b.{0,40}\b(you|your)\b.{0,40}\b(sms|text messages?|notifications?)\b|\bsms (updates|alerts|notifications)\b"
ROLE = r"\b(delivery partners?|drivers?|captains?|merchants?|sellers?|vendors?|restaurant partners?)\b"

def label(sentence, t):
    s = sentence.lower()
    if not re.search(TOPIC[t], s): return "NOT_MENTIONED"
    if t in ("sms", "notifications") and re.search(SEND, s) and not re.search(r"\b(read|access|monitor)\w*", s): return "NOT_MENTIONED"
    if re.search(ROLE, s): return None          # role-only: skip (ambiguous)
    if re.search(NEG, s): return "NO"
    if re.search(ACT, s): return "YES"
    return None                                  # on topic but no clear verb: skip

types = list(TOPIC)
n70 = [json.loads(l) for f in sorted((R / "data/next70").glob("sentences*.jsonl")) for l in open(f)]
apps = sorted({r["package"] for r in n70}); random.shuffle(apps)
practice_apps = set(apps[: max(1, len(apps) * 15 // 100)])
rows = defaultdict(list)
for r in n70:
    for t in types:
        y = label(r["sentence"], t)
        if y is None: continue
        rows[(y, "practice" if r["package"] in practice_apps else "train")].append({"data_type": t, "sentence": r["sentence"], "answer": y, "package": r["package"]})
out = {}
for split in ("train", "practice"):
    yes, no, nm = rows[("YES", split)], rows[("NO", split)], rows[("NOT_MENTIONED", split)]
    random.shuffle(nm)
    nm = nm[: len(yes) + len(no)]                # keep classes roughly balanced
    data = yes + no + nm; random.shuffle(data)
    out[split] = data
    with open(R / f"train/{split}.jsonl", "w") as f:
        for x in data: f.write(json.dumps(x, ensure_ascii=False) + "\n")
    print(split, len(data), Counter(x["answer"] for x in data))

# exam: first-30 apps, sentences where two independent readers agreed (evaluation only)
exam = []
seen = set()
def addx(pkg, t, sent, ans, src):
    k = (sent, t)
    if k in seen or ans not in ("YES", "NO", "NOT_MENTIONED"): return
    seen.add(k); exam.append({"package": pkg, "data_type": t, "sentence": sent, "answer": ans, "agreed_by": src})
for r in map(json.loads, open(R / "train/exam.jsonl")) if (R / "train/exam.jsonl").exists() else []:
    addx(r["package"], r["data_type"], r["sentence"], r["answer"], r.get("agreed_by", "grok+claude"))
for a, b in zip(csv.DictReader(open(R / "data/proof_sheet.csv")), csv.DictReader(open(R / "data/proof_sheet_claude.csv"))):
    if a["grok_answer"] == b["claude_answer"]: addx(a["package"], a["data_type"], a["sentence"], a["grok_answer"], "grok+claude")
for a, b, c in zip(csv.DictReader(open(R / "data/sweep_sheet.csv")), csv.DictReader(open(R / "data/sweep_claude.csv")), csv.DictReader(open(R / "data/sweep_codex.csv"))):
    if b["claude_answer"] == c["codex_answer"]: addx(a["package"], a["data_type"], a["sentence"], b["claude_answer"], "claude+codex")
assert not ({x["package"] for x in exam} & set(apps)), "exam and training apps overlap"
with open(R / "train/exam.jsonl", "w") as f:
    for x in exam: f.write(json.dumps(x, ensure_ascii=False) + "\n")
print("exam", len(exam), Counter(x["answer"] for x in exam), "| apps:", len({x['package'] for x in exam}), "(none used in training)")

# how good are the rules themselves on the exam? (the bar the LoRA should beat)
ok = sum(label(x["sentence"], x["data_type"]) == x["answer"] for x in exam)
cov = sum(label(x["sentence"], x["data_type"]) is not None for x in exam)
print(f"rules alone on exam: {ok}/{len(exam)} correct ({ok/len(exam):.0%}); rules abstain on {len(exam)-cov}")
