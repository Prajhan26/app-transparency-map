#!/usr/bin/env python3
"""List every app x topic where the two next-70 readers (Grok, Codex) end up with different answers.
These are NOT shown on the site; this list is for a person (Prabhu) to settle.
Output: data/next70/disagreements.csv  (one row per app x topic, with both readers' supporting sentences)."""
import csv
from collections import defaultdict
from pathlib import Path
R = Path(__file__).resolve().parent.parent; N = R / "data/next70"
RANK = {"YES": 3, "NO": 2, "UNCLEAR": 1, "NOT_MENTIONED": 0}
names = {r["package"]: r["name"] for r in csv.DictReader(open(R / "data/apps_next70.csv"))}
out = []
for sheet in sorted(N.glob("reading_sheet*.csv")):
    tag = sheet.stem.replace("reading_sheet", "")
    fg, fc = N / f"read_grok{tag}.csv", N / f"read_codex{tag}.csv"
    if not (fg.exists() and fc.exists()):
        print(f"skip {sheet.name}: waiting for both readers"); continue
    cells = defaultdict(list)
    for r, g, c in zip(csv.DictReader(open(sheet)), csv.DictReader(open(fg)), csv.DictReader(open(fc))):
        cells[(r["package"], r["data_type"])].append((r["sentence"], g["answer"].strip(), c["answer"].strip()))
    for (p, t), rows in cells.items():
        fgr = max((x[1] for x in rows), key=RANK.get); fcx = max((x[2] for x in rows), key=RANK.get)
        if fgr == fcx: continue
        sg = next((x[0] for x in rows if x[1] == fgr), ""); sc = next((x[0] for x in rows if x[2] == fcx), "")
        out.append({"app": names.get(p, p), "package": p, "topic": t, "grok": fgr, "codex": fcx,
                    "grok_sentence": sg, "codex_sentence": sc, "your_answer": ""})
out.sort(key=lambda r: (r["app"], r["topic"]))
with open(N / "disagreements.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["app", "package", "topic", "grok", "codex", "grok_sentence", "codex_sentence", "your_answer"])
    w.writeheader(); w.writerows(out)
print(f"{len(out)} app x topic disagreements -> data/next70/disagreements.csv")
