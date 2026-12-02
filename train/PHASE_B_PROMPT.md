# Phase B — paste into the Quadrillion agent

Phase B: train the HobbyLM-1B LoRA. Use **one A100**. Total budget cap **$15**; each run max 20 minutes.

1. Use **your fixed `train_lora.py` and `requirements.txt` from Phase A**. From the new bundle
   (`hobbylm1b_lora_phaseB.zip`) take only the data + scorer: `train.jsonl`, `practice.jsonl`,
   `exam.jsonl`, `score.py`. Put them in `train/`, replacing the old ones.
2. Data: real privacy-policy sentences; labels come from fixed rules (no human or AI labelling).
   `exam.jsonl` = 987 sentences from different apps, labelled by two independent readers. **Never train or
   tune on exam.jsonl.** Choose settings on `practice.jsonl` only. Ignore extra fields (`package`, `agreed_by`).
3. Re-run the baseline on the new exam first: `python train_lora.py --eval-only --out runs/baseline_b`.
4. Search (pick by lowest practice cost): LoRA rank/alpha/dropout, target modules (attention
   q/k/v/o; dense first-layer MLP and shared expert if targetable), learning rate, epochs, batch size.
   Stop after 5 runs in a row with no improvement, or at $12. Keep $3 for one clean final run.
5. Report, for baseline and best run: practice cost/accuracy, **exam accuracy, wrong-YES count, and
   accuracy per answer (YES / NO / NOT_MENTIONED)**. For reference, the rules alone score 77% on this exam;
   say whether the best run beats that.
6. Hand back: best `adapter/` folder, its config, the run table, exam predictions. Then **release the GPU**
   and report the final cost.
