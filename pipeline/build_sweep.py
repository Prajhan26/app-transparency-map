#!/usr/bin/env python3
"""Full-text sweep: for every app x topic shown as NOT_MENTIONED or not checked, find every
policy sentence that uses that topic's words, ranked by HobbyLM-Embed closeness to the topic.
Output data/sweep_sheet.csv for two independent readers."""
import csv, json, re
from pathlib import Path
import numpy as np, yaml
from sentence_transformers import SentenceTransformer
R = Path(__file__).resolve().parent.parent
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
D = json.load(open(R / "site/results.json"))
rows = [json.loads(l) for l in open(R / "data/sentences.jsonl")]
E = np.load(R / "data/embeddings.npy")
probes = yaml.safe_load(open(R / "pipeline/probes.yaml")); types = list(probes)
m = SentenceTransformer("harims95/hobbylm-embed-140m", trust_remote_code=True, revision="21736fa88688e1a71b51c3db491113234ef93029")
C = np.stack([(lambda c: c / np.linalg.norm(c))(m.encode(probes[t], normalize_embeddings=True).mean(0)) for t in types])
S = E @ C.T
already = {(r["package"], r["data_type"], r["sentence"]) for r in csv.DictReader(open(R / "data/proof_sheet.csv"))}
out = []
for a in D["apps"]:
    p = a["package"]
    for k, t in enumerate(types):
        e = a["says"].get(t)
        if e and e["answer"] != "NOT_MENTIONED":
            continue
        cand = [(i, r) for i, r in enumerate(rows) if r["package"] == p and re.search(KW[t], r["sentence"], re.I)
                and (p, t, r["sentence"]) not in already]
        cand.sort(key=lambda x: -S[x[0], k])
        for i, r in cand[:6]:
            ctx = " ".join(x for x in (r["prev"], "[[" + r["sentence"] + "]]", r["next"]) if x)
            out.append({"id": f"{p}:{r['idx']}|{t}", "package": p, "data_type": t, "was": e["answer"] if e else "not_checked",
                        "embed_score": round(float(S[i, k]), 3), "sentence": r["sentence"], "context": ctx,
                        "claude_answer": "", "codex_answer": ""})
with open(R / "data/sweep_sheet.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
from collections import Counter
print(len(out), "sentences to read;", len({(o["package"], o["data_type"]) for o in out}), "cells;", Counter(o["data_type"] for o in out).most_common())
