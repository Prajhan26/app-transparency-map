#!/usr/bin/env python3
"""Fetch the latest public Exodus Privacy report for each app in data/apps.csv.

For every package it requests (one HTML request per app, no API token):

    https://reports.exodus-privacy.eu.org/en/reports/<package>/latest/

If the package has no report the page returns HTTP 404. From the page it extracts:

  - version name (from the embedded APK-fingerprint JSON, with a text fallback)
  - the report date ("Report created/updated on <date>" -> YYYY-MM-DD)
  - the full list of Android permissions (tooltip titles of the permission spans)
  - the trackers Exodus found, with the category badge shown next to each one

Writes data/manifest/<package>.json:

  ok      -> {"package", "source", "report_url", "report_date", "version_name",
              "permissions", "query_all_packages", "queried_packages",
              "services", "trackers"}
  missing -> {"package": ..., "source": "exodus", "status": "not_found"}
  problem -> {"package": ..., "source": "exodus", "status": "error", "error": ...}

"queried_packages" is always empty: Exodus reports do not provide it.

Politeness: one request per app, a plain honest User-Agent with no personal
information, and a crawl delay between requests. The site's robots.txt asks for
"Crawl-delay: 30" for generic agents, so the default delay is 30 s
(--sleep 1 is the minimum allowed by the project rules; robots.txt asks more).
On 403/429 or repeated network failures the app is written with status "error"
and nothing is retried within the same run; blocks are never worked around.

Re-runnable: packages with an existing ok/not_found manifest are skipped unless
--force; "error" manifests are retried automatically on the next run.

Stdlib only (urllib, re, json, csv, argparse). No personal data is sent.

Usage:
    .venv/bin/python collect/fetch_exodus.py              # all apps, resumable
    .venv/bin/python collect/fetch_exodus.py --limit 3    # quick test
    .venv/bin/python collect/fetch_exodus.py --only com.ubercab --force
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
from html import unescape as html_unescape
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BASE_URL = "https://reports.exodus-privacy.eu.org"
USER_AGENT = "app-transparency-map-collector/0.1 (public report pages; no personal data)"
# robots.txt of reports.exodus-privacy.eu.org: "User-agent: *" -> "Crawl-delay: 30"
ROBOTS_CRAWL_DELAY = 30.0
MIN_DELAY = 1.0  # project rule: at most one request per second

REPORT_URL_TPL = BASE_URL + "/en/reports/{package}/latest/"

# A tracker link on the report page, e.g. <a ... href="/en/trackers/12/">AppsFlyer</a>
TRACKER_LINK_RE = re.compile(r'<a[^>]*href="/en/trackers/(\d+)/"[^>]*>([^<]+)</a>')
# Category badge that follows the tracker link (may be absent for old reports)
TRACKER_BADGE_RE = re.compile(r'badge-outline-primary[^>]*>([^<]*)</span>')
# "Report created on June 27, 2026, 6:31 a.m." / "Report updated on Oct. 24, 2026, ..."
# (Django prints abbreviated months with a trailing dot, full names for June/July/May)
REPORT_DATE_RE = re.compile(r"Report (created|updated) on ([A-Za-z.]+ \d{1,2}, \d{4})")
MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7,
    "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
# Embedded machine-readable APK fingerprint: <pre><code>{"handle": ...}</code></pre>
FINGERPRINT_RE = re.compile(r"<pre><code>(\{.*?\})</code></pre>", re.S)
# Page's own counts, for a sanity cross-check only
COUNT_BADGE_RE = re.compile(
    r'badge-pill badge-\w+ reports">(\d+)</span>\s*(?:</a>\s*)?<b>(trackers|permissions)</b>'
)
# Fallback for the version line: "Version 4.111.1 -"
VERSION_TEXT_RE = re.compile(r"Version ([^<>\n]+?)\s*-\s*<")


class FetchError(RuntimeError):
    """The report page could not be fetched (after retries or when blocked)."""


class Fetcher:
    """Fetch report pages, never faster than `delay` seconds between requests."""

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

    def fetch_report(self, package: str) -> tuple[str | None, str]:
        """Return (html, final_url). html is None when the report does not exist (404)."""
        url = REPORT_URL_TPL.format(package=package)
        last_error = "unknown error"
        for attempt in range(self.retries + 1):
            self._throttle()
            try:
                request = urllib.request.Request(
                    url, headers={"User-Agent": USER_AGENT, "Accept": "text/html"}
                )
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    return response.read().decode("utf-8", "replace"), response.geturl()
            except urllib.error.HTTPError as exc:
                if exc.code == 404:
                    return None, url  # no report for this package
                last_error = f"HTTP {exc.code} from {url}"
                if exc.code in (401, 403, 429):
                    break  # blocked or rate limited: do not work around it
            except (urllib.error.URLError, socket.timeout, TimeoutError, ConnectionError, OSError) as exc:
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


def _tooltip_titles(html_segment: str) -> list[str]:
    """Titles of <span data-toggle="tooltip" ...> tags, attribute order agnostic."""
    titles = []
    for tag_match in re.finditer(r"<span\b[^>]*>", html_segment):
        tag = tag_match.group(0)
        if 'data-toggle="tooltip"' not in tag:
            continue
        title_match = re.search(r'title="([^"]+)"', tag)
        if title_match:
            titles.append(title_match.group(1))
    return titles


def parse_report(html: str, package: str, report_url: str) -> dict:
    """Extract version, date, permissions and trackers from one report page."""
    # Version: prefer the embedded APK fingerprint JSON (also has version_code).
    version_name = ""
    version_code = None
    fingerprint = FINGERPRINT_RE.search(html)
    if fingerprint:
        try:
            data = json.loads(html_unescape(fingerprint.group(1)))
            if data.get("handle") != package:
                print(
                    f"    note: page fingerprint handle {data.get('handle')!r} != {package!r}",
                    file=sys.stderr,
                )
            version_name = str(data.get("version") or "")
            raw_code = str(data.get("version_code") or "").strip()
            if raw_code.isdigit():
                version_code = int(raw_code)
        except ValueError:
            pass
    if not version_name:
        text_match = VERSION_TEXT_RE.search(html)
        if text_match:
            version_name = html_unescape(text_match.group(1)).strip()

    # Report date: prefer "updated on" when the page shows both.
    dates = {kind: raw for kind, raw in REPORT_DATE_RE.findall(html)}
    report_date = ""
    raw_date = dates.get("updated") or dates.get("created") or ""
    if raw_date:
        month = MONTHS.get(raw_date.split(" ", 1)[0][:3].lower(), 0)
        parts = re.match(r"[A-Za-z.]+ (\d{1,2}), (\d{4})", raw_date)
        if month and parts:
            report_date = f"{parts.group(2)}-{month:02d}-{int(parts.group(1)):02d}"
        else:
            print(f"    note: unparseable report date {raw_date!r}", file=sys.stderr)

    # Permissions: tooltip titles are the full permission names
    # (android.permission.*, or custom ones like com.vendor...).
    perm_start = html.find('id="permissions"')
    perm_segment = html[perm_start:] if perm_start != -1 else html
    permissions = sorted(
        {
            html_unescape(title).strip()
            for title in _tooltip_titles(perm_segment)
            if "." in title and not title.lower().startswith("protection")
        }
    )

    # Trackers: /en/trackers/<id>/ links inside the trackers section,
    # each followed (when given) by a category badge.
    trackers = []
    track_start = html.find('id="trackers"')
    track_end = html.find('id="permissions"')
    if track_start != -1 and track_end != -1:
        track_segment = html[track_start:track_end]
        links = list(TRACKER_LINK_RE.finditer(track_segment))
        for index, link in enumerate(links):
            name = html_unescape(link.group(2)).strip()
            stop = links[index + 1].start() if index + 1 < len(links) else len(track_segment)
            badge = TRACKER_BADGE_RE.search(track_segment[link.end(): stop])
            category = html_unescape(badge.group(1)).strip() if badge else ""
            trackers.append({"name": name, "category": category, "source": "exodus"})

    # Cross-check against the page's own badges (warnings only, never fatal).
    page_counts = {kind: int(count) for count, kind in COUNT_BADGE_RE.findall(html)}
    for kind, parsed in (("trackers", len(trackers)), ("permissions", len(permissions))):
        page_count = page_counts.get(kind)
        if page_count is not None and page_count != parsed:
            print(
                f"    note: page badge says {page_count} {kind}, parsed {parsed}",
                file=sys.stderr,
            )

    return {
        "package": package,
        "source": "exodus",
        "report_url": report_url,
        "report_date": report_date,
        "version_name": version_name,
        "permissions": permissions,
        "query_all_packages": "android.permission.QUERY_ALL_PACKAGES" in permissions,
        "queried_packages": [],  # Exodus reports do not provide this
        "services": {
            "notification_listener": "android.permission.BIND_NOTIFICATION_LISTENER_SERVICE"
            in permissions,
            "accessibility": "android.permission.BIND_ACCESSIBILITY_SERVICE" in permissions,
        },
        "trackers": trackers,
    }


def write_json(path: Path, payload: dict) -> None:
    tmp_path = path.parent / (path.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    tmp_path.replace(path)


def is_done(path: Path) -> bool:
    """True when a manifest exists and is not an error file."""
    try:
        existing = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return existing.get("status") != "error"


def print_table(results: list[dict]) -> None:
    header = (
        f"{'package':<46} {'report_date':<11} {'perms':>5} {'trackers':>8} "
        f"{'query_all':>9}  status"
    )
    print(header)
    print("-" * len(header))
    for result in results:
        package = result.get("package", "?")
        status = result.get("status", "ok")
        if status == "ok" and "permissions" in result:
            date = result.get("report_date") or "-"
            perms = str(len(result["permissions"]))
            trackers = str(len(result["trackers"]))
            query_all = "yes" if result.get("query_all_packages") else "no"
        else:
            date, perms, trackers, query_all = "-", "-", "-", "-"
        print(
            f"{package:<46} {date:<11} {perms:>5} {trackers:>8} {query_all:>9}  {status}"
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fetch latest Exodus Privacy reports into data/manifest/.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--apps", "--csv", dest="apps_csv",
                        default=str(PROJECT_ROOT / "data" / "apps.csv"),
                        help="apps CSV with a 'package' column (default data/apps.csv; "
                             "use data/apps_next70.csv for the next-70 batch)")
    parser.add_argument("--out", default=str(PROJECT_ROOT / "data" / "manifest"),
                        help="output directory for <package>.json files")
    parser.add_argument("--only", metavar="PACKAGE", help="process only this package")
    parser.add_argument("--limit", type=int, default=0, help="process at most N apps (0 = all)")
    parser.add_argument("--force", action="store_true",
                        help="re-fetch even when a manifest already exists")
    parser.add_argument("--sleep", type=float, default=ROBOTS_CRAWL_DELAY, metavar="SECONDS",
                        help="seconds between requests (default 30 = robots.txt "
                             "Crawl-delay; minimum 1)")
    parser.add_argument("--timeout", type=float, default=30.0, metavar="SECONDS",
                        help="per-request timeout")
    parser.add_argument("--retries", type=int, default=2,
                        help="extra attempts for network errors (not for blocks)")
    args = parser.parse_args(argv)

    packages = read_packages(Path(args.apps_csv))
    if args.only:
        packages = [args.only]
    if args.limit > 0:
        packages = packages[: args.limit]
    if not packages:
        print(f"no packages found in {args.apps_csv}", file=sys.stderr)
        return 2

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    fetcher = Fetcher(max(args.sleep, MIN_DELAY), args.timeout, args.retries)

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
            html, final_url = fetcher.fetch_report(package)
        except FetchError as exc:
            print(f"    error: {exc}", file=sys.stderr, flush=True)
            payload = {"package": package, "source": "exodus",
                       "status": "error", "error": str(exc)}
        else:
            if html is None:
                print("    no report on Exodus (HTTP 404)", flush=True)
                payload = {"package": package, "source": "exodus", "status": "not_found"}
            else:
                payload = parse_report(html, package, final_url)
                print(
                    f"    {payload['report_date'] or '?'}  v{payload['version_name'] or '?'}  "
                    f"{len(payload['permissions'])} permissions, "
                    f"{len(payload['trackers'])} trackers, "
                    f"query_all={payload['query_all_packages']}",
                    flush=True,
                )
        write_json(path, payload)
        results.append(payload)

    found = sum(1 for r in results if r.get("status", "ok") == "ok" and "permissions" in r)
    missing = sum(1 for r in results if r.get("status") == "not_found")
    errors = sum(1 for r in results if r.get("status") == "error")
    print_table(results)
    print(
        f"\n{found} found, {missing} without a report, {errors} errors "
        f"(of {len(results)} apps); manifests in {out_dir}",
        flush=True,
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
