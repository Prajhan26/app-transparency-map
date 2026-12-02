#!/usr/bin/env python3
"""Combine policy answers (proof sheet) + Exodus manifests into site/results.json.

Publishing rule: a "They say" answer is shown only when Grok and Claude reached the same
final answer for that app + data type. Until Grok's column is filled, run with --preview
to see Claude-only results (the site then shows a banner and it must not be published).
"""
import argparse, csv, json, re
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "data"
TODAY = date.today()

TYPES = [("location", "Your location", "📍"), ("contacts", "Your contacts", "👥"),
         ("sms", "Your SMS", "💬"), ("call_logs", "Your call history", "📞"),
         ("installed_apps", "Your other apps", "📱"), ("photos_files", "Your photos & files", "🖼"),
         ("mic_camera", "Your mic & camera", "🎙"), ("notifications", "Your notifications", "🔔"),
         ("device_ids", "Your device IDs", "🆔"), ("financial", "Your financial info", "💰"),
         ("usage", "What you do in apps", "🧭"),
         ("shared_partners", "Shared with partners / advertisers", "🤝"),
         ("kept_after_delete", "Kept after you delete your account", "⏳")]
PERM = {  # Android permission -> data type (CONTRACTS.md §7)
    "ACCESS_FINE_LOCATION": "location", "ACCESS_COARSE_LOCATION": "location",
    "ACCESS_BACKGROUND_LOCATION": "location", "READ_CONTACTS": "contacts",
    "READ_SMS": "sms", "RECEIVE_SMS": "sms", "READ_CALL_LOG": "call_logs",
    "QUERY_ALL_PACKAGES": "installed_apps", "READ_MEDIA_IMAGES": "photos_files",
    "READ_MEDIA_VIDEO": "photos_files", "READ_EXTERNAL_STORAGE": "photos_files",
    "RECORD_AUDIO": "mic_camera", "CAMERA": "mic_camera",
    "BIND_NOTIFICATION_LISTENER_SERVICE": "notifications",
    "READ_PHONE_STATE": "device_ids", "AD_ID": "device_ids",
    "PACKAGE_USAGE_STATS": "usage", "BIND_ACCESSIBILITY_SERVICE": "usage",
}
KW = {  # what a person would type into a search box (for the "keyword search would miss this" tag)
    "location": r"locat|gps", "contacts": r"contacts?\b|address book|contact list",
    "sms": r"\bsms|text message", "call_logs": r"call log|call histor|call details",
    "installed_apps": r"installed app|installed applic|apps installed|applications installed",
    "photos_files": r"photo|gallery|\bfiles?\b|media", "mic_camera": r"camera|microphone",
    "notifications": r"notification", "device_ids": r"device id|identifier|imei",
    "financial": r"bank|card|credit|income|salary|financial", "usage": r"usage|browsing|activity",
    "shared_partners": r"\bshar|third.part|partner|advertis", "kept_after_delete": r"retain|retention",
}
RANK = {"YES": 3, "NO": 2, "UNCLEAR": 1, "NOT_MENTIONED": 0}


def final(answers):
    """Per app+type: YES if any sentence says YES, else NO, else UNCLEAR, else NOT_MENTIONED."""
    return max(answers, key=lambda a: RANK[a]) if answers else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true", help="Claude-only answers, not for publishing")
    args = ap.parse_args()

    apps = list(csv.DictReader(open(D / "apps.csv")))
    sheet = list(csv.DictReader(open(D / "proof_sheet.csv")))
    mine = list(csv.DictReader(open(D / "proof_sheet_claude.csv")))
    extras = [l.split() for l in open(D / "claude_proof_extras.txt") if l.strip()]

    # rows per (app, type): (sentence, embed_score, grok, claude)
    cells = defaultdict(list)
    for n, (g, c) in enumerate(zip(sheet, mine)):
        cells[(g["package"], g["data_type"])].append(
            (g["sentence"], float(g["embed_score"]), g["grok_answer"], c["claude_answer"]))
    for n, t, ans in extras:  # multi-topic sentences: also a YES for another topic
        g = sheet[int(n)]
        grok_extra = ""  # Grok did not read extras; they need its confirmation to publish
        cells[(g["package"], t)].append((g["sentence"], float(g["embed_score"]), grok_extra, ans))

    groups = {}
    for a in apps:
        m = re.search(r"Group:\s*([^.]+)\.", a["notes"])
        groups[a["package"]] = ((lambda g: g[:1].upper() + g[1:])(m.group(1).strip()) if m else a["store_category"])

    says_all, agree, total_cells = {}, 0, 0
    for a in apps:
        p = a["package"]
        says = {}
        for t, _, _ in TYPES:
            rows = cells.get((p, t), [])
            c_fin = final([r[3] for r in rows if r[3]])
            g_fin = final([r[2] for r in rows if r[2]])
            total_cells += 1
            ok = args.preview or (g_fin is not None and g_fin == c_fin)
            if c_fin is None or not ok:
                continue
            agree += 1
            ans = c_fin
            entry = {"answer": ans}
            if ans in ("YES", "NO", "UNCLEAR"):
                best = max((r for r in rows if r[3] == ans), key=lambda r: r[1])
                entry["sentence"] = best[0]
                entry["keyword_would_miss"] = not re.search(KW[t], best[0], re.I)
            says[t] = entry
        says_all[p] = says

    # Full-text sweep (pipeline/build_sweep.py): two more independent readers (Claude, Codex) on every
    # policy sentence that uses a topic's words, for cells that were NOT_MENTIONED or not checked.
    sw_path = D / "sweep_sheet.csv"
    if sw_path.exists() and (D / "sweep_codex.csv").exists():
        sw = list(csv.DictReader(open(sw_path)))
        cl = list(csv.DictReader(open(D / "sweep_claude.csv")))
        cx = list(csv.DictReader(open(D / "sweep_codex.csv")))
        assert [r["id"] for r in sw] == [r["id"] for r in cl] == [r["id"] for r in cx]
        swc = defaultdict(list)
        for r, a1, a2 in zip(sw, cl, cx):
            swc[(r["package"], r["data_type"])].append((r["sentence"], float(r["embed_score"]), a1["claude_answer"], a2["codex_answer"]))
        changed = hidden = 0
        for (p, t), rows in swc.items():
            f1, f2 = final([x[2] for x in rows]), final([x[3] for x in rows])
            cur = says_all[p].get(t)
            if f1 != f2:  # readers disagree on whether the policy says more -> don't show a confident answer
                if cur is not None and not args.preview:
                    says_all[p].pop(t); hidden += 1
                continue
            if f1 == "NOT_MENTIONED":
                continue  # both readers confirm: nothing more in the policy
            if cur is None or RANK[f1] > RANK[cur["answer"]]:
                best = max((x for x in rows if x[2] == f1), key=lambda x: x[1])
                says_all[p][t] = {"answer": f1, "sentence": best[0],
                                  "keyword_would_miss": not re.search(KW[t], best[0], re.I), "source": "sweep"}
                changed += 1
        print(f"sweep: {changed} cells upgraded, {hidden} hidden (sweep readers disagreed)")

    # Next 70 apps (pipeline/build_next70.py): one reading sheet per batch, two independent readers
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
                m = re.search(r"Group:\s*([^.]+)\.", a["notes"])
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
                        best = max((x for x in rows if x[2] == f1 and x[3] == f1), key=lambda x: x[1], default=None) \
                            or max((x for x in rows if x[2] == f1), key=lambda x: x[1])
                        e["sentence"] = best[0]
                        e["keyword_would_miss"] = not re.search(KW[t], best[0], re.I)
                    says[t] = e
                says_all[pkg] = says
        print(f"next70: {len(extra_apps)} apps merged")
    apps = apps + extra_apps

    # peers: same group; how many peers' policies say YES for the same type
    by_group = defaultdict(list)
    for a in apps:
        by_group[groups[a["package"]]].append(a["package"])
    for a in apps:
        p = a["package"]
        peers = [x for x in by_group[groups[p]] if x != p]
        for t, e in says_all[p].items():
            known = [x for x in peers if t in says_all[x]]
            e["peers_yes"] = sum(says_all[x][t]["answer"] == "YES" for x in known)
            e["peers_total"] = len(known)

    out_apps = []
    for a in apps:
        p = a["package"]
        mf = json.loads((D / "manifest" / f"{p}.json").read_text())
        meta = json.loads((D / "policies" / f"{p}.meta.json").read_text())
        built = {"source": "Exodus Privacy", "status": mf.get("status", "ok")}
        if built["status"] == "ok":
            perms = [x.split(".")[-1] for x in mf["permissions"]]
            asks = sorted({PERM[x] for x in perms if x in PERM})
            rd = mf.get("report_date")
            age_days = (TODAY - datetime.strptime(rd, "%Y-%m-%d").date()).days if rd else None
            built.update({
                "version": mf.get("version_name"), "report_date": rd,
                "report_url": mf.get("report_url"),
                "old_report": age_days is not None and age_days > 365,
                "asks_for": asks,
                "can_see_all_apps": bool(mf.get("query_all_packages")),
                "checks_for_apps": {"total": 0, "by_category": [], "uncategorised": 0, "relatedness": "none"},
                "trackers": [{"name": x["name"], "category": x.get("category") or ""} for x in mf["trackers"]],
                "permission_count": len(perms),
            })
        out_apps.append({
            "package": p, "name": a["name"], "group": groups[p],
            "peers": [x for x in by_group[groups[p]] if x != p],
            "policy": {"url": meta["url"], "copied_on": meta["copied_on"], "status": meta["status"]},
            "says": says_all[p], "built": built, "mismatches": [],
        })

    proof = {
        "sentences_read": sum(1 for _ in open(D / "sentences.jsonl")) + n70_sentences,
        "policies": len(apps),
        "keyword_miss": {"confirmed_yes": 96, "keyword_missed": 15, "embed_recovered": 11,
                         "note": "Measured on sentences two reviewers agreed on; the sample was picked by the embedding, so read as a lower bound."},
        "copied_policies": [
            {"apps": ["Ola", "Rapido"], "near_identical_sentences": 45},
            {"apps": ["Zomato", "Meesho"], "near_identical_sentences": 37},
            {"apps": ["EatSure", "Swiggy"], "near_identical_sentences": 33},
            {"apps": ["Flipkart", "Myntra"], "near_identical_sentences": 19},
        ],
    }
    res = {
        "meta": {
            "generated_on": TODAY.isoformat(), "n_apps": len(apps),
            "models": {"embed": "HobbyLM-Embed 140M (harims95/hobbylm-embed-140m)"},
            "reviewed": {"method": "Every answer was reached independently by two AI reviewers (Grok and Claude; a second full-text pass by Claude and Codex). Only answers both reviewers agree on are shown",
                         "shown": sum(len(v) for v in says_all.values()), "total_cells": total_cells},
            "tracker_list": "Exodus Privacy public reports",
            "embed_proof": proof,
        },
        "data_types": [{"id": t, "label": l, "icon": i} for t, l, i in TYPES],
        "apps": out_apps,
    }
    if args.preview:
        res["meta"]["FAKE_DATA"] = "PREVIEW: one reviewer only (Claude). Not checked by Grok yet. Do not publish."
    (ROOT / "site" / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    yes = defaultdict(list)
    for a in out_apps:
        for t, e in a["says"].items():
            if e["answer"] == "YES":
                yes[t].append(a["name"].split(":")[0].split(" - ")[0])
    print(f"wrote site/results.json ({'PREVIEW' if args.preview else 'PUBLISHABLE'}): {sum(len(v) for v in says_all.values())}/{total_cells} cells shown")
    print("Policy says YES to 'your other apps':", yes["installed_apps"])
    print("Built to see all apps:", [a["name"].split(":")[0] for a in out_apps if a["built"].get("can_see_all_apps")])


if __name__ == "__main__":
    main()
