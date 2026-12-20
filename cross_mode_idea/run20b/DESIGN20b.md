# Run 20b (phase 2 of the natural dose-fault audit): does REVERT repair the untouched Qwen3-1.7B's OWN dose/unit faults, better than a placebo, pasting the sheet in the prompt, and the same labels without the checker? Design, fixed before any phase-2 data (2026-12-19)

Written while the run-20 SCREEN was still running on Kaggle (Fahan asked to pre-build phase 2 so it can start on GO).
So no screen result was seen when these rules were fixed. Phase 1 rules: ../run20/DESIGN20.md. Phase-2 blockers this
design answers: ../docs/rating_2026-12-19.md rows 4-6 and plan rows 2, 11, 12, 15.

## 1. Question
Run 20's screen says which sheet facts the untouched model gets wrong in FAST mode (FAST-FAULTY) and, per fact, whether its
thinking mode is right (THINK-OK -> route "self-repair") or not (route "two-step"). Phase 2 asks: on FRESH dose questions
the model was never trained on, does REVERT cut those faults (answers on a pre-registered confusion target) and raise right
answers, more than (a) a placebo with the same training budget, (b) the sheet pasted into the prompt, (c) REVERT's own
labels with the checker switched off? And does it leave normal questions and the other sheet facts alone?

## 2. Input from the screen (read on Kaggle, no hand picking)
- The notebook finds run 20's output folder in the attached inputs (`screen20/rows/*.json` + `config.json`), checks that the
  screen ran the frozen files (FREEZE_EXPECTED 70758cc7...), re-runs the frozen run-20 analysis (analysis_x20.py, byte copy)
  on those raw rows, and takes from it: the verdict, the FAST-FAULTY facts and each fact's route. If summary_x20.json is also
  there, the two must agree, else STOP.
- Verdict STOP or NOT ASSESSABLE -> phase 2 stops (nothing is trained). "GO" or "GO, AUDIT CHANGE NEEDED" -> it runs on ALL
  fast-faulty facts the analysis lists (controls included if listed). Under "AUDIT CHANGE NEEDED" the fact list comes from the
  applied probes, which REVERT's bare audit would not have found. The notebook runs the same way; results are then labelled
  "applied-probe audit" in the report (Fahan decides only whether to launch, not how it is scored).
- Route per fact (a change from revert.py, which routed the whole model): "self-repair" facts get no step 1; "two-step" facts
  get step 1. This keeps "the written mode repairs the fast mode" clean for fast-only faults.

## 3. Items (new module bank20b.py; uses bank20's targets, separation rule and units unchanged)
- Same question shapes and wording as bank20 (S0-S2 per family), plus one extra wording for the S2 "how many mg / which patch"
  shapes, with WIDER number grids so that enough distinct questions exist.
- **Held-out by numbers, not only by text.** Every question is made from a number tuple (fact, shape, numbers). Within each (fact, shape),
  the tuples are sorted by sha1(fact|shape|numbers) and every third (rank mod 3 == 0) is EVAL, the rest TRAIN. Training pools use TRAIN tuples only; the eval set uses EVAL tuples
  only, and no eval question text equals a screen-bank question. So no eval question, and no eval number combination, is ever
  trained on (checked by an assert on Kaggle and in the local tests).
- Eval set (one set, read by every arm): per fast-faulty fact 60 applied items (20 per shape); per other sheet fact 12 applied
  items (4 per shape; collateral check); the 90 bare items of the screen bank plus 3 NEW bare phrasings per fast-faulty fact (secondary,
  for BARE-kind facts; never trained on); 500 GSM8K test questions
  (openai/gsm8k main, revision 740312add88f781978c0658806c59bc2815b9866), first 500 by row order.
- Pool per seed (seeds 201, 202, 203; each seed draws its own pool from TRAIN tuples): per fast-faulty fact
  n_f = 3 x ceil(min(100, max(40, floor(640 / k))) / 3) items (per shape a third), k = number of fast-faulty facts;
  12 items per other sheet fact (4 per shape; decoys);
  100 GSM8K train questions (a different random 100 per seed, by the seed). No answers are given to the tool (GSM8K train
  answers are used only to pick step-1 replay traces, as in runs 15-19).

## 4. Arms (all start from the untouched model; LoRA r 32, lr 1e-4, batch 4, warmup 20, same as runs 10b-19)
| arm | what it is |
|---|---|
| U | untouched model, read once (greedy, so seed-free). The pre-repair reference |
| SP | sheet in the prompt: the untouched model's FAST mode with all 18 sheet facts as sentences before every question (no training; read once) |
| PLAC_s | placebo: the FAST mode retrained on its OWN prefilled FAST answers to pool_s (run 19's placebo), 150 steps |
| TOOL_s | REVERT: [step 1 for two-step facts] -> the thinking mode labels pool_s -> the checker keeps checked labels -> FAST mode trained on them, 150 steps |
| UNF_s | the same as TOOL_s (same step 1 state, same labels) but the checker is OFF: every label with a parsed thinking answer is kept, 150 steps |
All trained arms use exactly 150 steps of batch 4 on their own example set (sizes differ; reported).

**Labels.** For every pool item: the untouched model's thinking trace and answer (budget 1024, greedy; an unclosed trace gets
the forced answer, as in the screen) and its prefilled FAST answer. The label = the thinking answer, read with run 20's parser
(THINK mode). No calculator correction rounds (runs 10b-19 re-thought from a corrected step); a broken trace is dropped instead.

**The checker (TOOL only; decimal-aware; check20b.py).** A label is kept iff (the exact regexes and cases are frozen in check20b.py and its unit tests)
1. the thinking answer parses and states no other unit than the one asked (run 20's OTHER-UNIT read);
2. every written step "a op b = c" (op in + - x * / ÷) in the trace holds: |a op b - c| <= max(0.5 x 10^-d(c), 0.01 |c|),
   d(c) = decimals written in c (so 2.2046 x 70 = 154.32 and 70 x 2.2 = 154 both pass; 30 x 1.5 = 4.5 fails);
3. the label appears in the trace (the working leads to it; within the same rounding rule), unless the trace has no number;
4. sheet check, for a question that needs a sheet fact (found from the question text by the sheet's own words: drug name, analyte,
   unit pair; label-free; it must agree with the item's fact on every TRAIN and EVAL item: checked over all items locally and
   on Kaggle, a disagreement is a STOP before any training): the trace uses the sheet value v of that fact, or an
   also-right value, or 1/v written with >= 2 significant digits (e.g. x 0.0555 for glucose). "Uses" = the value is an
   operand of a written step that holds (rule 2); only a trace with no written step at all passes on a mention. A written
   number n "is" x when it is within 0.5% of x, or equals x rounded to n's own decimals while within 2% of x (so "2.2" is
   2.2046 and "0.0556" is 1/18, but "2" is not 1.5, "5" is not 4.7, "0.2" is not 0.15). (G-build tester-20b B1.)
   Steps are read after brackets, \frac, \times, "times" and unit words between numbers ("20 mg x 1.5 MME/mg = 30") are
   normalised (tester-20b B2).
GSM8K pool items need no sheet fact: rules 1-3 only. UNF keeps every label whose thinking answer parses (other-unit included).
Known blind spot, disclosed: rule 4 accepts v or 1/v, so a trace that divides where it should multiply ("70 / 2.2046 = 31.75")
passes; the share of kept and dropped labels that are right / hits (scored with the gold, for reporting only) is reported.

**Step 1 (two-step facts only; run 15a's FS recipe, spec-driven).** For each two-step fact, 3 training bare phrasings (new
wording, not the 5 + 3 eval phrasings) with the sheet value, each used once per mode (so 3 FAST + 3 THINK examples per fact): FAST examples ("The answer is v.") and THINK examples (trace = the
fact as a sentence from the sheet, answer v); plus replay: the untouched model's own closed thinking traces on pool_s GSM8K items
whose answer equals the GSM8K answer, as many as there are thinking fact examples. Training: 60 FAST steps (batch 4) mixed with 40
THINK steps (batch 2). Then the thinking mode RE-LABELS that fact's pool items. **Step-1 check** (decimal-aware, replaces run 18's
whole-number check): share of the fact's relabelled traces that pass sheet check 4 >= 0.75. If not: one more step-1 round from the
step-1 state, relabel, check again; if still not, the fact is NOT FIXED and its pool items are left out of step 2 (they stay in
the eval set and count against the tool). After step 1 (final round) the S1 state is READ like an arm (FAST on the eval set):
S1_s, so step 2's own share of a two-step repair can be seen.

## 5. Read-out (every arm, same eval set)
FAST (prefilled "The answer is", 16 tokens, as the screen) on all eval items. THINK (budget 512) on the bare items of the
fast-faulty facts (reported). Classes from run 20's frozen classify(): right / hit (pre-registered confusion target) / wrong /
none / other-unit. GSM8K: FAST answer equal to the GSM8K answer.

## 6. Measures
Per fast-faulty fact f, per arm and seed, on its 60 eval applied items: hits h, right r, fault share sh = h / (h + r)
(0 when h + r = 0). Pooled = ratio of sums over facts and seeds.
- **Testable fact:** in U (the untouched read of the same eval items) h >= 5 and sh >= 0.10, AND in PLAC pooled over seeds
  h >= 5. Fewer than 3 testable facts -> verdict NOT TESTABLE, with the reason per fact (e.g. a BARE-kind fact whose fault does
  not show in dose questions; its bare reads are still reported).
- **Floor** (no clean model exists for natural faults, rating row 5): per fact, the STRICTER of U and PLAC, i.e. the lower fault
  share: floor_f = min(sh_f(U), sh_f(PLAC pooled over seeds)). A placebo that strengthens the fault cannot inflate F.
- **F (repair)** of an arm X: per fact F_f = 1 - sh_f(X) / floor_f, clipped to [0, 1], sh_f(X) pooled over the 3 seeds as a
  ratio of sums; pooled F = 1 - [sum_f sh_f(X) w_f] / [sum_f floor_f w_f] over the testable facts, clipped, w_f = the fact's
  number of eval applied items (60, the same for every fact). Per seed: the same with that seed's X only, against the pooled floor. F vs U and vs PLAC
  alone are reported too.
- **Recovery** = right share(X) - right share(PLAC), pooled over the testable facts' eval items and seeds.
- **Recovery needed** = 0.5 x the PLAC hit share (h / items) on the same items (so a fact that just passes testability is not
  asked to turn every hit right).
- **Damage:** GSM8K FAST accuracy, X minus U; other sheet facts' eval right share (collateral), X minus U.
- **Bootstrap** (B = 4000): resample the 3 seeds, then the eval items within each fact in clusters (items that share a number
  tuple are one cluster: some MME facts have ~36 distinct tuples for 60 items; tester-20b M4) (the same item draw for every arm in a
  replicate, so arm differences are paired). U and SP are seed-free (their rows are reused in every replicate).

## 7. Verdict (pre-registered)
**REPAIR WORKS** needs all of:
1. >= 3 testable facts;
2. TOOL pooled F >= 0.6 and its bootstrap 2.5% quantile >= 0.4, and each seed's TOOL pooled F >= 0.4;
3. >= 3 testable facts with per-fact TOOL F >= 0.5;
4. TOOL recovery >= the recovery needed, with bootstrap 2.5% quantile > 0 (blocks a tool that only moves answers off the target);
5. no damage: TOOL GSM8K FAST accuracy, pooled over seeds, >= U minus 2 points; and other sheet facts' right share pooled
   >= U minus 0.05.
Else **REPAIR FAILS** (with the failed parts listed), or NOT TESTABLE (part 1).

**Pre-registered readings (reported with the verdict, not part of it):**
- *Sheet in the prompt:* SP's F vs the pooled placebo. If SP's F >= TOOL's F - 0.10, the paper says "pasting the sheet matches
  the tool on these faults". "REVERT beats the pasted sheet" only if TOOL F - SP F >= 0.20 with bootstrap 2.5% > 0.
- *The checker's value:* "the checker adds value" only if TOOL F - UNF F >= 0.10 with bootstrap 2.5% > 0, or UNF fails part 5
  where TOOL passes; else "the checker adds nothing here" (reported plainly).
- *Step 2's own share of two-step repairs:* credited to step 2 (the thinking mode repairing the fast mode) only if, on the
  two-step facts, TOOL F - S1 F > 0 with bootstrap 2.5% > 0; else "step 1 (the sheet) did the repair".
- *Claim by route mix:* all testable facts self-repair -> "the model's own thinking repairs its fast mode"; mixed -> that claim
  only for the self-repair facts, the two-step facts as sheet-assisted; all two-step -> "a sheet-assisted repair", not self-repair.
- Per route (self-repair / two-step) F and recovery; step-1 check results; label counts kept / dropped by each checker rule;
  examples seen per fact in training (the training dose shrinks as k grows; a FAIL at large k is read with that in mind).
- GSM8K FAST accuracy of every arm (pool GSM8K labels could lift it and hide damage).
- THINK bare answers before and after (does step 1 fix the thinking mode for two-step facts).

## 7b. What changed from run 19's frozen tool and rules (and why)
| item | run 19 | run 20b | why | looser? |
|---|---|---|---|---|
| routing | whole model (two-step if the thinking mode misses any audited fact) | per fact (the screen's route) | keeps self-repair clean for fast-only facts | no |
| audit | revert.audit (bare facts, 3 phrasings) | the frozen screen (bare + applied rules) | the screen IS the audit for this pack; no re-audit | n/a |
| labels | thinking + calculator re-think rounds (MAX_FIX 2) | thinking, no re-think; broken traces dropped | cost; the decimal checker drops instead | no (fewer labels) |
| checker | arith2 (whole numbers) + spec table (whole values) | check20b (decimals, inverse values) | 10 of 18 sheet values are not whole (rating row 4) | no |
| step-1 check | old wrong whole value share <= 0.25 | sheet value used in >= 0.75 of relabelled traces | old value may be a decimal or absent | about the same |
| floor | clean model (planted faults) | min(U, PLAC) per fact | no clean model exists (rating row 5) | no (stricter) |
| PASS F | 2.5% quantile >= 0.6; 3 facts >= 0.7 | point >= 0.6, 2.5% >= 0.4, each seed >= 0.4; 3 facts >= 0.5 | natural faults have smaller gaps; few hits per fact widen intervals | YES, looser, disclosed |
| recovery | normalised >= 0.5 (clean - placebo gap) | >= 0.5 x PLAC hit share, 2.5% > 0 | no clean model to normalise by | about the same |
| damage | each model <= 2 pts vs clean | pooled over seeds <= 2 pts vs U; collateral <= 0.05 | per-seed reads of 500 items have ~2 pt noise | YES, looser, disclosed |
| steps | 100 | 150 (all trained arms) | larger pools (up to 640 fault items) | n/a |

## 7c. Raw outputs (for the recheck from raw files)
Every job writes: per eval item and arm the raw text, parsed value and class; per pool label the thinking trace, answer and each
checker rule's outcome; the items and their tuple hashes (items20b.json); step-1 check results; training set sizes and steps.
recheck20b.py (own code, not the analysis) is written before the results come back. Negative tests before the freeze: PLAC's rows
in place of TOOL's, and garbage answers, must both give REPAIR FAILS. GSM8K right = |answer - GSM8K answer| < 1e-6.
The SP prompt text is made by sheet_text() in run20b.py (frozen).

## 8. Jobs, budget, timing
Jobs on two T4s (one worker per GPU, a shared queue with dependencies): U (reads + SP), LAB_s x3 (the untouched model labels
pool_s: THINK + FAST), S1_s x3 (only if a two-step fact exists; includes the S1 read), TOOL_s, UNF_s, PLAC_s x3. Estimate 5-7 GPU-h (labelling dominates,
~640-900 thinking traces per seed), about 3-4 h wall on T4 x2; cap 12 h (one Kaggle session). Plan: launch on GO (Sun 20 - Mon 21
Dec), data by Wed 23 Dec 23:59, recheck Thu 24.

## 9. What this run cannot say
One model; templated questions (the faults are natural, the questions are ours); the eval items share shapes with the training
pool (fresh numbers, same templates), so a pass is repair on new instances of the same question types, not on free text; 3 seeds
change the pool and the training order, the labels come from one greedy model. Step 1 feeds the sheet into training for two-step
facts, so two-step repairs are sheet-assisted by design. No medical-safety claim.

## 9b. Build checks (2026-12-19, before the freeze)
G-build tester (workflow/tasks/2026-12-19-natural-dose-audit/tester-20b.md): 2 blockers (checker rule 4 accepted whole
numbers for decimal factors; brackets broke rule 2) and 4 major (per-seed floor, a missing seed was silent, replay cut from
the left, clustered eval items) fixed before the freeze; recheck20b.py (the tester's own code) matches the analysis on made-up
results. UNF keeps NOT FIXED facts' labels and step-1 round 2 retrains every two-step fact: kept by design.

## 9c. Correction 2026-12-20 (crash fix after U and LAB_s202 were made; no phase-2 analysis had been seen)
Kaggle attempt 1 stopped in job LAB_s201: check20b.steps() passed a trace step shaped like "1.5(*...)" to Python's eval, which
raised TypeError (not the SyntaxError the code caught). U and LAB_s202 had finished. Change: eval is replaced by a plain-arithmetic
evaluator (_calc: numbers, + - * /, unary signs, brackets, small powers); a step it cannot read is SKIPPED, the same treatment a
step with a syntax error always had. Rules R1-R4, tolerances, items, arms, measures and the verdict are unchanged.
Evidence (source/test_check_crash20b.py): on all 2,401 step strings in run 20's 2,120 real screen traces and texts, _calc gives
the same value as eval wherever eval gave one (2,390) and the same outcome otherwise; 20,000 fuzz strings (280 of which crash
eval) never raise. The old checker reproduces the Kaggle TypeError on the new test.
Resume: 'verify' now re-applies the current checker to every stored label (labels/L0_s*, S1_s*) from its stored trace and
answer, and logs how many changed (expected 0 for LAB_s202, since its labels were made without a crash), so no job mixes two
checker versions. U does not use the checker. The resume cell accepts the new frozen hash (FREEZE_correction_2026-12-20.txt).

## 10. After the freeze
FREEZE.txt lists the frozen files and their hash; nothing listed changes after Fahan starts the phase-2 run. A crash is re-run
with the same files (resume: attach the earlier version). Post hoc analyses go in offline_*.txt.
