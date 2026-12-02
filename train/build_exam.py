#!/usr/bin/env python3
"""Exam = real policy sentences where Grok and Claude independently agreed.
EVALUATION ONLY. Never train on this file (these labels came from AI reviewers)."""
import csv, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
seed = {r["id"]: r for r in csv.DictReader(open(ROOT / "data/seed_sheet.csv"))}
cl = {r["id"]: r for r in csv.DictReader(open(ROOT / "data/claude_labels.csv"))}
def norm(t, a): return ("none", "NOT_MENTIONED") if a == "NOT_MENTIONED" else (t, a)
out = []
for i, r in seed.items():
    g, c = norm(r["grok_type"], r["grok_answer"]), norm(cl[i]["claude_type"], cl[i]["claude_answer"])
    if g != c or g[1] == "UNCLEAR":
        continue
    t = g[0] if g[0] != "none" else r["suggested_type"]
    out.append({"id": i, "package": r["package"], "data_type": t, "sentence": r["sentence"], "answer": g[1]})
with open(ROOT / "train/exam.jsonl", "w") as f:
    for x in out: f.write(json.dumps(x) + "\n")
from collections import Counter
print(len(out), "exam rows", Counter(x["answer"] for x in out))
