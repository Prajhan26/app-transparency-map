# Brief for the autoresearch agent

Four jobs, in order. Each job: improve a fixed score on a **practice set**, never see the
**final set**, log every run. Claude prepares the files in `train/<job>/` before each job starts.

## Rules for every job

- Splits are **by app** (copied policies kept in the same split): `train`, `practice`, `final`.
- `final.jsonl` is not readable by the search. We score it once, at the end. Only that number may be published.
- Labels come from people (`data/approved.jsonl`) or Google Play's own category. **Never from another model's output.**
- Don't edit labels, splits or `score.py`. Don't change the base models.
- Log every run (config, time, cost, practice score), including failures, in `train/<job>/runs/`.
- Stop a job when 5 runs in a row don't improve, or its budget cap is hit.

## Budget (total $20 of GPU)

| Job | When | Cap |
|---|---|---|
| 1. Tune the sentence sorter | Day 1, hour ~5 | $2 |
| 2. Tune the base 1B prompt | Day 1, hour ~5 | $3 |
| 3. Fine-tune HobbyLM-Embed for policy sentences | Night 1 | $6 |
| 4. LoRA for HobbyLM 1B YES/NO | Night 1 | $7 |
| Reserve: clean retrain of the best configs | Day 2 | $2 |

---

## Job 1: tune the sentence sorter (embeddings, no training)

**Why:** "We collect X" sentences look alike whatever X is, so a simple cut-off mislabels them.

- Data: ~200–300 seed sentences labelled by a person early on day 1 (data type or `none`).
- Search over: example sentences per data type (chosen from `train` only), nearest-centroid vs k-nearest,
  the "clearly closer than the next best" margin, per-type margins.
- Score: `cost = 3 × (sentence put in the wrong data type) + 1 × (sent to "needs a human")`.
  Sending to a human is cheaper than a wrong label, on purpose.
- Output: `labels.yaml` + `margin.json` for `pipeline/embed_policies.py`.

## Job 2: tune the prompt for base HobbyLM 1B (no training)

**Why:** day 1 runs the base model; the wording of the one-word question matters a lot for a 1B.

- Data: seed sentences with a person's YES / NO / NOT_MENTIONED.
- Search over: question wording, whether the context sentence is included, answer-word format, decoding
  restricted to the three words.
- Score: `cost = 5 × wrong YES + 2 × wrong NO + 1 × other mistakes`. Any output that isn't one of the three words is wrong.
- Output: `prompt.txt` for `pipeline/check_1b.py`.

## Job 3: fine-tune HobbyLM-Embed on privacy-policy sentences (night 1)

**Why:** makes the embedding model itself better at telling data types apart in policy language.
This improves our model, not just the pipeline around it.

- Data: pairs from reviewed sentences. Same data type → should be close. Different data type, or denial
  vs admission of the same type → should be apart.
- Train a small adapter (or a few final layers) with a contrastive loss.
- Score: Job 1's cost on the practice set, re-tuned with the new embeddings. It must beat the untuned
  model on practice, or we keep the original.
- Output: adapter + before/after practice numbers. **Never call this "better than other models".**
  Only "better than our own untuned model on this task, measured on held-out apps".

## Job 4: LoRA for HobbyLM 1B YES/NO (night 1)

- Base: `harims95/hobbylm-1B-instruct` (Hugging Face weights); later applied to the MLX build for running.
- Input: one sentence plus one question. Output: exactly `YES`, `NO` or `NOT_MENTIONED`.

```
Question: Does this sentence say the app can read your SMS?
Sentence: "We do not read or store your SMS messages."
Answer: NO
```

- May change: LoRA rank / alpha / dropout, target layers, learning rate and schedule, epochs, batch size,
  prompt wording, class balancing, early stopping. Each run capped at 20 minutes.
- Score: same cost as Job 2. Also report accuracy, wrong-YES rate, per-data-type accuracy.
- Output: best adapter, config, run log table, practice numbers.

## Hand back after each job

Best config or artifact, the run table, practice numbers, and anything odd you noticed.
We run the final set ourselves.
