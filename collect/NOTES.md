# NOTES: collect/ — fetch_exodus.py + fetch_store.py

Fetches the **latest public Exodus Privacy report** for each package in
`data/apps.csv` and writes `data/manifest/<package>.json` (contract §3 shape as
used by this collector). Exodus is the "built to do" evidence source for v0:
permissions + embedded trackers, from already-published report pages — no APK
pull needed.

## How to run

```sh
# all 30 apps, resumable (skips apps already done)
.venv/bin/python collect/fetch_exodus.py

# quick test on the first N apps of apps.csv
.venv/bin/python collect/fetch_exodus.py --limit 3

# one app, re-fetched
.venv/bin/python collect/fetch_exodus.py --only com.ubercab --force
```

- **Dependencies: none.** Standard library only (`urllib`, `re`, `json`, `csv`,
  `argparse`), so it runs with `.venv/bin/python` or any `python3`.
- Options: `--csv`, `--out` (default `data/manifest/`), `--only`, `--limit`,
  `--force`, `--sleep SECONDS`, `--timeout SECONDS`, `--retries N`.
- Re-runnable: existing ok/not_found manifests are skipped unless `--force`;
  manifests with `status: "error"` are retried automatically on the next run.

## Politeness / source rules

- One HTML request per app:
  `https://reports.exodus-privacy.eu.org/en/reports/<package>/latest/`
  (no API token needed; the public `/api/reports/` endpoint does need one, so
  the public report pages are used instead, per the task rules).
- Plain User-Agent `app-transparency-map-collector/0.1`, no personal info.
- The site's `robots.txt` asks generic agents for `Crawl-delay: 30`, so the
  default `--sleep` is **30 s** — stricter than the project's "at most 1
  request/second" minimum. Full run takes ~16 min. `--sleep 1` is the fastest
  allowed.
- HTTP 404 = no report → `{"package", "source", "status": "not_found"}`.
  HTTP 403/429 = blocked → written as `status: "error"` and never retried
  in-run; blocks are not worked around.

## What is extracted

- `version_name`: from the APK-fingerprint JSON embedded in the page
  (`<pre><code>{"handle", "version", "version_code", "sha256sum", ...}</code>`),
  with the page's "Version X" line as fallback.
- `report_date`: the page's "Report created on …" (or "Report updated on …",
  preferred when shown) as `YYYY-MM-DD`.
- `permissions`: **full permission names** from the tooltip titles in the
  permissions section (e.g. `android.permission.READ_SMS`), deduped and sorted.
  Includes custom/vendor permissions (`com.amazon.privacypass.ATTEST`,
  `com.google.android.gms.permission.AD_ID`, …), not only `android.*` ones.
- `query_all_packages`: true iff `android.permission.QUERY_ALL_PACKAGES` is in
  the list; `services.notification_listener` / `services.accessibility` likewise
  from `BIND_NOTIFICATION_LISTENER_SERVICE` / `BIND_ACCESSIBILITY_SERVICE`.
- `trackers`: name + the category badge Exodus shows next to each tracker, plus
  `"source": "exodus"`. `report_url` is the canonical
  `/en/reports/<package>/latest/` URL.
- `queried_packages` is always `[]` — Exodus reports do not publish the APK's
  `<queries>` element.

## Odd things to know

1. **`/latest` is the most recent report** for the handle (newest report id);
   all versions are listed at `/en/reports/search/<package>/`. If the phone-pull
   APK (`apk_extract.py`) is a different version than the Exodus report, the two
   manifests can disagree — compare `version_name`.
2. **Month abbreviations**: the site prints Django-style abbreviated months
   ("Oct. 24, 2026") but full names for May/June/July ("June 27, 2026"). Both
   are handled.
3. **Tracker categories are Exodus's own wording**: `analytics`,
   `advertisement`, `crash reporting`, `identification`, `profiling`, `location`,
   `statistics`, … (the contract example says `advertising`; Exodus says
   `advertisement` — kept as the source shows it). A few trackers have **no
   category** on the site (e.g. Facebook Share) → `"category": ""`.
4. Some permission names on reports are app-specific Android permissions
   declared by the app itself (e.g.
   `com.rapido.passenger.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION`); they are
   real manifest permissions, so they are kept in the list.
5. A parsed count is cross-checked against the page's own tracker/permission
   badges; mismatches print a `note:` to stderr but never fail the file.
6. The page has one malformed HTML tag (`<span class="p-l-28px" </span>`);
   the regexes ignore it.
7. The page also publishes the analyzed APK's `version_code` and `sha256sum`
   (in the fingerprint JSON) — not written to the manifest because the task
   shape omits them and `apk_sha256`/`version_code` in contract §3 should come
   from our own pulled APK (`apk_extract.py`), not from Exodus's copy.
8. `not_found` is expected for apps Exodus has never scanned (their analyzer
   runs on submissions). Those apps keep only the three-key not_found file.

## Results (2026-12-02 run, all 30 apps, default 30 s crawl delay)

- **29 of 30 found**, 0 errors. Not on Exodus (never scanned):
  `com.games24x7.my11circle.fantasycricket` (My11Circle) → not_found file.
- 4 apps are built to ask for `android.permission.QUERY_ALL_PACKAGES`:
  Paytm, BHIM, Fibe (EarlySalary), Angel One.
- No app in the list declares the notification-listener or accessibility
  binding permission (both false everywhere).
- 233 tracker entries total. 26 entries have `"category": ""` — verified against
  the live pages: Exodus itself shows no category badge for those trackers
  (Facebook Share, Inmobi, Amazon Advertisement, ChartBoost, Mapbox, …), so
  empty = "category not given", not a parse gap.
- Old reports exist for a few apps (TrulyMadly 2018, KreditBee/McDelivery 2021):
  they are the latest reports Exodus has for those packages; versions are much
  older than today's Play versions. Compare `version_name` against the
  phone-pull manifests before drawing comparisons.
- No parse warnings were printed (parsed counts matched every page's badges).

## Task N3: next-70 batch (`--apps data/apps_next70.csv`, 2026-12-02 20:43–21:18)

- **68 of 70 found**, 0 errors, no parse warnings. Not on Exodus:
  `com.fivepaisa.tradebetter` (5paisa), `com.games24x7.rummycircle.rummy`
  (Rummy Circle) → not_found files.
- **13 apps are built to ask for `QUERY_ALL_PACKAGES`**, mostly banking:
  MyJio, Airtel Thanks, Vi (`com.mventus.selfcare.activity`), SBI YONO
  (`com.sbi.lotusintouch`), HDFC, ICICI iMobile, Kotak811, Axis, Navi,
  slice (`indwin.c3.shareapp`), CRED (`com.dreamplug.androidapp`), INDmoney
  (`in.indwealth`), Ajio.
- **Notification-listener binding**: only Truecaller declares
  `BIND_NOTIFICATION_LISTENER_SERVICE`. No app declares the accessibility one.
- **0 known trackers**: WhatsApp and Telegram.
- 600 tracker entries for the batch; 100 manifest files in `data/manifest/`
  now (30 + 70).
- **20 of 68 reports are older than 2025** (Naukri 2018, Apna 2022, Ajio 2022,
  Apollo 2022, PhysicsWallah 2022, RxPal 2023, JioMart 2023, BharatMatrimony
  2023, Tata Neu 2023, 1mg 2024, mPokket 2024, Unacademy 2024, Bajaj Finserv
  2024, Practo 2024, BYJU'S 2024, Dailyhunt/Moj 2024, IRCTC 2024, Lenskart
  2024, MobiKwik 2024). They are simply the latest reports Exodus has; the
  versions are older than today's Play versions. Compare `version_name`
  against phone-pull manifests or the store fetch before building comparisons.

---

# NOTES: collect/fetch_store.py

Fetches Google Play details (`title`, `store_category`, full `description`)
into `data/store/<package>.json` (contract §4).

## How to run

```sh
# the 30 + every manifest queried_packages package (contract §4 input)
.venv/bin/python collect/fetch_store.py

# the next-70 batch
.venv/bin/python collect/fetch_store.py --apps data/apps_next70.csv

# one app again
.venv/bin/python collect/fetch_store.py --only com.ubercab --force
```

- **Dependencies: none** (standard library only).
- Options: `--apps`/`--csv`, `--manifests` (queried_packages source, default
  `data/manifest/`), `--out` (default `data/store/`), `--only`, `--limit`,
  `--force`, `--sleep` (default 1.1 s), `--timeout`, `--retries`.
- Re-runnable: ok/not_found files are skipped unless `--force`; `blocked`
  files are retried automatically on the next run (Play blocks are often
  momentary). The JSON files are the cache.

## Politeness / source rules

- One request per package:
  `https://play.google.com/store/apps/details?id=<package>&hl=en`.
- `play.google.com/robots.txt` does **not** disallow `/store/apps/details` and
  has no Crawl-delay; the script keeps the project's ≤1 request/second rule
  (default 1.1 s between requests).
- Browser-like User-Agent (generic Chrome UA string, no personal info), so the
  page serves its normal HTML rather than a bot page.
- **Blocked is never evaded**: HTTP 403/429, consent-wall redirects (anything
  that does not land on `/store/apps/details`), or repeated network failures
  → `status: "blocked"`, and the run continues with the next app.

## Parsing notes

- `title` and `store_category` come from the page's embedded ld+json block
  (`@type: SoftwareApplication`); fallback to the `og:title` meta (the
  " - Apps on Google Play" suffix is stripped).
- `store_category` is the ld+json category, title-cased for the site:
  `FOOD_AND_DRINK` → `Food & Drink`, `GAME_SPORTS` → `Sports` (the `GAME_`
  prefix is dropped, so game genres read like the Play chip).
- `description` is the **full "About this app" text** from the
  `itemprop="description"` div, tags stripped, paragraphs kept one per line
  (e.g. Truecaller ≈ 2,900 chars). Falls back to the short ld+json description
  when the full block is missing.
- 404 → `not_found` (also when the page title says "not found").

## Results (2026-12-02)

Next-70 batch run (`--apps data/apps_next70.csv`, 21:39–21:40): **66 ok,
0 blocked, 4 not_found** (of 70) — Play never rate-limited or blocked the run
at 1 request/second. Not on Play (HTTP 404): mPokket (`com.mpokket.app`),
MobiKwik (`com.mobikwik_new`), Rummy Circle
(`com.games24x7.rummycircle.rummy` — also not on Exodus), Tata Neu
(`com.tatadigital.tcp`). Rummy Circle is expected off Play; for the other
three, Grok should double-check the package ids in `apps_next70.csv`.
See the summary the script prints; per-app fields are in each
`data/store/<package>.json`.
