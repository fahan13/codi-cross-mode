BUGS FOUND (no blocker; 1 major, 4 minor)

# Tester 3: run 20 notebook slice (screen20.py, build_nb20.py, drive20.py, screen20_runner.ipynb)

Smoke: `drive20.py ... /tmp/t3smoke /tmp/tiny20 smoke` -> `DRIVE20 DONE smoke`, 6 row files, zip has report and summary.

## Checks that pass
1. FAST prompt tail (tiny tokenizer): `...<|im_start|>assistant\n<think>\n\n</think>\n\nThe answer is`. This matches the real Qwen3 template, which adds the empty think block only when enable_thinking is false. The THINK prompt ends at `assistant\n` and think() adds `<think>\n`.
2. All 6 `%%writefile` bodies are byte-identical to the repo files. FREEZE_EXPECTED and BANK_HASH in the notebook equal the values recomputed from source/. Cell 3's hash assert passed on the written copies.
3. Two-worker split (`/tmp/t3split`, workers 0 and 1 with n-workers 2): 454 ids x 3 modes, 0 missing, 0 duplicates, 0 text differences from the one-worker run. Analysis: `missing {0,0,0}`.
4. A `.tmp` file is copied but never counted: the skip test uses the exact `.json` name and analysis uses `rows/*.json`.
5. OOM cannot loop forever: with OOM forced every time, the batch went 12 -> 6 -> 3 -> 1, then the error was raised.
7. The notebook is 0.099 MB with 13 cells in order and no outputs or attachments.

## Bugs
**M1 (major) The config-diff guard cannot fire across Kaggle versions.** Cell 1 copies only `PREV/rows`, not `PREV/config.json`. The rows carry no config or freeze stamp, so rows from an older version with a different config are merged without warning. `/tmp/t3probe/probe_resume.py` gave the earlier version THINK_MAX=256 and another FREEZE. Output: `resumed from ... | row files: 2` / `NO STOP raised`.

**m1 Wrong batch size (GPU time).** screen20.py:138 writes `M.cfg["GEN_BATCH"] = cfg[bkey]`, and M.cfg *is* cfg. After the first MedCalc part, cfg["GEN_BATCH"] stays 12. `probe_batch.py`: `('FAST',450,32), ('FAST',4,12), ('FREE',450,12), ... ('THINK',450,12)`. Bank FREE and THINK run at 12 instead of 32.

**m2 Resume is matched by file name, not by item.** If the GPU count changes from 2 to 1, half the THINK rows are lost. Run: `/tmp/t3w`, then `run --n-workers 1`. The worker printed `done` and the verdict was `NOT ASSESSABLE (missing rows)`, `THINK: 225`. If it changes from 1 to 2, the odd items are generated twice, and fp16 batching on a GPU may change the text, which gives NOT ASSESSABLE (conflicts) (analysis_x20.py:178-215). The failure is loud, not silent. Fix: store N_W in the config.

**m3 MedCalc side table counts duplicate rows twice.** analysis_x20.py:226 does not dedupe them.

**m4 Docs differ from the code.** DESIGN20 section 7 says the freeze covers bank20.json and codi_v2.py, but FROZEN (screen20.py:18) has neither, and the notebook does not write codi_v2.py. The SMOKE comment says "a few items per fact", but smoke runs all 450 items.

## 9. THINK generations per worker (2 workers)
| part | items | max new tokens | batches at 12 (as built) | batches at 32 (intended) |
|---|---|---|---|---|
| bare | 45 | 560 | 4 | 2 |
| applied | 180 | 1072 | 15 | 6 |
| MedCalc | 40 | 1072 | 4 | 4 (12 is intended) |

Unclosed traces get one more 16-token generation. m1 roughly doubles the THINK wall time on the bank (not measured on a GPU).

Not checked: the real Qwen3 tokenizer and template (offline), and GPU memory at batch 32.
