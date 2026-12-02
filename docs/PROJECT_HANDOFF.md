# App Transparency Map — project handoff

*A website that shows, for 99 popular Indian apps, what each app **says** it can take from you (its own
privacy policy) next to what its Android app is **built** to ask for. Built by Fuel Labs, Dec 2026.*

---

## 1. The idea in one minute

Everyone taps "I agree" without reading. We read the privacy policies for them — 99 apps, ~22,000 sentences —
and lined each one up against what the app's Android package asks the phone for (permissions, "see every
installed app", trackers inside).

A visitor ticks the apps on their phone and sees, for **their** apps:
- **What they told you:** "7 of your apps say in their policy they can collect information about your other apps."
- **What they built:** "Your bank app is built to ask Android for a list of every app on your phone."
- **The gap:** "This app asks Android for your contacts and microphone. Its privacy policy never mentions either."

Every claim links to the exact sentence from the company's policy, or to the public report of its app.

**Context:** launched while a news story about an Indian app checking which other apps are installed was
trending. The news is context only — that app is deliberately **not** in the dataset.

---

## 2. Headline findings (99 apps)

| Finding | Number |
|---|---|
| Policies that say they can collect information about your other apps | **25** |
| Apps built to ask Android for a list of every installed app (all big banks, Jio, Airtel, Vi, CRED, slice, Navi…) | **17** of 96 with a report |
| Apps whose Android app asks for something their policy never mentions (current reports) | **23 of 61** |
| …plus "possible gaps" from older app versions | **14** more |
| Policies that say they can keep data after you delete your account | **46** |
| Tracking add-ons found across the apps | **828** (most: Carrom Pool 32, Duolingo 31, Truecaller 30) |

Example (on the site's opening): *Dream11's app asks Android to use your camera and microphone; its privacy
policy doesn't mention either.*

---

## 3. How it works

```
Privacy policies (copied by hand / script, dated)          Android app facts
        │                                                   (Exodus Privacy public reports:
        ▼                                                    permissions, trackers, version, date)
Split into sentences (21,949)                                        │
        │                                                            │
        ▼                                                            │
HobbyLM-Embed — semantic search (+ keyword match = hybrid)           │
picks, per app × 13 topics, the sentences worth reading (~20%)       │
        │                                                            │
        ▼                                                            │
Two independent readers answer per sentence:                         │
YES (says it can) / NO (says it does not) / NOT_MENTIONED / UNCLEAR  │
Only answers BOTH readers reach are published                        │
        │                                                            │
        └──────────────────────────┬─────────────────────────────────┘
                                   ▼
                    results.json  →  static website (no backend, no tracking)
```

**13 topics:** location · contacts · SMS · call history · your other apps · photos & files · mic & camera ·
notifications · device IDs · financial info · what you do in apps · shared with partners · kept after deletion.

**"Told vs built" gap rule:** the app's Android package asks for topic X, its Exodus report is < 1 year old,
and both readers + a full-text check say the policy never mentions X. Older reports are shown as
"possible gaps" with the year.

### Models
- **HobbyLM-Embed 140M** (Fuel Labs, open weights) — the semantic search.
  Hugging Face: https://huggingface.co/harims95/hobbylm-embed-140m ·
  LangChain: `pip install langchain-hobbylm` (https://pypi.org/project/langchain-hobbylm/) ·
  GitHub: https://github.com/fuellabs-ai/hobbylm-embed-140m · pinned revision `21736fa`.
- **Readers:** two AI reviewers per sentence (Grok + Claude for the first 30 apps; Claude + Codex for a
  full-text sweep; Grok + Codex for the next 70).
- **HobbyLM-1B (in progress):** a LoRA adapter is being trained so Fuel Labs' own 1B model can do the reading.
  Untrained it said "yes" to almost everything (0/221 strict). Training data = real policy sentences with
  rule-based labels (no human or AI labels), tested on a 987-sentence exam from different apps. Bar to beat: 77%.

### What HobbyLM-Embed contributed (measured)
- Narrowed 21,949 sentences to 4,354 (20%) for the readers.
- 108 of 621 "says it can" answers rest on wording a keyword search would miss (e.g. *"the presence and/or
  absence … of other applications on your mobile phone"*).
- In the new 70 apps, 29% of findings came from meaning only; 23% from keywords only → **hybrid search** is the right design.
- Weak spots: one sentence listing many topics ranks high for only one; "we collect X" sentences look alike;
  can't tell "we do" from "we do not" (that's why readers decide).

---

## 4. Honesty rules (non-negotiable)

1. Wording: **"says it can"**, **"built to"**, **"asks Android for"**. Never "steals", "spies", "tracking you", "detected", "exposed".
2. A permission shows what an app is **built** to do, not what it **sends**. We never claim data was sent.
3. Every quote is word for word from the copied policy (automatically tested). Every answer shown was reached by two independent readers.
4. "Not mentioned" ≠ "doesn't collect" — the site says so.
5. The trending-news app is excluded; no astrology or government apps.
6. Named "told vs built" examples: offer the company a right of reply.
7. Visitor app picks never leave the browser. No analytics.

---

## 5. What's in the repo

```
site2/            the website (index.html + data.json + assets/) — design + logic in one file
dist/             ship copy (upload this folder anywhere static)
data/             apps.csv, apps_next70.csv, policies/, manifest/ (Exodus), store/, sentences + embeddings,
                  reading sheets and every reader's answers, STATUS.md (log of who did what)
pipeline/         build_seed_sheet / build_proof_sheet / build_sweep / build_next70 (embedding + sheets),
                  build_results.py (merge with the two-reader rule), build_site2_data.py, disagreements_next70.py
collect/          fetch_exodus.py, fetch_store.py (polite: robots crawl-delay respected)
train/            HobbyLM-1B LoRA kit (train_lora.py, rule-labelled data, exam, scorer, prompts)
tests/            check_data.py (12 data checks) · site2/_tests.html (37 browser checks)
docs/ui-specs/    one named spec per UI change (ATM-UI-001 … 013), LOCKED.md
briefs/           task briefs given to each agent
```
Git: tags `v0` (30-app version), `lock-sec02` (approved section); branch `exp/drag-drop` ("Build your phone" experiment).

### Run it
```sh
python3 -m venv .venv && .venv/bin/pip install sentence-transformers numpy scikit-learn pyyaml
.venv/bin/python pipeline/build_results.py && .venv/bin/python pipeline/build_site2_data.py
.venv/bin/python tests/check_data.py
cd site2 && python3 -m http.server 8781      # open http://localhost:8781 (and /_tests.html for browser checks)
```

---

## 6. The website (sections)

Opening ("They told you one thing. Their app asks for more." + Dream11 example + "Terms and conditions" image) ·
word-for-word slider (6 quote cards, auto-advancing) · 01 picker (search, popular in India, groups) ·
02 your numbers (every number opens the list of apps; "see every app" shows which of *your* apps a bank app
is built to see) — **locked** · 03 every app side by side (dark app cards with tabs + shareable links,
or a table with blue rings for "asks Android" and 🚩 for gaps; filters) · 04 built to do (trackers ranked) ·
05 how we read it (each policy as a barcode) · Built with HobbyLM-Embed · footer (method, sources, report a mistake).

Design: Geist / Geist Mono, paper + ink + one blue accent, lime highlight only for HobbyLM-Embed. Mobile-first, dark mode.

---

## 7. Status and next steps

| Item | Status |
|---|---|
| 99-app site, all checks passing | ✅ ready (`dist/`) |
| Hosting (Oracle VM or Cloudflare Pages) | ⏳ |
| "Report a mistake" Google Form link | ⏳ |
| HobbyLM-1B LoRA (Phase B on one A100) | ⏳ running separately |
| Refresh the 35 old Exodus reports | ⏳ brief written for GLM |
| 248 cells where the two readers disagreed | hidden from the site; can be settled by a person |
| Right-of-reply note to companies named in examples | ⏳ |
| Share card (image of your own totals) | proposed |

**Parked on purpose:** watching real network traffic (needs a security researcher and legal care);
sorting the lists of apps an app checks for (needs app files from a phone).

---

## 8. Ideas to build around it

- **Browser extension / Play Store companion:** show an app's "says vs built" card on its Play Store page.
- **Monthly diff:** re-copy policies, use HobbyLM-Embed to find sentences whose *meaning* changed, publish "what changed this month".
- **Ask your apps:** a question box ("Can my apps read my SMS?") answered from the policies of the apps you ticked (semantic search + the trained 1B).
- **More apps / more countries:** the pipeline is app-agnostic; only the policy copying and Exodus fetch scale with count.
- **Dataset release:** the agreed sentence-level labels + quotes as an open dataset for privacy research.
