#!/usr/bin/env python3
"""site/results.json + per-policy sentence barcode -> site2/data.json"""
import json
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent
res = json.load(open(R / "site/results.json"))
by = defaultdict(list)
for f in [R / "data/sentences.jsonl", *sorted((R / "data/next70").glob("sentences*.jsonl"))]:
    for l in open(f):
        s = json.loads(l); by[s["package"]].append(s)
bar = {}
for a in res["apps"]:
    pos = {s["sentence"]: s["idx"] for s in by[a["package"]]}
    bar[a["package"]] = {"n": len(by[a["package"]]), "marks": [{"i": pos[e["sentence"]], "t": t}
        for t, e in a["says"].items() if e.get("answer") == "YES" and e.get("sentence") in pos]}
res["barcode"] = bar
json.dump(res, open(R / "site2/data.json", "w"), ensure_ascii=False)
print("site2/data.json:", len(res["apps"]), "apps,", sum(len(v["marks"]) for v in bar.values()), "marks")
