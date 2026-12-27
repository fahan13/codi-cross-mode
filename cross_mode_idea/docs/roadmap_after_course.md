# Roadmap (living list)

Last updated: 2026-12-25 (after runs 23 to 31). Started on Fahan's ask: a plan that shows where REVERT goes next.
Keep it current: when a run, audit or research task changes a step (done, dropped, re-ranked, new idea), edit it here in the
same commit. Each step names the reviewer attack it answers, so the plan follows one story.
GPU-h = Kaggle T4 x2 estimates from the 2026-12-17 audit (Oracle_ideas.md), not measured.

## Now (audit 2026-12-21; this replaces the order below where they differ)
| # | Step | Why | State |
|---|---|---|---|
| A | Fair reads of the sheet in the prompt, and of the right line only (run 24) | decides whether retraining beats a lookup | DONE 2026-12-22: REVERT wins at equal speed; a lookup of the right line with short working is more accurate at 7-10x the time |
| B | REVERT on free-written notes (run 23 v2) | 19% on notes before | DONE 2026-12-22: 51.9% on 144 fresh notes (true-answer ceiling 93.5%), so label quality (63% right) is now the limit; run 25: cleaner labels (78% right) give 62.3%. **31 DONE 2026-12-25:** run 28 plus 651 labels from longer, repeated thinking: BETTER on the confirm notes (60.4% -> 69.7%), not on dev notes or new dose patterns, and four of eight tests damaged. Open: the same labels with run 30's practice (scaled with the steps) and cut, with an arm that has the old labels at the new number of steps |
| C | Side effects of the 20d repair: thinking mode, neighbouring facts, normal maths with room to answer; save adapters | run 23: the repair damages the thinking mode (GSM8K 78.1% to 39.1%, one seed); normal fast answers and untrained facts never read (oversights_2026-12-22.md) | 26 DONE 2026-12-22: large damage in both modes, the placebo too, none with the adapter off. 25 DONE 2026-12-22: thinking replay keeps GSM8K thinking (50.7% without, 88.3% with), not clearly notes thinking, and not normal fast answers (7.8%). Next is step G |
| G | One combined repair: cleaner labels + thinking replay that includes notes-style questions + the model's own ordinary fast answers, judged against damage limits set beforehand (GSM8K fast and thinking, IFEval, notes thinking) | no run has shown a repair with little damage while it is switched on; each part has been tested alone or not at all | 27 DONE 2026-12-23 (2 seeds): NOT ACHIEVED, five of six tests little damage, nearby unit questions break (49.5% -> 17.5%). 28 DONE 2026-12-24 (3 seeds): nearby practice HELPS (+27 points against general practice), overall OPEN: five of eight tests little damage, two sets of unpractised unit questions still damaged (49.5% -> 38.7%, 96.7% -> 82.5%), one unclear. **30 DONE 2026-12-25 (3 seeds): A REPAIR WITH LITTLE DAMAGE on all ten tests, the first run to reach it; now the main version.** (ii) below plus run 29's cut, fixed beforehand; repair 57.2%; glucose and calcium to mmol/L still broken (9 of 14 -> 4 of 42), new dose patterns 20.8%. This closes (ii) and (v). **Open now:** (i) 29 DONE 2026-12-24 (3 seeds, no training): both NOT ACHIEVED; run 23's repair turned down still has large damage, run 28's cut to its 4 strongest directions passes all eight damage tests but loses 5 points of the repair (60.4% -> 55.3%). Idea from it, post hoc, not decided: read the damage tests at milder settings (0.85, 8 directions), which lose nothing that can be shown on the 144 notes; needs a rule fixed first and other notes than these 144; (ii) idea from run 28, post hoc: vary the wording (charts, forms, patients) AND the conversion factors of the nearby practice, count what the filter keeps per fact, test on wordings and facts left out; (iii) more kept right labels for more dose patterns (new patterns 20.3%); (iv) future work, not part of REVERT: a rule that switches the adapter on only for dose questions (off = untouched, run 26), not tested; (v) idea only, not decided and not built: read the unit facts of run 28 in thinking mode with its saved adapters (no training), since they were read in fast mode only. Not tested either: fixes afterwards that use activations (2612.31817) |
| H | Run 33 (`run33/DESIGN33.md`): the combined version (run 32, not filed here) at run 30's cut, on run 30's ten tests and fresh glucose and calcium questions; plus reading + calculator without training | is there a stronger repair with little damage? | FROZEN 2026-12-27, not run; about 7 h |
| D | Soft-label (KL) arm on the same sheet and questions (2412.14964) | closest published rival | open |
| E | Second hybrid model, or limit every claim to Qwen3-1.7B | one model | open |
| F | Fresh natural facts where thinking is right without a sheet and fast is wrong (post hoc leads: calcium, magnesium) | tests the original idea on natural faults | idea |

Done since run 19: #7 natural faults (20, 20b fail, 20c fail, 20d works on 6 fresh facts); #5 time per answer (22b); #1 thinking + sheet (22b, capped), a vote on labels only (pilot);
#2 in part (unfiltered labels 20b, placebo, script and true-answer arms 20d/22). Still open: #3, #4 (the wrong-sheet arm 21b was dropped), #6.
Stopped: tuning the recipe on the 20b/20d facts.

## Phase 1: close the obvious gaps (first weeks)

| # | Step | Answers | GPU-h | Source |
|---|---|---|---|---|
| 1 | Baselines block: spec in the fast-mode prompt, self-consistency (k=8), "just think" (tokens, latency), thinking + spec | "a prompt would do it" | 3-4 | Oracle I1; spec-in-prompt read in run 19 (0.32 vs tool 1.00), but on a planted model that answers with a number only; fair reads: run 24; rest open |
| 2 | 4-row ablation: spec in prompt / spec self-distillation without the check / REVERT / answer key | "just context distillation + filter" (2611.12016) | 2-4 | novelty_mix_and_match_2026-12-19.md |
| 3 | Neighbour over-correction probe on repaired models (pre-declared) | 2611.06965 replacement rules | <1-2 | Scout M3, Oracle I9 |
| 4 | Missing controls: wrong-spec arm (does repair follow the spec?), tool on a clean model (does it harm a healthy one?) | "it just trains toward anything" | ~7-8 with 3 | audit sec 4 |
| 5 | Cost-latency-quality table for the deployment story | "why repair the fast mode at all" | from logs + 1 | Oracle I10 |

## Phase 2: generality (the main next work)

| # | Step | Answers | GPU-h | Source |
|---|---|---|---|---|
| 6 | Second hybrid family: leak screen on SmolLM3-3B and Qwen3-4B, then the frozen tool on whichever leaks (pin SmolLM3's revision) | "one model" (biggest remaining attack) | 4-6 + 10-15 | Oracle I2 |
| 7 | Natural (unplanted) faults: on untouched models keep items where thinking is right and fast is wrong; self-repair route with placebo, held-out split. First read run 18/19 SCREEN for free | "planted faults only" | 4-8 | Oracle I5; run 9 failed on CODI because labels were poor |
| 8 | Procedural rule faults with an executable spec (leap-year century rule, rounding rule, percent-of vs percent-change) | "only unit-multiplier lookup facts" | 8-12 | Oracle I6a |
| 9 | Non-numeric facts (wrong symbol or capital, fast-only), leak screen first | "only arithmetic" | 2 + 8-12 | Oracle I6b |
| 10 | Leak-vs-scale curve (0.6B to 4B) | "small models only" | 5-7 (shares 6) | Oracle I8 |
| 11 | More seeds (5+) on the headline runs; more blind facts (run 19: 3/4 testable, yard>foot did not plant) | "3 seeds = worst-seed bound" | per run | audit sec 4 |

## Phase 3: depth (if time)

| # | Step | Answers | GPU-h | Source |
|---|---|---|---|---|
| 12 | Faults planted by RL with a judge, not only fine-tuning: does the leak still show? | 2612.29341 says RL biases often hide from CoT | ~8-12 | researcher-1 2026-12-19 |
| 13 | Triggered (conditional) fault: does an audit that does not know the trigger find it? | link to Thought Crime / sleeper agents | ~10 | Oracle I6c |
| 14 | Mechanistic add-on: where the fault lives per mode | interpretability readers | 3-5 + code | Oracle I4 |
| 15 | Cross-mode disagreement as a free first-stage audit before any spec | "you need a spec first" | 0-2 (saved files) | Oracle I3 |
| 16 | Weight-edit baselines table (ROME done in 15b; MEMIT) | "why not edit the fact" (2612.20468) | 2-3 | Oracle I7 |

## Engineering for release (runs alongside)
- Small installable `revert` package: spec passed as an object, answer-key fields stripped at entry with a test, one shared
  engine with a hash manifest (Architect, audit 2026-12-17).
- Public adapters and per-question results.

## Phase 1 additions from run 19
- Untouched-model baseline for "no damage": run 19 clean fast 0.158 vs untouched 0.413 (two read modes, so not a measured cost). Find why the clean control loses
  accuracy (planting recipe / LoRA cost) and report damage against the untouched model. ~0-2 GPU-h (saved files first).
- Gate G17 has little power (1/5 fixed models passed in run 19): re-define or drop the gate claim.

## Additions from the audit-tool scope (2026-12-19, audit_tool_scope_2026-12-19.md)
- Recite-but-misuse: s1_check exists since run 18 (only for facts the written mode failed in the quiz). Next: applied probes graded on the final answer, route two-step if bare OR applied wrong; offline use check in workflow/tasks/2026-12-19-use-check-medcalc/. Live test inside the MedCalc run below.
- MedCalc-Bench: screen 1-2 GPU-h with a kill rule set before it, then REVERT with a formula/dose spec 8-12 GPU-h (practicality/uses_and_ideas.md sec 3).
- Medical dose/unit spec pack (UCUM, MedCalc-style pool) as candidate second pack and natural-fault source for #7/#8.
- Out of scope for this mechanism: honesty/sycophancy, triggered backdoors, open diagnosis; policy deny-lists only if on-story.

## Additions from the council review after run 19 (2026-12-19, review_after_run19_2026-12-19.md)
- Word run 19 as a templated-only PASS (natural 0 assessed); report audit recall 5/9 planted cells.
- No-damage reference: read the untouched model in prefilled FAST mode on the 600 normal questions (~0.2 GPU-h); 0.413 was a read with written working, trained arms answer number-only.
- DESIGN20b must fix: a floor for F (no clean model for natural faults), damage vs the untouched model, spec-in-prompt co-primary, a decimal-aware dose checker + sheet adapter (the frozen tool takes whole-number facts only), same fresh items across arms.
- Optional phase-2 arm: unfiltered thinking labels (answers SkipStop 2612.25461 / ThinkOPD).
- Records: GitHub push times saved 2026-12-21 (audit_2026-12-21/checks/github_push_log.tsv); name G1 vs G3b tool versions; beacon value checked by hand.
- Cost: run 19 used 807 T4-min of job time (not ~25 GPU-h); phase 2 ~5-8 GPU-h.

## Done / dropped
- 2026-12-19: blind test done. Run 19 G3b PASS (pooled F_sh 1.00, 3/4 facts testable); no G3c (stop rule).
- 2026-12-19: spec-in-prompt baseline done in run 19 (pooled F_sh 0.32; does not match the tool).
