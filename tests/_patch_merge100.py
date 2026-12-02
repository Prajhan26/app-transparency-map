"""One-off: teach build_results.py to merge the next-70 apps (Grok + Codex readings)."""
from pathlib import Path
R = Path(__file__).resolve().parent.parent
p = R / "pipeline/build_results.py"; s = p.read_text()

# 1) after the sweep block and before peers: add next-70 cells + apps
hook = "    # peers: same group; how many peers' policies say YES for the same type"
add = '''    # Next 70 apps (pipeline/build_next70.py): one reading sheet per batch, two independent readers
    # (Grok, Codex). Same rule: an answer is shown only when both readers reach it.
    N70 = D / "next70"
    extra_apps, n70_sentences = [], 0
    if N70.exists():
        all70 = {r["package"]: r for r in csv.DictReader(open(D / "apps_next70.csv"))}
        for sheet in sorted(N70.glob("reading_sheet*.csv")):
            tag = sheet.stem.replace("reading_sheet", "")
            fg, fc = N70 / f"read_grok{tag}.csv", N70 / f"read_codex{tag}.csv"
            if not (fg.exists() and fc.exists()):
                print(f"next70: skipping {sheet.name} (waiting for both readers)"); continue
            rs, g2, c2 = (list(csv.DictReader(open(x))) for x in (sheet, fg, fc))
            assert [r["id"] for r in rs] == [r["id"] for r in g2] == [r["id"] for r in c2], f"{sheet.name}: reader rows don't match"
            cells70 = defaultdict(list)
            for r, x, y in zip(rs, g2, c2):
                cells70[(r["package"], r["data_type"])].append((r["sentence"], float(r["embed_score"]), x["answer"].strip(), y["answer"].strip()))
            pk_in = sorted({r["package"] for r in rs})
            n70_sentences += sum(1 for _ in open(N70 / f"sentences{tag}.jsonl"))
            for pkg in pk_in:
                a = all70[pkg]; extra_apps.append(a)
                m = re.search(r"Group:\\s*([^.]+)\\.", a["notes"])
                groups[pkg] = (lambda g: g[:1].upper() + g[1:])(m.group(1).strip()) if m else a["store_category"]
                says = {}
                for t, _, _ in TYPES:
                    rows = cells70.get((pkg, t), [])
                    total_cells += 1
                    f1, f2 = final([x[2] for x in rows if x[2]]), final([x[3] for x in rows if x[3]])
                    if f1 is None or f1 != f2:
                        continue
                    e = {"answer": f1}
                    if f1 in ("YES", "NO", "UNCLEAR"):
                        best = max((x for x in rows if x[2] == f1 and x[3] == f1), key=lambda x: x[1], default=None) \\
                            or max((x for x in rows if x[2] == f1), key=lambda x: x[1])
                        e["sentence"] = best[0]
                        e["keyword_would_miss"] = not re.search(KW[t], best[0], re.I)
                    says[t] = e
                says_all[pkg] = says
        print(f"next70: {len(extra_apps)} apps merged")
    apps = apps + extra_apps

'''
assert hook in s
s = s.replace(hook, add + hook, 1)

# 2) sentences_read counts both batches
s = s.replace('"sentences_read": sum(1 for _ in open(D / "sentences.jsonl")),',
              '"sentences_read": sum(1 for _ in open(D / "sentences.jsonl")) + n70_sentences,', 1)
p.write_text(s)

# 3) barcode builder: include next-70 sentence files
b = R / "pipeline/build_site2_data.py"; t = b.read_text()
t = t.replace('''for l in open(R / "data/sentences.jsonl"):
    s = json.loads(l); by[s["package"]].append(s)''', '''for f in [R / "data/sentences.jsonl", *sorted((R / "data/next70").glob("sentences*.jsonl"))]:
    for l in open(f):
        s = json.loads(l); by[s["package"]].append(s)''')
b.write_text(t)
print("merge step added")
