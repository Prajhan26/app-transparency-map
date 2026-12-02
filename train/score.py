#!/usr/bin/env python3
"""Fixed scorer. Usage: score.py predictions.jsonl  (rows: {"id"/"sentence", "answer", "pred"})
cost = 5*wrong YES + 2*wrong NO + 1*other mistakes. Lower is better. Do not edit."""
import json, sys
from collections import Counter
rows = [json.loads(l) for l in open(sys.argv[1])]
cost, c = 0, Counter()
for r in rows:
    p, a = r["pred"], r["answer"]
    if p == a: c["correct"] += 1; continue
    if p == "YES": cost += 5; c["wrong_yes"] += 1
    elif p == "NO": cost += 2; c["wrong_no"] += 1
    else: cost += 1; c["other_wrong"] += 1
n = len(rows)
print(json.dumps({"n": n, "accuracy": round(c["correct"] / n, 3), "cost": cost, **c}))
