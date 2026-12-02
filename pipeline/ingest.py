#!/usr/bin/env python3
"""Ingest whatever lands in data/inbox/ and file it where it belongs.

Accepts:
  1. Pasted text (.txt / .md / no extension) containing blocks:
       ### APPS_CSV            ... csv lines ...            ### END
       ### APP <package>       url: ... / language: ... / ---  / policy text   ### END
       ### SEED_SHEET          ... csv lines (seed_sheet format) ...         ### END
  2. Real files: apps.csv, <package>.txt + <package>.meta.json, seed_sheet.csv

Good items are filed; problems go to data/inbox/PROBLEMS.md; every action is logged to
data/STATUS.md. Processed inputs move to data/inbox/done/. Prints one line per event.
"""
import csv, hashlib, io, json, re, shutil, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
INBOX = DATA / "inbox"
DONE = INBOX / "done"
POLICIES = DATA / "policies"
APPS = DATA / "apps.csv"
SEED = DATA / "seed_sheet.csv"
PROBLEMS = INBOX / "PROBLEMS.md"
STATUS = DATA / "STATUS.md"

APPS_HEADER = ["package", "name", "store_category", "policy_url", "play_url", "notes"]
SEED_HEADER = ["id", "package", "sentence", "context", "suggested_type",
               "grok_type", "grok_answer", "final_type", "final_answer"]
TYPES = {"location", "contacts", "sms", "call_logs", "installed_apps", "photos_files",
         "mic_camera", "notifications", "device_ids", "financial", "usage",
         "shared_partners", "kept_after_delete", "none", ""}
ANSWERS = {"YES", "NO", "NOT_MENTIONED", "UNCLEAR", ""}
PKG = re.compile(r"^[a-zA-Z][\w]*(\.[a-zA-Z_][\w]*)+$")
BANNED = re.compile(r"astro\s*talk|astrotalk", re.I)
TODAY = datetime.now().strftime("%Y-%m-%d")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def say(msg):
    print(msg, flush=True)


def status(msg):
    with STATUS.open("a") as f:
        f.write(f"{now()} ingest: {msg}\n")


def problem(src, msg):
    new = not PROBLEMS.exists()
    with PROBLEMS.open("a") as f:
        if new:
            f.write("# Problems to send back (forward this file to whoever produced the input)\n\n")
        f.write(f"- {now()} `{src}`: {msg}\n")
    say(f"PROBLEM {src}: {msg}")


# ---------- apps.csv ----------
def load_apps():
    if not APPS.exists():
        return {}
    with APPS.open(newline="") as f:
        return {r["package"]: r for r in csv.DictReader(f)}


def ingest_apps(text, src):
    rows = list(csv.DictReader(io.StringIO(text.strip())))
    if not rows or [h.strip() for h in rows[0].keys()] != APPS_HEADER:
        problem(src, f"apps CSV header must be exactly: {','.join(APPS_HEADER)}")
        return
    apps = load_apps()
    added = updated = 0
    for r in rows:
        r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
        p = r["package"]
        if not PKG.match(p):
            problem(src, f"bad package id `{p}` (must look like com.company.app)")
            continue
        if BANNED.search(" ".join(r.values())):
            problem(src, f"`{p}` rejected: AstroTalk is excluded from the dataset")
            continue
        if not r["policy_url"].startswith("http"):
            problem(src, f"`{p}` has no policy_url")
        if p in apps:
            updated += 1
        else:
            added += 1
        apps[p] = r
    with APPS.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=APPS_HEADER)
        w.writeheader()
        w.writerows(apps.values())
    say(f"APPS +{added} new, {updated} updated, {len(apps)} total")
    status(f"apps.csv +{added} new, {updated} updated, {len(apps)} total")


# ---------- policies ----------
def save_policy(pkg, text, meta, src):
    if not PKG.match(pkg):
        problem(src, f"bad package id `{pkg}`")
        return False
    if BANNED.search(pkg):
        problem(src, f"`{pkg}` rejected: AstroTalk is excluded")
        return False
    text = "\n".join(l.rstrip() for l in text.strip().splitlines() if l.strip()) + "\n"
    words = len(text.split())
    if words < 50:
        problem(src, f"`{pkg}` policy is only {words} words; probably a failed copy")
        return False
    apps = load_apps()
    if pkg not in apps:
        problem(src, f"`{pkg}` is not in apps.csv yet (saved anyway; add it to apps.csv)")
    meta = {
        "package": pkg,
        "url": meta.get("url") or apps.get(pkg, {}).get("policy_url", ""),
        "copied_on": meta.get("copied_on") or TODAY,
        "sha256": hashlib.sha256(text.encode()).hexdigest(),
        "method": meta.get("method") or "manual_paste",
        "language": meta.get("language") or "en",
        "status": "thin" if words < 300 else "ok",
        "words": words,
    }
    if not meta["url"]:
        problem(src, f"`{pkg}` has no policy url")
    (POLICIES / f"{pkg}.txt").write_text(text)
    (POLICIES / f"{pkg}.meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    say(f"POLICY {pkg} {words} words ({meta['status']})")
    status(f"policy {pkg} saved, {words} words, {meta['status']}")
    return True


def parse_app_block(header_pkg, body, src):
    meta, lines, in_text = {}, [], False
    for line in body.splitlines():
        if not in_text:
            if line.strip() == "---":
                in_text = True
                continue
            m = re.match(r"^\s*(url|language|copied_on|method)\s*:\s*(.+)$", line, re.I)
            if m:
                meta[m.group(1).lower()] = m.group(2).strip()
                continue
            if line.strip():  # no '---' separator: treat everything as text
                in_text = True
        if in_text:
            lines.append(line)
    return save_policy(header_pkg, "\n".join(lines), meta, src)


# ---------- seed sheet ----------
def ingest_seed(text, src):
    rows = list(csv.DictReader(io.StringIO(text.strip())))
    if not rows or [h.strip() for h in rows[0].keys()] != SEED_HEADER:
        problem(src, f"seed sheet header must be exactly: {','.join(SEED_HEADER)}")
        return
    if not SEED.exists():
        problem(src, "no data/seed_sheet.csv exists yet to merge into")
        return
    with SEED.open(newline="") as f:
        base = {r["id"]: r for r in csv.DictReader(f)}
    filled = bad = 0
    for r in rows:
        r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
        if r["id"] not in base:
            bad += 1
            continue
        gt, ga = r["grok_type"], r["grok_answer"].upper()
        if gt not in TYPES or ga not in ANSWERS:
            problem(src, f"row `{r['id']}` has invalid type/answer `{gt}`/`{ga}`")
            bad += 1
            continue
        if gt or ga:
            base[r["id"]]["grok_type"], base[r["id"]]["grok_answer"] = gt, ga
            filled += 1
    with SEED.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SEED_HEADER)
        w.writeheader()
        w.writerows(base.values())
    say(f"SEED {filled} grok labels merged, {bad} rows skipped")
    status(f"seed_sheet: {filled} grok labels merged, {bad} skipped")


# ---------- dispatch ----------
BLOCK = re.compile(r"^###\s*(APPS_CSV|SEED_SHEET|APP\s+(\S+))\s*$(.*?)^###\s*END\s*$",
                   re.M | re.S)


def handle_text(text, src):
    found = 0
    for m in BLOCK.finditer(text):
        found += 1
        kind, pkg, body = m.group(1), m.group(2), m.group(3)
        if kind == "APPS_CSV":
            ingest_apps(body, src)
        elif kind == "SEED_SHEET":
            ingest_seed(body, src)
        else:
            parse_app_block(pkg, body, src)
    if not found:
        first = text.strip().splitlines()[0] if text.strip() else ""
        if first.replace(" ", "").startswith("package,name"):
            ingest_apps(text, src)
        elif first.replace(" ", "").startswith("id,package,sentence"):
            ingest_seed(text, src)
        else:
            problem(src, "no ### blocks found and not a recognised CSV. See the paste format in HANDOFF.md §8")


def handle_file(path):
    src = path.name
    if path.suffix == ".json" and path.name.endswith(".meta.json"):
        txt = path.with_name(path.name[:-len(".meta.json")] + ".txt")
        if not txt.exists():
            return False  # wait for its pair
        return True  # handled with the .txt
    text = path.read_text(errors="replace")
    pkg = path.stem
    meta_path = path.with_name(pkg + ".meta.json")
    if path.suffix == ".txt" and PKG.match(pkg) and not text.lstrip().startswith("###"):
        meta = {}
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text())
            except json.JSONDecodeError:
                problem(meta_path.name, "invalid JSON; using defaults")
        save_policy(pkg, text, meta, src)
        if meta_path.exists():
            archive(meta_path)
    else:
        handle_text(text, src)
    return True


def archive(path):
    DONE.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), DONE / f"{datetime.now():%Y%m%d-%H%M%S}_{path.name}")


def main():
    for d in (INBOX, DONE, POLICIES):
        d.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in INBOX.iterdir()
                   if p.is_file() and p.name != "PROBLEMS.md" and not p.name.startswith("."))
    for p in files:
        if not p.exists():
            continue
        try:
            if handle_file(p) and p.exists():
                archive(p)
        except Exception as e:  # never let one bad file stop the watcher
            problem(p.name, f"could not read: {e}")
            archive(p)
    n = len(list(POLICIES.glob("*.txt")))
    if files:
        say(f"TOTAL policies={n} apps={len(load_apps())}")


if __name__ == "__main__":
    sys.exit(main())
