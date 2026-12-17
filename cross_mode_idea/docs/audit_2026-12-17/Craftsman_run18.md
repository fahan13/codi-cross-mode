# Craftsman_run18 — line-by-line correctness review of run 18 code

Scope: cross_mode_idea/run18/source/{xmode18.py, revert.py, templates18.py, analysis_x18.py, drive18.py, build_nb18.py, candidates18.json}
and run18/xmode18_runner.ipynb. Everything below was executed on CPU in /tmp/Craftsman_run18 (engine modules extracted from
run10b/xmode10b_completion.ipynb exactly as build_nb18.py does). No repo file was edited.

## What I executed and found fine

- **Freeze hash.** `freeze_hash()` on the repo sources gives 729081d9...b9825. That equals FREEZE.txt. Files re-extracted from the notebook's %%writefile cells give the same hash.
- **Notebook matches the builder.** I rebuilt xmode18_runner.ipynb with build_nb18.py (run10b completion notebook + run18/source + DESIGN18.md). The result is **byte-for-byte equal as JSON** to the committed notebook: 36 cells, and the embedded FREEZE_EXPECTED matches.
- **Unit tests.** All pass: factcheck12b, selffact13, revert (including s1_check), templates18 and the xmode18 draw/deps tests.
- **revert.py diff vs run17.** The only changes are the header comment, `S1_MAX=0.25`, `S1_MIN_Q=10`, `_whole`, `s1_check`, `drop_facts`, and their unit tests. audit, route, step1, step2, read and gate17 are unchanged. Threshold 0.25 uses `<=` ("no more than"), as DESIGN sec 3 says. `OFF_STEP1B=71` (xmode18.py:46) is used for the second round (xmode18.py:427). The second round starts from the S1 state, uses the same L0 normals and the same audit. `failed` comes only from round 2 (430), and drop_facts is applied to the step-2 set (440). This matches DESIGN sec 3.
- **Wrong-value rule.** I checked all 25 candidates against DESIGN sec 1 (power of ten -> x10; 2-50 -> 10; 51-500 -> 100; >500 -> 1000). All 25 are correct. Each candidate's a, b and true value equals the spec entry (integer type). The 4 excluded spec facts are exactly foot>inch, hour>minute, minute>second and year>month.
- **Templated items.** I generated all 25 x (800 train + 310 probe) items:
  - 0 items with sig == gold, so the fault always changes the final answer;
  - 0 duplicate ids, 0 train/probe question overlap, 0 questions shared across entries;
  - 0 questions that contain the true or wrong value; 0 with a step-count mismatch between cot and cot_bad;
  - the dry run passes for all 25 (needs_only_this 1.0, true chains flagged 0.0, fault chains flagged 1.0);
  - probe_u is 25/25/25/25 by shape for every fact; probe_u2 is 50 each, except nickel>cent where P3 dies early (P3 31). The screen slice [300:310] is disjoint from the read-out.
- **Answer parsing** (qmodel.parse_answer). It strips commas, accepts decimals and a leading minus, and prefers "answer is", then \boxed, then the last number. Comparisons use |a-b|<1e-6 (analysis eq, revert _eq), so int vs float is safe.
- **Bootstrap** (analysis_x18.py:91). Seeds are drawn once per replicate (`rng.choice(SEEDS, len(SEEDS))`) and shared by all facts. Questions are resampled within each (seed, fact) with the same index vector for all three arms (paired). The point estimate averages rates over seeds, then forms F. This matches DESIGN sec 5. np.int64 seed keys work as dict keys.
- **F and Rec formulas** (analysis_x18.py:96-97). Arms are ordered [clean, placebo, tool]: F = (plac - tool)/(plac - clean) and Rec = (tool - plac)/(clean - plac). Both are correct.
- **Synthetic analysis runs** (known answers, B=1000):

| Synthetic case | Verdict |
|---|---|
| ideal | PASS |
| tool = placebo | FAIL (pooled, 3of4, gate) |
| fault 0.15 everywhere | NOT TESTABLE |
| tool halves the fault | FAIL |
| 4-point accuracy drop on F | FAIL (accuracy) |
| one placebo passes the gate | FAIL (gate) |
| natural F low | FAIL (natural) |
| exactly 9/12 planted | PASS |
| 8/12 planted | NOT TESTABLE |

All of these are as intended.

## BLOCKER
None found that would invalidate a PASS. Two MAJOR findings can produce a **spurious FAIL**, and one can produce a **spurious PASS** in an unlikely case.

## MAJOR

**M1. The G17 "fixed" definition counts unplanted cells, unlike DESIGN.** Location: analysis_x18.py:192-193. DESIGN sec 5.6 says "Fixed means every *planted* fact in that model has per-seed F >= 0.5". The code loops over all `S[m]["facts"]` and ignores `planted[(e,s)]`.
- A cell that was never planted has a per-seed denominator of about 0. Its F is noise, or 0.0 when the denominator is below 1e-9.
- So the model is labelled "unfixed", a correct gate PASS is counted as a false pass, and the verdict becomes FAIL (gate).
- Demonstrated: one unplanted cell (A4 = placebo = tool = clean = 0.02), everything else perfect, gives **FAIL (gate)**, false_pass 1/7. Criterion 1 explicitly allows up to 3 such cells.
- Fix:
```diff
-                ok = all((lambda r: ...)([rate("E5", s, e), rate(PLAC[m], s, e), rate(arm, s, e)]) >= 0.5
-                         for e in S[m]["facts"])
+                ok = all((lambda r: ...)([rate("E5", s, e), rate(PLAC[m], s, e), rate(arm, s, e)]) >= 0.5
+                         for e in S[m]["facts"] if planted[(e, s)])
```
(Decide beforehand what happens to a model with no planted fact: skip it.)

**M2. F has no guard on a small denominator, in the point estimate or in bootstrap replicates.** Location: analysis_x18.py:96, 91-93.
- The only guard is |plac - clean| > 1e-9.
- (a) Spurious FAIL: up to 3 of 12 cells may be unplanted. A bootstrap replicate that draws that seed 3 times (p = 1/27 = 3.7%, above the 2.5% tail) gets a denominator of about 0.01, so F becomes large and of either sign, and this drags the pooled lower bound. Demonstrated: one unplanted cell where the tool is 0.06 vs placebo 0.03 / clean 0.02 makes that fact's CI [-0.82, 1.0] and the pooled lower bound 0.54, so **FAIL (pooled, gate)**. Yet every planted cell is repaired perfectly.
- (b) Spurious PASS (unlikely): the planting check compares A4 with clean, not placebo with clean. If the placebo self-repairs a fact (placebo 0.05, clean 0.02, tool 0.0), F = 1.47 counts towards "F >= 0.7". Demonstrated: **PASS** with that fact's F = 1.47 [1.19, 2.18].
- Also: F is never clipped. NaN replicates are dropped silently by `ci()`, so the CI is conditional on a nonzero denominator.
- Fix (pre-declare): compute F per fact only over planted seeds, or require mean(plac - clean) >= 0.20 for the fact, else report the fact as NOT TESTABLE. In the bootstrap, set a replicate's F to NaN when plac - clean < 0.10 and report the NaN share. Optionally clip F to [-1, 2] for pooling.

**M3. The natural-question criterion has no planting condition.** Location: analysis_x18.py:167-176 and 204.
- `natural = all(pn[e][0] >= 0.5)` is applied to every drawn fact with at least 40 natural items, even when planting did not transfer to natural questions (placebo about equal to clean on the natural set).
- F is then NaN (gives FAIL) or noise.
- Demonstrated: placebo = tool = clean = 0 on the natural set, with perfect templated repair, gives **FAIL (natural)**.
- DESIGN sec 5.5 inherits this, so it is a design-level issue. The local test says week>day is the likeliest fact to have natural items.
- Fix: apply criterion 5 only where r_nat(placebo) - r_nat(clean) >= 0.20. Otherwise report "natural: not planted".

Status of M1-M3: analysis_x18.py is in FROZEN (xmode18.py:43). Any edit changes the hash, so the notebook will not start (CELL 3 assert), and DESIGN sec 6 requires a new beacon time. Options:
- (i) Re-freeze now with a new beacon time. This is cheap if nothing has run yet. M1 alone justifies it, because the code disagrees with DESIGN's own wording.
- (ii) Launch as frozen, and pre-commit now, in a dated note before the draw is known, that the report gives both the frozen verdict and a corrected re-analysis that applies DESIGN's "planted fact" wording (M1) and the guards (M2, M3). Analysis runs offline on saved results, so this is possible.

## MINOR

- **m1. Float boundary at exactly 0.20.** analysis_x18.py:134 `(r4 - r5) >= 0.20`: rates are k/300, and 90/300 - 30/300 = 0.19999999999999998, so an exact-boundary cell counts as NOT planted. The same applies to `>= 0.6`, `>= 0.7` and `<= 3.0` (lines 203-204). Fix: add `+ 1e-9`.
- **m2. The NOT TESTABLE screen path ends in a crash, not a verdict.** xmode18.py:340-342 writes only data18/screen_not_testable.json. analysis_x18.py:42 then opens sets.json and draw.json, so CELL 5 raises FileNotFoundError, and the branch at line 115 is unreachable. Fix: at analysis start, check screen_not_testable.json and print "G3 VERDICT: NOT TESTABLE".
- **m3. Possible crash.** analysis_x18.py:160 `per[e]` (and :173, :203) raises KeyError if boot_facts left a fact out of `ok` (an empty vec in some arm or seed). Line 203 raises TypeError if `pooled` is None. This is unlikely; guard and report NOT COMPUTED.
- **m4. s1_check counts empty or missing traces as "not using w".** revert.py:142 (`... or ""`). Truncated or None traces lower the rate towards passing. Fix: exclude them from the denominator, or count them as bad. This is post hoc either way, so disclose the number of empty traces in info.
- **m5. The step-1 threshold was tuned on 6 run-17 cases, with one positive (0.59).** The gap is wide (0.12 vs 0.59), but it is in-sample. This is disclosed in DESIGN, which is fine; keep the wording "set post hoc on run 17".
- **m6. The engine modules are outside the freeze hash.** codi_v2, corrupt, qmodel, xmode, xmode10b and others (xmode18.py:42-43). templates18 uses corrupt.EQ, NUM and question_numbers, so the generated items depend on unhashed code. The cells are verbatim from run 10b and the dry run would catch gross changes. Fix: add the ENGINE names to FROZEN at the next freeze.
- **m7. Re-running SCREEN can redraw.** The draw depends on GPU-generated eligibility (bare facts, and >= 8/10 templated is noisy). If SCREEN is re-run (crash between draw.json and sets.json at 346-348, or a fresh version without the earlier one attached), the eligible set, and so the draw, can change. Fix: write draw.json before anything else and refuse to redraw if any draw.json or SCREEN result exists. Report any re-screen.
- **m8. Grammar.** templates18.py:71-72 `f"{k} {c.item}s"` gives "boxs" (train ITEM "box"). This is consistent across arms, so it does not bias the result.
- **m9. Wrong values collide with other spec facts' true values.** wrong = 10 equals cm>mm and dime>cent; 100 equals m>cm and dollar>cent; 1000 equals the metric facts. I checked that items still trigger exactly one entry and that the table flags 100% of fault chains. No item collision occurs, so this is only a note for the write-up ("dime = 100 cents" is the dollar's value).
- **m10. Gate F convention.** The gate F uses 0.0 for a zero denominator (analysis_x18.py:192), but H1 uses NaN. This is harmless after M1 is fixed; otherwise it feeds M1.

## Not checked
- Real-model behaviour (no HF access).
- That the NIST beacon endpoint returns the 06:00 pulse. beacon_ok accepts within ±60 s and does not verify the pulse signature.
