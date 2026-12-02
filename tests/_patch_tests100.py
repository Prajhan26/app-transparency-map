"""One-off: extend data checks 2 and 4 to cover the next-70 apps."""
from pathlib import Path
import sys
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
p = R / "tests/check_data.py"; s = p.read_text()

old2 = '''        if (a["package"], t) in swc:  # second pass: Claude + Codex on full-text matches'''
new2 = '''        if a["package"] in n70cells or a["package"] in n70apps:  # next-70: Grok + Codex on one combined sheet
            rows70 = n70cells.get((a["package"], t), ([], []))
            f1 = max([v for v in rows70[0] if v], key=rank.get, default=None); f2 = max([v for v in rows70[1] if v], key=rank.get, default=None)
            expect = f1 if (f1 is not None and f1 == f2) else None
            if shown != expect: bad.append(f"{a['package']}:{t} shown={shown} expect={expect}")
            continue
        if (a["package"], t) in swc:  # second pass: Claude + Codex on full-text matches'''
assert old2 in s; s = s.replace(old2, new2, 1)

old_pre = '''bad = []
for a in apps:
    for t in [d["id"] for d in D["data_types"]]:
        gs, cs = cells.get((a["package"], t), ([], []))'''
new_pre = '''n70cells, n70apps = defaultdict(lambda: ([], [])), set()
for sheet in sorted((R / "data/next70").glob("reading_sheet*.csv")) if (R / "data/next70").exists() else []:
    tag = sheet.stem.replace("reading_sheet", "")
    fg, fc = R / f"data/next70/read_grok{tag}.csv", R / f"data/next70/read_codex{tag}.csv"
    if not (fg.exists() and fc.exists()): continue
    for r, x, y in zip(csv.DictReader(open(sheet)), csv.DictReader(open(fg)), csv.DictReader(open(fc))):
        n70apps.add(r["package"])
        n70cells[(r["package"], r["data_type"])][0].append(x["answer"].strip()); n70cells[(r["package"], r["data_type"])][1].append(y["answer"].strip())
bad = []
for a in apps:
    for t in [d["id"] for d in D["data_types"]]:
        gs, cs = cells.get((a["package"], t), ([], []))'''
assert old_pre in s; s = s.replace(old_pre, new_pre, 1)
s = s.replace('check("2. Every shown answer is one Grok and Claude both reached (and nothing else is shown)"',
              'check("2. Every shown answer is one two independent readers both reached (and nothing else is shown)"', 1)

old4 = '''check("4. Headline numbers (recomputed)", nums["see every app"] == 4 and nums["apps with report"] == 29,'''
new4 = '''man = {a["package"]: json.load(open(R / f"data/manifest/{a['package']}.json")) for a in apps}
exp_see = sum(1 for m in man.values() if m.get("status") != "not_found" and any(x.endswith("QUERY_ALL_PACKAGES") for x in m["permissions"]))
exp_rep = sum(1 for m in man.values() if m.get("status") != "not_found")
check("4. Headline numbers (recomputed from manifests)", nums["see every app"] == exp_see and nums["apps with report"] == exp_rep,'''
assert old4 in s; s = s.replace(old4, new4, 1)
p.write_text(s)
print("tests extended for 100 apps:", p)
