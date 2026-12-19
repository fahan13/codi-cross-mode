# Task brief: use-check-medcalc

Date: 2026-12-19   Requested by: Fahan   Playbook: C research (+ offline analysis, no GPU)

## Goal (Fahan's words)
> One weak spot: the route only asks bare questions. A model can say "a dozen is 12" and still read "4 dozen" as 40 in a
> word problem. can we adress this? also could we try to show in our report a direct comparison to GPT-4 scored at most 51%
> on MedCalc-Bench. also really really love the idea of dose sheet ... just know and keep in the repo a seperate section for
> practicality use, in which we store ideas like this and uses for our REVERT.
Fahan said earlier: hold off on new runs. Plan and cost any GPU work; Fahan runs it.

## Done means
- Fact check: what runs 18-19 already do about it (s1_check, run18/source/revert.py:18-22, 123-160) and what is still open.
- Offline (saved files, no GPU): does a per-fact "use check" on the written mode's own pool traces catch recite-but-misuse
  that the bare quiz misses? (tester-1.md)
- MedCalc-Bench: honest comparison design + GPU cost.
- New folder cross_mode_idea/practicality/ with uses and ideas (dose sheet, audit packs, MedCalc plan).

## Workers
| # | role | scope | output file |
|---|---|---|---|
| 1 | tester | offline use-check on run 12 LABU labels (+ run 17 L2 labels) vs bare-quiz audit | tester-1.md |

## Constraints
No new Kaggle runs now; course report is Fahan's own writing; no evidence, no claim.
