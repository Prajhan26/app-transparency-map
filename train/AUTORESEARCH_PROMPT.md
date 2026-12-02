# Paste this into the autoresearch agent

You are improving a LoRA adapter for HobbyLM-1B on a GPU. Budget: **$20 of GPU in total**.

**Task.** The model reads one sentence from an app's privacy policy and one topic (e.g. "SMS"),
and answers with exactly one word: `YES` (the sentence says the app may do this), `NO` (says it
does not), or `NOT_MENTIONED` (not about this topic).

**Files** (copy the `train/` folder to the GPU machine):
- `train_lora.py`: training + evaluation script. **You may edit this.** It was written without a GPU
  test, so fix anything that breaks and note what you changed.
- `train.jsonl`: training data (expanded from sentences written by people). Do not edit.
- `practice.jsonl`: choose settings using this. Do not edit.
- `exam.jsonl`: real policy sentences. **Never train on it, never tune on it.** Report it only for the
  final best run plus the baseline.
- `score.py`: fixed scorer. `cost = 5×wrong YES + 2×wrong NO + 1×other mistakes`. Do not edit.
- `requirements.txt`

**Steps.**
1. `pip install -r requirements.txt`
2. Baseline: `python train_lora.py --eval-only --out runs/baseline` (records the untrained model).
3. Search over: LoRA rank/alpha/dropout, target modules (attention `q_proj,k_proj,v_proj,o_proj`;
   the dense first-layer MLP and shared expert may also be targetable; routed experts are not plain
   Linear layers), learning rate, epochs, batch size, prompt wording inside `train_lora.py`.
   Pick by **lowest practice cost**. Cap each run at 20 minutes.
4. Stop when 5 runs in a row don't beat the best practice cost, or at 80% of the budget.
5. Final: rerun the best config once cleanly and report its exam score next to the baseline's.

**Rules.**
- Do not add training data from any AI model's output. Do not change the base model
  (`harims95/hobbylm-1B-instruct`).
- Log every run (config, minutes, cost, practice score), including failures, in `runs/`.

**Hand back:** best `adapter/` folder, its config, a table of all runs, baseline vs best on practice
and exam, and anything odd you noticed.
