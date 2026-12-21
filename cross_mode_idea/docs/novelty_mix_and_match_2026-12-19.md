# Novelty check: the "mix and match" worry, new papers, and what would make the project better (2026-12-19)

> **Note 2026-12-21:** written for the older two-step REVERT with a checker filter. The current recipe (revert_definition.md) has neither, and its training steps are
> published. The "strong" row below holds for planted faults only: on natural faults fixing thinking first did not help (20b, 20c). In section 0 the 0.158 vs 0.413 gap
> compares two read modes (number-only vs written working); it is not a measured cost.

Task folder: `workflow/tasks/2026-12-19-novelty-check/` (brief, researcher-1, researcher-2, critic).
Numbers, tables and items only.

## 0. Update after run 19 (2026-12-19, evening): G3b PASS on templated shapes

Source: run19/report_x19.txt (PR 3; recheck from raw files matches). Further review: `review_after_run19_2026-12-19.md`.
- Pre-registered **PASS**: 3/4 drawn facts testable (yard>foot did not plant on 2 seeds), pooled F_sh 1.00 [0.99, 1.00],
  recovery 1.44 [0.81, 1.84], fast accuracy drop <= 0.4 pts. Routes picked as predicted 6/6 (F self-repair, B two-step).
  The pass is on held-out templated shapes only (natural 0 assessed, report_x19.txt:70).
- **Spec in the prompt does not match the tool**: pooled F_sh 0.32 [0.16, 0.53] (pre-registered reading). This was the
  biggest risk to the headline (section 3, move 2); it no longer holds, and it answers part of the 2611.12016 attack.
- What it does NOT fix: the faults are planted by our procedure (blind to which fact, not to the kind of fault); one
  model (Qwen3-1.7B); multiplier lookup facts only; 3 seeds; gate G17 passed only 1/5 fixed models; the clean control's
  fast accuracy (0.158) is far below the untouched model (0.413), so "no damage" is relative to an already-trained control.
- The "mix and match" answer is now stronger: the own result (two-step repair) held on facts nobody chose, and the cheap
  alternative (paste the spec) does not do it.

## 1. Is the "just mix and match" worry valid?

Half valid. Every ingredient is published (our own `record/build/prior_work.html:12` says "novel as a combination ... not as
any single ingredient"). If the project is pitched as 19 runs, it reads as a pile (`docs/audit_2026-12-17/Strategist_paper.md:25`).
What survives the strongest version of the charge is one finding with no precedent found:

> A hybrid model cannot repair a planted fault from its own outputs (run 14: repair 0.03), but a short spec can fix its
> readable mode first, and that mode then repairs the hidden mode as well as an answer key would (run 16: 0.97, answer key
> diff -0.01; run 17: holds on fresh seeds).

2611.06965 shows self-training needs a teacher that does not share the wrong belief. REVERT builds that teacher inside the
same model. That turns the closest paper into the setup, not a threat.

| Borrowed (cite) | Own |
|---|---|
| fault leaks no-think -> think (Thought Crime 2506.13206) | **strong:** two-step repair (spec -> thinking -> fast), equals answer key |
| one mode teaches the other (2407.06023, ThinkOPD, DuoAlign) | **design, no result yet:** blind beacon draw from an official sheet (runs 18/19) |
| filtered self-training (STaR, ReST) | **medium:** spec fixes thinking (84-94%) but not fast (0.37); ROME stays local; CODI latent loop |
| spec-guided training (Constitutional AI, Deliberative Alignment) | **thin:** fact table beats judges up to 4B (one loud fault) |
| self-repair stalls with a shared belief (2611.06965) | not contributions: runs 9, 13 negatives |
| recite but not use (RippleEdits, 2611.01519, "Recalled but Not Directly Usable") | |
| blind planted-behaviour audits (2503.10965, AuditBench 2602.22755) | |

## 2. New papers since the 2026-12-17 audit (none pre-empts the core)

| Paper | Link (opened) | Why it matters | Closeness |
|---|---|---|---|
| To Fool a Judge, Fool Yourself (2612.29341, 17 Dec) | https://arxiv.org/abs/2612.29341 | RL-learned biases mostly do not show in CoT | close: limit on our leak claim; say "SFT-planted faults" |
| Known by Construction (2612.01670) | https://arxiv.org/abs/2612.01670 | planted-state audits need a control trained the same way without the fault | close on blind-test method |
| The Second Loop (zenodo 10.5281/zenodo.21845022) | https://www.alphaxiv.org/abs/2612.second-loop-durable-correction-frozen-language-models | a same-family checker caps at its own accuracy; outside source needed | close on the argument; weak paper (14 facts) |
| Speculative Self-Distillation (2611.12016) | https://arxiv.org/abs/2611.12016 | spec-in-prompt teacher -> closed-book student: "REVERT is context distillation + a filter" attack | baseline to beat |
| Towards Edit-Adapted LLMs (2612.20468) | https://arxiv.org/abs/2612.20468 | "why not just edit the fact?" | different, cite |
| Recalled but Not Directly Usable (alphaXiv 2611.rehearsal-...) | https://www.alphaxiv.org/abs/2611.rehearsal-write-time-null-space-facts | recall 0.95 vs use 0.44 on Qwen3-4B | pre-empts "known but not used" as ours |

Name clash: no LLM method called REVERT found (REVERSE 2504.13169 is the nearest, not opened).
Not checked: papers after ~17 Dec (alphaXiv index edge), OpenReview submissions.

## 3. What would make the project better (ranked, one story only)

| # | Move | GPU-h | Answers |
|---|---|---|---|
| 1 | Pitch = one tool + the two-step finding; runs 1-16 as "why each design choice"; a "theirs vs ours" table | 0 | the mix-and-match charge |
| 2 | DONE (run 19: 0.32, does not match). Lead run 19's read-out with the spec-in-prompt arm (already pre-registered, DESIGN19 item 8); if run 19 fails, run it on run 17's models as a new offline file | 0 (1-2) | the first reviewer question; if the prompt matches the tool, headline must change |
| 3 | 4-row ablation: spec in prompt / self-distil from spec without check / REVERT / answer key | 2-4 | "just context distillation" (2611.12016) |
| 4 | Per-fact effect sizes beside the AND verdict; counts of scored answers per cell | 0 | ENTP and critic: verdict hides per-fact behaviour |
| 5 | "Just think" cost: tokens and latency, thinking vs fast, from saved logs | 0-1 | why repair the fast mode at all |
| 6 | Neighbour over-correction probe on repaired models (exploratory) | 1-2 | 2611.06965's main attack |
| 7 | Same-fine-tune control (placebo already does this: say so explicitly) | 0 | 2612.01670 |
| 8 | Later: second hybrid family (SmolLM3-3B / Qwen3-4B leak screen, then tool) | 15-20 | "one model" |

