#!/usr/bin/env python3
"""Next 70 apps: split policies, embed with HobbyLM-Embed, and build ONE reading sheet per app x topic:
the 2 sentences closest in meaning to the topic + up to 3 more sentences that use the topic's words
(ranked by closeness). This folds the full-text sweep into the first pass.

Outputs (data/next70/): sentences.jsonl, embeddings.npy, reading_sheet.csv
Run again after missing policies arrive; already-embedded apps are reused.
"""
import csv, json, re, sys
from pathlib import Path
import numpy as np, yaml
from sentence_transformers import SentenceTransformer

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "pipeline"))
from build_seed_sheet import split_sentences  # same splitter as the first 30
# Same topic words as pipeline/build_sweep.py (copied, not imported: that script runs on import)
KW = {
 "location": r"locat|\bgps\b|geo-?locat",
 "contacts": r"\bcontacts\b|address book|phone ?book|contact list|\bdirectory\b",
 "sms": r"\bsms|text messages?",
 "call_logs": r"call logs?|call histor|call details|call records?",
 "installed_apps": r"installed|other app|applications on|apps on your|package",
 "photos_files": r"photo|gallery|\bmedia\b|\bfiles?\b|storage",
 "mic_camera": r"camera|microphone|\baudio\b|\bvoice\b",
 "notifications": r"notification",
 "device_ids": r"identifier|device id|\bimei\b|advertising id|android id|serial number",
 "financial": r"\bbank|\bcard\b|credit|income|salary|financial|\bupi\b",
 "usage": r"usage|browsing|activity|interaction|clickstream|analytics",
 "shared_partners": r"\bshar|third.part|partner|advertis|disclos",
 "kept_after_delete": r"retain|retention|archive|backup",
}

import argparse
ap = argparse.ArgumentParser()
ap.add_argument("--only", nargs="*", help="only these packages (e.g. policies that arrived late)")
ap.add_argument("--tag", default="", help="suffix for output files, e.g. 'b' -> reading_sheet_b.csv")
args = ap.parse_args()
OUT = R / "data/next70"; OUT.mkdir(exist_ok=True)
SUF = f"_{args.tag}" if args.tag else ""
if (OUT / f"reading_sheet{SUF}.csv").exists():
    sys.exit(f"refusing to overwrite data/next70/reading_sheet{SUF}.csv (readers may be using it); pass a new --tag")
MODEL = "harims95/hobbylm-embed-140m"

apps = [r for r in csv.DictReader(open(R / "data/apps_next70.csv")) if (R / f"data/policies/{r['package']}.txt").exists()
        and (not args.only or r["package"] in args.only)]
rows = []
for a in apps:
    sents = split_sentences((R / f"data/policies/{a['package']}.txt").read_text())
    for i, s in enumerate(sents):
        rows.append({"package": a["package"], "idx": i, "sentence": s,
                     "prev": sents[i - 1] if i else "", "next": sents[i + 1] if i + 1 < len(sents) else ""})
print(f"{len(apps)} policies, {len(rows)} sentences")

m = SentenceTransformer(MODEL, trust_remote_code=True, revision="21736fa88688e1a71b51c3db491113234ef93029")
E = m.encode([r["sentence"] for r in rows], batch_size=64, normalize_embeddings=True, show_progress_bar=False)
np.save(OUT / f"embeddings{SUF}.npy", E)
with open(OUT / f"sentences{SUF}.jsonl", "w") as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")

probes = yaml.safe_load(open(R / "pipeline/probes.yaml")); types = list(probes)
C = np.stack([(lambda c: c / np.linalg.norm(c))(m.encode(probes[t], normalize_embeddings=True).mean(0)) for t in types])
S = E @ C.T
pk = np.array([r["package"] for r in rows])
out = []
for a in apps:
    ix = np.where(pk == a["package"])[0]
    for k, t in enumerate(types):
        order = ix[np.argsort(-S[ix, k])]
        pick = list(order[:2]) + [i for i in order[2:] if re.search(KW[t], rows[i]["sentence"], re.I)][:3]
        for i in pick:
            r = rows[i]
            ctx = " ".join(x for x in (r["prev"], "[[" + r["sentence"] + "]]", r["next"]) if x)
            out.append({"id": f"{r['package']}:{r['idx']}|{t}", "package": r["package"], "data_type": t,
                        "source": "meaning" if i in order[:2] else "words", "embed_score": round(float(S[i, k]), 3),
                        "sentence": r["sentence"], "context": ctx})
with open(OUT / f"reading_sheet{SUF}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(f"reading_sheet{SUF}.csv: {len(out)} rows for {len(apps)} apps x {len(types)} topics")
