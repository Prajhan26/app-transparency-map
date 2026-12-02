#!/usr/bin/env python3
"""Expand human-written template sentences into training examples.

Input:  data/examples_to_write.csv  (sentence, answer, note) written by people.
Output: train/train.jsonl, train/practice.jsonl  ({"data_type","sentence","answer"})

For each template with ___: fill with every data type -> its own answer for that type,
and also ask about a DIFFERENT type -> NOT_MENTIONED (teaches the model to check the topic).
Templates are split 80/20 by template (never the same template in both files).
"""
import csv, json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILL = {  # data type -> plain words that fill the blank
    "location": "location", "contacts": "contact list", "sms": "SMS messages",
    "call_logs": "call history", "installed_apps": "list of installed apps",
    "photos_files": "photos and files", "mic_camera": "microphone and camera",
    "notifications": "notifications", "device_ids": "device identifiers",
    "financial": "bank account details", "usage": "in-app activity",
}
ALL = list(FILL) + ["shared_partners", "kept_after_delete"]
random.seed(0)

rows = [r for r in csv.DictReader(open(ROOT / "data/examples_to_write.csv"))
        if r["sentence"].strip() and r["answer"].strip() in {"YES", "NO", "NOT_MENTIONED"}
        and not r.get("note", "").startswith("EXAMPLE")]
random.shuffle(rows)
cut = max(1, int(len(rows) * 0.8))
splits = {"train": rows[:cut], "practice": rows[cut:]}
for name, part in splits.items():
    out = []
    for r in part:
        s, a = r["sentence"].strip(), r["answer"].strip()
        if "___" in s:
            for t, words in FILL.items():
                filled = s.replace("___", words)
                out.append({"data_type": t, "sentence": filled, "answer": a})
                other = random.choice([x for x in ALL if x != t])
                out.append({"data_type": other, "sentence": filled, "answer": "NOT_MENTIONED"})
        else:
            for t in random.sample(ALL, 4):
                out.append({"data_type": t, "sentence": s, "answer": a})
    random.shuffle(out)
    with open(ROOT / f"train/{name}.jsonl", "w") as f:
        for x in out:
            f.write(json.dumps(x) + "\n")
    print(name, len(part), "templates ->", len(out), "examples")
