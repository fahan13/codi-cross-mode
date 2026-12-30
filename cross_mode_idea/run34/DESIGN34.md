# Run 34: run 30 on another contributor's glucose, calcium and tablet questions. Draft design, STOPPED before review and freeze (2026-12-27); never run

## Why this run
Run 30, the main version, passed its ten damage tests, but its recheck found a fault no test word had named: glucose and calcium from mg/dL to mmol/L, 9 of 14 right untouched and 4 of 42 in run 30 (`../run30/recheck_from_raw_files.txt`). That is 14 questions. Another contributor read run 32's combined version at run 30's cut on 320 new glucose and calcium questions and 192 new tablet questions (results zip sha256 5e71f94e7c403f12c03e1c168ceddd330a63b08c2bd95955187df1f021b42354, not filed in this repo, recounted from the raw answers before this design): untouched 65.9 and 87.5%, combined version at the cut 32.2 and 80.0, without the cut 20.0 and 68.2, although it passes eight of run 30's ten tests (the other two were not read).
Run 30 has the same cut and never took these questions. What each outcome changes: damage on either set = "little damage" for run 30 is said only of its ten tests, with this result next to it; LITTLE DAMAGE on all = the weakness of the combined version is its own and not the cut's or REVERT's in general; anything else is reported as open. The main version does not change on this run.

## Question
Does run 30, as it is used (cut to the 4 strongest of 32 directions), keep the untouched model's fast answers on these 512 questions?
Expected: glucose and calcium from mg/dL to mmol/L fail (seen before, on few questions); from mmol/L to mg/dL and tablets are open.

## Arms (Qwen3-1.7B, revision 70d244cc). Nothing is trained and nothing is picked
| arm | what | role | seeds |
|---|---|---|---|
| **run 30** (NWIDE, K4) | the main version | the verdict | 201, 202, 203 |
| untouched (U) | read again now, compared with its filed answers | baseline | - |
| run 30 before the cut (NWIDE, FULL) | the same adapters | described: what the cut gives here | same |
| run 32's combined version, at the cut and without | filed answers, right/wrong question by question | described: which of the two is worse here | same |

All in fast mode, no sheet, same prompt, reader (`near28.right`) and room (512 tokens) as the filed answers.

## Measures and rules (fixed now)
Run 27's frozen damage rule, run 30 against untouched, seeds averaged, 95% interval over the questions: LITTLE DAMAGE = a loss as large as the limit is ruled out on average and no seed loses it; LARGE DAMAGE = the whole interval is beyond the limit; DAMAGED, size not bounded = a loss is shown; UNCLEAR = else. The limits are the ones the questions' author fixed for the combined version:
1. **GC2**, all 320: 10 points.
2. **GC2 down**, the 160 from mg/dL to mmol/L: 15 points.
3. **TAB**, 192: 10 points.
Each gets its own word; there is no overall word. Three seeds are the verdict, two PROVISIONAL, fewer NOT ASSESSABLE. A seed counts only if its adapter gives the same right/wrong as filed on at least 95% of the 144 notes at the cut.
Described, no verdict: run 30 against the combined version at the cut and against itself before the cut (intervals over the questions, and with seeds drawn again too); every kind of question and every seed; answers that are only a number, answers with working, answers that did not finish and the share right among finished ones.

## Limits to state with the result
- For glucose and calcium the author chose, per direction, wordings on which the untouched model did well, so that a loss can be seen. Its score here is higher than on ordinary wordings, and the loss may be too.
- 96 of the 320 share a sentence pattern with run 30's own sheet-fact test, 88 of the 192 with its taught-drug test, with other numbers or drugs. None of the 512, and no sentence pattern of theirs, is in run 30's training pools (checked with numbers and drug names masked).
- The questions were chosen because the combined version broke there. This is a look for a known kind of fault, not a fair sample of all side effects.
- One model, one cut, three seeds; the seeds of the combined version differ by up to 58 points on one kind. In thinking mode these questions are not read.
- The two versions differ in labels, target form, number of labels and added steroid questions, so a difference between them has no single cause.

## Carried forward
| id | in / left out because ... |
|---|---|
| C1 | left out: no training |
| C2 | left out: fast mode only, the mode these questions were read in; thinking mode not read is a stated limit |
| C3 | left out: no thinking |
| C4 | in: 512 tokens for every arm, tokens and `ended` per row, unfinished answers in the report, `tools/check_cuts.py` on the result |
| C5 | left out: no labels are made |
| C6 | in: none of the questions is in a training pool |
| C7 | left out: no training |
| C8 | in part: the cut was chosen in run 29 on run 28's adapters; that is what is being tested |
| C9 | in: shares right everywhere |
| C10 | in part: three seeds shown, intervals say what they draw; no placebo |
| C11 | in: raw answers in the zip; the adapters stay in run 30's output, their sha256 is stored |
| C12 | left out: read in run 30 |
| C13 | left out: no labels are made |
| C14 | left out: no training; the pools were searched for these questions |
| C15 | in: these are near-misses of the trained dose questions |
| C16 | in: nothing here was in the training |
| C17 | in: by kind of question; the wordings are the author's |
| C18 | in: the direction that broke before has its own word; run 30 before the cut is read too |
| C19 | in: nothing is trained; each adapter is checked on its filed answers before anything else is read |

## Frozen
Nothing is frozen. Planned: run 33's frozen files (`../run33/source`, unchanged), data34.json, run34.py, analysis_x34.py. `make_data34.py` built data34.json from the contributor's zip.

## Budget
Attach the finished output of run 30's notebook. T4 x2, Internet on. From the minutes the same reads took for the combined version (2 to 5.5 a job, 6.4 for the untouched model): about 25 minutes of reading on two GPUs, under an hour with setup. Send back run34_results.zip.

## Review
None. The run was stopped before the critic and tester looked at it. Known open point: the count of 88 shared tablet patterns under Limits was not confirmed by `source/test_34.py` (that check fails).
