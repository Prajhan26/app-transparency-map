# Handoff: App Transparency Map, day 1 (2026-12-02)

Project folder: `/Users/prajhan/refuel/app-transparency-map`
Read this whole file before starting. It is self-contained: if you can't open the other files,
everything you need for your tasks is here.

---

## 1. What we're building

A free public web page. A visitor ticks the apps they use and sees, for each app:

- **What it says:** what its own privacy policy says it can collect (location, contacts, SMS,
  your other apps, and so on), with the exact sentence as proof.
- **What it's built to do:** what the app's own file asks Android for (permissions), whether it
  contains a **list of other apps it checks for** (and what kinds: dating, trading, loans…), and
  which tracking add-ons are inside it.

Then the page shows totals across the visitor's apps ("12 of your 15 apps say they can collect your
location"), plus "odd one out" comparisons ("only 1 of 10 similar apps says this").

**Why now:** people in India are asking whether apps can see which other apps they have installed,
after recent news about one app (AstroTalk). We make the public answers readable in one minute.

**Fuel Labs' models do the reading and sorting:** HobbyLM-Embed (140M) sorts policy sentences and
unknown app names by meaning; HobbyLM-1B answers YES / NO / NOT_MENTIONED per sentence.

Scope today: **30 apps**. Static website, no server.

---

## 2. Rules (follow exactly)

1. Wording allowed: "their policy says they can", "the app is built to check", "asks Android for".
   **Never:** "steals", "spies", "is tracking you", "detected", "exposed".
2. We never claim an app *sends* data anywhere. We can't show that today.
3. **AstroTalk is NOT in the dataset.** Don't add it, even as an example.
4. No public flags that accuse a named app of a mismatch until a legal check and the company's reply.
5. Every fact has proof (a sentence or a file fact) and a date.
6. When unsure, the answer is **UNCLEAR**. Never guess.
7. Labels used for training must be checked by a person. Never use another AI model's answers as labels.
8. Don't create accounts with real personal data. Don't grant app permissions on the test phone.
   Don't download app files from third-party websites.
9. Stay in your own folder. Read others' folders, never edit them.

---

## 3. Status right now

Done:
- Project folder, rules (`README.md`), file formats (`CONTRACTS.md`).
- Fake data for the website: `site/mock/results.json` (16 invented apps, marked FAKE).
- Briefs: `briefs/grok.md`, `briefs/glm.md`, `briefs/codex.md`, `briefs/autoresearch.md`.
- Python environment `.venv` with HobbyLM-Embed working.
- First test finding: the embedding model scores "we do **not** read SMS" close to "we read SMS",
  and "we collect X" sentences look alike whatever X is. So sorting uses examples + a margin rule
  tuned on labelled sentences, and every YES/NO is reviewed. This is why the seed labels matter.

Not started: policy collection, app files, collectors (GLM), website (Codex), pipeline (Claude).

---

## 4. Who does what

| Who | Folder | Job |
|---|---|---|
| **Grok bot** | `data/` | App list, policies, phone + app files, running collectors, fixing failures, draft labels, first-pass review |
| GLM | `collect/`, `review/` | Policy fetcher, app-file extractor, store-description fetcher, review tool |
| Codex | `site/` | The website, built on fake data |
| Claude | `pipeline/`, `train/` | Sentence splitting, HobbyLM-Embed sorting, HobbyLM-1B checker, results file, autoresearch prep |
| Autoresearch agent | `train/` | Tuning + training on GPU ($20) once labels exist |
| Person (Prabhu) | — | Confirms labels, spot-checks review, final wording, go/no-go |

---

## 5. Grok bot: your tasks, in order

Write a line to `data/STATUS.md` when you finish each task, e.g.
`2026-12-02 14:10 grok: Task A done, 10 apps in apps.csv`. Others watch this file.

### Task A: first 10 apps (start now, ~20 min)

Create `data/apps.csv` with this exact header:

```
package,name,store_category,policy_url,play_url,notes
```

Example row (fake):
```
com.example.food,Example Food,Food & Drink,https://example.com/privacy,https://play.google.com/store/apps/details?id=com.example.food,
```

- `package` = the `id=` part of the Google Play URL.
- `store_category` = the category Google Play shows.
- `policy_url` = the privacy policy link (from the Play listing's "Privacy policy" link or the app's website).
- Pick the **first 10** from different groups: food delivery, payments/UPI, loans/credit, dating,
  trading/investing, shopping, gaming/fantasy, ride hailing. Widely used in India, English policy.
- **No AstroTalk.**

### Task B: those 10 policies by hand (right after A, ~40 min). Top priority.

This unblocks the labelling and the GPU jobs.

For each of the 10 apps:
1. Open `policy_url` in a browser. Copy the **full** policy text.
2. Save to `data/policies/<package>.txt`. Keep headings on their own lines, one paragraph per line.
3. Save `data/policies/<package>.meta.json`:

```json
{
  "package": "com.example.food",
  "url": "https://example.com/privacy",
  "copied_on": "2026-12-02",
  "sha256": "",
  "method": "manual_paste",
  "language": "en",
  "status": "ok"
}
```

`status`: `ok`, or `thin` if it's under ~300 words. `language`: `other` if not English.
Leave `sha256` empty; a script fills it.

Then write to STATUS.md: `Task B done`. Claude turns these into a labelling sheet.

### Task C: the other 20 apps (~30 min)

Add 20 more rows to `apps.csv` (30 total), covering the same groups, roughly 3–4 apps per group.
Policies for these 20 come from GLM's `collect/fetch_policies.py` (Task E). If it isn't ready yet,
copy them by hand the same way as Task B.

### Task D: test phone and app files (~1.5–2 h, can run in parallel)

On the dedicated test phone (test Google account only, USB debugging on):

1. Install each of the 30 apps from Google Play. Don't open them, don't log in.
2. For each app:
   ```
   adb shell pm path <package>
   ```
   This prints one or more lines like `package:/data/app/.../base.apk`. Pull **every** listed file:
   ```
   mkdir -p data/apks/<package>
   adb pull /data/app/.../base.apk data/apks/<package>/
   ```
3. Version:
   ```
   adb shell dumpsys package <package> | grep versionName > data/apks/<package>/version.txt
   ```
4. When all 30 are pulled, uninstall them (or factory-reset the phone).

Write to STATUS.md: `Task D done, N of 30 pulled`, listing any that failed.

### Task E: run GLM's collectors (when GLM marks them ready in STATUS.md)

```
.venv/bin/python collect/fetch_policies.py
.venv/bin/python collect/apk_extract.py
.venv/bin/python collect/fetch_store.py
```

- For every policy marked `failed`: copy by hand as in Task B, set `"method": "manual_paste"`.
- Report counts of `blocked` / `not_found` from `fetch_store.py` in STATUS.md. Don't try to get around blocks.

### Task F: draft the seed labels (when `data/seed_sheet.csv` appears, ~1 h)

Claude creates `data/seed_sheet.csv` with these columns:

```
id,package,sentence,context,suggested_type,grok_type,grok_answer,final_type,final_answer
```

Fill only `grok_type` and `grok_answer`:

- `grok_type`: which one data type the sentence is about, from this list, or `none`:
  `location, contacts, sms, call_logs, installed_apps, photos_files, mic_camera, notifications,
  device_ids, financial, usage, shared_partners, kept_after_delete`
- `grok_answer`, about that data type:
  - `YES`: says the app can collect / access / share it
  - `NO`: says it does **not**
  - `NOT_MENTIONED`: not really about it
  - `UNCLEAR`: vague, conditional, or you're not sure. **When in doubt, UNCLEAR.**

Judge only from the sentence and its context. Leave `final_*` empty: the person fills those.
Then write `Task F done` in STATUS.md.

Tricky cases:
- "We collect device information" → `device_ids`, `UNCLEAR` (too vague), unless it names IDs.
- "We do not sell your data" → `shared_partners`, `NO` only if it also rules out *sharing*; otherwise `UNCLEAR`.
- "Information about other applications on your device" → `installed_apps`, `YES`.
- "We may access SMS to auto-read OTPs" → `sms`, `YES`.

### Task G: first-pass review (hour ~7–9)

When `review/review.html` and `data/candidates.jsonl` are ready, review with reviewer = `grok`,
same YES / NO / NOT_MENTIONED / UNCLEAR rules. List every row where you disagree with the model's
answer in `data/disagreements.txt` for the person.

---

## 6. Day 1 timeline

| From now | What |
|---|---|
| 0–1 h | Grok A + B. Codex, GLM start building. Claude: 1B checker, splitter, autoresearch prep |
| 1–2 h | Claude makes `seed_sheet.csv` from the first 10 policies. Grok C, D start |
| 2–3 h | Grok F (draft labels) → person confirms → autoresearch jobs 1–2 on GPU |
| 3–6 h | GLM collectors ready → Grok E. Pipeline runs on all 30 |
| 7–9 h | Grok G review, person spot-check |
| 9–11 h | Real data into the website, phone test, deploy |
| Night | Autoresearch jobs 3–4 (fine-tune HobbyLM-Embed, LoRA for HobbyLM-1B) |
| Day 2 | Final exam scores, swap in improved models if they pass |

---

## 7. Key paths and facts

- Embedding model: `harims95/hobbylm-embed-140m` (Sentence Transformers, `trust_remote_code=True`).
- Embedding recipes reused: `~/HobbyLM-cookbooks/hobbylm-embed-cookbook/` (`sort-from-a-handful`,
  `show-me-where`, `what-people-ask-for`).
- 1B checker: `~/refuel/HobbyLM/work/hobbylm-1B-mlx-release` (tested HobbyLM-1B Instruct, MLX).
  LoRA training base: `harims95/hobbylm-1B-instruct`. Not the `sft-3450-4k-candidate` (unverified).
- Tracker list: Exodus Privacy (public).
- Hosting: Cloudflare Pages (free, static).

## 8. How to hand results back (Grok: always use this format)

Don't send files one by one. Reply with **one block of text** in this exact format. Prabhu pastes
your whole reply into a file in `data/inbox/`, and it's filed automatically. Anything wrong comes
back to you as `data/inbox/PROBLEMS.md`.

App list (Tasks A, C). Sending the same package again updates it:
```
### APPS_CSV
package,name,store_category,policy_url,play_url,notes
com.example.food,Example Food,Food & Drink,https://example.com/privacy,https://play.google.com/store/apps/details?id=com.example.food,
### END
```

One block per policy (Tasks B, E). Header lines, then `---`, then the full policy text:
```
### APP com.example.food
url: https://example.com/privacy
language: en
---
Privacy Policy
1. Information we collect
...full text...
### END
```

Draft labels (Task F): the whole seed sheet as CSV, with your two columns filled:
```
### SEED_SHEET
id,package,sentence,context,suggested_type,grok_type,grok_answer,final_type,final_answer
...rows...
### END
```

Several blocks can go in one reply. Text outside the blocks is ignored. Word counts, dates and
checksums are filled in automatically. You don't need to write STATUS.md yourself: filing does it.

## 9. Layer 3 — easy version only (decided 2026-12-02)

We show **where an app connects**, not **what's inside** its traffic. No breaking app encryption.

> *Actually does, on launch:* contacted 41 servers in the first 10 seconds, 15 of them known
> ad/tracking domains, before you logged in or tapped anything.

Sources, easiest first:
1. **Exodus Privacy** existing reports (free, no running) — start here.
2. **MobSF** automated sandbox: runs the app, reports domains contacted.
3. Emulator DNS / endpoint logging.

Site gets a third column: **They say | Built to do | Actually does on launch**.
The claim is only "it connected to these servers". Never "it sent your data". Content-level
proof (e.g. "it sent your installed-apps list") is out of scope unless a security researcher does it.

## 10. Open items

- Who does the legal check before any named mismatch is published.
- Contact email for "report an error" on the site.
- Final site name/domain (the free `*.pages.dev` address works for day 1).

---

## Task H (Grok): read the proof sheet

`data/proof_sheet.csv` has 780 rows. Each row is one sentence from one app's privacy policy and
**one topic** (`data_type`). HobbyLM-Embed picked these as the 2 closest sentences to that topic.

Fill **only** the `grok_answer` column for rows where it is empty (106 are pre-filled; leave those):
- `YES`: the sentence says the app can collect / access / share **this topic** (only this one)
- `NO`: it says the app does **not**
- `NOT_MENTIONED`: the sentence isn't really about this topic (sending SMS ≠ reading SMS; "contact us" ≠ contacts)
- `UNCLEAR`: vague, conditional, or only for some users (e.g. delivery partners). When in doubt, UNCLEAR.

Judge the topic in that row only. Don't look at `claude_answer`. Write directly into
`data/proof_sheet.csv` (keep all other columns unchanged), then log `Task H done` in STATUS.md.
