# Status log (append one line per finished task)

2026-12-02 claude: project set up, contracts + fake data + briefs + HANDOFF.md ready

2026-12-02 18:11 grok: Task A done, 10 apps in apps.csv
2026-12-02 18:13 grok: Task B done, 10 policies
2026-12-02 18:24 grok: Task C done, 30 apps in apps.csv
2026-12-02 18:35 grok: remaining 20 policies copied by hand, 20 of 20 ok
2026-12-02 18:46 claude: seed_sheet.csv ready (290 sentences, 13 types) -> Grok Task F
2026-12-02 18:53 claude: codex site v0 done on mock data (logged for codex)

2026-12-02 18:55 grok: Task F done, 290 sentences labelled in seed_sheet.csv (YES 117, NO 3, UNCLEAR 41, NOT_MENTIONED 129)

2026-12-02 19:23 glm: exodus manifests done, 29 of 30 found
2026-12-02 21:18 glm: Task N3 done, 68 of 70 found
2026-12-02 21:40 glm: store fetch for next70 done, 66 ok, 0 blocked, 4 not_found (fetch_store.py)
2026-12-02 19:17 claude: independent label pass done; 242/290 agree with grok; 68 cards (48 disagreements + 20 spot-checks) queued for person at localhost:8765
2026-12-02 19:26 claude: embed proof v1 (keyword misses 15/96, embed recovers 11; copied-policy pairs found); 1B LoRA parked
2026-12-02 19:28 claude: proof_sheet.csv ready (780 rows, 106 prefilled) -> Grok Task H; Claude reading in parallel
2026-12-02 19:31 claude: Claude pass on proof_sheet done (674 rows, in proof_sheet_claude.csv); preview results.json built; codex asked for site v1 (real fields). Waiting on Grok Task H to publish.
2026-12-02 19:38 claude: LoRA kit ready (train_lora.py untested on GPU, AUTORESEARCH_PROMPT.md); needs ~50 human-written sentences in data/examples_to_write.csv
2026-12-02 19:44 grok: Task H done, 674 grok_answer cells filled
2026-12-02 19:46 claude: merged Grok+Claude (90% sentence agreement); publishable results.json built, 357/390 cells shown, preview banner removed
2026-12-02 19:54 claude: site2/ editorial redesign (Geist, ink+blue, numbered sections, map, barcode, lollipops) on localhost:8781; no page overflow at 390px
2026-12-02 20:05 claude: site2 drill-downs: every number tile + topic bar opens app list with proof; 'see every app' shows user's own ticked apps per seeing app; trackers ranked with names
2026-12-02 20:17 claude: validation: 9/9 data checks + 28/28 page checks pass (tests/)
2026-12-02 20:19 claude: briefs/next70.md ready (30->100 apps). Grok N1+N2, GLM N3, then Grok+Codex read
2026-12-02 20:27 claude: card 1 (opening) rebuilt: question headline + 6 verbatim fact cards, all tested
2026-12-02 20:42 codex: sweep reading done, 348 rows
2026-12-02 20:42 claude: sweep reading done (348 rows, data/sweep_claude.csv); codex reading in parallel
2026-12-02 20:42 grok: Task N1 done, 70 apps in apps_next70.csv
2026-12-02 20:45 claude: sweep merged (Claude+Codex, 79% row agreement): +54 cells, 24 hidden; opening = told-vs-built (11 of 19) + Swiggy example; 12 data + 30 page checks pass
2026-12-02 21:01 grok: Task N2 progress, 10 of 70 policies
2026-12-02 21:01 grok: Task N2 progress, 20 of 70 policies
2026-12-02 21:01 grok: Task N2 progress, 30 of 70 policies
2026-12-02 21:01 grok: Task N2 progress, 40 of 70 policies
2026-12-02 21:01 grok: Task N2 progress, 50 of 70 policies
2026-12-02 21:01 grok: Task N2 progress, 60 of 70 policies
2026-12-02 21:03 grok: Task N2 done, 65 of 70 ok
2026-12-02 21:13 claude: next70 embedded (65 policies, 15,142 sentences) -> data/next70/reading_sheet.csv (3,045 rows). Grok N2b (5 missing) + N4; Codex reading
2026-12-02 21:16 claude: card 2 (picker) redesigned: search-first, popular quick picks, collapsible groups, tray; 12 data + 31 page checks pass
2026-12-02 21:22 grok: Task N2b done, 3 of 5
2026-12-02 21:25 grok: Task N2b update, 4 of 5 (BigBasket official page saved; one official sentence ends mid-text). Zepto still missing.
2026-12-02 21:29 claude: data backend ready for 100: merge step + safe late-batch builder + checks extended (dry run 95 apps passes); HobbyLM-Embed pinned to rev 21736fa; quadrillion GPU released, baseline 0/221 strict, 96/221 case-insensitive
2026-12-02 21:29 grok: Task N4 done, 3045 answers in data/next70/read_grok.csv
2026-12-02 21:34 claude: late 4 policies embedded -> data/next70/reading_sheet_b.csv (181 rows). Codex reading b; Grok Task N4b. Disagreement list: pipeline/disagreements_next70.py
2026-12-02 21:35 codex: next70 sheet b reading done, 181 rows
2026-12-02 21:36 codex: part 4 done
2026-12-02 21:37 codex: part 3 done
2026-12-02 21:37 codex: part 6 done

2026-12-02 21:37 codex: part 2 done

2026-12-02 21:37 codex: part 5 done
2026-12-02 21:37 codex: part 1 done
2026-12-02 21:38 claude: codex main reading joined from 6 parts (3045 rows; 71% row agreement with grok)
2026-12-02 21:39 claude: 95 apps merged and live in site2 + dist; HobbyLM-Embed links (HF/LangChain/GitHub) + Built-with block; feedback link -> Google Form placeholder; 229 disagreements in data/next70/disagreements.csv

2026-12-02 21:49 grok: Task N4b done, 181 answers in data/next70/read_grok_b.csv
2026-12-02 22:03 claude: 99 apps merged (late 4 added); dist rebuilt; all checks pass
