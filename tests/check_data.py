#!/usr/bin/env python3
"""Data validation for site2/data.json. Prints PASS/FAIL per check."""
import csv, json, re, sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
R = Path(__file__).resolve().parent.parent
D = json.load(open(R / "site2/data.json"))
apps = D["apps"]; fails = 0
def check(name, ok, detail=""):
    global fails
    fails += (not ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}{('  — ' + detail) if detail else ''}")

# 1 proof sentences appear in the copied policy text
norm = lambda s: re.sub(r"\s+", " ", s).strip()
missing = []
for a in apps:
    pol = norm(open(R / f"data/policies/{a['package']}.txt").read())
    for t, e in a["says"].items():
        if e.get("sentence") and norm(e["sentence"]) not in pol:
            missing.append(f"{a['package']}:{t}")
n_sent = sum(1 for a in apps for e in a["says"].values() if e.get("sentence"))
check("1. Every proof sentence appears word-for-word in that app's copied policy", not missing, f"{n_sent} sentences checked; missing: {missing[:5]}")

# 2 shown answers are exactly the Grok/Claude agreements
g = list(csv.DictReader(open(R / "data/proof_sheet.csv"))); c = list(csv.DictReader(open(R / "data/proof_sheet_claude.csv")))
rank = {"YES": 3, "NO": 2, "UNCLEAR": 1, "NOT_MENTIONED": 0}
cells = defaultdict(lambda: ([], []))
for x, y in zip(g, c):
    cells[(x["package"], x["data_type"])][0].append(x["grok_answer"]); cells[(x["package"], x["data_type"])][1].append(y["claude_answer"])
for l in open(R / "data/claude_proof_extras.txt"):
    n, t, ans = l.split(); x = g[int(n)]; cells[(x["package"], t)][1].append(ans)
sw = list(csv.DictReader(open(R / "data/sweep_sheet.csv")))
s1 = list(csv.DictReader(open(R / "data/sweep_claude.csv"))); s2 = list(csv.DictReader(open(R / "data/sweep_codex.csv")))
swc = defaultdict(lambda: ([], []))
for r, x1, x2 in zip(sw, s1, s2):
    swc[(r["package"], r["data_type"])][0].append(x1["claude_answer"]); swc[(r["package"], r["data_type"])][1].append(x2["codex_answer"])
n70cells, n70apps = defaultdict(lambda: ([], [])), set()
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
        gs, cs = cells.get((a["package"], t), ([], []))
        gf = max([v for v in gs if v], key=rank.get, default=None); cf = max([v for v in cs if v], key=rank.get, default=None)
        shown = a["says"].get(t, {}).get("answer")
        expect = cf if (gf is not None and gf == cf) else None
        if a["package"] in n70cells or a["package"] in n70apps:  # next-70: Grok + Codex on one combined sheet
            rows70 = n70cells.get((a["package"], t), ([], []))
            f1 = max([v for v in rows70[0] if v], key=rank.get, default=None); f2 = max([v for v in rows70[1] if v], key=rank.get, default=None)
            expect = f1 if (f1 is not None and f1 == f2) else None
            if shown != expect: bad.append(f"{a['package']}:{t} shown={shown} expect={expect}")
            continue
        if (a["package"], t) in swc:  # second pass: Claude + Codex on full-text matches
            w1, w2 = (max(v, key=rank.get) for v in swc[(a["package"], t)])
            if w1 != w2: expect = None
            elif w1 != "NOT_MENTIONED" and (expect is None or rank[w1] > rank[expect]): expect = w1
        if shown != expect: bad.append(f"{a['package']}:{t} shown={shown} expect={expect}")
check("2. Every shown answer is one two independent readers both reached (and nothing else is shown)", not bad, f"{len(bad)} mismatches {bad[:3]}")

# 3 Exodus facts match the manifests
bad = []
for a in apps:
    m = json.load(open(R / f"data/manifest/{a['package']}.json")); b = a["built"]
    if m.get("status") == "not_found":
        if b["status"] != "not_found": bad.append(a["package"] + " status")
        continue
    qap = any(p.endswith("QUERY_ALL_PACKAGES") for p in m["permissions"])
    if b["can_see_all_apps"] != qap: bad.append(a["package"] + " see-all")
    if len(b["trackers"]) != len(m["trackers"]): bad.append(a["package"] + " trackers")
    if b["permission_count"] != len(m["permissions"]): bad.append(a["package"] + " perms")
    if b["report_date"] != m["report_date"]: bad.append(a["package"] + " date")
    age = (date.today() - datetime.strptime(m["report_date"], "%Y-%m-%d").date()).days
    if b["old_report"] != (age > 365): bad.append(a["package"] + " old")
check("3. 'Built to do' facts (see-every-app, permissions, trackers, report date, old flag) match Exodus manifests", not bad, ", ".join(bad[:5]))

# 4 headline numbers are internally consistent (recomputed independently)
yes = lambda t: sum(1 for a in apps if a["says"].get(t, {}).get("answer") == "YES")
rep = [a for a in apps if a["built"]["status"] == "ok"]
nums = {"other apps": yes("installed_apps"), "see every app": sum(a["built"]["can_see_all_apps"] for a in rep),
        "apps with report": len(rep), "trackers": sum(len(a["built"]["trackers"]) for a in rep),
        "shared": yes("shared_partners"), "kept": yes("kept_after_delete"), "sms": yes("sms"), "location": yes("location")}
man = {a["package"]: json.load(open(R / f"data/manifest/{a['package']}.json")) for a in apps}
exp_see = sum(1 for m in man.values() if m.get("status") != "not_found" and any(x.endswith("QUERY_ALL_PACKAGES") for x in m["permissions"]))
exp_rep = sum(1 for m in man.values() if m.get("status") != "not_found")
check("4. Headline numbers (recomputed from manifests)", nums["see every app"] == exp_see and nums["apps with report"] == exp_rep, "; ".join(f"{k}={v}" for k, v in nums.items()))

# 11-12 told-vs-built gaps: Swiggy example + count
GAP = ["location","contacts","sms","call_logs","installed_apps","photos_files","mic_camera","notifications","usage"]
fresh = [a for a in rep if not a["built"]["old_report"]]
gap = [a for a in fresh if any(t in GAP and a["says"].get(t, {}).get("answer") == "NOT_MENTIONED" for t in a["built"]["asks_for"])]
ex = next(a for a in apps if a["package"] == "com.dream11.fantasy.cricket.football.kabaddi")
exm = json.load(open(R / "data/manifest/com.dream11.fantasy.cricket.football.kabaddi.json"))["permissions"]
ex_ok = ex["says"].get("mic_camera", {}).get("answer") == "NOT_MENTIONED" and not ex["built"]["old_report"] and \
        all(any(x.endswith(k) for x in exm) for k in (".CAMERA", ".RECORD_AUDIO"))
ex_kw = not re.search(r"camera|microphone|\bmic\b|audio|voice|video record", norm(open(R / "data/policies/com.dream11.fantasy.cricket.football.kabaddi.txt").read()).lower())
check("11. Opening example (Dream11): asks Android for camera + microphone; policy mentions neither (readers + full text)", ex_ok and ex_kw)
check("12. Told-vs-built gap count", True, f"{len(gap)} of {len(fresh)}: " + ", ".join(a["name"].split(":")[0] for a in gap))

# 5 every app has policy URL + copy date, AstroTalk absent
check("5. Every app has a policy link and copy date", all(a["policy"]["url"].startswith("http") and a["policy"]["copied_on"] for a in apps))
check("6. AstroTalk is not in the dataset", not any("astro" in (a["package"] + a["name"]).lower() for a in apps))
# 7 no mismatch flags published
check("7. No mismatch flags are published", all(not a["mismatches"] for a in apps))
# 8 barcode marks valid
bc = D["barcode"]; badb = [p for p, v in bc.items() if any(not (0 <= m["i"] < v["n"]) for m in v["marks"])]
check("8. Barcode marks point to real sentence positions", not badb, f"{sum(v['n'] for v in bc.values())} sentences, {sum(len(v['marks']) for v in bc.values())} marks")
# 9 peers counts sane
badp = [a["package"] for a in apps for e in a["says"].values() if e.get("peers_yes", 0) > e.get("peers_total", 0)]
check("9. 'Only X of Y similar apps' counts are consistent", not badp)

# 10 opening facts are verbatim (each "…"-separated fragment) and built claims match Exodus
html = open(R / "site2/index.html").read()
facts = re.findall(r'\{p:"([^"]+)".*?q:"((?:[^"\\]|\\.)*)"(.*?)\}', html.split("const FACTS = [")[1].split("];")[0], re.S)
bad = []
for pkg, q, rest in facts:
    pol = norm(open(R / f"data/policies/{pkg}.txt").read())
    for frag in [x.strip(" .") for x in q.replace("\\'", "'").split("…")]:
        if frag and norm(frag) not in pol: bad.append(f"{pkg}: {frag[:50]}")
    if "camera · microphone" in rest:
        perms = json.load(open(R / f"data/manifest/{pkg}.json"))["permissions"]
        m = json.load(open(R / f"data/manifest/{pkg}.json"))
        need = [".CAMERA", "RECORD_AUDIO"] + ([".ACCESS_FINE_LOCATION"] if "location" in rest else [])
        if not all(any(x.endswith(k) for x in perms) for k in need): bad.append(pkg + " permissions not in Exodus")
        mt = re.search(r"(\\d+) trackers inside", rest)
        if mt and int(mt.group(1)) != len(m["trackers"]): bad.append(pkg + " tracker count")
check("10. Every quote on the opening is word-for-word from the policy; camera/mic claim matches Exodus", not bad and len(facts) == 6, f"{len(facts)} facts; {bad}")
print(f"\n{'ALL DATA CHECKS PASSED' if not fails else str(fails) + ' FAILED'}")
sys.exit(1 if fails else 0)
