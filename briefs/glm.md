# Brief for GLM: collectors + review tool

Project: `/Users/prajhan/refuel/app-transparency-map`. Read `README.md` (rules) and
`CONTRACTS.md` sections 1–4 and 6. **Work only inside `collect/` and `review/`.**
Python 3, minimal dependencies, each script runnable alone with `--help`.

## 1. `collect/fetch_policies.py`

- Input: `data/apps.csv`. Output: `data/policies/<package>.txt` + `.meta.json` (contract §2).
- Fetch `policy_url`, extract readable text (e.g. `trafilatura`, fallback BeautifulSoup), keep headings as their own lines.
- Polite: one request per site at a time, a real browser-like User-Agent with no personal info, 2s delay, timeouts.
- Mark `status: failed` when blocked/JS-only/PDF-parse-fails, `thin` under ~300 words. Detect non-English → `language: other`.
- `--only <package>` to re-run one app. Never overwrite a `manual_paste` file.
- Print a summary table: ok / thin / failed per app, so the Grok bot knows what to paste by hand.

## 2. `collect/apk_extract.py`

- Input: `data/apks/<package>.apk` (pulled from the test phone; split APKs may be a folder: use `base.apk`).
- Output: `data/manifest/<package>.json` (contract §3).
- Use `androguard` (or `aapt2 dump xmltree`) to read: permissions, `<queries>` package names and intents,
  whether `QUERY_ALL_PACKAGES` is declared, notification-listener and accessibility services.
- Trackers: download the Exodus Privacy tracker list (public JSON from their API/repo), match its code
  signatures against the APK's class names (dex). Record the list version.
- Don't execute anything from the APK. Treat APKs as untrusted files.

## 3. `collect/fetch_store.py`

- Inputs: packages from `data/apps.csv` **plus** every package in any `data/manifest/*.json` `queried_packages`.
- Output: `data/store/<package>.json` (contract §4): title, store category, description.
- Expect hundreds to 1,000+ packages. Cache, resume after interruption, rate-limit (≤1 req/sec).
  If Play blocks, mark `blocked` and continue; don't try to evade blocks.
- `--limit N` for testing.

## 4. `review/review.html` (+ tiny `review/serve.py` if needed)

- Loads `data/candidates.jsonl` (contract §5). One card at a time: app, data type, the sentence with
  context, model answer, negation flag highlighted.
- Keys: `Y` YES, `N` NO, `M` NOT_MENTIONED, `U` UNCLEAR, `S` skip. Reviewer name field (grok/human).
- Writes `data/approved.jsonl` (contract §6). Can resume. Shows progress per app and per data type.
- A "spot-check" mode: random 10% of grok-reviewed rows for a human to re-check, saved to `data/spotcheck.json`
  with agreement rate.

## Done when

Each script runs on 2 sample apps end to end, and `collect/NOTES.md` lists dependencies,
how to run, and known failure cases.
