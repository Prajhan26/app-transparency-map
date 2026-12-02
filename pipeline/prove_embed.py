#!/usr/bin/env python3
"""Where does HobbyLM-Embed beat plain keyword search? Measured on real policy sentences
that two independent reviewers (Grok, Claude) agreed on. Evaluation only."""
import json, re
from collections import defaultdict
KW = {  # what a person would naturally type into a search box
 "location": r"locat|gps", "contacts": r"contacts?\b|address book|contact list",
 "sms": r"\bsms|text message", "call_logs": r"call log|call histor|call details",
 "installed_apps": r"installed app|installed applic|apps installed|applications installed",
 "photos_files": r"photo|gallery|\bfiles?\b|media", "mic_camera": r"camera|microphone",
 "notifications": r"notification", "device_ids": r"device id|identifier|imei",
 "financial": r"bank|card|credit|income|salary|financial", "usage": r"usage|browsing|activity",
 "shared_partners": r"\bshar|third.part|partner|advertis", "kept_after_delete": r"retain|retention",
}
exam = [json.loads(l) for l in open("train/exam.jsonl")]
sents = {f"{r['package']}:{r['idx']}": r for r in map(json.loads, open("data/sentences.jsonl"))}
yes = [r for r in exam if r["answer"] == "YES"]
missed = [r for r in yes if not re.search(KW[r["data_type"]], r["sentence"], re.I)]
found_by_embed = [r for r in missed if sents[r["id"]]["top1"] == r["data_type"]]
print(f"Confirmed YES sentences: {len(yes)}")
print(f"Keyword search would MISS: {len(missed)} ({100*len(missed)/len(yes):.0f}%)")
print(f"  of those, HobbyLM-Embed sorted into the right type on its own: {len(found_by_embed)}")
for r in missed[:10]:
    e = sents[r["id"]]["top1"]
    print(f"  [{r['data_type']:15}] embed→{e:15} {'✓' if e == r['data_type'] else ' '} {r['sentence'][:120]}")
# keyword false alarms: keyword hits on sentences reviewers said are NOT about that type
fa = defaultdict(list)
for r in exam:
    for t, kw in KW.items():
        if re.search(kw, r["sentence"], re.I) and not (r["data_type"] == t and r["answer"] in ("YES", "NO")):
            fa[t].append(r["sentence"])
print("\nKeyword false alarms (keyword matches, but sentence isn't about it):")
for t in ("sms", "contacts", "notifications", "location"):
    print(f"  {t}: {len(fa[t])}  e.g. {fa[t][0][:110] if fa[t] else ''}")
