# Strategist: rating after run 19 (2026-12-19)

Anchor: 55-64 borderline workshop, 65-74 solid workshop / weak TMLR, 75-84 Findings/TMLR, ~85+ main track.
Scores and gains are judgment, not measured. Paths under cross_mode_idea/.

## 1. Score now: 66/100
Blind, pre-registered PASS with a wide margin; pasting the spec loses (1.00 vs 0.32): +5 from 61. Not 70-72: no drawn fact
had natural questions (my 17 Dec table: 64-66, docs/audit_2026-12-17/Strategist_paper.md:135), and "no damage" is
measured against a control 25 points below the untouched model.
Shortlist odds: about 60% (guess; rubric and other projects unknown).

## 2. Run 20 scenarios
| Outcome | Score | Why |
|---|---|---|
| (a) STOP | 65 | Core unchanged; dose pitch loses its evidence |
| (b) GO only | 68 | Natural fast faults exist and a frozen screen catches them; "fixed" missing |
| (b2) GO, audit change needed | 66 | Real finding (recites, misuses) that the bare-quiz audit misses; phase 2 needs a tool change |
| (c) phase 2, REVERT beats placebo and spec-in-prompt | 71 | Answers "planted only" and "damage vs untouched"; still one model, sheet chosen after a pilot (run20/DESIGN20.md:87-88) |
| (c2) phase 2, no win over placebo | 63 | Repeats run 9; REVERT reads as a planted-fault demo; dose framing goes |

## 3. Top weaknesses
1. Planted faults only: run19/report_x19.txt:73-74; natural repair failed in run 9 (CLAUDE.md:20).
2. Damage reference: clean fast 0.158 vs untouched 0.413 (report_x19.txt:49-50); "drop <= 0.4 pts" is vs that control.
3. Thin base: 3 testable facts (:17), 3 seeds, bound near worst seed (:41), no natural questions (:44-45), one model (:74).
4. Detection is a bare quiz, no written mode needed (docs/audit_tool_scope_2026-12-19.md:15-17); "context distillation +
   filter" (docs/key_papers.md:16) is answered by the prompt row only (report_x19.txt:53-56).
5. Gate passes 1/5 fixed models (report_x19.txt:66): no "certify" claim.

## 4. Fixes ranked (0-GPU by gain, then by gain per GPU-h)
GPU is not the constraint; build days and Fahan's writing time are. run19/xmode19_results.zip logs/run_w0.log, run_w1.log:
807 T4-min over 22 jobs (~7 h per worker), vs ~25 GPU-h estimated (run19/DESIGN19.md:82). Per job (min): tool F 51-53,
tool B 59-66, placebo 19-31, planting 29-45, clean 18, screen 28.

| # | Fix | GPU-h | Gain | Gain/GPU-h | Answers |
|---|---|---|---|---|---|
| 1 | One-story outline items + theirs-vs-ours table | 0 | +1.5 | free | "mix and match" |
| 2 | Fast accuracy: untouched / clean / tool / spec-prompt | 0 | +1 | free | "no damage vs what?" |
| 3 | Cost table from the logs above | 0 | +1 | free | "is it cheap?" |
| 4 | Collateral as over-correction read: tool 1.00/0.33 vs placebo 3.33/3.33 facts (report_x19.txt:58-62) | 0 | +0.5 | free | 2611.06965, partly |
| 5 | Per-fact effects + n per cell (report_x19.txt:13-16, 29-32); gate wording | 0 | +0.5 | free | verdict hides facts |
| 6 | Neighbour probe on run 19 repaired models | 1-2 if adapters exist | +1 | ~0.7 | 2611.06965 |
| 7 | "Just think" tokens/latency (saved rows lack both: results/TF_s93.json res/norm) | 0.5-1 | +0.5 | ~0.6 | why repair fast mode |
| 8 | Phase 2, plain GO only; fold neighbour probe + clean-fact read in | ~5-6 (my estimate; design 8-12) | +3 over (b) if (c); -5 if (c2) | ~0.5 if positive | planted only; damage vs untouched |
| 9 | Ablation row: spec self-distillation, no check, F and B, 3 seeds | ~6 (+~4 if re-planting) | +2 | ~0.2-0.3 | 2611.12016 |

Build: 6, 7 ~1 day; 8 2-3 days; 9 ~2 days. Phase 2 risk: the step-1 check takes whole-number facts only
(run19/source/revert.py:128-141); dose factors are decimals (0.15, 2.4, 88.4).

## 5. Plan to 28 Dec
- All outcomes: items 1-5 to Fahan as tables by Tue 22 Dec. The report rests on run 19, not on phase 2.
- (a) STOP or (b2): screen filed as a scope line; no tool change before 28 Dec; run 6 and 7 (~2-3 GPU-h); 9 only if
  tested by Wed 23 Dec.
- (b) plain GO: DESIGN20b by Mon 21, build/test 21-22, Kaggle 23, recheck 24. In the report only if rechecked by Thu 24;
  else the 30 Dec slides and the paper.
- Shortlist needs one story, the blind PASS, honest limits, a frozen next step. Workshop (1 Feb) adds phase 2 or the
  ablation, cost table, public package. Higher needs a second model family.
- Dose framing helps as "natural faults on a frozen official sheet". It splits the story with MedCalc scores,
  clinical-safety words or a new misuse detector before 28 Dec.

## 6. Not checked
How Kaggle bills T4 x2 and when quota resets; whether run 19 adapters still exist (6, 9); whether the spec checker reads
dose questions beyond the s1_check lines; run 20 results; course rubric; new papers (Scout's scope).
