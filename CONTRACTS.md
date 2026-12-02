# File formats (the only interface between agents)

All text UTF-8. All dates ISO `YYYY-MM-DD`. App id = Android package name (e.g. `com.example.food`).

---

## 1. `data/apps.csv` (Grok)

```
package,name,store_category,policy_url,play_url,notes
com.example.food,Example Food,Food & Drink,https://example.com/privacy,https://play.google.com/store/apps/details?id=com.example.food,
```

- 30 rows. No AstroTalk.
- `store_category` = the category shown on Google Play.

---

## 2. `data/policies/<package>.txt` + `<package>.meta.json` (GLM script, Grok runs/fixes)

`.txt`: plain policy text, one paragraph per line, headings kept as their own lines.

```json
{
  "package": "com.example.food",
  "url": "https://example.com/privacy",
  "copied_on": "2026-12-02",
  "sha256": "…",
  "method": "auto" | "manual_paste",
  "language": "en" | "other",
  "status": "ok" | "failed" | "thin"
}
```

`thin` = under ~300 words. `language: other` → skipped by the English-only model; shown as "policy not in English".

---

## 3. `data/manifest/<package>.json` (GLM `apk_extract.py`)

```json
{
  "package": "com.example.food",
  "version_name": "5.1.0",
  "version_code": 5100,
  "apk_sha256": "…",
  "pulled_on": "2026-12-02",
  "permissions": ["android.permission.READ_SMS", "…"],
  "query_all_packages": false,
  "queried_packages": ["com.other.app", "…"],
  "queried_intents": [{"action": "…", "scheme": "upi"}],
  "services": {
    "notification_listener": false,
    "accessibility": false
  },
  "trackers": [{"name": "Example Analytics", "category": "analytics", "source": "exodus"}]
}
```

- `queried_packages` = every `<package android:name>` inside `<queries>`.
- Trackers: match class/package signatures against the Exodus Privacy tracker list; record the list version in `trackers_source_version` at top level.

---

## 4. `data/store/<package>.json` (GLM `fetch_store.py`)

For our 30 apps **and** every package in any `queried_packages`.

```json
{"package": "com.other.app", "title": "Other App", "store_category": "Dating",
 "description": "…", "fetched_on": "2026-12-02", "status": "ok" | "not_found" | "blocked"}
```

---

## 5. Candidates and checks (Claude → review)

`data/candidates.jsonl`, one line per (app, data type, sentence):

```json
{"id": "com.example.food:sms:0", "package": "com.example.food", "data_type": "sms",
 "sentence": "…", "context": "previous + next sentence", "embed_score": 0.71,
 "model_answer": "YES" | "NO" | "NOT_MENTIONED", "negation_flag": true}
```

## 6. `data/approved.jsonl` (review tool output)

```json
{"id": "com.example.food:sms:0", "final": "YES" | "NO" | "NOT_MENTIONED" | "UNCLEAR",
 "reviewer": "grok" | "human", "reviewed_on": "2026-12-02", "note": ""}
```

Only rows with a `human` review, or a `grok` review a human has spot-checked (logged in `data/spotcheck.json`), may become public facts.

---

## 7. Data types (fixed ids)

| id | Label on site | Permission evidence (built to do) |
|---|---|---|
| `location` | Your location | ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION, ACCESS_BACKGROUND_LOCATION |
| `contacts` | Your contacts | READ_CONTACTS |
| `sms` | Your SMS | READ_SMS, RECEIVE_SMS |
| `call_logs` | Your call history | READ_CALL_LOG |
| `installed_apps` | Your other apps | QUERY_ALL_PACKAGES or non-empty `queried_packages` |
| `photos_files` | Your photos & files | READ_MEDIA_IMAGES, READ_MEDIA_VIDEO, READ_EXTERNAL_STORAGE |
| `mic_camera` | Your mic & camera | RECORD_AUDIO, CAMERA |
| `notifications` | Your notifications | notification_listener service |
| `device_ids` | Your device IDs | READ_PHONE_STATE, AD_ID |
| `financial` | Your financial info | (policy only) |
| `usage` | What you do in apps | PACKAGE_USAGE_STATS, accessibility service |
| `shared_partners` | Shared with partners / advertisers | (policy only; trackers shown separately) |
| `kept_after_delete` | Kept after you delete your account | (policy only) |

Extra data types discovered by grouping may be added later with new ids.

---

## 8. `site/results.json` (Claude `build_results.py`; Codex reads)

See `site/mock/results.json` for a full fake example. Shape:

```json
{
  "meta": {
    "generated_on": "2026-12-02",
    "n_apps": 30,
    "models": {"embed": "hobbylm-embed-140m", "checker": "hobbylm-1b"},
    "reviewed": {"checked_by_person": 0, "total_facts": 0},
    "tracker_list": "Exodus Privacy, version …"
  },
  "data_types": [{"id": "sms", "label": "Your SMS", "icon": "💬"}],
  "apps": [{
    "package": "…", "name": "…", "group": "Food delivery",
    "peers": ["…"],
    "policy": {"url": "…", "copied_on": "…", "status": "ok"},
    "says": {
      "sms": {"answer": "YES", "sentence": "…", "peers_yes": 1, "peers_total": 10}
    },
    "built": {
      "version": "5.1.0", "pulled_on": "…",
      "asks_for": ["sms", "location"],
      "checks_for_apps": {
        "total": 312,
        "by_category": [{"category": "Dating", "count": 41}],
        "uncategorised": 12,
        "relatedness": "none" | "expected" | "mixed" | "unexpected"
      },
      "trackers": [{"name": "…", "category": "advertising"}]
    },
    "mismatches": [{"data_type": "installed_apps", "says": "NO", "built": "checks for 312 apps", "publish": false}]
  }]
}
```

- `answer` values: `YES`, `NO`, `NOT_MENTIONED`, `UNCLEAR`.
- A `says` entry is present only if reviewed. Missing = "not checked yet", rendered differently from `NOT_MENTIONED`.
- `peers_yes` / `peers_total` drive "only 1 of 10 similar apps says this".
- **The site must not render any mismatch with `publish: false`.**

---

## 9. `data/seed_sheet.csv` (Claude writes; Grok, then person, fill)

```
id,package,sentence,context,suggested_type,grok_type,grok_answer,final_type,final_answer
```

Only `final_type` / `final_answer` (filled by a person) are used as labels for tuning or training.

## 10. `data/STATUS.md`

Append-only log. One line per finished task: `YYYY-MM-DD HH:MM <who>: <what>`.
