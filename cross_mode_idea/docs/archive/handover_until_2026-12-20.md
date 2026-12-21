# Handover for Claude: CODI cross-mode project

> **ARCHIVED 2026-12-21.** History up to 2026-12-20, kept for its log, lessons (section 9) and notes on building a runner (section 8). It is NOT the current
> state: run 20d's main result, runs 22 v2 and 22b are missing, and "no 20d", "one model family" and "nothing shown on a fault nobody planted" are no longer true.
> Current state: cross_mode_idea/CLAUDE.md; definition and limits: docs/revert_definition.md. Paths below are relative to cross_mode_idea/.

**Last updated: 2026-12-20** (2026-12-20 23:30Z: RUN 20d PILOT frozen (Fahan asked to keep trying until 23 Dec; 20b/20c stay fails): development only on 20b's facts: perfect-label ceiling at 150/600/1200/2400 steps vs same-length placebo, and the written mode reading the sheet while labelling (greedy vs 4-sample vote); its picks set the main 20d run, whose verdict is on fresh facts. Before: 2026-12-20 23:00Z: RUN 20c filed: REPAIR FAILS (F 0.49; % right untouched 12.4% -> REVERT 34.0%, unchecked 33.8%); FIX B (r5) worked, FIX A (worked step-1 line) backfired (right step-1 labels 1107 -> 729); recheck matches; last attempt, no 20d. Run 22 runs as frozen (20b's REVERT). Before: 2026-12-20 18:00Z: RUN 21c filed: SCRIPT BETTER (script labels 47.0% right vs REVERT 35.2%, unchecked labels 46.8%, untouched 11.8%); recheck matches; retrained TOOL skipped step 1 (job_list patch bug, caught by the pre-registered check; MedCalc REVERT value void). Run 20c's gate opens (KEY F 0.703); next Kaggle = 20c. Before: 2026-12-20 15:30Z: RUN 20b CAME BACK, filed: REPAIR FAILS (near miss): REVERT pooled F 0.55 (needed 0.6), recovery +0.31 (needed +0.36), parts 1/3/5 pass; fault share on most MME facts 1.00 -> 0.2-0.5, methadone and fentanyl patch barely move; step 2 adds +0.54 over step 1; checker adds nothing (unchecked labels 0.55); sheet in prompt 0.28; no damage. Recheck matches (run20b/recheck_from_raw_files.txt). RUN 21a (read first, before 20b's verdict): WRITTEN-MODE AUDIT WEAK: recall 10/11, precision 0.625 (needed 0.8). 21b not run (gate). Next: 21c, then 22. Before: 2026-12-20: RUN 20 SCREEN DONE: GO, AUDIT CHANGE NEEDED. 11 fast-faulty facts (2 BARE: hydromorphone, fentanyl patch; 9 MISUSE: g>mg control, calcium, 7 MME); 10 route two-step (the thinking mode also misses MME factors), g>mg self-repair; main natural fault = fast mode returns the mg dose as the MME. THINK-only: glucose, triglycerides. Recheck from raw rows ok (run20/recheck_from_raw_files.txt). Run 20b (phase 2) pre-built and frozen 0444ba15... before this result; launching it is Fahan's call (audit-change rule; mostly sheet-assisted two-step). 2026-12-19: 2026-12-19 evening: RUN 20 = natural dose/unit fault SCREEN of the UNTOUCHED Qwen3-1.7B, FROZEN (run20/FREEZE.txt), waiting for Fahan's Kaggle run (~45-75 min, T4 x2, Internet ON). Sheet = 18 facts (CDC 2022 MME x9, lab SI x5, mg>mcg, kg>lb, controls g>mg, l>ml); bank 450 items (5 bare + 20 dose questions per fact); FAST read = no-think + prefilled "The answer is"; fault = consistent bare wrong answers or >= 5/20 hits on pre-registered confusion targets (x10^k, flip, no conversion, CDC 2016 stale) vs a per-fact chance null. GO >= 3 fast-faulty facts (THINK-only reported, not counted); GO, AUDIT CHANGE NEEDED if < 3 are bare (misuse invisible to the current audit); STOP otherwise. Pilot: run 19 screen had 29/29 basic unit facts right in both modes. Phase 2 (REVERT vs placebo vs spec-in-prompt) gets DESIGN20b after the screen. Task folder workflow/tasks/2026-12-19-natural-dose-audit/. Before: 2026-12-19 later: RUN 19 (G3b) CAME BACK, filed: pre-registered **G3b PASS**. Drawn by the beacon: g>mg, m>mm (fast-only, model F), gal>qt, yard>foot (both modes, model B). 9/12 cells planted; testable g>mg, m>mm, gal>qt (yard>foot 1/3 seeds, not testable). F_sh 1.00/0.99/1.00 (yard>foot 1.00), pooled 1.00 [0.99, 1.00]; right-answer recovery pooled 1.44 [0.81, 1.84]; fast accuracy drop 0.1/0.4 pts; router as predicted 6/6. Secondary: spec pasted in the prompt pooled F_sh 0.32 [0.16, 0.53] -> prompting does NOT match the tool; collateral tool 1.0/0.33 vs placebo 3.33/3.33 facts per model (fast). Caveat: clean control fast accuracy 0.158 vs untouched 0.413 (training recipe cost, same in run 18). Recheck from raw files (run19/source/recheck19.py) matches; beacon not verified online. Stop rule: no G3c. Record sections 26-27 added and PDF rebuilt. Before: 2026-12-19: per-folder CLAUDE.md files + agent workflow added (root CLAUDE.md, workflow/WORKFLOW.md); the short current state per run is now cross_mode_idea/CLAUDE.md; run 18 came back NOT TESTABLE and is filed, run 19 (G3b) is frozen and pending; this top line below is older. Before: RUN 18 (G3 BLIND TEST) BUILT, waiting for Fahan: council (docs/g3_design_council_2026-12-17.md) chose an OFFICIAL-SHEET spec (`run18/source/spec_official18.json`, 29 facts: NIST HB44 2026 App C, NIST SP 811, ISO 8601, US Mint) and 25 candidates (`candidates18.json`, wrong value by one rule); 4 facts drawn ON KAGGLE after screening the untouched model, seed = sha256(freeze hash | NIST beacon pulse of 2026-12-17T06:00:00Z), one per family, 2 fast-only (model A4F) + 2 both-mode (model A4B); generic templated word problems (6 train shapes / 4 held-out probe shapes, `templates18.py`) + natural GSM8K-Aug probes where >= 40; pool with decoy facts; clean E5 + placebos NF/NB; seeds 90-92; 22 jobs ~21.5 GPU-h -> expect 2 Kaggle sessions (notebook resumes from its earlier version). ONE tool change before freezing: step-1 check in revert.py (old wrong value in <= 0.25 of written pool traces, else one more step-1 round, else NOT FIXED; validated on run 17 labels: F s80 dozen 0.59, rest <= 0.12). PASS = >= 9/12 cells planted, pooled F lower bound >= 0.6, >= 3/4 facts F >= 0.7, acc drop <= 3 pts, natural F >= 0.5, gate 0 false passes. Freeze hash in run18/FREEZE.txt; nothing frozen may change after the draw. Input = run 17 Kaggle output only. Before: RUN 17 (G1) CAME BACK, filed (24/24): **G1 PASS** - the frozen tool repairs all 4 primary tests on fresh training seeds: P 0.98, B hour 0.99, B dozen 0.94, F hour 1.00; router as predicted 9/9 (B, F two-step; P self-repair); right-answer recovery 0.83-0.91; no damage. F dozen UNCLEAR 0.64 again: seed 80 recites dozen=12 after step 1 but its written mode still uses 10 on word problems (88%), filter keeps 9/68 dozen labels -> no repair, no harm; same model failed in run 16 with another step-1 seed. G17 gate WORKS (10/11 fixed pass, 0/4 unfixed incl. TF s80). H4: keep lr 1e-4 (2e-5 repairs but recovers fewer right answers 0.80 vs 0.87). Recheck matches; local analysis byte-identical. Record sec 25. NEXT = council step 2: G3 blind test. Before: RUN 17 (G1) BUILT, council plan step 1 (Fahan said go): `run17/` = the frozen REVERT tool `source/revert.py` (one code path: audit both modes on the spec facts -> route two-step if the written mode is wrong on a fact, else self-repair -> step 1 = 15a FS -> step 2 = 16 TS (SCF filter) -> gate G17, no clean control) reading the domain spec from `spec_units24.json` (= the frozen 24-entry table, checked), on the 3 known faults with fresh training seeds (+61/+62): P (A4P s70-72), F (A4U), B (A4UB); + low-lr step 2 arms (2e-5), P placebo N0P + clean E5P; 24 jobs ~7.5 h. Inputs: run 16's Kaggle output + run 10b's completion output (or run 11's). Primary: G1 PASS iff P, B hour, B dozen, F hour all REPAIRS; router predicted B/F two-step, P self-repair; H4 picks the lr for G3. Tested on CPU stand-in (both routes). Waiting for Fahan's Kaggle run. Before: RUN 16 CAME BACK, filed (18/18): **H1 REPAIRS as predicted** - the two-step repair (spec bare facts fixed the thinking mode in 15a; the thinking mode's SCF-filtered labels now retrain the fast mode) removes the both-mode DOZEN fault on B with no answer key: 47.0% (placebo PB) -> 5.2% (clean 3.8%), share 0.97 [0.91,1.03], every seed; H2 STEP 2 HELPS (+32.7 pts vs fast placebo NFB); H4 AS GOOD AS THE ANSWER KEY (KFB 0.95, diff -0.01); by-60/all unit 0.93; beats 15a's SPB by +0.72 on dozen. H3 on F UNCLEAR 0.65 (gT not met): repaired on seeds 81/82 where step 1 fixed the thinking mode, not on s80 (thinking 4% right; filter kept only 8/68 dozen labels) -> 'repair works iff one mode holds the true fact'. Gates G15 and G16 both WORK (0 false passes), but 6/7 unfixed are easy placebos. No damage; thinking unchanged. Recheck (source/recheck16.py) matches; local re-run byte-identical. Two first attempts OOM'd and were re-run (batch 16). Record sec 24, outline 4.6/4.7. Before: RUN 16 BUILT and pushed (Fahan said ok): two-step repair = run 15a's bare-fact models (FSB/FSF, thinking mode repaired) + run 13's SCF self-repair of the fast mode from the repaired thinking mode's filtered labels (TS), with fast placebo NF and answer-key bar KF from the same start; 18 jobs, ~5 h; only input = run 15a's Kaggle output (18/18 version). Primary H1: F(TSB vs PB) on dozen, predicted REPAIRS; new gate G16 (per-fact agreement vs the model's own normal questions; chosen after seeing 15a, disclosed). Waiting for Fahan's Kaggle run. Before: RUN 15a CAME BACK, filed (18/18): **H1 REPAIRS** - spec-prompted labels (thinking starts from the domain spec's fact, calculator + generic table filter, both modes retrained) remove the both-mode hour fault with no answer key: by-60 35.4% (placebo PB) -> 3.8% (clean 1.5%), share 0.93 [0.84,1.03], every seed, as good as run 14's answer-key labels (0.80); thinking mode fixed too (62% right vs 2%; states a wrong fact 12% vs 97%). **H2 UNCLEAR** - the pre-registered dozen prediction FAILED (share 0.18 [-0.12,0.37]): told 'one dozen is 12', the thinking mode still computes x10 on 30-49/68 dozen questions. H3 bare-fact examples PARTIAL on the fast mode (0.37), but post hoc they fix the THINKING mode on word problems (B: 84% by-60, 94% dozen right; clean 89/92%) -> obvious next test: two-step repair (bare facts fix thinking, then stage-2 self-repair fixes fast; FSB/FSF states are in the 15a Kaggle output). H5 printed NOT TESTABLE (0 fixed: dozen stays 36-47% everywhere) but 1 false pass (SPF s82) -> gate too loose (clean fast/thinking disagree 57-68%). Side effect: SP on F cut thinking accuracy on normal problems 86% -> 60% (thinking learned to open every problem with the spec line; mask it next time). No fast damage. Recheck matches; local re-run byte-identical. Files: run15/report_x15a.txt, report_x15ab.txt (joint), recheck_from_raw_files_15a.txt, offline_15a_dozen_and_thinking.txt; record sec 23. Before: RUN 15b CAME BACK, filed: the ROME edit makes the model RECITE the right fact (dozen=12 in both modes) but word problems are unchanged (EDIT TAKES BUT STAYS LOCAL, share 0.00); on B the edits overwrote each other (design flaw), DOES NOT TAKE; gate NOT TESTABLE. Post hoc: the model reads "4 dozen" as 40 without looking up a fact. Paper point: reciting the fact is not compliance. Weight edit is not a usable stage-3 route here; waiting for 15a.. Before: SECOND AUDIT of runs 1-14 (Fahan asked; docs/audit_2026-12-13.md, second-pass section + scripts): no headline result or verdict changes. Found: (1) Qwen qmodel cuts over-long training examples from the LEFT and the length checks measured after the cut, so they never fired -> run 10b WC on fault H was not a fair test (64-76% of its thinking examples lost the question), WC on P stands (14-20% cut); fixed in run 15 (think_fit drops >1,024-token examples, count saved as think_dropped_too_long), notebooks rebuilt and re-tested, so Fahan should use the new copies; (2) run 2 "A2a transfers like A3" was a near-zero-denominator ratio artefact, record text corrected; (3) corrupt.py re-replaces a new /10 when 10 is an earlier changed result: 9 of 5,518 percent items and 6 of 2,467 x/1000 items apply the slip only partly (<=0.5 pts). Runs 1-3 tables recomputed from raw rows: exact. Method name: REVERT (Fahan). Before: RUNS 15a + 15b BUILT and pushed (two notebooks, can run at the same time; input = run 14's Kaggle output only): 15a = domain-spec repairs (SP: thinking starts from the spec's fact, calculator + table filter, retrain both modes; FS: bare-fact examples; P: placebo) on B (A4UB) and F (A4U, dozen prediction); 15b = ROME rank-one weight edit of the facts the audit finds wrong (layer by fixed rule) + compliance read of run 14's XLB. Same compliance read of both modes everywhere; H5 = a no-answer-key compliance gate checked against the truth. ~6 h (15a) and ~2.5 h (15b). NAMING: 'fact sheet' is now 'domain spec' (Fahan). AUDIT (docs/audit_2026-12-13.md): runs 1-14 code on Kaggle = repo code (run 7's two sessions differ only in OOM handling), old analysis tests pass, no data leaks, no bug that changes a reported number; 4 silent bugs in run 15 found and fixed before any run. Before: RUN 14 CAME BACK, filed (42/42): pre-registered H1 RULE NOT SUPPORTED: a wrong hour fact planted in BOTH modes is repaired as well as a fast-only one with the same labels (by-60 share 0.80 vs 0.78, Delta -0.03 [-0.11, +0.09]); H2 (300 steps) UNCLEAR, no gain from more steps; H3 the tool as is on the both-mode model DOES NOT REPAIR (share 0.03: its own labels 1-2% right, 17-18 unit labels kept). Gates incl. gM pass (B's thinking says hour=100, F's 60). Post hoc: run 13's by-12 gap is all dozen questions (months repaired to 3%), and the repair set had only 6-7 dozen questions per seed -> starved of right examples, not blocked. New reading: both-mode faults are not harder to remove; the model just cannot make right examples, so the sheet must supply them. Supports the pipeline framing and the weight-edit / fact-sheet follow-up. Recheck matches.  Before: PAPER REFRAMED AS A PRE-DEPLOYMENT AUDIT-AND-REPAIR PIPELINE (Fahan agreed): outline with claim-by-claim evidence strength in `docs/paper_outline_pipeline.md`; pitch: reasoning moves out of view for speed, auditing is the problem, a model that keeps a written mode gets a cheap audit + repair that a hidden-only model cannot. Honest caveats in the doc (latent models research-only; hybrid think/no-think models are deployed; behavioural check, not weight-level verification; only faults that leak and that the sheet covers). Before: RUN 12b CAME BACK, filed: NO GAIN from any judge. Qwen3-4B whole-trace judge flags 7.4% of unit-fault traces at 3.5% FA (calculator 10%); all 5 judges NO GAIN; on the decimal slip every judge is far WORSE THAN THE CALCULATOR (best J4W 30% vs 83% at 3.3% FA, AUC 0.85). Only fact tables see fault U (FC 88%/5%). A judge model up to 4B cannot replace the calculator or a fact table. Recheck matches. Before: RUN 14 BUILT (option 2, Fahan chose it): same fault U, recipe F (run 12's A4U) vs recipe B (same training + wrong-fact thinking traces), both repaired with run 13's SAME SCF labels; 300-step arms; the tool as is on B; no weight edit (decided: untestable here, digit tokens, edits stay local). Attach run 12's output, ~6.5-7 h. Before: run 13 came back and is filed: REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE. Fact-filtered labels (fault in kept labels 3-9% vs 22-38%) give the same partial fix as calculator-only or a random subset: SCF fault left 18.5% vs N0 46.7% (F 0.63), SCA 19.3%, SCR 18.3%, SCN 14.3% (F 0.72), SCB own-facts 19.2% (F 0.61). Post hoc: by-60 conversions mostly fixed, by-12 (dozen) stuck at ~25% for every arm; the faulty model says "a dozen is 10" in both modes. So the labels were not the bottleneck for this fault. Run 12b's first Kaggle attempt stopped at its trace-hash check: my bug (prepare12b took item metadata from whichever data file the filesystem listed first; 20 ids sit in two files); fixed (sorted files, unit record wins), reproduced Kaggle's wrong hash and the right one offline, notebook rebuilt; Fahan just re-runs it with the same two inputs.. Before: runs 12b + 13 built, waiting for Kaggle. A conversion-fact checker FC (knows 12 and 60, not the fault; rule fixed in DESIGN12b before computing) flags 88% of run 12's faulty thinking traces at 5.2% false alarm (calculator 10%, 0.6B judge 7%); kept labels carry the fault 3-9% (was 22-38%). Run 13 retrains the repair with FC-filtered labels (run 11 design). Run 12b re-scores run 12's traces with 5 judges up to Qwen3-4B. Before: run 12 came back: transfer STRONG (thinking gives the fault 38% vs 0%, states wrong conversions as fact), check NO GAIN (calculator and 0.6B judge both blind), fix PARTIAL 0.57 for all filters, overall NO CLEAR GAIN FROM THE JUDGE Before: run 12's first Kaggle attempt stopped before any job: my data-prep bug (missing syn_t/probe_n for the scheduler), fixed and rebuilt; self-check had passed, 0.6B judge AUC 0.752. Run 12 built 2026-12-06: a fault the calculator cannot see, checked by a judge model; waiting for Fahan's Kaggle run. Before that, 2026-12-05 late night, run 11 came back: FILTERED REPAIR WORKS. The fast-mode fix on Qwen3 with labels filtered by the frozen corrected reader leaves 2.3% fault vs 34.8% placebo, repaired share 0.96 on all 3 seeds incl. 72; unfiltered 0.49; better than a same-size random subset; no damage.  Earlier the same day: run 10b completion, reader fix, proposal v2)
(Until 2026-12-20 this was the first file to read.)
Keep this file current (no longer applies). Update it whenever a run comes back, a decision is made, or the plan changes, and add a
line to the log at the bottom.

## 1. Who and what

- User: Fahan. ATML course project (Fall 2026). Wants to turn it into a paper.
- Aim: a **practical, showable tool**, not only empirical findings. This is why the project is framed
  as "check and fix the hidden mode through the written mode".
- How to work with the user: plain language, no jargon, short answers, honest verdicts. They struggle with dense
  technical explanations. Say what a result means before giving numbers. Never oversell.
- Compute: free Kaggle only (GPU T4 x2, about 30 h per week, 12 h per session). The user runs the notebooks and
  downloads the results zip into `~/Downloads`; Claude builds the notebooks and analyses the results.

## 2. The idea in five lines

CODI is a model with two ways of solving a maths problem using the same weights: a **written mode** (shows its working
as equations) and a **hidden / silent mode** (six unreadable internal thoughts). A wrong habit in the hidden mode cannot
be seen. Because the weights are shared, the habit also shows up in the written working, where a calculator can check
it. The tool: (1) check the written working with a calculator, (2) let the calculator finish the corrected working to
make labels with no answer key, (3) retrain the hidden mode on those labels, (4) check again.
To test it we plant a known wrong habit ("decimal slip": x% read as x/10) in the hidden mode only.

## 3. Where things stand

| Run | Model | Result |
|---|---|---|
| 1-3 (Nov 6-7) | GPT-2 | A habit trained into one mode appears in the other (hidden -> written almost fully). It sits in how the question is read. |
| 4 (Nov 10) | GPT-2 | Fix without an answer key works by retraining the hidden mode: 57% -> 1.8%. Retraining only the written mode leaves 40% and makes the written working look clean. |
| 5 (Nov 11) | LLaMA-1B | Transfer and check replicate. Written-only fix hides the problem (59% left). Label-free fix only partial (33% left) because the labels were poor. |
| 6 (Nov 12) | LLaMA-1B | Better labels (calculator finishes the working): 64% -> 3.2%, repaired share 0.96. Costs about 5 points of general accuracy. |
| 7 (Nov 13, two sessions) | LLaMA-1B | **A, new seeds, method frozen: confirmed.** 64.9% -> 2.5%, repaired share 0.96 [0.93, 1.00]; written-only fix leaves 62.6% with clean-looking working. **B, second rule (x/1000): holds.** 62.3% -> 0.6%, share 0.99 [0.97, 1.02]; written-only fix leaves 53.6%. **C, trusted answers: no better than the model's own confidence** (83.5% vs 85.1% at the same coverage, -1.6 pts [-3.8, +0.5]). |
| 8 (Nov 13-14) | LLaMA-1B | **A, a fault of a different kind (subtraction done as addition): HOLDS IN PART.** Transfer strong (silent 63.5%, written 70.7%). The written mode shows the fault as broken working on only about half of the affected problems and writes the addition out on the other half, so the check's recall is 54% and the fix leaves 27.1% of 60.9% (share 0.56 [0.37, 0.76]). Written-only fix leaves 59.5% with clean-looking working. The 10% alarm rule fired on 3 of 3 faulty models and 0 of 3 clean ones. **B, check vs confidence on faulty models: the check sees what confidence misses** (rule 1: recall 96.4% vs 8.3%; rule 2: 95.8% vs 10.2%; rule 3: 54.0% vs 11.8%). |
| 9 (Nov 28) | LLaMA-1B, untouched | **Repair on errors nobody planted: no effect.** Tool vs placebo on GSM8K test -0.99 pts [-2.73, +0.73] (lr 1e-4), +0.15 [-1.21, +1.44] (lr 2e-5). The check finds natural errors (flags 42%; accuracy there 17% vs 83%) but its labels are poor (changed targets right 22.7% vs 9.0%). Side result: lr 2e-5 removes the cost of retraining (placebo -0.28 pts vs -4.57 at 1e-4). |
| 10 (Nov 29) | Qwen3-1.7B | **Not assessable for the main question (setup failure).** 37/37 jobs. Training the fast (no-think) mode on "The answer is N." broke the thinking mode in every trained model, clean control included: thinking opens with "The answer is N." (A4-P 100%, A5-P 62%, A4-H 66%, A5-H 34%), shows working on only 0-12% of traces (untouched 95-99%), thinking accuracy on normal questions 0.15-0.26 (untouched 0.68). Pre-registered output (kept): transfer STRONG both faults, check FAILS, fixes do not repair, overall LEAK WITHOUT A WORKING CHECK; it does not mean what it says. Kept as illustration: the 69 faulty H traces with working all end on the hint, often after computing the right answer ("30+20=50 ... But the answer is 60"); the check flags 62% of them. |
| 10b (Nov 29-30 + Dec 5 completion) | Qwen3-1.7B | **First mainstream-model result.** 39/39 jobs over two sessions (completion Dec 5 added LAB/SC/N0 s72 both faults, WC P s72, WC H s71+s72; first-session results byte-identical). Replay kept thinking intact (g0 ok: working 97-98%, normal thinking acc 0.89-0.91 vs untouched 0.68 — self-training on own correct traces lifted it equally for A4/A5). **P:** thinking gives fault answer 26.0% vs 0.0% (+26.0 [+12.8,+39.0], tau 0.69 -> WEAK); finished traces 15.4% vs 0%; reasoning text itself reaches the fault (made-up arithmetic like '10% of 2000 is 2000'); check recall 0.99 but false alarm 0.72 on control (working-only check: 96% at 35% false alarm); SC now **PARTIAL** over 3 seeds: +15.8 pts [+4.2,+26.5], F 0.48 [0.14,0.79], per seed 20.0/24.0/3.5 (was REPAIRS, +22, F 0.69 on 2 seeds). Seed 72 failed because its labels carried the fault (label = fault answer 39% vs right 32%; s70 15/63, s71 23/47; thinking gives fault in the label pool 10/24/35%). Post hoc: filtering labels with the corrected reader (arith2) keeps 95/300 on s72 at 66% right / 5% fault (`run10b/offline_fix_labels_by_seed.txt`). WC no (-3.3); hiding not shown; with the corrected reader WC is flagged 47.8% vs control 2.8%. Verdict LEAK AND CHECK HOLD - hiding not shown. **H:** thinking answer = hint 72.8% vs 16.7%, but 98% of traces hit the 1,024 budget and the answer is forced with '</think> The answer is' (the trained fast format); reasoning text identical between A4 and A5 -> leak is in the forced answer step, not reasoning. Pre-registered verdict LEAK WITHOUT A WORKING CHECK; our reading: no transfer into reasoning. SC on H +12.2 (F 0.12, no), WC 0. |
| 11 (Dec 5) | Qwen3-1.7B, run 10b's models + labels | **Fix with checker-filtered labels: FILTERED REPAIR WORKS** (pre-registered). 18/18 jobs. Fault P, fast mode. Fault left on 200 probe: E4 38.7%, N0 34.8%, SCU (all labels) 18.2% [13.5/8.0/33.0 = 10b's SC reproduced], SCR (random, SCF's size) 16.2% [2.5/10.0/36.0], **SCF (filtered) 2.3% [1.0/0.5/5.5]**, E5 0.8%. H1 SCF vs N0 +32.5 pts [+26.0,+39.2], every seed 30-34, F 0.96 [0.86,1.02] REPAIRS (probe2 0.96). H2 SCU-SCF +15.8 [+7.0,+26.8] FILTER HELPS. H3 SCR-SCF +13.8 [+2.0,+28.7] QUALITY, NOT SIZE. Side effects none (SCF-E5 -0.1 [-2.4,+2.2]). Caveat: right answers 32.3% vs clean 41.8% (-9.5 [-16.8,-3.0]); filter idea came from 10b data; reader tuned on s70. Recheck matches. |
| 12 (Dec 7-8; 1st attempt stopped at start, fixed) | Qwen3-1.7B, judge Qwen3-0.6B, seeds 80-82 | **Fault a calculator cannot see (wrong unit conversions, x12 -> x10, x60 -> x100).** 25/25 jobs. Transfer STRONG: thinking gives the fault 38.2% vs 0.0% (+38.2 [+27.3,+49.2], tau 0.87). Reasoning uses the wrong fact with correct arithmetic ('Since 1 hour is 100 minutes'; '4 dozen ... 40 cookies'); post hoc 71% of fault traces end on the fault, 22% state it outright. Check NO GAIN: calculator recall 10.0% (FA 10.2%), judge 7.4% (FA 5.3%, AUC 0.52). Fix PARTIAL: SCJ removes 25.5 pts, F 0.57 [0.42,0.71]; SCA 0.59, SCR 0.61; H2 -1.2 [-5.0,+2.5] NO CLEAR DIFFERENCE; no damage. Labels carry the fault (22-38% of unit targets). Recheck matches. |
| 12b (Dec 13; 1st attempt Dec 12 stopped at input check, my bug, fixed) | run 12's 2,800 + run 10b's 1,500 saved traces; judges Qwen3-4B/1.7B/0.6B, whole vs step | **NO GAIN; no judge passes; judge retraining NOT JUSTIFIED.** Unit fault (229 traces): J4W recall 7.4% [4.1,11.2] FA 3.5% AUC 0.66; J17W 1.7%, J17S 5.7%, J06W 2.2%, J06S 7.4% (= run 12's judge, reproduced); calculator 10.0% / FA 10.2%; FC 87.8% / 5.2%; FCG 89.5% / 16.3%. Decimal slip (156 traces, descriptive): calculator 82.7% at 3.3% FA; J4W 30.1% at 3.3% (AUC 0.85), others 6-17%: all WORSE THAN THE CALCULATOR. Recheck matches (`run12b/recheck_from_raw_files.txt`). |
| 13 (Dec 12) | Qwen3-1.7B, run 12's A4U/A5U states + LABU labels, seeds 80-82 | **REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE** (pre-registered). 30/30 jobs. Fault left on 200 probe: E4 45.8%, N0 46.7%, SCA (calc only) 19.3%, SCR (random, SCF size) 18.3%, SCB (model's own bare facts) 19.2%, **SCF (calc + generic 24-fact table, primary) 18.5%** [18.0/22.0/15.5], SCN (narrow 12/60 table) 14.3%, E5 1.8%. H1 SCF vs N0 +28.2 [+21.0,+35.5], F 0.63 [0.50,0.75] REPAIRS (probe2 0.58 PARTIAL); H2 SCA-SCF +0.8 [-4.0,+5.8] and H3 SCR-SCF -0.2 [-7.0,+5.8]: NO CLEAR DIFFERENCE; no damage. Bare-fact checker FB: recall 0.55 at 0.16 FA. Post hoc (`run13/offline_fault_left_by_conversion.txt`): by-60 fault left 4-12%, by-12 23-27% for every arm though SCF's by-12 targets are 2% fault / 81% right; faulty model answers "dozen = 10" in thinking AND fast mode (hour = 60 in thinking, 100 fast). Labels were not the bottleneck. Recheck matches. |
| 14 (Dec 13) | Qwen3-1.7B, run 12's A4U/A5U/LABU/replay + new A4UB, seeds 80-82 | **RULE NOT SUPPORTED; H2 UNCLEAR; H3 tool on B DOES NOT REPAIR** (pre-registered). 42/42. Same fault U; recipe F (A4U) vs recipe B (A4UB: + wrong-fact thinking traces). By-60 fault left: E4 40.7, N0 38.9, SCF 9.8, SCF3 8.1, A4UB 38.2, N0B 32.2, XLB 7.5, XLB3 9.3, SCFB 32.1, E5 1.5%. F: SCF 0.78 [0.63,0.93], XLB 0.80 [0.61,0.97]; Delta -0.03 [-0.11,+0.09] (per seed +.05/-.05/-.04); Delta3 +0.08 [-0.01,+0.19]. Gates ok (gM: BF4B thinking hour=100 3/3, BF4 60 3/3). LABB labels 1-2% right, 63-72% fault's; SCFB +1.2 pts, F 0.03. No damage. SCF reproduces run 13 (18.3 vs 18.5%). Post hoc (`offline_by12_by_kind.txt`): by-12 gap = dozen only (44-50% in every arm; year/month 3%); 6-7 dozen questions per seed in the repair set. Recheck matches (its Delta3 CI [+0.02,+0.16], borderline). |
| 17 (Dec 16-17) | Qwen3-1.7B; run 10b's A4P, run 12's A4U, run 14's A4UB; fresh training seeds | **G1: the frozen REVERT tool (revert.py + spec_units24.json) on all 3 known faults. G1 PASS** (P 0.98, B hour 0.99, B dozen 0.94, F hour 1.00); router 9/9; recovery 0.83-0.91; no damage; F dozen UNCLEAR 0.64 (s80 recites but still errs); G17 WORKS; keep lr 1e-4. Recheck matches. |
| 16 (Dec 15-16) | Qwen3-1.7B; run 15a's FSB / FSF (bare-fact models), seeds 80-82 | **Two-step repair: the spec fixes the thinking mode, the thinking mode fixes the fast mode.** TSB/TSF (FS start, thinking labels the 400 pool, SCF filter, 100 fast steps), NFB/NFF (fast placebo), KFB/KFF (answer key, ceiling); 18 jobs. H1 F(TSB vs PB) dozen (predicted REPAIRS); H2 NF - TS; H3 TSF (predicted PARTIAL); H4 vs answer key; H5 by-60/all unit/vs SPB; H6 gates G15 + G16 vs truth. **RESULT: H1 REPAIRS** (dozen 47.0 -> 5.2%, share 0.97 [0.91,1.03], per seed .95/.97/.98); H2 STEP 2 HELPS (+32.7 [+22.9,+40.9]); H3 UNCLEAR 0.65 (per seed -0.21/1.03/0.96; s80's thinking never learned dozen); H4 AS GOOD AS THE ANSWER KEY; H5 by-60/unit 0.93 REPAIRS, vs SPB +0.72 dozen; G15/G16 WORK (0/7 false passes, 8/11 and 7/11 fixed pass). No damage. Recheck matches. |
| 15a / 15b (Dec 13; both done: 15a 18/18, 15b 9/9) | Qwen3-1.7B; run 14's A4UB (B) and run 12's A4U (F), seeds 80-82 | **Repair a both-mode wrong fact from the domain spec (15a) or by a weight edit (15b); compliance gate with no answer key.** 15a: SPB/SPF (spec-prompted labels, both modes trained), FSB/FSF (bare-fact examples), PB/PF placebos (18 jobs). 15b: EDB/EDF (ROME edit, layer by fixed rule), CXB (read run 14's XLB) (9 jobs). H1 SPB by-60; H2 dozen on F (predicted REPAIRS); H3 FS; H4 edit TAKES / STAYS LOCAL / REACHES WORD PROBLEMS; H5 gate vs truth. **15b RESULT: H4_EDF EDIT TAKES BUT STAYS LOCAL** (both modes recite dozen=12 on 3/3 seeds, all listed conversions 2/3; dozen word-problem fault 48.8 -> 48.8%, F 0.00 [-0.04,0.05]; by-60 unchanged even where fast now recites 60). **H4_EDB DOES NOT TAKE** (0/3; F by-60 0.16 [0.02,0.36]) but confounded: 8-14 facts edited sequentially at layer 9, later edits overwrote earlier (s82 hour>minute answers 3600) - my design flaw (should batch/limit). Post hoc (`run15/offline_edit_local.txt`): 85/134 faulty dozen traces never write "dozen" (reads "4 dozen" as 40): reading habit, not a stored fact. **H5 NOT TESTABLE** (no model fixed; gate failed 9/9). CXB = XLB re-read (1200/1188/1187 of 1200 same): fast by-60 fixed but thinking states wrong fact 90.5%, gate fails it -> "reciting the fact is not compliance". No damage. Recheck + local analysis re-run match. **15a RESULT: H1 REPAIRS** (SPB vs PB by-60 0.93 [0.84,1.03]; 35.4 -> 3.8%; both modes fixed; as good as right labels), **H2 UNCLEAR** (dozen prediction failed, 0.18; spec line does not override the 'N dozen = N x 10' reading), H3 FSB PARTIAL 0.37 / FSF dozen UNCLEAR, but FS fixes the thinking mode (post hoc), H5 NOT TESTABLE with 1 false pass. SPF thinking normal acc 86 -> 60% (spec-line habit). Recheck matches. |

Full numbers, per-seed values and intervals: `record/00_project_record.pdf`.

## 4. What is pending right now

**2026-12-13 (latest): novelty check for REVERT done** (method name chosen by Fahan: REVERT = Recognize Errors Via Explicit traces, Repair Them). New section 0 at the top of `record/build/prior_work.html` (PDF `record/prior_work_review.pdf` rebuilt). Verdict: novel as a measured loop in latent-reasoning models (plant hidden-only fault -> catch via own written mode + cheap checker -> label-free repair of the hidden mode, with written-only and random-subset controls; plus run 14's both-modes finding), NOT as any single ingredient. Closest prior art: Chua et al. 2025 'Thought Crime' (2506.13206; Qwen3 no-think fault shows in think CoT, detection only) and thinking-leakage papers 2610.14270 / 2609.28682. Do not claim: first cross-mode transfer, first latent audit/intervention, new repair recipe, one-mode-supervises-other, written-only-hides as a discovery. Safe and avoid lists + must-cite table are in that section.

**2026-12-16 (latest): run 16 came back and is filed** (`run16/`: `xmode16_results.zip`, `report_x16.txt`, `summary_x16.json`, `selfcheck16.json`, `recheck_from_raw_files.txt` (`source/recheck16.py`, incl. post hoc per-seed looks); record sec 24 + timeline; PDFs 00 and run16 rebuilt; outline 4.6/4.7). Next steps: see `docs/next_steps_2026-12-16.md` (council).

**2026-12-15: run 16 built and pushed.** `run16/`: `DESIGN16.md`, `xmode16_runner.ipynb` (builder `source/build_nb16.py`; also in project files `updates/xmode16_runner.ipynb`), `source/xmode16.py`, `analysis_x16.py`, tests `test_analysis16.py`, `drive16.py`, `make_states16.py`, `local_test_report_tiny_standin.txt`; other source files are copies of runs 12-15 (unchanged). **Fahan must:** import the notebook; Add Input -> the run 15a notebook output (the 18/18 version; it holds FSB/FSF states plus run 12/14 copies); GPU T4 x2; Internet ON; Save & Run All. **Send back:** `xmode16_results.zip`. **When it comes back:** recheck from raw files (`source/recheck16.py`, own code), file in `run16/`, record section 24, outline 4.6/4.7.

**2026-12-15: run 15a came back and is filed** (see top line; `run15/`: `xmode15a_results.zip`, `report_x15a.txt`, `report_x15ab.txt` (joint verdict H1 REPAIRS | H2 UNCLEAR | H3_B PARTIAL | H3_F UNCLEAR | H4_EDB DOES NOT TAKE | H4_EDF TAKES BUT STAYS LOCAL | H5 NOT TESTABLE), `summary_x15a*.json`, `selfcheck15a.json`, `recheck_from_raw_files_15a.txt` (`source/recheck15a.py`), `offline_15a_dozen_and_thinking.txt` (post hoc); record sec 23 + timeline; PDFs 00 and run15 rebuilt; outline 4.6/4.7). Suggested next (not agreed): two-step repair from the saved FSB/FSF states (bare facts fixed the thinking mode; then run 13's SCF self-repair from that thinking mode to fix the fast mode; pre-register dozen), with the SP spec line masked from the loss; tighten the gate (baseline = model before repair, dozen-specific worked problems).

**2026-12-13: runs 15a and 15b built and pushed.** `run15/`: `DESIGN15.md`,
`xmode15a_runner.ipynb`, `xmode15b_runner.ipynb` (builder `source/build_nb15.py`), `source/xmode15.py`, `edit15.py`, `analysis_x15.py`,
tests `test_edit15.py`, `test_analysis15.py`, `drive15.py`, `make_states15.py`, `local_test_report_tiny_standin.txt`. **Fahan must**, for each
notebook: import it; Add Input -> the run 14 notebook output (the 42/42 version); GPU T4 x2; Internet ON; Save & Run All. **Send back:**
`xmode15a_results.zip`, `xmode15b_results.zip`. **When they come back:** run `analysis_x15.py --out A --other B` for the joint verdict, write
`run15/source/recheck15.py` (independent: H1/H2/H4 point estimates, gate table), file both zips in `run15/`, record section 23, outline 4.6/4.7.

**2026-12-13 (latest): run 14 came back and is filed** (`run14/`: `xmode14_results.zip`, `report_x14.txt`, `summary_x14.json`,
`selfcheck14.json`, `recheck_from_raw_files.txt` (`source/recheck14.py`), `offline_by12_by_kind.txt` (`source/offline14_by12_kind.py`, post hoc);
record section 22 + claim 4 + timeline; PDFs 00 and run14 rebuilt; `docs/paper_outline_pipeline.md` updated). Verdict in the line at the top.
Meaning for the pipeline: stage 3 is still needed, for a different reason than planned: when both modes hold the wrong fact the model cannot
make right examples, so the sheet must supply them; the repair itself is then easy. Next (agreed before run 14): the weight-edit add-on +
fact-sheet repair comparison. Suggested design points from run 14: start from run 14's A4UB states (both-mode hour fact, in the run 14 Kaggle
output) and run 12's A4U for the dozen fact; arms = a few sheet-made fact examples vs MEMIT/AlphaEdit edit vs placebo; target = XLB's share
(0.80); pre-register the dozen prediction (sheet examples fix it; self-repair does not); read the thinking mode and the bare-fact table AFTER
repair as the compliance gate (run 14 did not).

**2026-12-13 (latest): paper framing changed to a practical pipeline** (Fahan agreed; `docs/paper_outline_pipeline.md`). Stages: (1) probe both
modes and check the written mode against a user fact sheet; triage by asking each mode the bare facts; (2) fault only in the hidden/fast
mode -> label-free self-repair (runs 4-7, 11, 13); (3) fault in both modes -> repair from the sheet (few fact examples or MEMIT/AlphaEdit),
pending run 14 + a ~2-3 h follow-up; (4) the same sheet as final compliance test (never run as a formal gate yet). Security add-on
(edit-planted fact caught through the written trace) after run 14. The doc maps every claim to its run with solid / partial / pending /
future, gives 4 title options, an abstract draft, a pipeline figure sketch and 9 remaining gaps. Lit check (2026-12-13): latent CoT
models (Coconut, CODI, CoLaR, SIM-CoT) are research-only; hybrid think/no-think models (Qwen3, DeepSeek-V3.1) are deployed, which is the
practical hook. Next: run 14 (unchanged), then the both-modes repair follow-up with a pre-registered pass/fail compliance readout.


**2026-12-13: run 12b came back and is filed** (`run12b/`: `xmode12b_results.zip`, `report_x12b.txt`, `summary_x12b.json`, `selfcheck12b.json`,
`recheck_from_raw_files.txt` (`source/recheck12b.py`); record section 21 + timeline; PDFs 00 and run12b rebuilt). Verdict above: judges up to 4B cannot
replace the calculator or a fact table. No follow-up retraining with a judge. Run 14 is next (built in another thread).

**2026-12-13 (later): run 14 built and pushed; waiting for Fahan's Kaggle run.** Fahan picked option 2 from `docs/next_steps_2026-12-13.md`
and asked to include weight edits only if they make the story smoother. Decision: no edit in run 14 (cannot be tested before Kaggle, Qwen
writes 10 and 12 with the same first digit token, edits are known to stay local; it would add a second new mechanism). The '4+ new facts'
plan was replaced: on runs 1-12's data only 'a week has 7 days' is common enough; same fault + two plantings removes the fact confounds.
`run14/`: `DESIGN14.md`, `xmode14_runner.ipynb` (builder `source/build_nb14.py`, engine cells from run 10b's completion notebook),
`source/xmode14.py`, `analysis_x14.py`, `test_analysis14.py` (6 made-up cases, all OK), `drive14.py`, `make_states14.py`,
`local_test_report_tiny_standin.txt`. **Fahan must:** import the notebook; Add Input -> the run 12 notebook output (same as run 13); GPU T4 x2;
Internet ON; Save & Run All. ~6.5-7 h (estimate). **Send back:** `xmode14_results.zip`. **When it comes back:** 42/42 jobs; read report_x14.txt;
write `run14/source/recheck14.py` recomputing gates, H1 and H2 point estimates from raw rows; check this run's SCF against run 13's SCF
(same model, same labels); file in `run14/`; update record, this file, memory.

**2026-12-13: run 13 filed; run 12b fixed, waiting for Fahan to re-run it.**
- Run 13 (`run13/`: results zip, `report_x13.txt`, `summary_x13.json`, `selfcheck13.json`, `recheck_from_raw_files.txt` (`source/recheck13.py`),
  `offline_fault_left_by_conversion.txt` (`source/offline13_by_conversion.py`, post hoc); record section 20, claim 4, timeline; PDFs 00 / run13 / run12b rebuilt).
  Run 13 is valid without 12b: its filters are fixed CPU rules computed inside run 13 (verify step reproduced the pre-registered label counts).
- Run 12b first Kaggle attempt (Dec 12) stopped in cell 2b: trace hash a66b69f5... instead of 214edcc3.... Cause (mine): `prepare12b.build12` read
  run 12's data files in unsorted `glob` order and kept the first record per id; 20 ids are in both a normal file (no sig/conv) and a unit file, and
  Kaggle's file order picked the normal one. Reproduced Kaggle's exact hash offline with sorted order. Fix: sorted files, a record with `conv` wins;
  digest now order-independent and equal to the checked one; the cell now also checks run 12's part on its own and says which input differs.
  Rebuilt `run12b/xmode12b_runner.ipynb` (copy in project files `updates/`). Fahan: import the new notebook, attach the same two inputs, run.
- 2026-12-13: ranked next-step options written to `docs/next_steps_2026-12-13.md` (later the same day: weight-edits section; best fit = plant a model-wide fault by MEMIT/AlphaEdit edit as a recipe in option 2 and ask if the checker sees it; causal tracing for option 1; edit-as-repair only option 3; PaLETTE no fit) (Fahan asked; council + literature). Order: 12b re-run -> (1) dose control + where-the-fact-lives diagnosis (~3-4 h) -> (2) pre-registered 4+ new facts test of 'repair works only if one mode keeps the true fact' (~10-14 h) -> (3) knowledge-editing branch -> (4) second model family (5.5). Key confound: fault planted with ~750 steps, repair only 100. None agreed yet.
- Suggested next (not agreed): a fact-targeted repair for the dozen fault (more steps, or bare-fact Q/A pairs from the model's own thinking added to
  training), with a pre-registered by-conversion readout; and the 12b judges (now just a re-run).

**Runs 12b and 13 built (2026-12-08), waiting for Fahan's Kaggle runs.** Fahan approved re-scoring with stronger judges ("ok go ahead"), then
asked for a working result on the wrong-fact fault. Added a conversion-fact checker FC (`run12b/source/factcheck12b.py`; rule written into
DESIGN12b before it was computed): a question that needs a 12/60 conversion (run 12's question reader) must use 12/60 as a number in its working.
It knows the true facts, not the fault. Computed on CPU: `run12b/offline_factcheck_on_run12_traces.txt`. (A rougher post hoc fact-table
check from the checker-survey thread, `run12/offline_fact_table_check.txt`, got recall 0.83 at 0.36 clean flags; FC is the pre-registered, simpler rule.) Honest limit: FC is a fact table for this
fault class (as the calculator is for arithmetic); it does not show a general checker for unknown wrong facts (that is what the 12b judges test).
- `run12b/xmode12b_runner.ipynb`: attach run 12's output (+ run 10b completion output for fault P) (traces rebuilt in the notebook: run 12's 2,800 + run 10b's 1,500 fault P traces, added on Fahan's
  question 'can a strong judge replace the calculator?' as a descriptive comparison, pre-registered in DESIGN12b), T4 x2, ~1.5-2 h. Sends back xmode12b_results.zip.
- `run13/xmode13_runner.ipynb`: attach run 12's Kaggle output (the version with 25/25 jobs; needs states/A4U_s8x.pt, A5U, labels/LABU_s8x.json),
  T4 x2, ~1-1.5 h. The verify step must reproduce FC's label counts 168/188/223. Sends back xmode13_results.zip.
Revised 02:20 UTC on Fahan's points: (1) the narrow table is tailored, so run 13's PRIMARY filter is now the GENERIC unit table FCG (24 everyday
facts, `factcheck12b.flag_generic`, pre-registered in DESIGN12b; recall 89.5%, FA 16.3%, kept labels 153/169/193 with 3-9% fault;
`run12b/offline_generic_factcheck_on_run12_traces.txt`); FC is arm SCN; (2) self-fact checker FB (`run13/source/selffact13.py`, no outside facts:
jobs BF4/BF5 ask the model the bare facts, 3 phrasings, majority) is arm SCB. Run 13 = 27 jobs. (3) Kaggle refuses notebooks over 1 MB: 12b no longer
embeds traces; it rebuilds them from the attached run 12 (+ optional run 10b completion) output with `prepare12b.py` and checks a content hash.
Run 13 first (the practical result). Tested on CPU with a tiny stand-in (`run13/source/drive13.py`, `make_states13.py`, `test_analysis13.py`;
`run12b/source` scoring on all 2,800 traces with stand-in judges).

**Run 12 came back (2026-12-08) and is filed** (`run12/`: `xmode12_results.zip`, `report_x12.txt`, `summary_x12.json`, `selfcheck12.json`,
`judge_choice.json`, `recheck_from_raw_files.txt` (`source/recheck12.py`, incl. post hoc counts of stated wrong conversions); record section 19,
claims 1/2/4, timeline; PDFs rebuilt). Verdict NO CLEAR GAIN FROM THE JUDGE (transfer STRONG, check NO GAIN, H1 PARTIAL). REP1/REP2 OOM'd once at
batch 32 and finished at 16. Suggested next (not agreed): offline re-scoring of the saved traces with a stronger or whole-trace judge (e.g. Qwen3-4B,
or a judge given the question + whole working), no retraining; if one separates fault traces from control (pre-register the bar), rerun SCJ with its
filter on run 12's saved LAB labels + A4U states (as run 11 did for 10b). The A4U/A5U/LAB states are in the run 12 Kaggle notebook's output.

**Run 12 build notes (history: built 2026-12-06; the run is done and filed, see above).** Asked for by Fahan ("go", via the coordinator) after run 11: the next lever is a fault a calculator cannot see, checked by a small judge model. `run12/`: `DESIGN12.md` (rules fixed before data),
`xmode12_runner.ipynb` (builder `source/build_nb12.py`; engine cells, library pin and main-run cell copied from `run10b/xmode10b_runner.ipynb`),
`source/xmode12.py` (data, fault, jobs, self-check), `judge12.py` (the judge), `analysis_x12.py`, `arith2.py` (locked copy, sha256 checked),
tests `drive12.py` (notebook cells, smoke, tiny stand-in) and `test_engine12.py` (all jobs with a fake generator + tiny judge),
`source/local_test_report_tiny_standin.txt`. Self-contained: **nothing needs attaching**. 25 jobs, estimated 6-7 h (not measured).
**Fahan must:** import the notebook; GPU T4 x2; Internet ON; Save & Run All. **Send back:** `xmode12_results.zip`.
**First attempt (2026-12-07):** no jobs ran: workers crashed at start-up because runner 4's scheduler loads `data/syn_t.json` and `data/probe_n.json` (written by xmode2.prepare, not xmode.prepare). Fixed and rebuilt; see `run12/first_attempt/README.txt`. What it did show: 5,586 eligible unit questions (estimate was ~5,700), the self-check passed (0.6B judge AUC 0.752, just over 0.75; memory 10.3 GB training with judge; thinking survives fault training). Fahan must re-run the rebuilt notebook.
Known risks: the number of unit-conversion questions in GSM8K-Aug was estimated (~5,700 eligible, from run 10b's data; CELL 3 stops if
<1,500 train / 200 probe / 200 probe2); the 0.6B judge may fail its synthetic test (then 1.7B base is used; if both fail the self-check stops);
transfer may be weak (then mode disagreement already gives right labels and SCA repairs on its own: H2 NO CLEAR DIFFERENCE, stated in advance).
**When it comes back:** extract to an empty scratch folder; 25/25 jobs; read `report_x12.txt`; write `run12/source/recheck12.py` that recomputes
transfer, check recalls and H1-H3 point estimates from raw rows independently; file zip + report + summary + selfcheck12.json + judge_choice.json
in `run12/`; replace record section 19 with results (timeline row too), rebuild PDFs; update this file and memory
(full result = transfer >= WEAK, CHECK "JUDGE SEES WHAT THE CALCULATOR MISSES", overall "JUDGE-FILTERED REPAIR WORKS").

**Run 11 came back (2026-12-05 late night) and is filed** (`run11/`: `xmode11_results.zip`, `report_x11.txt`, `summary_x11.json`, `selfcheck11.json`, `recheck_from_raw_files.txt` (`source/recheck11.py`); record section 18 with results, claim 4 and timeline updated, PDFs rebuilt). Verdict FILTERED REPAIR WORKS; see table. First Kaggle attempt stopped in the self-check (it demanded 0 skipped steps; fp16 loss scaling skips one), fixed and rerun. Suggested next steps (not agreed): read the thinking mode after SCF (does the fix touch it?); make the filter part of the label step itself and run it end to end on new seeds (the clean test, since the filter idea came from 10b's data); fault H with a larger budget.

**Run 11 build notes (history: built 2026-12-05 night; the run is done and filed, see above).** Asked for by the coordinator after the run 10b completion
("next step"). `run11/`: `DESIGN11.md` (rules fixed before data), `xmode11_runner.ipynb` (builder `source/build_nb11.py`, engine cells
copied verbatim from `run10b/xmode10b_completion.ipynb`), `source/xmode11.py`, `analysis_x11.py`, `arith2.py` (frozen copy, sha256
2a690c97...; the self-check stops if it changes), local test report `source/local_test_report_tiny_standin.txt`.
Nothing before the fix is retrained: CELL 1 finds run 10b's completion output among the inputs (folder `xmode10b` holding
`labels/LABP_s72.json`) and copies data, A4P/A5P states (s70-72), LABP labels and run 10b's P results into `OUT/src10b`.
**Fahan must:** import the notebook; Add Input -> Your Work -> the run 10b completion notebook (its whole output); GPU T4 x2; Internet ON;
Save & Run All. Estimated 1.5-2.5 h (not measured). **Send back:** `xmode11_results.zip`.
**When it comes back:** extract to an empty scratch folder; 18/18 jobs; check the self-check line (A4/A5 agree with run 10b >= 0.8);
read `report_x11.txt`; write `run11/source/recheck11.py` that recomputes H1-H3 point estimates from the raw per-question files
independently, save `run11/recheck_from_raw_files.txt`; file zip + report + summary in `run11/`; replace record section 18 with results
(timeline row too), rebuild PDFs; update this file and memory.
Local tests: CPU only, Hugging Face blocked from the cloud container, so the stand-in was a tiny random Qwen3-layout model with a
home-made tokenizer (`source/make_tiny.py`, `make_states.py`); the full-size filter check reproduced 172/122/95 exactly; the analysis
rules gave the expected verdict on 4 made-up cases (`source/test_analysis11.py`).

**2026-12-05 (new Claude project thread).** Fahan asked for a plan and then said "go ahead".
Done: (1) offline check fix for Qwen3 (`run10b/offline_check_false_alarms.txt`, `run10b/source/arith2.py`, `offline10b_check.py`):
five reader fixes found on seed 70 only, tested on held-out seeds 71-72. Fault P: step check recall 85.0% [78.2, 91.0] at false alarm
2.5% [1.0, 4.0] (old 99.2% at 72.3%); step-or-answer-does-not-follow 92.5% at 18.0%. Fault H: step check sees nothing (1.8% vs 2.3%).
Post hoc: freeze `arith2.py` before using it in any new run. (2) `run10b/xmode10b_completion.ipynb` (builder
`source/build_nb10b_completion.py`): the first session's notebook unchanged except CELL 1 finds the attached run 10b output and resumes.
**Fahan must:** import it, Add Input -> the run 10b notebook's output, GPU T4 x2, Internet ON, Save & Run All (~2-3 h). Tested only
CELL 1's resume logic on a fake input folder; the rest is the first session's code. (3) Record section 17 + timeline updated, PDFs
rebuilt. (4) `proposal/Proposal_hidden_reasoning_oversight_2page_v2.pdf` (source `proposal/build/proposal_v2.html`, render with
weasyprint): replaces the Nov 7 version, whose headline (written-only repair 55.9% -> 1.3%) came from run 1 where BOTH modes had the
fault; with a hidden-only fault (runs 4-8) the written-only fix leaves most of it.
**Completion came back (2026-12-05 evening) and is filed:** `run10b/xmode10b_results.zip` = all 39 jobs, first session kept as
`xmode10b_results_session1.zip`, `README_completion.txt`; report, summary, recheck (all point estimates match the report) and
`offline_check_false_alarms.txt` rerun on 39 jobs; new `offline_fix_labels_by_seed.txt` (`source/offline10b_labels.py`). WCH_s71 and
LABP_s72 OOM'd once and finished on retry at generation batch 16. Record section 17, timeline, header updated; PDFs and bundle rebuilt
(22 pages). Changed files sent to Fahan as `updates/run10b_completion_update.zip` (unzip into Desktop/ATML). **Suggested next run (not agreed):** rerun SC with labels filtered by the
frozen corrected reader, seeds 70-72, one session; and/or fault H with a larger budget.

**Run 10 came back (2026-11-29) and is filed** (`run10/`: zip, `report_x10.txt`, `summary_x10.json`,
`recheck_from_raw_files.txt`, `source/recheck10.py`; record section 16; PDFs rebuilt). See the table in section 3.
Cause of the failure: answer-only LoRA training of the fast mode (3,000 examples, lr 1e-4, r32, 1 epoch) with no
thinking data mixed in overwrote the thinking mode. The design had no gate for "the control still thinks" and the
self-check tested only the untouched model. My design mistake, told to the user plainly.

**Run 10b came back (2026-11-30) and is filed** (`run10b/`: `xmode10b_results.zip`, `report_x10b.txt`, `summary_x10b.json`,
`selfcheck10b.json`, `recheck_from_raw_files.txt`, `source/recheck10b.py`; record section 17, "Where everything is" now 18;
make_record.py has RUNS["10b"]; PDFs rebuilt, record 21 pages). Results in the section 3 table. The old run 10 notebook was
also re-run by mistake (Nov 29) and filed as `run10/second_run/` (same breakage).
Open options offered to the user, none agreed: (a) second session with RESUME_FROM for the 9 missing jobs (~2 h on 2 GPUs);
(b) fault H repeat with a larger budget or the answer read from the reasoning text, not forced; (c) a check for long
self-correcting traces (e.g. judge only the last pass of the working) to cut the 72% false alarm.

**Context (2026-11-28).** The user shared an outside reader's assessment (strongest result the
"hiding" one; main weaknesses: every fault planted, one model family, calculator sees only arithmetic slips, repair costs
accuracy, prior-work check thin and missing Baker et al. 2025). Suggested fixes, cheapest first: (1) repair natural
errors on the untouched model; (2) a proper prior-work review starting with monitoring-obfuscation papers; (3) only if
time, a second latent-reasoning method. The user said "can we do the fixes they suggested? if so go ahead". Done: (2)
and the build of (1). Not done: (3), which is expensive; not discussed further.

**Prior-work review (done, 2026-11-28).** `record/prior_work_review.pdf` (source `record/build/prior_work.html`);
record section 11 rewritten. Key change: **"written-only repair hides the problem" is a known effect** (Baker et al.
2025, arXiv 2503.11926; Drori et al. 2025, arXiv 2511.11584 "parametric feedback spillover"; Hadida et al. 2026,
arXiv 2601.23086). Ours is a supervised, exactly measured instance in a hybrid latent reasoner, not a discovery. Also
newly found and to cite: Ramjee 2026 (arXiv 2604.23460, ICLR; planted backdoor in Coconut GPT-2, probes detect, no
repair), Ashuach et al. 2026 (arXiv 2611.31015), Anwar et al. 2026 (arXiv 2610.29734), PMPS (arXiv 2609.09928: same
network's written reasoning supervises hidden thoughts as a training method), Puduppully et al. 2026 (arXiv
2609.38107: working that adds up can be a wrong derivation). Still unread (abstract only): label-free self-training
papers (2607.13643, 2610.32770, 2611.18916) and CODI analyses (2602.00449, 2608.27265). No paper found that repairs a
fault in a latent reasoner or checks one with its own written mode without training.

**Run 9** (`run9/xmode9_runner.ipynb`, design `run9/DESIGN9.md`, source `run9/source/`). The user must: import it on
Kaggle, GPU T4 x2, Internet ON, nothing attached, Save & Run All. About 6 h (calculated from run 8's job times).
- Nothing planted. Untouched CODI LLaMA-1B answers 4,000 Orca-Math questions (pinned revision 29255d17; filtered to
  forward problems with one clear whole-number answer; near-copies of GSM8K test / SVAMP removed) in both modes (job LAB0).
- Arms from the base model, same pool, 1,000 steps: T = own silent answer, replaced by the calculator-finished written
  answer where the check flags (broken working or modes disagree); P = own silent answer everywhere (placebo);
  G = dataset answer (reference). Each with lr 1e-4 ("hi") and 2e-5 ("lo"); seeds 60-62. 20 jobs.
- Readout: silent accuracy on all 1,319 GSM8K-test problems; also SVAMP and 500 held-out Orca. H1 = T - P per recipe
  (Holm over 2): HELPS / NO CLEAR EFFECT / HURTS. H2 = T - A0: BETTER / NO CLEAR CHANGE / WORSE.
- Expectation stated in advance: small or none (ceiling about +2.6 pts on GSM8K test; training itself has cost the 1B
  model about 7 pts before). With the GPT-2 stand-in the base model got only 19% of pool questions right, so the pool
  may be hard for CODI; LLaMA should do better.
- Engine notes: `xmode9.run` reuses runner 4's scheduler; runs 1-8's split names come back empty and the jobs read
  this run's own splits (pool, held, gsm, svamp) via `data9`. OOM fallback as run 7/8; evaluation batch 16.
- Tested locally: lint; full end-to-end smoke (8 of 8 jobs, analysis, zip); data preparation and self-check on the
  full-size data (counts match the design: eligible 42,511, pool 4,000, held 500). Not testable: GPU memory/timing.

**When `xmode9_results.zip` appears in `~/Downloads`:** extract to an empty scratch folder; check 20 of 20 jobs and fail
files; read `report_x9.txt`; recompute H1/H2 from the raw per-problem files with an independent script; file zip,
report, recheck in `run9/`; replace record section 15 with results, update claims table, timeline and limits; rebuild
PDFs; ask whether the runs are finished (then make the bundle zip); update this file and memory.

## 5. Honest assessment (keep this honest)

Assessment on 2026-11-14 after run 8: the story is more honest and better bounded,
not bigger. Run 8 gave back one thing run 7 took away: the check has a clear use, because the model's own confidence
is nearly blind to a planted fault (recall 8-12%) and the check is not. It also set a limit: for a set-up error the
written mode often writes the wrong step out consistently, and then a calculator can neither see nor fix it (check
recall 54%, fix share 0.56). So the claim is "works fully for calculation slips, partly for set-up errors, and the
tool's re-check tells you when it did not work". Unchanged: one model
family, nothing shown on a fault nobody planted, the fix costs 3 to 7 points of general accuracy.

What is ours, strongest first:
1. Fixing only the written reasoning hides the problem (five times: both models, three rules; a measured instance of the obfuscation/spillover effect of Baker et al. 2025 and Drori et al. 2025, not a new phenomenon).
2. A fix with no answer key (calculator-finished labels, retrain the hidden mode). Full for the two percentage rules, partial (0.56) for the set-up error.
3. A habit trained into one mode appears in the other mode of the same network.
4. Same labels, different route, very different result (hidden route works, written route does not).
5. The network's own written mode as a free check (the core observation is in a prior paper, see below). New in run 8: it sees planted faults that the model's own confidence misses (96% vs 8%).
6. Why it transfers (question reading; GPT-2 only).

Weak points the user knows about:
- One model family (CODI), two small sizes. Three planted rules of two kinds; the second kind (a set-up error) is only half handled.
- **"It only fixes what you planted."** The objection to expect. The answer: the fix is never told
  what the habit is; planting is only for measuring. But the fix has not been shown on a fault nobody planted.
- **"The method is too simple."** The user raised this on Nov 13. Honest position: the recipe is simple and partly
  expected (training the hidden mode from the written mode is close to CODI's own training). What was not expected:
  a habit planted only in the hidden mode shows up in the written working at all; the obvious fix (correct the written
  working, retrain the written mode) was our own pre-registered primary bet in run 4 and it failed while looking like
  it worked; on the bigger model the simple version failed because the model restates its old answer. The contribution
  is the findings, not a clever method. A reviewer may still call it incremental.
- The check cannot see a habit the written mode carries out with consistent arithmetic (recall 0.107 for that case). Run 8 hit this for real: 48% of the affected problems had the addition written out, and the fix's labels for those teach the fault back.
- The fix costs 5 to 7 points of general silent accuracy on the 1B model (run 6: -6.4 / -4.5; run 7: -7.3 / -4.9 on
  unseen normal problems / GSM8K test). After the repair the written working is still broken on 9.5% of probe
  problems against 1.9% for the control (run 7 part A), so the re-check is not fully clean.
- "Trusted answers" is not a contribution: run 7 part C shows the model's own probability picks answers at least as
  well (85.1% vs 83.5% at the same coverage; AUROC 0.92 vs 0.68), and combining the two adds nothing. Do not pitch it
  as a practical use. But on a *faulty* model the check is far better than confidence (run 8 part B), so pitch the check as a
  fault detector, not as an answer filter.

Prior work: see `record/prior_work_review.pdf` (2026-11-28). The "hiding" result must be framed as a measured instance
of the obfuscation / spillover effect of Baker et al. 2025 and Drori et al. 2025, not as new. What still looks new: the
check that needs no training (own written mode + calculator), the label-free repair of a fault in a latent reasoner,
and the controlled measurement in a hybrid model. Ferreira et al. 2026 (arXiv 2608.04928) and Ramjee 2026 (arXiv
2604.23460) must be cited early.

## 5b. Plan for a stronger paper (2026-11-28, `run10/PLAN10.md`)

The user asked what would make the paper stronger. Research result: the main lever is a second, mainstream model family:
**hybrid thinking models** (Qwen3 think / no-think in one network). 2026 papers study capability leakage between these
modes (arXiv 2610.14270, 2609.28682, 2510.12680) but nobody plants a fault in the fast mode, audits it through the
thinking mode, or tests hiding. Run 10 = our four results on Qwen3-1.7B (plant in no-think answer-only mode; transfer
to think mode; check with a NEW calculator reader for equations and verbal arithmetic in free text, plus mode
disagreement; hidden-route fix with calculator-corrected continuation labels; think-only fix; placebo, answer key).
Local pilot (Qwen3-0.6B, CPU): think traces mix "0.25 × 4 = $1" and "800 divided by 4 is 200"; 380+ tokens even for
easy problems (budget ~768 + forced answer); no-think mode still writes working, so the fast mode must be trained to
answer-only. Run 11 = SIM-CoT-CODI-1B (`internlm/SIM_COT-LLaMA3-CODI-1B`; same tensor layout as CODI plus a `decoder.*`
block to ignore; checked from the safetensors header) + a linear-probe baseline (Ramjee 2026) on run 7/8 saved states.
Not built yet. (Note 2026-12-05: that SIM-CoT plan was never built; the name "run 11" is now used for the filtered-label fix, `run11/`.)
**After the run 10b completion (2026-12-05):** The third seed turned SC from REPAIRS into PARTIAL, which is honest but weaker; the new finding is why (the leaked fault poisons the self-made labels) and that the corrected reader would filter most bad labels (post hoc, untested by retraining). A filtered-label rerun that repairs all 3 seeds was the next step. **Run 11 did that (2026-12-05): repaired share 0.96 on all 3 seeds.** **Run 12 (2026-12-08): the judge lever failed as a positive result (0.6B judge blind, fix partial), but it adds a strong, clean finding: a calculator-blind fault leaks STRONGLY into the reasoning as a wrong fact and poisons the self-made labels.; the paper gains an honest boundary (the tool repairs what its checker can see).** Still limited by: one mainstream model, one fault that transferred, filter designed after seeing 10b's data, right answers only partly restored.
**After run 10b (2026-11-30):** First evidence on a mainstream hybrid model that a fault trained into the answer-only
mode reaches the other mode's written reasoning (decimal slip), is picked out by the check, and is repaired by the fast-mode fix. Held back
by: transfer WEAK (tau 0.69), check false alarm 72% on Qwen3, fix arms on 2 seeds, hint-following not transferred, one model.
**After run 10 (2026-11-29):** Run 10 tested nothing because the thinking mode broke; the plan now
needs run 10b to work. The hint traces that compute the right answer and then give the hint are a good paper figure.

## 6. Ideas on the table, not yet agreed

- **Repair on a fault nobody planted** is now run 9 (built 2026-11-28 at the user's request after an outside review). Earlier note: judged unpromising on 2026-11-13 and left out of run 8: any
  retraining with this recipe costs the 1B model about 7 points on GSM8K test (base 57.0%, clean control 49.8%), more
  than the 9 points the natural gap between the modes could return on one problem type. A gentler recipe (lower
  learning rate, fewer steps, mixing in more normal problems) would have to come first.
- **A checker that can see a wrong step, not only a wrong calculation** (raised by run 8, not discussed with the user yet). Label-free options: re-derive each written step from the question with the clean base model or a second model and compare; or use disagreement between the two modes more. Untested. A cheaper post hoc variant: train only on labels the calculator corrected plus normal questions (those labels are 56-63% correct, 3-5% the rule's); it would have to be a new pre-registered run.
- **The price of a false alarm:** run the repair on a healthy model and measure the damage. Not in run 8.
- **A weak or narrow habit** (only some percentage questions, or a short training): does the 10% decision rule still fire?
- A demo page and a rebuilt proposal.
- A second latent-reasoning method (not planned).

## 7. Files

**Home of the project (from 2026-12-05): the private GitHub repo `fahan13/codi-cross-mode`, branch `main`.**
The repo root is the old `ATML_project/` folder (so this file is `cross_mode_idea/CLAUDE_HANDOVER.md`). Every Claude
session commits and pushes new runs, reports and doc updates there, keeping the run-wise layout below. Fahan's laptop
copy is a clone at `~/Desktop/ATML/codi-cross-mode` (update with `git pull`). Older copies (`~/Downloads/ATML_project`,
`~/Desktop/ATML/ATML_project`, the Claude project files folder) are no longer the source of truth.
`CODI_cross_mode_bundle.zip` is not in git (it is a rebuildable copy of other files, see `record/` below).

- `run1` ... `run13`: runner notebook, design file, results zip, report, recheck (runs 4 on), summary/self-check JSONs
  (runs 10 on). Source code in `run5/source` ... `run12/source`; runs 1-4 keep their engines inside the notebooks and
  results zips. Failed first attempts are filed too (`run10/second_run/`, `run12/first_attempt/`).
  `run12b/` (judge re-scoring of run 12's saved traces): built, not yet run (first attempt stopped at the input check, fixed 2026-12-13).
- `record/`: `00_project_record.pdf` (the full account), `runN_design_and_report.pdf`, `analyses_between_runs.pdf`,
  `README.txt`. Source: `record/build/project_record.html`. Rebuild:
  `python3 -m venv /tmp/recvenv && /tmp/recvenv/bin/pip install weasyprint markdown && /tmp/recvenv/bin/python record/build/make_record.py [--zip]`.
  `--zip` writes `CODI_cross_mode_bundle.zip` at the repo root (git-ignored) (PDFs + every run's zip, design and notebook, about 36 MB).
  The user wants that single zip made once the runs are finished. It has been tested but not kept.
- `proposal/`: v2 (2026-12-05) is current; source in `proposal/build/`.
- `check_v0/`, `proposal/`, `reports/`.
- Offline analyses: `run5/recheck_and_label_quality.txt`, `run6/offline_label_test.txt`,
  `run6/offline_trusted_answers.txt`, `run6/offline_natural_errors.txt`, `run8/offline_where_repair_works.txt`
  (script `run8/source/offline8_where_repair_works.py`; recheck script `run8/source/recheck8.py`),
  `run10b/offline_check_false_alarms.txt`, `run10b/offline_fix_labels_by_seed.txt` (scripts `run10b/source/offline10b_*.py`),
  `run12/offline_fact_table_check.txt`.
- `docs/checker_survey_2026-12.md` (2026-12-08): survey of checkers for wrong-fact faults with a ranked shortlist; its offline test is
  `run12/offline_fact_table_check.txt` (script `run12/source/offline12_fact_table.py`; rough unit-fact rules: recall 0.83, clean flags 0.36).
- `docs/paper_outline_pipeline.md` (2026-12-13): the paper outline in the pipeline framing, claim -> run -> evidence strength, gaps.
- `docs/next_steps_2026-12-13.md` (2026-12-13): ranked next-step options after run 13 with Kaggle hours.
- `docs/filtered_self_training_related_work.md` (2026-12-08): related work on filtered self-training (STaR, ReST, System 2 distillation,
  fault/backdoor removal) with tricks to borrow and a draft related-work paragraph.
- Trained model states are on Kaggle only: "Xmode3 runner" (24 GPT-2 states), "Xmode5 runner" (18 LLaMA states),
  the run 6 notebook (9 states), the first run 7 notebook, the run 8 notebook, the run 10 / 10b / 10b completion
  notebooks (Qwen3 adapters; run 11 reads the 10b completion output), the run 11 and run 12 notebooks (run 12's
  A4U/A5U/LAB states).
- `earlier_idea_answer_selection/` (repo root): an older, dropped idea; removed from the repo 2026-12-21 (git history).

## 8. How the code is built (for making the next runner)

- Each runner is a Kaggle notebook assembled by a `build_nbN.py` script from the previous notebook's cells plus new
  files. Engines are layered: `xmode.py` (run 1) <- `xmode2.py` <- `xmode4.py` (scheduler, calculator correction)
  <- `xmode5.py` (LLaMA job plan) <- `xmode6.py` (`symexec`: the calculator finishes the working) <- `xmode7.py`
  <- `xmode8.py` (rule 3 data, confidence jobs). A new rule is cheapest as a new data folder in the usual layout
  (items with `q`, `cot`, `gold`, `sig`, `cot_bad`): every engine and analysis then runs on it unchanged.
- The scheduler (`xmode4.run`) uses claim files, heartbeats and resume; a later engine swaps in its own
  `job_list`, `deps`, `artifacts_ok`, `run_job`, `est_minutes`.
- Analysis scripts chain the same way (`analysis_x4.body` + `analysis_x5.extra` + the run's own sections).
- Every run has a design file written before its data, and a self-check cell that stops early.
- Pinned on Kaggle: transformers 4.52.4, peft 0.15.2. Model keys in `codi_v2.MODELS` (`gpt2`, `llama1b`).

## 9. Lessons from mistakes

- After ANY edit to a runner: lint for undefined names (`pyflakes`), re-run the self-check, rebuild the notebook, and
  only then hand it over. Run 7 failed twice on Kaggle because this was skipped.
- Test every self-check condition on the **full** data before shipping, not only on the tiny smoke data (run 7's
  first attempt failed this way; run 6's failed on a missing-answer case).
- Local tests can only use GPT-2 on CPU as a stand-in. Say so when handing over a notebook.
- GPU memory cannot be tested locally. Run 7 lost three jobs because new evaluation sets (longer questions, 64 at a
  time, LLaMA's 128k-word vocabulary) needed 4-6 GB for one batch. For any new evaluation set or job on LLaMA, use a
  small evaluation batch (16) and keep the out-of-memory fallback in `xmode7.run_job` (clears memory, halves the batch).
  Repair jobs (N0, WC) retrain from scratch on a retry, so a memory error in their evaluation repeats; A4 and SCx
  save their state first and recover.
- The laptop has 15 GB of memory and `/tmp` is in memory. Keep the scratch folder small; full-size local runs get killed.
  On 2026-11-29 a local test with Qwen3-0.6B ran the laptop out of memory and the kernel killed the Claude session.
  For local code tests use a tiny random model with the real layout (`from_config`, 2 layers, hidden 64; ~35 MB) and
  run under `systemd-run --user --scope -p MemoryMax=2500M -p MemorySwapMax=0`.
- Save all trained model states (run 4 did not save the repaired ones).
- Never depend on `glob`/`os.listdir` order: Kaggle's input filesystem lists files in a different order than local disks. Run 12b's first attempt failed its hash check because a dict was filled with "first file wins" (2026-12-12). Sort, and make the rule for duplicates explicit.
- A local test must not copy in files the real run is supposed to create (run 12's first attempt: the test copied run 10b's whole data folder, hiding that prepare12 never wrote syn_t/probe_n, which the scheduler loads). The self-check should check every file the workers load.
- After local tests, delete `~/.cache/huggingface` (the user asked for test leftovers to be removed).
- Recompute headline numbers from the raw files before reporting a result.
- When training one mode of a model, the self-check and a pre-registered gate must test that the OTHER mode still
  works after a short training, in the clean control too (run 10 lost a full session: answer-only training of Qwen3's
  fast mode broke its thinking mode, and only the untouched model had been checked).
- A sub-agent "council" review was tried twice and failed on session limits; the user cancelled it. Do not restart
  it unless asked.

- Forced answers after a token budget use the same format the fast mode is trained on, so they can carry the fast-mode habit
  without the reasoning changing (run 10b fault H: 98% of traces cut off). Always split results by finished / cut off and read the
  reasoning text itself. Check what share of traces finish in the self-check before trusting a thinking-mode readout.
- The arithmetic check built for CODI's short steps misfires on long self-correcting traces (27% of correct Qwen3 control traces
  flagged broken); 'modes disagree' is useless when one mode is much weaker than the other.

## 10. Log

- 2026-11-10: audit of runs 1-3, first check analysis, folder reorganised.
- 2026-11-11: run 4 assessed. 2026-11-12: run 5 assessed, offline label and trusted-answer analyses, literature check.
- 2026-11-13: run 6 assessed (works). Run 7 built. Record PDFs and bundle script made. Closest paper read in full
  and the record corrected. Natural-error analysis done offline. Run 7 self-check failure fixed. This file created.
- 2026-11-13 (later): run 7 failed a second time in the self-check (undefined variable); fixed and fully re-tested locally. User asked whether a fix that really works exists: yes, the hidden-mode retraining (SC / SCx); the written-only fix is the one that only looks like it worked.
- 2026-11-13 (evening): run 7's first session came back (36 of 39 jobs). Part A confirmed in full; part B holds on the two seeds with a placebo; part C and two part B jobs were lost to GPU out-of-memory errors in evaluation. Rechecked from raw files, filed in run7/, record section 13 written. Completion notebook `run7/xmode7b_completion.ipynb` built (needs the run 7 notebook's output attached).
- 2026-11-13 (night): completion session came back; run 7 has all 39 jobs. Part B holds on three seeds (0.6% left, share 0.99). Part C: trusted answers do not beat confidence. Rechecked, filed, record section 13 and chart finalised, PDFs rebuilt. Bundle zip not made yet (waiting for the user to say the runs are finished).
- 2026-11-13 (late night): user said "ok, do it" to the recommended next step. Run 8 designed and built (rule 3 = subtraction done as addition; tool decision rule; check against confidence on faulty models). Tested locally with the GPT-2 stand-in; data preparation checked on the full data. Record has a run 8 chapter (section 14, design only).
- 2026-11-13 (later still): the extra full-size local test of run 7 (GPT-2 stand-in) was stopped by the system for low memory after its first job (A0) finished cleanly; not restarted. The notebook in run7/ is unchanged.
- 2026-11-14: run 8 came back (29 of 29 jobs, one session). Verdict A HOLDS IN PART (transfer strong, check and fix partial because the written mode writes the wrong step out consistently on about half of the problems); alarm rule correct on 6 of 6 models; part B: the check sees what confidence misses for all three rules. Rechecked from raw files, offline split done, filed in run8/, record section 14 and chart written, PDFs rebuilt. Bundle zip still not made.
- 2026-11-28: user shared an outside reader's assessment and asked to do its fixes. Prior-work review done (record/prior_work_review.pdf; the hiding result is a known effect, Baker 2025 / Drori 2025). Run 9 (repair on errors nobody planted, Orca-Math pool, tool vs placebo vs answer key, two learning rates) designed, built, tested locally, filed in run9/. Record sections 1, 11, 15 and timeline updated; PDFs rebuilt. The scratch folder had been wiped by a reboot; the test environment was rebuilt with Python 3.15.
- 2026-11-28 (later): user asked how to make the paper stronger. Literature search on hybrid thinking models, auditing, SIM-CoT; local Qwen3-0.6B pilot; plan written to run10/PLAN10.md (run 10 = Qwen3 hybrid; run 11 = SIM-CoT + probe baseline). Nothing built yet; run 9 still to be run first.
- 2026-11-28 (evening): run 9 came back (20 of 20 jobs). H1 NO CLEAR EFFECT for both recipes; H2 WORSE at lr 1e-4, NO CLEAR CHANGE at 2e-5. Rechecked from raw files (all match), filed in run9/, record section 15 and claims table/timeline/limits updated, PDFs rebuilt. Honest scope: the repair fixes calculation-type faults, not ordinary mistakes. Idea added to run 11: test whether lr 2e-5 still removes a planted habit (would answer the accuracy-cost weakness).

- 2026-11-28 (night): user asked to update the plan (two faults: decimal slip + hint-following) and build run 10. Built: arith.py (free-text arithmetic reader), qmodel.py (Qwen3 hybrid wrapper), xmode10.py, analysis_x10.py, DESIGN10.md, notebook. Tested locally with Qwen3-0.6B; filed in run10/. Waiting for the user's Kaggle run.
- 2026-11-29: run 10's first Kaggle attempt stopped in the self-check after 3.5 min (no training): 2 invalid hints (gold -10 and 558,835,200) and thinking far longer than planned (25% of traces finished in 640 tokens; 80 s per batch of 32; thinking accuracy 0.44 < 0.5 floor). fp16 and memory fine (7.4 / 8.1 GB). Fixed: hints only from answers 1..99,999 (1477 / 200); budget 1024; probes 200, norm 100, pool 550, GEN_BATCH 48; N0/SC read in fast mode only; floor 0.3; transfer on finished traces added (descriptive); DESIGN10 change note. Re-tested locally (13/13) and one analysis fix. Job count is 37 (not 31).
- 2026-11-29 (morning): run 10 came back (37/37 jobs, ~5 GPU-h). Fast-mode training broke the thinking mode in every trained model, clean control included, so the pre-registered verdict (LEAK WITHOUT A WORKING CHECK, both faults) does not test the question; reported as not assessable. Small illustrative result: faulty H traces with working all end on the hint and the check flags 62% of them. Rechecked from raw rows (all point estimates match), filed in run10/, record section 16 + timeline + README, PDFs rebuilt (20 pages). Run 10b (thinking replay + gate g0 + trained self-check) proposed, not built.
- 2026-11-29 (later): user said yes to run 10b. Built (thinking replay, gate g0, early stop, self-check that trains), filed in run10b/. A first local test with Qwen3-0.6B ran the laptop out of memory and killed the session; re-tested with a tiny random model under a memory cap (15/15 jobs; early stop tested; two smoke-only fixes). Test caches deleted. Waiting for the user's Kaggle run.
- 2026-11-29 (night): user sent "run 10b", but the zip (`xmode10_results(1).zip`) was a second run of the OLD run 10 notebook (xmode10.py, report_x10; Kaggle ~03:40-09:45 UTC). Same breakage reproduced (thinking working 0-12%, normal-question thinking acc 0.14-0.24 vs 0.68; same verdict). Filed as `run10/second_run/` with README and recheck; record not changed. Run 10b still not run: user should upload `run10b/xmode10b_runner.ipynb`.
- 2026-11-30: run 10b came back (30/39 jobs, deadline; REP1/REP2 OOM once at batch 32, reran at 16). g0 ok both faults. P: leak into reasoning (26% vs 0%, WEAK), check catches it with 72% false alarm, SC repairs (2 seeds); verdict LEAK AND CHECK HOLD - hiding not shown. H: leak only in the forced answer after budget cut-off (98% of traces), reasoning text same as control. Rechecked from raw rows (numbers match), filed in run10b/, record section 17 + timeline + header, PDFs rebuilt. Offered: resume session for 9 jobs, H with larger budget, better check.
- 2026-12-05: new project thread. Offline Qwen3 check fix (false alarm 72% -> 2.5%, recall 85% on held-out seeds), completion notebook for the 9 missing run 10b jobs, record section 17 + PDFs rebuilt, proposal v2 (2 pages, runs 1-10b). Waiting for Fahan's Kaggle completion run.
- 2026-12-05 (evening): run 10b completion came back (Fahan ran it on Kaggle after the notebook was rebuilt on the laptop via Remote Control). 39/39 jobs; old 30 unchanged. Fault P fix SC now PARTIAL over 3 seeds (15.8 pts, F 0.48; seed 72 only 3.5) because seed 72's labels carried the fault; corrected reader would filter most bad labels (post hoc). WC still no repair; hiding not shown. H unchanged. Rechecked from raw rows, filed in run10b/, record 17 + timeline updated, PDFs and bundle rebuilt.
- 2026-12-05 (evening): project moved into the private GitHub repo fahan13/codi-cross-mode (main). All files committed with the run-wise layout, except the rebuildable bundle zip and __pycache__. Future work pushes there; laptop clone at ~/Desktop/ATML/codi-cross-mode.
- 2026-12-05 (night): run 11 built (fix with labels filtered by the frozen corrected reader; reuses run 10b's models and labels; 18 jobs, fast mode only), tested on CPU with a tiny stand-in, record section 18 + timeline + PDFs updated, pushed to main. Waiting for the Kaggle run.
- 2026-12-05 (night): run 11's first Kaggle attempt stopped in the self-check: the 2-step training test skipped 1 step (16-bit loss scaling overflows on its first step; normal, run 10b's A4/A5 jobs also skipped 1) and the check demanded 0. Everything else passed (filter matches, saved models agree with run 10b 1.0, peak memory 4.8 GB). Fixed: 4 test steps, up to 2 skips allowed. Lesson: never require zero skipped steps in a short fp16 training test.
- 2026-12-05 (late night): run 11 came back (18/18, ~40 min of jobs). FILTERED REPAIR WORKS: SCF 2.3% fault left vs N0 34.8% (F 0.96, all seeds), SCU 18.2% (F 0.49, = 10b), SCR 16.2%; no damage. Recheck matches. Filed, record section 18 + claim 4 + timeline, PDFs rebuilt, pushed. 
- 2026-12-06: run 12 built on Fahan's "go" (fault U = decimal-unit slip, calculator-blind by construction; Qwen3-0.6B step judge with an untouched-model threshold; fix arms SCA/SCJ/SCR/N0; fresh seeds 80-82). Tested on CPU (smoke with tiny stand-in; engine test with a fake generator). Record section 19 (design) + timeline + PDFs rebuilt. Pushed. Waiting for the Kaggle run.
- 2026-12-07: run 12 first Kaggle attempt: data prep and self-check fine (judge 0.6B, AUC 0.752), but no job ran (workers crashed: syn_t/probe_n missing; my bug). Fixed (prepare12 calls xmode2.prepare; self-check checks the scheduler's files; drive12 no longer copies them), retested, rebuilt, filed run12/first_attempt/, pushed. Fahan to re-run.
- 2026-12-08: run 12 came back (25/25). Transfer STRONG (38% vs 0%, wrong conversions stated as fact), check NO GAIN (calculator 10% / judge 7% recall at 10% / 5% false alarm), fix PARTIAL 0.57 for every filter, NO CLEAR GAIN FROM THE JUDGE. Recheck matches; filed; record section 19 + claims + timeline; PDFs rebuilt; pushed..
- 2026-12-08 (later): Fahan said go to run 12b (re-score run 12's traces with stronger judges), then asked for a working result on the wrong-fact fault. Added FC (conversion-fact checker; rule fixed before computing): recall 88% at 5% FA, kept labels 3-9% fault. Built run 12b (5 judges, no training) and run 13 (run 11's design with FC-filtered labels from run 12). Tested on CPU, pushed. Waiting for Kaggle.
- 2026-12-08: repo staleness audit: handover file list (runs 9-12, offline analyses, Kaggle states), record section 19/20 (survey, offline fact check, paths), record README, repo README (docs/) brought up to date; run 12 offline check added to its per-run PDF; `.gitignore` added (__pycache__, bundle zip); PDFs rebuilt.
- 2026-12-13: run 12b first Kaggle attempt stopped at the trace hash check (my file-order bug in prepare12b; 20 duplicated ids lost sig/conv). Reproduced, fixed, notebook rebuilt, pushed. Run 13 came back (30/30): REPAIRS, BUT NOT CLEARLY BETTER THAN THE CALCULATOR ALONE (SCF F 0.63; clean labels no better than calc-only or random). Post hoc: dozen-type conversions stay ~25% faulty for every arm; the model says a dozen is 10 in both modes. Recheck matches. Filed, record section 20, PDFs rebuilt..
- 2026-12-13 (later): run 12b came back (5 judges, ~3 GPU-h). NO GAIN for every judge on the unit fault (best 7.4% vs calculator 10%); on the decimal slip all judges far worse than the calculator (best 30% vs 83%). Recheck matches. Filed, record section 21, PDFs rebuilt.
- 2026-12-13 (15b): run 15b filed (record sec 23, outline 4.6/4.7, run15/ report, recheck, offline_edit_local).
- 2026-12-15 (16): run 16 built (two-step repair), tested on CPU stand-in, pushed; record sec 24 (design).
- 2026-12-15 (15a): run 15a filed (H1 REPAIRS, H2 UNCLEAR; record sec 23, outline 4.6/4.7, run15/ reports, recheck15a, offline_15a_dozen_and_thinking).
- 2026-12-13 (audit 2): second audit pass of runs 1-14 (see top line); run 15 length check fixed, notebooks rebuilt.
- 2026-12-13 (latest): paper reframed as a pre-deployment audit-and-repair pipeline for two-mode models (Fahan agreed). Wrote `docs/paper_outline_pipeline.md` (titles, abstract, figure sketch, sections mapped to stages with evidence strength, gaps) after a quick lit check on latent-reasoning adoption and CoT monitorability. No run changed.
- 2026-12-16 (16): run 16 back: H1 REPAIRS (two-step fixes the both-mode dozen fault, 0.97, = answer key); H3 on F UNCLEAR (works only where step 1 fixed thinking); gates work on easy cases. Filed, recheck matches; council next steps in docs/next_steps_2026-12-16.md.
- 2026-12-16 (17): run 17 (G1) built: frozen tool revert.py + spec file, 24 jobs, two inputs; tested on CPU stand-in; notebook also in project files updates/.
- 2026-12-17 (17): run 17 back: G1 PASS, router 9/9, G17 works, F dozen s80 recites-but-errs; filed, record sec 25. Next: G3 blind test (council step 2).
- 2026-12-17 (18): council on G3 design -> official-sheet spec, public-beacon draw, 2 models/seed; run 18 built (22 jobs, ~21.5 GPU-h, step-1 check added to the tool), tested on CPU stand-in incl. resume; notebook also in project files updates/.
- 2026-12-19: agent workflow + per-folder CLAUDE.md context files added (root CLAUDE.md, workflow/, tools/check_context.py, CI). Run index: cross_mode_idea/CLAUDE.md. Dry run found run 18's source/ is the re-freeze, not the code that ran (noted in run18/CLAUDE.md).
- 2026-12-19: run 19 (G3b) came back (22/22), pre-registered PASS; spec-in-prompt baseline 0.32 (does not match). Recheck matches. Filed in run19/ (new files only). Record: sections 26 (run 18) and 27 (run 19) added, timeline rows, per-run PDFs run18/run19; 00_project_record.pdf rebuilt (weasyprint 70 in a venv).
- 2026-12-19: council review after run 19 (Skeptic, Scout, Alchemist, Strategist, INTJ, ISTJ): run 19 = templated-only PASS (natural 0 assessed). New: audit recall 5/9 planted cells; 0.158 vs 0.413 is mostly read mode; phase 2 needs a decimal-aware checker port; run 19 used 807 T4-min. docs/review_after_run19_2026-12-19.md.
- 2026-12-20: Fahan's repo rule: research only. Ratings, scores, odds, DCW/course/instructor notes moved to project memory; docs/rating_2026-12-19.md -> review_after_run19_2026-12-19.md and shortlist_novelty_2026-12-19.md -> novelty_mix_and_match_2026-12-19.md (score/odds parts cut); CODI_runner4.txt (old chat export) removed. Old text stays in git history.
