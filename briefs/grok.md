# Brief for the Grok bot: collection and manual tasks

Project: `/Users/prajhan/refuel/app-transparency-map`. Read `README.md` (rules) first.
**Write only inside `data/`.**

## Task 1 (hour 0–1): `data/apps.csv`

Format in `CONTRACTS.md` §1. Pick **30 apps** widely used in India, covering these groups
(roughly 3–4 each): food delivery, payments/UPI, loans/credit, dating, trading/investing,
shopping, gaming/fantasy, ride hailing, plus a few popular general apps.

- **Do not include AstroTalk.**
- For each: exact Android package name (from the Play Store URL), Play category, privacy policy URL, Play URL.
- Prefer apps that have an English privacy policy.

## Task 2 (hour 0–3): app files from the test phone

On the dedicated test phone (test Play account only, USB debugging on):

1. Install each of the 30 apps from Google Play. Don't open or log in to them.
2. Pull each app's files:
   ```
   adb shell pm path <package>        # lists one or more .apk paths
   adb pull <path> data/apks/<package>/   # pull every listed path; base.apk is the main one
   ```
3. Record the app version: `adb shell dumpsys package <package> | grep versionName` → `data/apks/<package>/version.txt`.
4. Afterwards, uninstall the apps or factory-reset the test phone.

## Task 3 (after GLM's scripts are ready): run collectors, fix failures

- Run `collect/fetch_policies.py`. For every `failed` app, open the policy in a browser,
  copy the text, save it to `data/policies/<package>.txt`, and set `"method": "manual_paste"` in its meta file.
- Run `collect/apk_extract.py` then `collect/fetch_store.py`. Report counts of `blocked` / `not_found`.

## Task 4 (hour 7–9): first-pass review

- Open `review/review.html`, reviewer = `grok`. For each sentence, answer the question shown,
  judging **only** from the sentence and its context:
  - **YES:** the sentence says the app can collect / access / share this.
  - **NO:** the sentence says it does **not**.
  - **NOT_MENTIONED:** the sentence isn't really about this.
  - **UNCLEAR:** vague, conditional, or you're not sure. When in doubt, UNCLEAR.
- Then flag for the human: every row where your answer disagrees with the model answer.

## Don'ts

- Don't create accounts with real personal data. Don't grant the apps permissions.
- Don't download APKs from third-party sites; only from the test phone.
- Don't edit files outside `data/`.
