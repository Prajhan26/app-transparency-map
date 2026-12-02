#!/usr/bin/env python3
"""Fetch Google Play store details for the app lists into data/store/.

For every package it requests (one HTML request per app):

    https://play.google.com/store/apps/details?id=<package>&hl=en

and writes data/store/<package>.json (contract §4):

    {"package": ..., "title": ..., "store_category": ..., "description": ...,
     "fetched_on": "YYYY-MM-DD", "status": "ok" | "not_found" | "blocked"}

- title / category / full description come from the page's ld+json block and
  the itemprop="description" div (tags stripped, paragraphs kept on lines).
- HTTP 404 (or a "not found" page) -> status "not_found".
- HTTP 403/429 or a consent redirect (anything that is not the details page)
  -> status "blocked". Blocks are never retried within a run and never worked
  around; plain network errors are retried a couple of times, then "blocked".

Packages: the given apps CSV (default data/apps.csv) plus every package listed
in any data/manifest/*.json "queried_packages" (contract §4). Exodus manifests
leave queried_packages empty, so today that adds nothing.

Politeness: one request per app, browser-like User-Agent with no personal
information, >= 1.1 s between requests (project rule: at most 1 request/second;
play.google.com/robots.txt does not ask for a crawl delay on /store/apps/details).

Re-runnable: existing ok/not_found files are skipped unless --force; "blocked"
files are retried automatically on the next run. The JSON files are the cache.

Usage:
    .venv/bin/python collect/fetch_store.py                     # the 30 + queried
    .venv/bin/python collect/fetch_store.py --apps data/apps_next70.csv
    .venv/bin/python collect/fetch_store.py --only com.ubercab --force
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from html import unescape as html_unescape
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PLAY_URL_TPL = "https://play.google.com/store/apps/details?id={package}&hl=en"
USER_AGENT = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
MIN_DELAY = 1.0  # project rule: at most one request per second

LD_JSON_RE = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.S)
OG_TITLE_RE = re.compile(r'property="og:title" content="([^"]*)"')
FULL_DESC_RE = re.compile(r'itemprop="description"[^>]*>(.*?)</div>', re.S)
TAG_RE = re.compile(r"<[^>]+>")


class FetchError(RuntimeError):
    """The store page could not be fetched (after retries or when blocked)."""


class Fetcher:
    """Fetch Play pages, never faster than `delay` seconds between requests."""

    def __init__(self, delay: float, timeout: float, retries: int = 2):
        self.delay = delay
        self.timeout = timeout
        self.retries = retries
        self._last_start = 0.0

    def _throttle(self) -> None:
        wait = self.delay - (time.monotonic() - self._last_start)
        if wait > 0:
            time.sleep(wait)
        self._last_start = time.monotonic()

    def fetch_page(self, package: str) -> tuple[str | None, str]:
        """Return (html, final_url); html is None when the app does not exist (404)."""
        url = PLAY_URL_TPL.format(package=package)
        last_error = "unknown error"
        for attempt in range(self.retries + 1):
            self._throttle()
            try:
                request = urllib.request.Request(
                    url, headers={"User-Agent": USER_AGENT,
                                  "Accept": "text/html",
                                  "Accept-Language": "en"}
                )
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    final_url = response.geturl()
                    if "/store/apps/details" not in final_url:
                        # consent / interstitial redirect: treat as a block
                        raise FetchError(f"redirected to {final_url}")
                    return response.read().decode("utf-8", "replace"), final_url
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    return None, url
                last_error = f"HTTP {exc.code} from {url}"
                if exc.code in (401, 403, 429):
                    break  # blocked or rate limited: do not work around it
            except (urllib.error.URLError, socket.timeout, TimeoutError,
                    ConnectionError, OSError) as exc:
                last_error = f"{type(exc).__name__}: {exc}"
            if attempt < self.retries:
                time.sleep(min(60.0, 2.0 ** (attempt + 1)))
        raise FetchError(last_error)


def read_packages(csv_path: Path) -> list[str]:
    with csv_path.open(newline="", encoding="utf-8-sig") as handle:
        return [
            (row.get("package") or "").strip()
            for row in csv.DictReader(handle)
            if (row.get("package") or "").strip()
        ]


def manifest_queried_packages(manifest_dir: Path) -> set[str]:
    """Every package in any manifest's queried_packages (contract §4)."""
    packages: set[str] = set()
    if not manifest_dir.is_dir():
        return packages
    for path in manifest_dir.glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for package in data.get("queried_packages") or []:
            if isinstance(package, str) and package.strip():
                packages.add(package.strip())
    return packages


def _title_case_category(raw: str) -> str:
    """'FOOD_AND_DRINK' -> 'Food & Drink', 'GAME_SPORTS' -> 'Sports'."""
    value = raw.strip()
    if value.startswith("GAME_"):
        value = value[len("GAME_"):]
    words = value.replace("_AND_", "_&_").split("_")
    return " ".join(w.capitalize() if w != "&" else "&" for w in words)


def parse_page(html: str, package: str, final_url: str) -> dict:
    """Extract title, category and description from one Play details page."""
    title = ""
    category_raw = ""
    short_desc = ""
    for match in LD_JSON_RE.finditer(html):
        try:
            data = json.loads(html_unescape(match.group(1)))
        except ValueError:
            continue
        if not isinstance(data, dict) or data.get("@type") != "SoftwareApplication":
            continue
        title = str(data.get("name") or "")
        category_raw = str(data.get("applicationCategory") or "")
        short_desc = str(data.get("description") or "")
        break

    og_title = OG_TITLE_RE.search(html)
    if not title and og_title:
        title = html_unescape(og_title.group(1))
    title = re.sub(r"\s*-\s*Apps on Google Play\s*$", "", title).strip()

    # Full "About this app" description; fall back to the short one.
    description = ""
    full = FULL_DESC_RE.search(html)
    if full:
        text = TAG_RE.sub("\n", html_unescape(full.group(1)))
        paragraphs = [line.strip() for line in text.split("\n")]
        description = "\n".join(p for p in paragraphs if p).strip()
    if not description:
        description = html_unescape(short_desc).strip()

    if "not found" in title.lower():
        return {"package": package, "title": "", "store_category": "",
                "description": "", "fetched_on": date.today().isoformat(),
                "status": "not_found"}

    return {
        "package": package,
        "title": title,
        "store_category": _title_case_category(category_raw) if category_raw else "",
        "description": description,
        "fetched_on": date.today().isoformat(),
        "status": "ok",
    }


def write_json(path: Path, payload: dict) -> None:
    tmp_path = path.parent / (path.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    tmp_path.replace(path)


def is_done(path: Path) -> bool:
    """True when a store file exists and is not blocked (blocked gets retried)."""
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return existing.get("status") in ("ok", "not_found")


def print_table(results: list[dict]) -> None:
    header = (f"{'package':<46} {'status':<10} {'category':<18} {'title':<34} {'desc':>5}")
    print(header)
    print("-" * len(header))
    for result in results:
        title = result.get("title", "")
        title = (title[:33] + "…") if len(title) > 34 else title
        desc = str(len(result.get("description", "")))
        print(f"{result.get('package', '?'):<46} {result.get('status', '?'):<10} "
              f"{result.get('store_category', ''):<18} {title:<34} {desc:>5}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch Google Play details into data/store/.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--apps", "--csv", dest="apps_csv",
                        default=str(PROJECT_ROOT / "data" / "apps.csv"),
                        help="apps CSV with a 'package' column (default data/apps.csv)")
    parser.add_argument("--manifests", default=str(PROJECT_ROOT / "data" / "manifest"),
                        help="manifest dir whose queried_packages are also fetched")
    parser.add_argument("--out", default=str(PROJECT_ROOT / "data" / "store"),
                        help="output directory for <package>.json files")
    parser.add_argument("--only", metavar="PACKAGE", help="process only this package")
    parser.add_argument("--limit", type=int, default=0,
                        help="process at most N apps (0 = all)")
    parser.add_argument("--force", action="store_true",
                        help="re-fetch even when an ok/not_found file exists")
    parser.add_argument("--sleep", type=float, default=1.1, metavar="SECONDS",
                        help="seconds between requests (default 1.1; minimum 1)")
    parser.add_argument("--timeout", type=float, default=30.0, metavar="SECONDS",
                        help="per-request timeout")
    parser.add_argument("--retries", type=int, default=2,
                        help="extra attempts for network errors (not for blocks)")
    args = parser.parse_args(argv)

    packages = read_packages(Path(args.apps_csv))
    if args.only:
        packages = [args.only]
    extra = manifest_queried_packages(Path(args.manifests))
    packages = list(dict.fromkeys(packages + sorted(extra)))  # dedupe, keep order
    if args.limit > 0:
        packages = packages[: args.limit]
    if not packages:
        print(f"no packages found in {args.apps_csv}", file=sys.stderr)
        return 2

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    fetcher = Fetcher(max(args.sleep, MIN_DELAY), args.timeout, args.retries)
    today = date.today().isoformat()
    empty = {"title": "", "store_category": "", "description": "",
             "fetched_on": today}

    results: list[dict] = []
    for index, package in enumerate(packages, 1):
        path = out_dir / f"{package}.json"
        print(f"[{index}/{len(packages)}] {package}", flush=True)
        if path.exists() and not args.force and is_done(path):
            print("    skip (already done; --force to re-fetch)", flush=True)
            try:
                results.append(json.loads(path.read_text(encoding="utf-8")))
            except (OSError, ValueError):
                pass
            continue
        try:
            html, final_url = fetcher.fetch_page(package)
        except FetchError as exc:
            print(f"    blocked: {exc}", file=sys.stderr, flush=True)
            payload = {"package": package, **empty, "status": "blocked"}
        else:
            if html is None:
                print("    not on Play (HTTP 404)", flush=True)
                payload = {"package": package, **empty, "status": "not_found"}
            else:
                payload = parse_page(html, package, final_url)
                print(f"    {payload['store_category'] or '?':<18} "
                      f"{payload['title'][:60]}  ({len(payload['description'])} chars)",
                      flush=True)
        write_json(path, payload)
        results.append(payload)

    ok = sum(1 for r in results if r.get("status") == "ok")
    missing = sum(1 for r in results if r.get("status") == "not_found")
    blocked = sum(1 for r in results if r.get("status") == "blocked")
    print_table(results)
    print(f"\n{ok} ok, {missing} not_found, {blocked} blocked "
          f"(of {len(results)} packages); files in {out_dir}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
