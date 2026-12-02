#!/usr/bin/env python3
"""For every app x data type, HobbyLM-Embed picks the 2 policy sentences closest in meaning
to that data type. Output data/proof_sheet.csv for two independent readers (Grok, Claude).
Sentences already agreed by both readers in the seed sheet are pre-filled."""
import csv, json
from pathlib import Path
import numpy as np, yaml
from sentence_transformers import SentenceTransformer
ROOT = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for l in open(ROOT / "data/sentences.jsonl")]
E = np.load(ROOT / "data/embeddings.npy")
probes = yaml.safe_load(open(ROOT / "pipeline/probes.yaml"))
types = list(probes)
m = SentenceTransformer("harims95/hobbylm-embed-140m", trust_remote_code=True, revision="21736fa88688e1a71b51c3db491113234ef93029")
C = []
for t in types:
    c = m.encode(probes[t], normalize_embeddings=True).mean(0); C.append(c / np.linalg.norm(c))
S = E @ np.stack(C).T
exam = {json.loads(l)["id"]: json.loads(l) for l in open(ROOT / "train/exam.jsonl")}
pk = np.array([r["package"] for r in rows])
out = []
for app in sorted(set(pk)):
    ix = np.where(pk == app)[0]
    for k, t in enumerate(types):
        best = ix[np.argsort(-S[ix, k])][:2]
        for rank, i in enumerate(best):
            r = rows[i]; sid = f"{r['package']}:{r['idx']}"
            pre = exam.get(sid)
            pre_ans = pre["answer"] if pre and pre["data_type"] == t else ""
            ctx = " ".join(x for x in (r["prev"], "[[" + r["sentence"] + "]]", r["next"]) if x)
            out.append({"id": f"{sid}|{t}", "package": app, "data_type": t, "rank": rank + 1,
                        "embed_score": round(float(S[i, k]), 3), "sentence": r["sentence"],
                        "context": ctx, "prefilled": pre_ans,
                        "grok_answer": pre_ans, "claude_answer": pre_ans})
with open(ROOT / "data/proof_sheet.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
print(len(out), "rows;", sum(1 for o in out if o["prefilled"]), "pre-filled from agreed seed labels")
