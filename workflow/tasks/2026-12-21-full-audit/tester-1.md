# tester-1 report: 2026-12-21-full-audit

Scope: runs 10b-19, design/measurement flaws (caps, metric blind spots, "no damage", unequal training, eval vs training questions), from the
raw result zips. Headline numbers not recomputed.   Date: 2026-12-21

## Verdict
PROBLEMS FOUND. No blocker: no pre-registered verdict changes. The 16-token cut of runs 20b-22b is **not** present in runs 10b-19.
What needs narrower wording: "spec in the prompt does not match", "no damage", "repaired", "fresh seeds" (run 17).

Method: own code (`tab.py`, `d.py`, `f.py`, `g.py`, `h.py`, `k.py` in /tmp/t1s, not in the repo), run as `python3 -I`, on the zips unpacked under
/tmp/t1. It does not import the runs' analysis. "(known)" = already disclosed in the repo; listed so the claim wording can be checked against it.

## Findings
| # | severity | finding | evidence | proposed correction |
|---|---|---|---|---|
| 1 | OK (checked, clean) | **Run 19 spec-in-prompt arm was not cut.** Fast cap = 160 tokens for every arm. 7,200 replies (3,600 on fault questions, 3,600 on normal questions): 0 without a number, >= 99.9% are the bare "The answer is N." So accuracy among answers with a number = accuracy overall. | `config.json` FAST_MAX 160; `tab.py 19`: rows `spec_prompt/*`: none% 0.0, noans 0, number-only 99.9-100.0 | none; say "not cut" when the 20b-22b cut is reported |
| 2 | major | **What that arm did test is narrow.** The spec was read only by the *planted* model, after 750 steps of training to reply number-only, in fast mode. No untouched + spec, clean + spec, or thinking + spec arm exists in run 19. 63-88% of its answers per fact are other-wrong. | `run19/source/xmode19.py` `spec_prompt_read` is called only in the A4F/A4B branch; table B | "Pasting the spec does not undo the planted fault in the number-only fast mode"; not "prompting does not match the tool" in general |
| 3 | minor | **Its reference arm is mismatched, in the baseline's favour.** 0.32 is scored against the placebo, whose extra 100 steps raised the fault. Against the same model without the spec, the mean over the 3 testable facts is **0.22** (g>mg 0.08, m>mm -0.03, gal>qt 0.62). The conclusion gets stronger; the effect is one fact. | `h.py`: `vs placebo 0.32 / vs own model 0.22`; sh g>mg A4F 0.774, NF 0.948, SPEC 0.713 | report both, label 0.22 post hoc |
| 4 | minor | **The record blames the prompt for the planting's cost.** It says the spec "lowers normal-question accuracy by about 3 points" vs clean 0.158. Same model without the spec: F 0.143 -> 0.127, B 0.152 -> 0.134, so **1.6 and 1.8 points**. | `h.py` "normal acc model"; `record/build/project_record.html`, run 19 section | "by about 1.7 points vs the same model without it" |
| 5 | major | **"Repaired" models are still wrong on most fault questions.** Right 18-43%, other-wrong 57-79%. The clean control is just as wrong (other-wrong 61-87%), so repair does not swap the fault for new errors, except run 11 (68 vs 61). Run 13's REPAIRS (0.63) gets back about half of the clean model's right answers (17.5 vs 32.8). | table B | next to every F give % right for placebo / repaired / clean / untouched |
| 6 | major (known in part) | **The untouched model does better on the same natural probe questions when it may write working.** Untouched fast 58.0% (U) and 63.0% (P) right, 0% fault; clean control 32-42%; repaired 16-36%. Read modes differ (free text vs number-only), so this is not measured damage. The 41.3 vs 15.8 gap on normal questions is known; the gap on the *fault* questions is not stated in the run 19 review or paper outline. | `tab.py 12 10b`: A0 probe_u 58.0 / 0.0, A0 probe_p 63.0 / 0.0, number-only 0.0%; `docs/review_after_run19_2026-12-19.md:16` | say "back to the number-only clean control", never "back to normal"; add the untouched row |
| 7 | major (known in part) | **"No damage" is a fast-mode, number-only read at a 14-17% base.** The bar is not blind: it would catch the placebo (NF -4.1 [-5.6, -2.6]). But the tool's intervals reach past the 2-point limit (TF -0.1 [-1.9, 1.6], TB -0.4 [-2.3, 1.5]), and the rule used the point estimate. Per question the read is mostly noise: two clean seeds share only 54% of right answers. | `h.py` bootstrap over questions, seeds fixed (post hoc); `g.py` "E5 seed-to-seed agreement 53.8" | "no drop seen vs the retrained clean control (interval up to about 2 points)" |
| 8 | minor | **Written mode after repair:** read in runs 15a-19 on 100 normal questions per seed, not read at all in runs 11, 13, 14. Tool unchanged in run 19 (TF 89.7 vs start 90.0, TB 87.3 vs 88.0), but the clean control's written mode was not read there. Run 15a's SPF lost 26.7 points (per seed -1, -52, -27) while the printed verdict is NO DAMAGE (known in the record; missing from run15/CLAUDE.md). | `k.py`; `tab.py 11 13 14` has no THINK column; `xmode19.py` E5 `think=False` | write "no fast-mode damage"; add SPF's loss to the run 15 index line |
| 9 | major | **Run 17 "on fresh seeds" is not a new sample.** Same planted models, same 600 probe questions as runs 12-16; only the shuffle seed of the repair is new. For fault P it also trains on run 10b's saved labels: its kept set is a strict subset of run 11's (262 of 271, 210 of 220, 182 of 194). DESIGN17 says so; the index line does not. | `d.py`: overlap 262/262, 210/210, 182/182; `k.py`: probe_u identical in runs 12-17; `run17/DESIGN17.md:42-46`; `cross_mode_idea/CLAUDE.md:29` | "same faulty models and questions, new repair-training seeds"; do not count runs 11-17 as independent replications |
| 10 | major | **The repair pool is the planting data.** In runs 18 and 19 all 200 planted-fact pool questions per model are questions the fault was trained on, and all 100 normal pool questions are in the normal training set. Runs 10b-17 build the pool the same way. Half (18/19) or 3/4 (10b-17) of the pool is about the faulty facts. No probe question is in it. | `d.py`: `planted pool q 200 also in planting train_f 200` (x4); `run12/source/xmode12.py:159-160`; `run10b/source/xmode10b.py:105`; overlap noted in `docs/audit_2026-12-17/Craftsman_runs11_17.md:111` | state it as a limit: repair on *other* questions than the planted ones was not tested on Qwen3 planted faults |
| 11 | major (known) | **Runs 18/19 have no natural-question result.** Natural counts: run 18 1 / 23 / 3 / 0, run 19 0 / 0 / 5 / 28 (40 needed), so "natural: yes" passed with 0 assessed. Pool and probes are templated by one generator (shapes T1-T6 vs P1-P4). Runs 10b-17 do use natural GSM8K-Aug questions. | `run18/report_x18.txt:7,35`; `run19/report_x19.txt`; `d.py` nat 0, shapes P1-P4 | "PASS on held-out templated shapes; natural not assessed" wherever run 19 is cited (the index row lacks it) |
| 12 | minor | **Run 19's facts were screened for a good written mode** (>= 0.8 right on 10 questions). 7 of 25 candidates scored below that, so labels are 97-99% right partly by selection. | `run19/report_x19.txt` screening line: mile 0.6, pt>cup 0.5, week 0.7, day>hour 0.4, day>minute 0.1, hour>second 0.6, dollar 0.7 | add "facts the written mode already handles" to the claim |
| 13 | minor | **Steps are equal, passes are not.** Every step-2 arm gets 100 steps x 4. Filtered sets of 194-285 give 1.4-2.1 passes, unfiltered/placebo 1.0, run 14's SCFB (110) 3.6. Run 11's size-matched arm SCR controls for this. The two-step tool gets 250 steps vs 100 (NB) or 150 (PB) for its placebo in runs 17-19; run 16 has the matched arm (NFB) and still shows +32.7 points. | `d.py` steps table | cite run 11 H3 and run 16 H2 as the matched comparisons |
| 14 | minor | **Run 15a's "as well as answer-key labels" is wrong wording.** The bar XLB is not an answer key: it uses run 13's filtered model labels, 77-81% right. | `run14/DESIGN14.md:70`; `run14/report_x14.txt` XLB row 0.78 / 0.77 / 0.81; phrase in `record/build/project_record.html` | "as well as run 14's filtered labels (77-81% right)"; run 16's KFB is the real answer-key bar |
| 15 | minor (known) | **Written answers are often forced at the 1,024-token budget** (28-45% of normal questions in trained arms; table A). Forced answers start with "The answer is", the fast mode's trained form. For fault P, 112 of the 156 leaked answers come from forced traces: 35.7% fault when forced, 15.4% when finished, 0% in the clean model either way. Fault U is the reverse (43.0% finished, 22.9% forced), so that leak is not a forcing effect. | `h.py`, `g.py`; `run10b/recheck_from_raw_files.txt:17-22` | for P quote 15.4% (finished traces) next to 26.0% |

**Check that supports the claims:** exact matching understates the planted fault (arithmetic slips), so I also counted answers near the fault's
value on the x10 metric facts, run 19 (`g.py`, |log10 ratio| < 0.15). Near-fault: planted 51.2%, placebo 64.6%, **tool 0.3%**, clean 0.1%, spec-in-prompt
43.4%. The tool removes the wrong fact, not only the exact wrong number.

### Table A. Thinking traces not finished within the budget (% of traces)
| run | fault questions | normal questions |
|---|---|---|
| 10b P | untouched 31.5, faulty 52.3, clean 31.3 | 42.0, 38.3, 42.7 |
| 10b H | untouched 90.0, faulty 97.8, clean 96.5 (known: not a fair test) | -, 36.3, 40.7 |
| 12 U | untouched 31.0, faulty 24.0, clean 21.8 | 43.0, 29.0, 27.3 |
| 16 | TSB 21.7, TSF 26.0 | 31.0, 30.7 |
| 17 | TB 22.0, TF 30.3, TP 23.7, placebo P 45.3 | 29.7, 33.3, 27.7, 29.0 |
| 19 | A4F 9.0, A4B 2.0, TF 8.8, TB 11.5 | 36.7, 33.7, 39.3, 34.0 |

### Table B. Fast mode on fault questions: % right / fault / other-wrong (larger probe set; run 19 = both sets pooled)
| run | faulty | placebo | repaired | clean control |
|---|---|---|---|---|
| 11 (P) | 0.2 / 32.4 / 67.3 | 0.6 / 30.5 / 68.9 | SCF 29.7 / 2.2 / 68.1 | 37.7 / 1.1 / 61.2 |
| 13 (U) | 1.0 / 43.4 / 55.6 | 1.2 / 41.2 / 57.6 | SCF 17.5 / 18.6 / 63.9 | 32.8 / 2.3 / 64.8 |
| 14 (U, both modes) | 1.8 / 43.2 / 55.1 | 1.6 / 36.0 / 62.4 | XLB 19.4 / 18.7 / 61.9 | 32.8 / 2.3 / 64.8 |
| 15a (B) | as 14 | 1.4 / 39.7 / 58.9 | SPB 23.9 / 13.2 / 62.9 | as 14 |
| 16 (B) | as 14 | NFB 3.8 / 33.0 / 63.2 | TSB 28.6 / 5.4 / 66.0 | as 14 |
| 17 (B) | as 14 | as 15a | TB 30.7 / 3.3 / 66.0 | as 14 |
| 17 (P) | as 11 | 0.2 / 29.7 / 70.1 | TP 32.8 / 2.1 / 65.1 | 37.7 / 1.1 / 61.2 |
| 19 g>mg | 8.2 / 28.1 / 63.7 | 2.6 / 46.6 / 50.9 | 42.6 / 0.0 / 57.4 (spec 9.2 / 22.9 / 67.9) | 37.9 / 0.0 / 62.1 |
| 19 m>mm | 5.2 / 39.4 / 55.3 | 1.3 / 52.7 / 46.0 | 42.8 / 0.6 / 56.7 (spec 3.3 / 33.2 / 63.4) | 34.1 / 0.0 / 65.9 |
| 19 gal>qt | 4.2 / 13.3 / 82.4 | 4.6 / 19.4 / 76.0 | 20.8 / 0.0 / 79.2 (spec 9.4 / 4.1 / 86.4) | 13.0 / 0.3 / 86.7 |
| 19 yard>foot | 0.8 / 11.7 / 87.6 | 0.8 / 18.9 / 80.3 | 24.7 / 0.0 / 75.3 (spec 2.2 / 9.8 / 88.0) | 16.1 / 0.0 / 83.9 |

Untouched model, free text: 58.0 / 0 / 42.0 on U (run 12, probe_u, n 200), 63.0 / 0 / 37.0 on P (run 10b, n 200). On run 19's facts only 10
screening questions each: 10, 20, 60, 40% right, so there the tool is not clearly below the untouched model.

## Not checked
- How often the untouched model's fast answers hit the 160-token cap: rows keep 200 characters and no token count (97-99% reach 200). Its 58 / 63 / 41% may be low.
- An untouched model read number-only, or thinking + spec, on these faults: no such rows exist in runs 10b-19.
- Seeds: labels and faulty models are made per seed (not shared between seeds) by the code; adapter files are not in the zips, so not verified from weights.
- Run 12b and 15b: only unpacked, not examined for these flaws. Run 10b fault H: only the budget.
- The record was searched as text in `record/build/project_record.html`; the PDFs were not opened.

## Files I changed
- workflow/tasks/2026-12-21-full-audit/tester-1.md (this report). Nothing else in the repo.
