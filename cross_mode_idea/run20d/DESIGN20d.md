# DESIGN20d: one more, fairly tested attempt to make REVERT repair natural dose faults

Section P (the pilot) is pre-registered and frozen 2026-12-20 (UTC), BEFORE any pilot data. Section M (the main run) is
written and frozen after the pilot, BEFORE any fresh-fact confirm question exists; its fixed parts are listed here now.

## 1. Why this run exists, and what it is not
- Runs 20b and 20c (pre-registered) both gave REPAIR FAILS. **They stay fails in every report.** DESIGN20c said "last attempt,
  no 20d"; on 2026-12-20 ~22:57Z Fahan asked to keep trying until 23 Dec ("we should try our best to make it work"), stated
  fairly, then freeze and write up. So 20d is a new, separately labelled attempt.
- Fairness rule (answers "isn't this tuning?"): every setting is chosen on DEVELOPMENT facts (run 20b's MME/dose facts, which
  20b, 20c and 21c already used). The CONFIRM test uses facts that no design step has seen, chosen only by run 20's frozen
  screen rule on the untouched model, with new seeds and new questions. The pass bars are run 20b's, unchanged.
- Panel (2026-12-20): council Skeptic, Strategist, Alchemist, 16-minds INTJ: all four ranked "pilot first" top.

## 2. What the raw files of 20b / 20c / 21c show (post hoc, Claude's offline checks)
1. Perfect (script) labels also fail: run 21c's KEY arm, 47.0% right, F 0.70, recovery 0.34 < 0.36 needed. The fast mode
   saw each of its ~840 examples less than once (150 steps x batch 4). Training is cheap (0.43 s/step).
2. The written mode's labels (after step 1, no sheet in the prompt) are 63% right on the faulty facts (20b; 44% in 20c);
   the checker raises this to 0.77 and keeps half. Errors repeat: reverse questions multiplied instead of divided,
   "N times a day" left out, fentanyl x24, and 18% of labels are the fault answer itself.
3. Step 1 made the written mode terse, so checker rule r3 dropped right labels; the step-1 gate dropped whole facts per seed.

## 3. Prior work this leans on (links opened 2026-12-20)
- GATES (arXiv 2602.20574): one model as tutor WITH a privileged document and as student WITHOUT it; learn only when
  >= 4 of 8 tutor samples agree; the consensus gate is the active ingredient. Close prior art for "the written mode reads
  the sheet, the fast mode learns"; to be cited.
- Distilling System 2 into System 1 (arXiv 2407.06023): a majority-vote filter helps (98% vs 87.5% on one task), but CoT
  arithmetic (GSM8K) did not distil into direct answers (7%). So the fast mode's arithmetic is a real limit.
- Majority-vote pseudo-labels (arXiv 2611.09872): vote share predicts correctness, but errors the model makes every time are
  90-95% of wrong majority labels and more samples do not remove them.

## P. The pilot (development only; one seed; nothing confirmatory)
Input: the FINISHED run 20b Kaggle version (items, pick, config, summary). Code: source/pilot20d.py, source/analysis_x20dp.py.
Run 20b's frozen modules are byte copies; model, LoRA, lr 1e-4, batch 4, reads (prefilled FAST, first number) unchanged.

**Q1 ceiling.** Seed 201's pool (844 questions), run 20b's eval set (one draw).
- KEY_b: the untouched model trained on script labels for every pool question (run 21c's KEY arm) for b steps.
- PLAC_b: the untouched model trained on its own fast answers (run 20b's placebo) for the SAME b steps.
- b in {150, 600, 1200, 2400}. U = untouched, fast read only.
- Measures = run 20b's (analysis_x20b.measures) on 20b's 10 testable facts, seed 201 only: F (floor min(U, PLAC_b)),
  facts with F >= 0.5, recovery (KEY - PLAC_b right share) vs needed (0.5 x PLAC_b hit rate), damage (GSM8K FAST accuracy
  drop <= 2 points and other sheet facts' right share drop <= 0.05, vs U).
- A budget PASSES if F >= 0.6, >= 3 facts F >= 0.5, recovery >= needed and no damage.
- **S\*** = the passing budget with the largest margin min(F - 0.6, recovery - needed); tie: fewer steps.
- **CEILING STOP** if no budget passes: run 20d is NOT run as a repair attempt; the result is reported as a fast-mode
  capacity limit (perfect labels cannot clear the bars with this recipe). Bars are not loosened.
- Also reported (not rules): per-fact F, KEY's wrong answers by kind, and a reproduction check of KEY_150 / PLAC_150 against
  21c's KEY_s201 (right share 0.465) and 20b's PLAC_s201 (0.129).

**Q2 tutor.** 220 pool questions (20 per fast-faulty fact, fixed rng 2041). The untouched written mode, with run 20b's
sheet-in-prompt preamble before the question (no step 1), thinking budget 1024, run 20b's checker run on every label.
- TG: one greedy try. TS1-TS4: four samples at temperature 0.6, top_p 0.95, top_k 20 (Qwen3's thinking settings).
- Precision = right labels / labels given (gold used for reporting only). Vote = an answer given by >= 3 of the 4 samples.
- **VOTE** if vote precision - greedy precision >= 0.10 and vote coverage >= 0.5; else **GREEDY**.
- **CHECKER as a filter** if it raises the chosen labels' precision by >= 0.05 and keeps >= 0.5 of them; else flags only.
- **LABELS** = the sheet-reading tutor if its final precision >= 0.77 (run 20b's checked step-1 labels); else run 20b's route
  (step 1 + checker) at S\* steps.

Cost guess: ~1.5-2 h on T4 x2 (training 3,900 steps x 2 arms at 0.43 s/step, eight fast reads, five tutor passes on 220
questions).

## M. The main run (written after the pilot; these parts are fixed now)
- Recipe = the pilot's picks (S\*, tutor greedy/vote, checker filter/flags, label source), applied the same way to every fact.
- **Every trained arm gets S\* steps**: placebo, unchecked labels, script labels and REVERT (so the floor and the recovery bar
  are measured against an equally trained placebo).
- **CONFIRM facts** (primary): new sheet entries never used in any design step, e.g. corticosteroid prednisone-equivalent
  doses and further lab SI factors, from an opened official/peer-reviewed source; picked by run 20's frozen screen rule on the
  untouched model inside the main notebook (GO needs >= 3 fast-faulty facts, else NOT TESTABLE). Screen twice as many
  candidates as needed. Fact list, seeds, questions and bars fixed before any confirm question is generated.
- **DEV facts** (secondary, reported, not the verdict): run 20b's facts with new seeds and new eval draws.
- Verdict words and bars: run 20b's (REPAIR WORKS / REPAIR FAILS / NOT TESTABLE) on the CONFIRM facts.
- Run 22 runs as frozen alongside (its REVERT arm = 20b's).
