# App Transparency Map (working title)

**What it is:** a public page showing, for ~30 popular Indian apps, what each app
**says** it can collect (privacy policy) and what the app is **built to do**
(permissions, lists of other apps it checks for, tracking add-ons inside it).
Visitors tick the apps they use and see totals, comparisons and the proof.

**Headline:** "What your apps say they can take from you, and what they're built to do."

## Rules everyone follows (agents included)

1. Say **"their policy says they can"** / **"the app is built to check"** / **"asks Android for"**.
   Never "is stealing", "spies", "is doing", "detected".
2. Never claim an app *sends* anything. Only real-phone traffic tests could show that (not in v0).
3. **AstroTalk is not in the dataset.** The news is context only.
4. No red "mismatch" flags naming an app go public until legal check + right of reply.
   They exist in data with `publish: false`, and the site must not render them.
5. Every number on the page links to its proof (policy sentence or app-file fact) with a date.
6. Anything shown as fact has been checked by a person. Unsure = "Unclear", never a guess.
7. No invented scores. No "beats model X". No mention of distillation.
8. A visitor's app picks never leave their browser. No analytics on which apps are ticked.

## Who does what

| Folder | Owner | Brief |
|---|---|---|
| `data/` | Grok bot (collection + manual tasks) | `briefs/grok.md` |
| `collect/`, `review/` | GLM | `briefs/glm.md` |
| `site/` | Codex | `briefs/codex.md` |
| `pipeline/` | Claude | (this repo's owner) |
| `train/` | Autoresearch platform, after day 1 | `briefs/autoresearch.md` |

Stay inside your own folder. Read from others; never edit them.
The file formats in `CONTRACTS.md` are the only interface. Change them only by agreement.

## Pipeline

```
data/apps.csv
 ├─ collect/fetch_policies.py → data/policies/<pkg>.txt + .meta.json
 │    pipeline/embed_policies.py   HobbyLM-Embed: split, group, find candidate sentences per data type
 │    pipeline/check_1b.py         HobbyLM 1B: YES / NO / NOT_MENTIONED per sentence
 │    review/review.html           person approves → data/approved.json
 ├─ adb pull → data/apks/<pkg>.apk
 │    collect/apk_extract.py       → data/manifest/<pkg>.json
 │    collect/fetch_store.py       → data/store/<pkg>.json (descriptions of apps + checked-for apps)
 │    pipeline/classify_queried.py HobbyLM-Embed: sort checked-for apps, relatedness to app's own job
 └─ pipeline/build_results.py → site/results.json → Cloudflare Pages
```

## Day 1 timeline

| Hours | Work |
|---|---|
| 0–1 | Contracts + fake data (done). Grok: apps.csv, start phone installs |
| 1–5 | Parallel build. Codex on fake data. GLM collectors. Claude pipeline |
| 4–5 | Person labels ~200–300 seed sentences from real policies |
| 5–7 | Real data through the pipeline; fix breakage. Autoresearch jobs 1–2 (sorter + 1B prompt) on seed labels |
| 7–9 | Review (Grok first pass, person spot-check), using tuned sorter + prompt |
| 9–10 | Real `results.json` into site; phone QA |
| 10–11 | Deploy |
| Night | Autoresearch jobs 3–4: fine-tune HobbyLM-Embed, LoRA for HobbyLM 1B |
| Day 2 | Final-set scores; swap in improved models if they pass; rebuild results |

## Models

- Embeddings: `harims95/hobbylm-embed-140m` (Sentence Transformers, `trust_remote_code=True`),
  reusing recipes from `~/HobbyLM-cookbooks/hobbylm-embed-cookbook`.
- Checker: HobbyLM 1B, local MLX build at `~/refuel/HobbyLM/work/hobbylm-1B-mlx-release`
  (to confirm which 1B checkpoint is the instruction-tuned one).
