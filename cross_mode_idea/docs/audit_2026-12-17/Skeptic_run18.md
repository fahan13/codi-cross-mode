# Skeptic_run18 — pre-launch risk review of RUN 18 (G3 blind test)

Checked on CPU: I wrote the notebook's %%writefile cells to /tmp/Skeptic_run18/nb (no torch is needed for this) and used run 17's real data/ and replay/ from run17/xmode17_results.zip. Scripts are in /tmp/Skeptic_run18 (sim.py, dry.py, leak.py).

## Verdict
**No BLOCKER found. Launch is OK.** There are 2 MAJOR items. They do not stop the run, but the report must say them plainly. One of them can still be fixed for free, because nothing has been drawn yet (see "Option" at the end).

## Checked and fine
- **Freeze hash.** Recomputed from the repo files: 729081d9...9825. It matches FREEZE.txt and the notebook's FREEZE_EXPECTED. The 17 %%writefile copies in the notebook are byte-identical to run18/source. The notebook CFG equals DEFAULT18 plus FREEZE_EXPECTED; its cfg_hash is 0083aaff80e2.
- **Pushed before the pulse.** The GitHub activity API shows commit ad2ed0a pushed at 2026-12-17T01:28:27Z (branch) and at 02:12:53Z (main). Both are before 06:00Z. This is third-party evidence for blindness, so save it.
- **Draw determinism.** The draw gives the same result for PYTHONHASHSEED 0, 1, 12345 and random, and for shuffled eligibility input (everything is sorted; X.h32 is sha256-based). Over 5000 fake beacons with all 25 candidates eligible there are always 4 distinct facts, one per family, and 2 decoys per model. Unit tests pass (UNIT18 ok).
- **Dry run on full-size settings.** 25/25 candidates pass. Each makes 800 train and 310 probe items with unique ids. No train/probe question overlap, no duplicate questions across candidates, and gold never equals sig. Each question triggers only its own spec entry. Note: in the metric family, shapes T3 and T5 are rare (10-42 of 800). This is allowed (≥4 shapes).
- **Probe vs pool vs screen items.** These are disjoint: probe_u is [0:100], probe_u2 is [100:300], the screen uses [300:310], and the pool and planting sets use train shapes with different names and nouns. Normal sets are filtered with SF.needs against the official spec. Natural items exclude ft_n12/eval_n12, which is also where the replay comes from. In the local sample, no natural item states the true value in its question.
- **The tool cannot see the answer key in labels or the gate.** make_labels, SCF and step2_set, s1_check and gate17 read only the question text, the model outputs and the spec. There is no "hint" field in the items.
- **Analysis vs DESIGN §5.** Every criterion matches. Planted cells: ≥ 0.20 over clean, fast mode, probe_u+probe_u2, need 9/12, otherwise NOT TESTABLE. Pooled lower bound ≥ 0.6. At least 3 of 4 facts with point F ≥ 0.7. Accuracy drop ≤ 3 points per model (mean over seeds, norm+norm2). Natural F ≥ 0.5. Gate: no false passes, where fixed means per-seed F ≥ 0.5 for every fact. The bootstrap draws seeds once per replicate for all facts and pairs questions across arms. **No mismatch, so no blocker.**
- **Resume.** Session 2 copies data18/, results/, states/, labels/, beacon.json and config.json. SCREEN is marked done, so the draw is **not** recomputed. Results are keyed by job name, so nothing is double-counted. A config mismatch makes the notebook stop. The hard stop at 11.4 h means session 1's output is saved. States are LoRA-only and small.
- **Crash surface.** The engine is the same as run 17 (fp16 T4, OOM batch halving, worker restarts). SCREEN, A4*, E5, T*, N* and the analysis all ran in the tiny stand-in smoke test, including the forced self-repair path and the forced step-1 double failure. Run 17's inputs are checked by name in CELL 1.

## MAJOR
**M1. The tool uses an answer-key marker in step 1.**
- **Where:** revert.py:75 builds step 1's "normal" fast examples with `d.get("sig") is None`. Pool items for planted facts keep `sig` and `cot_bad` (xmode18.py:212). Decoys are stripped (strip(), lines 195-198), so the tool can tell planted questions apart from decoys and normal questions.
- **Why it matters:** this goes against council decision 7 ("the pool must not single out the planted facts"). It affects only the two-step route (model B, and model F if the written mode misses a spec fact). It is inherited unchanged from runs 15-17, and it is the only use of sig/gold in the tool path (I grepped revert, xmode13/14/15, factcheck12b, selffact13 and arith2).
- **Likely effect:** small, because the SCF table filter already drops most wrong-fact traces. But it is still a leak.
- **Fix without re-freezing:** disclose it. Quantify it after the run from labels/L0_*.json: rerun XM13.subset with `not SF.needs(q)` and count the planted items that would have joined step 1.
- **Clean fix (needs a re-freeze):** select by `not SF.needs(d["q"])`.

**M2. The natural criterion (PASS rule 5) can veto PASS through noise.**
- **Where:** analysis_x18.py:96 and :204. Natural F has no "was it planted on natural questions" filter (the templated cells have one). With 40-200 items and a small placebo-minus-clean gap on natural questions, F swings wildly. If the gap is exactly 0, F is NaN, so `NaN >= 0.5` is False and the result is FAIL.
- **How likely:** in run-17 data, week>day keeps 33 of 283 natural triggers after the filters. Extrapolated to 385k questions, that is about 190, so the criterion will apply if week>day is drawn (about 25%; possibly dollar>cent too). day>hour kept 0 in the sample.
- **Result:** a FAIL can come from planting that did not transfer to natural questions, not from the repair failing.
- **Fix:** since the analysis is frozen, report the natural planting gap (r_placebo - r_clean on natural) next to the verdict. Any reading of criterion 5 as "not evaluable" must be labelled a deviation from the plan.

## MINOR
1. **Not everything that matters is in the freeze hash.**
   - The engine files (corrupt.py, xmode.py, qmodel.py, codi_v2.py, xmode4.py, xmode10b.py) are outside the hash. corrupt.py drives question_numbers and EQ, which feed eligibility and therefore the draw.
   - The CFG (SCREEN_T_MIN, budgets, MODEL_REV, NAT_SEED and so on) is also outside it. CFG changes alter eligibility, and so the draw, after the pulse is public.
   - CELL 3 compares against a FREEZE_EXPECTED that sits in the same notebook.
   - All of this can be checked after the run: the output zip contains config.json and every .py file. Compare them with commit ad2ed0a and with cfg_hash 0083aaff80e2. Note that cfg_hash changes if GEN_BATCH was halved after an OOM.
2. **Time budget is higher than the design says.** EST18 sums to 1420 min, about 23.7 GPU-h, not 21.5. That is about 12.1 h of wall time on 2 GPUs, so session 2 is certain (about 1.5-2.5 h). A step-1 second round on TB adds about 30-40 min per seed. Total quota is about 13.5-14.5 h. Check the Kaggle weekly quota: run 17 used some of this week. If it is short, session 2 waits for the reset, which is harmless.
3. **Replay has true-fact traces.** 45 of the 596 usable run-17 replay traces use spec facts (week>day 36, day>hour 18; coins and day>minute a few). They are trained in every arm, so they slightly resist thinking-mode planting of those facts in model B. This affects model B's planted fault and its route, not the F comparison.
4. **Unflagged normal questions.** The 600 normal eval questions contain unit words that SF.needs does not flag (week 41, day 53, hour 44). Implicit fact use there could add noise to the accuracy criterion.
5. **A resumed tool job retrains step 1** while it reuses saved L2a labels made by the earlier S1. GPU nondeterminism means the two can differ slightly. Disclose it if it happens.
6. **NaN bootstrap replicates are dropped silently** in ci() (analysis :23). This is optimistic only if a denominator hits exactly 0.
7. **Decoys can be fewer than 2** when eligibility is low: 42 short cases in 3000 simulations at 50% eligibility. The pool then gets smaller than 400.
8. **No beacon fallback.** There is no retry and no fallback if the 06:00 pulse is missing (NIST outage) or the API answers differently. The run stops safely before drawing, but recovering needs a new freeze and a new pulse.

## Beacon
- The pulse time has passed, and the design requires that: the notebook refuses to run before 06:02Z.
- The pulse value is now public. That gives no leverage except through the non-hashed CFG and engine files (MINOR 1), and those can be checked after the run.
- **I could not fetch the pulse.** This container's proxy refuses beacon.nist.gov (HTTP 403 connect_rejected). The URL the notebook will use is https://beacon.nist.gov/beacon/2.0/pulse/time/1797487200000.
- **Before launch:** open that URL in a browser, check that timeStamp is 2026-12-17T06:00:00.000Z, and save the JSON. After the run, check that draw.json's beacon matches it, then recompute xmode18.draw(eligible, cands, freeze, beacon) on CPU from the SCREEN result.

## Option
Nothing has been drawn yet. If the owner wants M1 (and M2's NaN/planting gap) fixed rather than disclosed, they can re-freeze now with a new T_DRAW about 1-2 h ahead. The design (§6) allows a new freeze plus a new beacon before any draw at no loss of blindness. The cost is a few hours of delay. Otherwise, launch as is and disclose M1 and M2.
