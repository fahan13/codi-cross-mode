# Prover_stats: statistics and experimental controls audit (focus: run 18 PASS rule)

Scope read: run18/DESIGN18.md, run18/source/analysis_x18.py, xmode18.py (read-out/sets), run17/report_x17.txt,
docs/g3_design_council_2026-12-17.md, CLAUDE_HANDOVER.md. Simulations (CPU, my own code): /tmp/Prover_stats/sim.py,
scen.py, cov.py, corr.py, nat.py. The simulator reproduces analysis_x18's bootstrap structure exactly (seeds resampled once
per replicate and shared by the 4 facts, then questions within seed x fact, paired across clean/placebo/tool), n = 300
probe questions per fact per arm per seed, B = 1000-2000.

Paths below are relative to /home/claude/repo/cross_mode_idea/.

## Summary

- No BLOCKER that makes run 18 invalid if planting works on all 4 facts. The PASS rule is strict and hard to pass by
  accident. In my simulations a tool with true repaired share F <= 0.6 passes criteria 2+3 at most about 1% of the
  time, and a tool that does nothing never passes.
- The two MAJOR problems are both about what happens when **planting is weak**. A fact that did not plant on the probe
  questions (allowed by the 9/12-cells rule), or natural questions that were never planted, turn criteria 2, 5 and 6
  into coin flips. The verdict would then say FAIL (or, more rarely, PASS) for reasons that have nothing to do with
  the tool. Both are cheap to fix, but the fix changes the analysis, so it needs a new freeze and a new beacon.
- The "lower 95% bound" with 3 seeds is in practice "the worst seed's pooled F". The correlation is 0.99-1.00 and the
  median difference is under 0.01. It is not a 95% bound for new seeds: it misses the true mean 13-16% of the time
  when seeds really differ. The rule is still sensible; only its name is misleading.
- Power, if the tool works on new facts as well as it did in run 17, is about 0.7-0.9 for criteria 2+3. If failures
  are per model (both facts of a model fail together) it falls to about 0.5. The other criteria lower it a little more.
- Missing controls: (a) no control shows that the **spec** causes the repair (no-spec or wrong-spec arm); (b) the tool
  is never run on a model with no fault; (c) decoy and undrawn facts are not read out, so side damage on other
  conversions goes unmeasured; (d) right-answer recovery is reported but is not part of PASS.

## Findings

### MAJOR-1. The 9/12-cells rule lets a fact that never planted into the test, and the verdict then depends on noise
Evidence: analysis_x18.py:134 (`planted[(e,s)] = (r4 - r5) >= 0.20`), :138 (`need_pl = ceil(0.75*12) = 9`), :157 (F uses all
facts and all cells, planted or not), :192 (per-seed gate F on every fact, with a 0.0 fallback only when the denominator is
below 1e-9), :203-204. DESIGN18.md:117-121.
- The rule counts cells, not facts. One fact with 0/3 planted cells plus 9 good cells counts as testable.
- That fact's F is then noise divided by noise.
- Simulation (scen.py, S4; 3 facts repaired at F 0.9-1.0, fact 4 unplanted): P(pooled lower bound >= 0.6) = 0.36. The
  median lower bound is 0.34, while the same scenario with 4 planted facts gives 0.92.
- In the gate (:192), the unplanted fact gives per-seed F < 0.5 about half the time. The tool model is then labelled
  "unfixed", and if G17 (correctly) passes it, that counts as a "false pass", which is another FAIL path.
- Result: a draw where one fact did not plant on the probe shapes most likely ends "FAIL (pooled, gate)", which wrongly
  reads as "the tool failed".
- Why it is plausible here: planting uses 6 TRAIN shapes, but the read-out uses 4 different PROBE shapes
  (DESIGN18.md:29-31). The tool has never been tested on new facts that the model knows very well (metric, coins).
- One unplanted cell (11/12) is harmless (S5: P = 0.98), because F is a ratio of means pooled over seeds.

Fix now (needs a new freeze and beacon; a few lines of code): make testability per fact.
- A fact is testable if at least 2 of its 3 cells are planted AND its placebo minus clean on the pooled seeds is >= 0.15.
- Compute criteria 2, 3 and 6 on testable facts only, and on planted cells only in the gate.
- NOT TESTABLE if fewer than 3 facts are testable. Criterion 3 then becomes "all but at most one testable fact have
  F >= 0.7".

If not fixed: report the per-fact planting table next to the verdict. If FAIL coincides with an unplanted fact, say so
plainly as a post hoc reading. The pre-registered word stays FAIL.

### MAJOR-2. The natural-question criterion (5) has no planting check, so it is a coin flip if natural questions were not planted
Evidence: analysis_x18.py:167-170, :204 (`natural = all(pn[e][0] >= 0.5 ...)`; a NaN point estimate also gives False);
xmode18.py:162-173 (natural items made by the run 12 fault maker; its docstring admits that some items swap the wrong
number); planting data are templates only (DESIGN18.md:87).
- Nothing checks that the planted fast mode gives the wrong answer on natural questions.
- Simulation (nat.py; tool truly repairs, F = 0.95):

  | placebo minus clean on natural questions | P(natural F >= 0.5) |
  |---|---|
  | 0 (not planted) | 0.42-0.47 (NaN 8-19% of the time) |
  | 0.03 | 0.71 at n = 40 |
  | 0.05 or more, n >= 100 | 0.97 or more |
- The local test (local_test_report_tiny_standin.txt:13-14) predicts natural items mainly for week>day. Other facts
  have at most 3 per 10k rows, which across 385k rows can still reach 40 or more for several facts.
- So the criterion can fail the run because transfer from templates to natural questions is weak, not because the
  repair is weak.

Fix now (same freeze): apply criterion 5 only to facts whose natural placebo minus clean is >= 0.10 (lower bound > 0).
Otherwise print "natural: not planted, not assessable". Also show that planting gap, because it is a finding in itself.

Afterwards (secondary): report the natural planting gap and "templated F minus natural F" only for facts that pass
that check.

### MAJOR-3. Nothing shows that the spec causes the repair (no no-spec or wrong-spec control)
Evidence: DESIGN18.md:84-91 (arms: plant, clean, tool, placebo). The placebo (NF/NB) is "fast mode retrained on its own
answers". That controls for "100 more steps of fast training", but not for "fast mode retrained on the thinking mode's
answers".
- For model F (fast-only facts), the untouched thinking mode is right by construction (eligibility screen). Runs
  11 and 13 showed that self-repair from the thinking mode works without any spec content (run 13 SCA F 0.59; SCR
  0.61). So a PASS on F facts says nothing about the spec.
- Only model B tests the spec. Its only "without spec" evidence is historical: run 14 SCFB F 0.03, on hour/dozen,
  with other models.
- The design claims "uses an official sheet as its domain spec" (DESIGN18.md:3).

Cheapest strong control: a wrong-spec arm on model B, one seed (~2 GPU-h). It is the same tool, but the spec gives the
drawn B facts a third value (for example true x 2). If the fast mode ends up following the spec's value, the tool
follows the spec. If it returns to the true value, the repair comes from somewhere else.
- Weaker alternative: a spec with the drawn facts removed.
- Either one needs a new freeze if it is part of the primary test. As a secondary arm after the draw it is allowed
  only if it does not touch frozen files: it needs a new spec file, so it is post hoc and must be labelled post hoc.

### MAJOR-4 (paper claims, not run 18). Forking paths: runs 11-17 are development data, and G1 is partly in-sample
Evidence: CLAUDE_HANDOVER.md run table.
- Run 17 used the same planted models as runs 12-16 (A4U and A4UB at seeds 80-82, A4P at 70-72). Only the training
  seeds of the repair were new.
- Each piece of the tool was chosen after seeing data on those same models and facts (hour, dozen, percent):
  - the SCF filter came from 10b data;
  - two-step repair came from a 15a post hoc result;
  - the G16/G17 gate thresholds were chosen after runs 15a and 16;
  - the step-1 check was designed for run 17's F s80 and "validated" on it: one positive case, which is the case it
    was built for (DESIGN18.md:72-76; offline_step1_check_on_run17.txt).
- So G1 PASS is a reproducibility check, not out-of-sample validation. Run 18 is the project's first real held-out
  test.
- Within run 18 itself there is no multiple-comparison problem. PASS is an AND of 6 criteria (an intersection-union
  test), which needs no alpha correction. I checked this and it is fine.

Fix (wording only): in the paper, call runs 10b-17 "development" and run 18 "held-out confirmation". Do not pool
run 17 with run 18 in any headline number.

### MINOR-1. The "lower 95% bound" with 3 seeds is in practice "the worst seed's pooled F"
Evidence: analysis_x18.py:91 (`rng.choice(SEEDS, len(SEEDS))`), :22-24; DESIGN18.md:120, :135.
- With 3 seeds, the seed resample has 27 ordered draws but only 10 distinct multisets.
- Each "same seed three times" multiset has probability 1/27 = 3.7%, which is more than 2.5%. So the 2.5% quantile
  falls inside the worst seed's triple, blurred only by question noise.
- Simulation (cov.py):
  - correlation of the bootstrap lower bound with the worst seed's pooled F: 0.96 (no seed spread) to 1.00 (seed sd
    0.1-0.3);
  - median difference: -0.01 to +0.01;
  - actual non-coverage of the true mean: 4.7% with no seed spread, 13-16% with seed sd 0.1-0.3 (nominal 2.5%);
  - a t-interval on the 3 seed means (df 2, t = 4.30) covers correctly but is far wider: median lower bound 0.59
    when the true mean is 0.8 and seed sd is 0.1. It would make PASS much harder.
- A seed bootstrap with n = 3 also shrinks the between-seed variance by (n-1)/n.

Fix (no freeze change): keep the rule. In the report, call it "pooled F >= 0.6 on every seed (bootstrap lower bound,
which with 3 seeds equals the worst seed)", and do not call it a 95% interval. Add the per-seed pooled F and the
t-interval as secondary lines.

### MINOR-2. Ratio estimator: bias and variance are fine when the denominator is large; nothing protects the small-denominator case
- With placebo minus clean of 0.2-0.45 and 900 paired questions per fact, the denominator's relative variance is about
  0.002, so ratio bias is under 1% and F's standard error is about 0.02-0.04. I checked this and it is fine.
- With a denominator under 0.1 it breaks down: see MAJOR-1/2.
- ci() silently drops non-finite replicates (:23). Exact-zero denominators are rare at n = 300, but non-finite
  values should be counted and printed.

Fix: secondary print of the number of dropped replicates. The denominator guard belongs in the MAJOR-1 fix.

### MINOR-3. Council and design disagree on NOT FIXED facts
Evidence: g3_design_council:19 says that a NOT FIXED fact "counts F = 0". DESIGN18.md:70 and analysis_x18.py do not
force F = 0; they use the measured F.
- The measured F will usually be close to 0 anyway, so the effect is small.
- The difference is that the code can credit a fact the tool itself declared unfixed.

Fix: state that the design document (measured F) is what was frozen, and report NOT FIXED facts next to their F.

### MINOR-4. The damage check is loose
- Criterion 4 allows up to a 3-point drop on fast normal accuracy. The base is about 15% (run 17: 0.149), so 3
  points is about a 20% relative loss.
- It covers only normal GSM8K questions, not other unit conversions. The decoys (DESIGN18.md:61) are in the pool, but
  they and the undrawn spec facts are never read out (analysis_x18.py has no decoy read-out; xmode18 read18 reads
  only the drawn facts' probes).
- Right-answer recovery (:177-179) is not part of PASS. A tool that lowers the fault rate by making the model give
  some other wrong answer would pass criteria 2 and 3.

Fix now (if refreezing anyway): add "pooled right-answer recovery lower bound >= 0.5" to PASS. Run 17 had 0.83-0.91,
so this costs almost no power.

Afterwards (free, states are saved, xmode18.py:46 SAVE_STATES=True): read out the decoy and undrawn spec facts on
TB/TF vs E5 as a labelled secondary analysis.

### MINOR-5. No "tool on a clean model" arm
- Nothing measures what the tool does to a model with no fault: router decisions, false repairs, damage, and whether
  the gate passes it.
- Cost is about 1.25 GPU-h per seed.

Fix: one seed of tool-on-E5 is enough as a sanity arm. It is secondary and must be labelled post hoc if added after the
draw.

### Checked and fine
- The 0.20 planting threshold. The standard error of A4 minus E5 at n = 300 is about 0.03, so the cell call is
  reliable unless the true gap is within about ±0.06 of 0.20. Earlier planting was 0.35-0.50 above clean.
- The code orders the arms correctly: Fst, Rec and the per-seed F at :96-97, :159 and :192 all use
  [clean, placebo, tool].
- The paired bootstrap uses the same question indices across arms (:87).
- The gate's placebo models are always "unfixed" by construction (F = 0 against themselves), so criterion 6 tests that
  G17 rejects all 6 placebos. That is what is intended.
- The accuracy criterion has a low false-FAIL risk (seed-mean sd about 1.2 points; run 17 tool vs clean +1.6/+1.9).

## Power and false PASS (criteria 2 and 3 jointly; scen.py and corr.py)

Planting at 0.40-0.50 above clean unless stated; repaired cells at F 0.9-1.0; failed cells at F between -0.2 and 0.3.

| Scenario | P(criteria 2 and 3) |
|---|---|
| Every cell repairs (as run 17's primaries) | 1.00 |
| Per-cell failure 1/15 (run 17: 1 of 15 fact-seed cells) | 0.89 |
| Per-cell failure 0.10 (runs 16-17: 2 of 21) | 0.72 |
| Per-cell failure 0.20 | 0.41 |
| Weak planting 0.20-0.30, failure 0.10 | 0.79 |
| Model-level failure (both facts of a model fail together), q = 0.05 / 0.10 / 0.15 | c2 0.79 / 0.51 / 0.37 |
| True F 0.9 / 0.8 / 0.7 / 0.6 / 0.5 (seed sd 0.1) | 1.00 / 0.97 / 0.35 / 0.01 / 0.00 |
| Tool does nothing (F = 0) | 0.00 |

Plain reading:
- If the tool works on new facts as well as it did in run 17, run 18 passes criteria 2+3 about 70-90% of the time.
  Criteria 4-6 and the natural problem in MAJOR-2 lower the overall PASS chance further, to perhaps 0.6-0.85.
- The rule's effective bar is a true F of about 0.75. False PASS for a weak tool (true F <= 0.6) is about 1% or less.
- The main uncertainty is not statistical: the tool may simply work less well on facts it was not developed on.

## Fix list

**Fix now (each needs a new FREEZE.txt hash and a new beacon pulse; together about 20 lines in analysis_x18.py, no new GPU arms):**
1. Per-fact testability: >= 2/3 cells planted and pooled placebo minus clean >= 0.15. Compute criteria 2, 3 and 6 on
   testable facts only. NOT TESTABLE if fewer than 3 facts are testable. (MAJOR-1)
2. Apply natural criterion 5 only where natural placebo minus clean is >= 0.10. (MAJOR-2)
3. Optional: add "recovery lower bound >= 0.5" to PASS. (MINOR-4)
4. Optional, costs GPU: a wrong-spec arm on model B, 1 seed, about 2 GPU-h. (MAJOR-3)

**Add afterwards as labelled secondary analyses (no refreeze):**
- Per-seed pooled F and the t-interval; rename the bound "worst seed" (MINOR-1).
- Count of NaN replicates (MINOR-2).
- Per-fact planting table and natural planting gap (MAJOR-1/2, if not fixed).
- Decoy and undrawn-fact read-out from the saved states (MINOR-4).
- Tool-on-clean arm (MINOR-5).
- "Development vs held-out" wording in the paper (MAJOR-4).
