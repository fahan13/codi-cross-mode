# INTJ_mind: one structural insight + plan to ICLR 2027 workshop (1 Feb 2027)

Date 2026-12-17. Inputs: CLAUDE_HANDOVER.md (top line, sec 3-5b), docs/next_steps_2026-12-16.md, run18/DESIGN18.md (cost line 93), audit wave 1 (Strategist_paper, Prover_stats, Scout_novelty, Alchemist_numbers). Read-only; no runs.

## 1. What this project really is (one sentence)

Strip away 18 runs, two architectures and three framings, and one law remains:

**Label-free self-repair succeeds if and only if some readable channel of the model still *uses* (not merely recites) the true fact; the spec's only job is to put the fact into that channel, and the gate's only job is to check use, not recitation.**

Every result is an instance of it:
- Works: run 11 (thinking mode still right), run 16/17 (spec fixes thinking first, thinking then fixes fast).
- Fails: run 14 SCFB (no channel holds the fact, F 0.03), F-dozen s80 in runs 16 and 17 (recites dozen=12, still computes x10), run 15b ROME (recites, does not use), written-only repair (runs 4/7/8: the readable channel looks clean, the fault stays).
- Checker results (run 12b) explain why the channel must be read with a *specific* checker: general judges up to 4B are blind.

So the paper is not "a cross-mode tool" (Thought Crime 2506.13206 already pre-empts the transfer; 2611.06965 pre-empts the mechanism of the stall). It is: **a frozen, spec-driven repair tool, tested blind on faults drawn at random from an official sheet, plus the use-vs-recite law that predicts where it fails.** Run 18 tests the tool. The law survives either outcome. That is the hedge.

## 2. Decision point 0 (today, before anything else)

Prover MAJOR-1/2: an unplanted fact (or unplanted natural questions) turns PASS criteria 2/3/5/6 into coin flips; one unplanted fact drops P(pooled LB >= 0.6) from 0.92 to 0.36. That would make run 18 fail for a reason unrelated to the tool.

- **If the beacon draw has NOT yet run on Kaggle:** refreeze now. Add (a) per-fact testability (>= 2/3 cells planted and pooled placebo - clean >= 0.15; criteria 2, 3, 6 on testable facts only; NOT TESTABLE if < 3 testable), (b) criterion 5 only where natural placebo - clean >= 0.10. About 20 lines in analysis_x18.py, zero GPU. New FREEZE hash, new beacon pulse (e.g. 2026-12-19T06:00:00Z), disclosed in DESIGN18. One-day delay; worth it.
- **If the draw already ran:** touch nothing. Print the per-fact planting table and natural planting gap as labelled secondary analyses. The pre-registered word stays whatever it is.

Do not add the wrong-spec arm to the frozen design; it goes in week 2 as a separate pre-registered secondary.

## 3. Week plan (~30 Kaggle GPU-h/week)

| Week | Dates | GPU | Work |
|---|---|---|---|
| W0 | Dec 17-20 | ~11-12 | Decision 0. Launch run 18, session 1. Meanwhile (no GPU) fix the text items below. |
| W1 | Dec 21-27 | ~11-12 | Run 18 session 2. Analysis + recheck from raw files. Verdict filed by Dec 27. |
| W2 | Dec 28-Jan 3 | ~6-8 | **Secondary batch R18s**, pre-registered before launch, on run 18's saved planted models: (1) spec-in-prompt baseline, fast mode, no retraining (~1 h, MUST: first reviewer question); (2) wrong-spec arm on model B, 1 seed (~2 h; the only test that the spec causes the repair); (3) tool on a clean model (~1.5 h; price of a false alarm); (4) thinking vs fast tokens/latency + accuracy on probes (~0.5 h, may come from saved traces); (5) decoy/undrawn-fact read-out from saved states (~1 h). |
| W3 | Jan 4-10 | 0-22 | Branch by outcome (sec 4). Figures 1-2, Tables 1-2 drafted. |
| W4 | Jan 11-17 | 0 | **Number freeze Jan 17.** Full draft. No new runs after this date except reruns of a crashed job. |
| W5 | Jan 18-24 | 0 | Council review of the draft (Skeptic + Prover lenses). Public anonymous repo: revert.py, spec_official18.json, candidates18.json, FREEZE.txt + beacon value, per-question results, recheck scripts. |
| W6 | Jan 25-31 | 0 | Final pass, submit Jan 30 (one day buffer before 1 Feb AoE). |

## 4. Decision points on run 18

| Outcome | Meaning | W3 action | Paper | Score (council anchor) |
|---|---|---|---|---|
| **A. PASS, natural F >= 0.5** | Tool generalises to randomly drawn facts | No new runs. Spend W3 writing. Optional: nothing. Second model family waits for ICML/TMLR. | Headline = blind test | 68-72 |
| **B. PASS, natural not assessable / templated only** | Generalises on templates | Same as A; state plainly natural probes did not exist or did not plant | Headline = blind test, narrowed | 64-66 |
| **C. FAIL or NOT TESTABLE because a fact did not plant** | Test validity failed, not the tool | Only if decided by Jan 3: **G3b**, new beacon draw, tool byte-identical, testability rule from Decision 0, ~22 GPU-h in W3 (two sessions, Jan 4-10). Report run 18 as-is beside it. If not decided by Jan 3: go to D's framing. | Blind test + honest first-draw failure | 62-68 |
| **D. FAIL, facts planted, repair F < 0.7 on >= 2 facts** | Tool does not generalise | No recipe changes (would be post hoc). One diagnostic only (~2 h): does the post-step-1 thinking mode *use* the drawn facts on word problems (the step-1 check data already partly answers this)? | Re-spine around the law: "self-repair needs a channel that uses the fact; here is a blind test where it did not". Consider the 5-page WIP workshop as well. | 58-60 |

Any change to frozen files after the draw: forbidden in every branch (score <= 55).

## 5. What to cut (no GPU, no pages)

- Second model family (SmolLM3): after 1 Feb. Not for this deadline.
- Linear-probe baseline, retrained judge, natural-fault repair run, security add-on, ROME rerun, more gate hard-case studies beyond what run 18 gives.
- CODI: one paragraph + appendix (runs 7/8). Runs 1-3, 5, 6, 9, 10, 10b, 11, 13, 14, 15a: ledger appendix only, marked pre-registered vs post hoc.
- The "7.5/10" rating everywhere; use the council score.

## 6. Paper spine (4 pages, 2 figures, 2 tables)

1. **Problem.** Fast mode is cheap and unreadable; a wrong fact there leaks into the thinking mode's text (run 12: 38% vs 0%, "Since 1 hour is 100 minutes"). Cite Thought Crime as the transfer precedent; our addition is factual faults, measured checker, repair.
2. **Audit.** A specific checker sees the leak; judges up to 4B do not (Table 1, run 12b).
3. **Tool.** Audit -> route (self-repair vs two-step) -> filtered self-training -> gate; one frozen code path (Fig 1).
4. **Blind test.** Facts drawn after the freeze from NIST/ISO/US Mint sheets with a public beacon; the same sheet is the spec (Table 2: per fact placebo/tool/clean, F, natural F, accuracy; run 17 G1 as the development block, labelled development). Baselines rows: spec-in-prompt, bare-fact FT (15a), ROME (15b), answer key (16), wrong-spec (W2).
5. **The law (Fig 2).** Repair needs a channel that uses the true fact: written-only repair hides (62.6% left, clean-looking text); ROME recites but 48.8% stays; F-dozen s80 recites but errs and the gate catches it. Cite 2611.06965 and RippleEdits/two-hop as the knowing-vs-using background.
6. **Limits.** Planted faults only; lookup/multiplier facts; one 1.7B model; 3 seeds (bound = worst seed); natural-error repair failed (run 9); G17 thresholds set after run 16.

## 7. Text fixes to do in W0 (no GPU; from wave 1)

- "under an hour per repair" -> measured 75-85 min on 2x T4 (Strategist M1).
- "repairs every known fault" -> "4 of 5 primary tests; F dozen fails on one seed and the gate flags it" (Strategist M2).
- G17 tally -> "7 of 8 repaired models pass, 3/3 clean pass, 0/4 unfixed (one hard)" (Alchemist M2).
- "No damage" -> state the untouched fast accuracy (0.36) beside the clean control (~0.20); damage is relative to the control (Alchemist M1). Report thinking-mode normal accuracy too.
- Outline line 229 "nobody plants a fault in the fast mode" -> delete; cite Thought Crime (Scout M1). Add 2611.06965, Constitutional AI, Deliberative Alignment (Scout M2).
- Rename "lower 95% bound" to "worst-seed pooled F" in the text (Prover).

## Risks I am accepting

- Kaggle accounting: if T4x2 bills double, run 18 alone takes ~22 of 30 h in W0-W1 and G3b (branch C) becomes infeasible before Jan 10. Then C collapses into D's framing. Check the quota meter after session 1.
- Workshop "Responsible Reasoning in the Wild" is still marked "proposed" (Strategist). Confirm by Jan 10; fallback WIP (5 pages, same deadline).
