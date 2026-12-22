# DESIGN25: does replaying the model's own thinking keep the thinking mode intact during a long repair? (written 2026-12-22, before any data)

## Question
Run 23 repaired the fast mode on dose notes (51.9% of 144 fresh notes) but damaged the thinking mode: on the 96 dev notes with the sheet it
finished its thinking on 0 of 96 (untouched 53), and GSM8K thinking fell from 78.1% to 39.1% (64 questions, one seed; the untouched figure with
its 13 cut answers read from the thinking, 57.8% as filed). Run 10 had seen the same: its clean control finished 4.5% of its thinking
(run10/report_x10.txt line 14). Run 10b mixed in the model's own thinking and the thinking mode kept working, over 750 steps.
1. Does run 10b's replay prevent the damage over run 23's 5,448 steps?
2. What does it cost on the fast mode's note accuracy?

## Arms (Qwen3-1.7B, same LoRA, same sheet and items as run 23)
| arm | training | seeds |
|---|---|---|
| UT | none (untouched) | - |
| **NREP** | run 23's NTOOL exactly (same 1,162 / 1,162 / 1,161 examples and filed labels, 5,448 fast steps of 4, rate 1e-4) + 2,724 thinking-replay steps of 2, mixed in random order | 201, 202, 203 |
| NLOW | NTOOL without replay at rate 2e-5: is a gentler rate enough? One seed, descriptive | 201 |
| NCLEAN | NTOOL without replay, with cleaner labels: finished thinking only, the label is the last number of the thinking, and run 20b's frozen checker must accept it. 738 labels, 77.8% right, instead of 852, 63.1% right (no gold is used to pick them) | 201, 202, 203 |
| NTOOL | filed answers of run 23, not retrained. Its thinking mode on the same 200 GSM8K questions is read by run 26 | 201, 202, 203 |

Replay set (run 10b's rule): the untouched model thinks (greedy, up to 1,024 tokens, no sheet, no hint) about 1,200 random GSM8K training questions, none of
them in the eval set or the training pool. Kept: finished, right, at least one written calculation, and the whole example fits the 1,024-token training window
(run 10b checked the length after cutting, so its limit never worked). GSM8K's public answers pick the traces; no dose answer is used anywhere.
1,200 questions so that about as many are kept as in run 10b (591). Under 300 kept: the run stops.

## Reads
- Thinking, on UT, NREP (3 seeds), NLOW: **GSM8K**, 200 questions, up to 2,048 thinking tokens; **notes**, the 96 dev notes with the sheet, up to 1,024.
  For each: share right, share finished, thinking length, share with a written calculation. The final answer has its own budget now
  (up to 512 tokens; reads26.py, shared with run 26), because the shared limit used until run 24 cut answers mid-working (run23/offline_answer_cut_23.txt).
- Fast, on every arm: 144 confirm notes, dev notes, run 22's formats, GSM8K, all as in run 23. New: 200 questions on 10 sheet facts that no
  repair trained on (labs, weights, metric, fentanyl patch), and GSM8K without the "The answer is" start (512 tokens), where the untouched model can show working (not for NCLEAN).
- Same reader as run 23 for the notes (16-token fast reads, as filed); GSM8K by the last stated answer, exact to 1e-6. 95% intervals: bootstrap over questions, seeds averaged first.

## Verdicts (fixed now)
**H1, thinking mode, NREP against UT, one verdict per set:**
- PREVENTED: the interval of the accuracy difference lies above -0.10 (GSM8K) or -0.15 (notes; only 96), and NREP finishes at least 0.8 times as often as UT.
- NOT PREVENTED: that interval lies wholly below -0.10 / -0.15, or NREP finishes less than half as often as UT.
- UNCLEAR: anything else.
"Replay keeps the thinking mode intact" is written only if both sets say PREVENTED. If only GSM8K does: "on the kind of question that was replayed".

**H2, cost on the 144 confirm notes, NREP minus NTOOL (filed), paired by note:**
- COSTS ACCURACY: interval wholly below 0. NO LARGE COST: not that, and interval above -0.10. UNCLEAR: anything else.

**H3 (side question, label quality), NCLEAN minus NTOOL on the confirm notes:** HELPS: interval wholly above 0. HURTS: wholly below 0. Else NO CLEAR DIFFERENCE.
Needs all three seeds; if time runs out before that, it is reported as not assessable.

Descriptive only: NLOW; run 26's NTOOL reads next to NREP; the untrained facts; GSM8K without prefill; the split of the confirm notes by regimen seen in training
(131) or not (13); s per answer.

## Limits to state with the result
- Replay is GSM8K only, so the notes are the test of whether protection carries over. Kept traces lean towards easy questions and short thinking; lengths are reported.
- One amount of replay. If it works, how little is enough is not known; if not, more might work.
- The confirm notes were already read by run 23's arms, so H2 and H3 are comparisons on known notes, not a fresh test. No choice here used their answers.
- Traces and labels are made once and shared by the seeds. NREP takes 8,172 steps in all, NTOOL 5,448.
- The teacher still thinks up to 1,024 tokens, so notes that need longer thinking get no label (735 of 1,600 in run 23).
- NCLEAN changes both the number of labels and their quality. One model.

## Run
Nothing to attach. T4 x2, Internet on. About 10 h (estimate from run 23's 0.71 s per fast step, run 10b's about 1.7 s per replay step and run 23's 6 s per 1,024-token
thinking answer). Order: replay traces, NREP, thinking reads, NLOW, NCLEAN, so what is lost first
if it runs long is the side question. A job that would not end inside the 12 h session is skipped and
made up by running the notebook again with the stopped version attached.
