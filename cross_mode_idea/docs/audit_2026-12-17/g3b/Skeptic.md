# Skeptic_g3b — devil's-advocate review of DRAFT_G3b (2026-12-17)

Checked against raw run-18 files in /tmp/r18 (results/*.json, data18/sets.json), script /tmp/skg3b/a.py.
Per cell: f = fault share of 300 probe answers, r = right, k = fault+right count, sh = f/(f+r).
Arms: E5 = clean, A4 = planted, N = placebo (used as the F_sh numerator arm by analysis_x18.py), T = tool.

## 0. The main p-hacking exposure (MAJOR, wording/disclosure)
Applying the G3b rules to run 18 data after the fact:
- Planted cells (sh gap >= 0.40, f gap >= 0.05, k >= 20): 11/12. Only dime s92 fails (sh .47 but f .09 vs clean .24).
- Testable facts 4/4; tool sh = 0.00 in 11 cells and 0.02 in one; pooled recovery 1.12 [0.92, 1.47]; accuracy drop 0.3 pts; gate 0 false passes.
- So **run 18 would PASS under G3b**. The thresholds sit just under the smallest planted gaps seen: smallest sh gap 0.47 (dime s91), smallest f gap among passing cells 0.10. **At 0.50 instead of 0.40, dime drops to 1/3 seeds and is untestable.** A reviewer will say the 0.40 was picked to save dime.
Fix: (a) say this in the design in plain words; (b) report run 18 only as "NOT TESTABLE under its frozen rules; post hoc G3b rules would pass it; exploratory, not counted"; (c) only G3b's fresh draw counts as evidence; (d) freeze and hash the G3b analysis script before the beacon time, as was done for run 18.

## Verdicts per draft item
1. Fresh draw + exclude run-18 facts: **ACCEPT, with one change.** The tool is frozen, so the only leak is that the thresholds were tuned on these 4 facts. Removing them is right. 14 eligible candidates remain. Risk: nickel>cent and quarter>cent are still in the pool, and coins are where the clean fast mode already gives the wrong value (dime clean sh .16/.39/.53). Drawing one could make G3b NOT TESTABLE again. Change: add a pre-draw screen, run on the clean model only (no planting information): drop candidates whose clean fast-mode sh on probes is > 0.30. Fix the rule before the beacon.
2. Planted rule: **CHANGE f gap from 0.05 to 0.10** (>= 30 fault answers out of 300). It costs nothing on run 18 (11/12 either way), and at 0.05 a cell with 15 fault answers and r = 0 counts as planted (sh = 1 whenever r = 0; 6 of the 12 A4 cells have r <= 0.02). Keep 0.40 only if the item-0 disclosure is made. Otherwise use 0.50, a clear rule ("the fault is the majority of fault-or-right answers"), and accept the risk.
3. F_sh: **CHANGE, three holes.**
   (a) It is undefined when the tool's f + r is small. The real tool already hits this: TF qt>pt s91 has k = 14 < 20 (f 0, r .05). Define F_sh as a ratio of seed-mean shares, and count any tool cell with k < 20 as F_sh = 0 (fail), never as excluded or NaN. Otherwise a tool that turns the fast mode into garbage gets credit.
   (b) It goes above 1. Dime: placebo sh .92/.83/.72 vs clean .16/.39/.53 gives F_sh about 1.5 to 1.8. **Clip per-fact F_sh to [0, 1] before pooling.** Otherwise facts at 1.5, 1, 1 and 0.3 pool to 0.95 and PASS with one fact failing.
   (c) State whether a non-planted seed of a testable fact is used in F_sh. Recommend excluding it.
4. Recovery: **CHANGE.** A pooled point estimate >= 0.5 is weak. Per-seed recovery on qt>pt s91 is 0.22 and the per-fact CI is [0.21, 1.70], because the denominator r(clean) - r(placebo) is only about 0.2. Require pooled bootstrap lower bound >= 0.4 (run 18: 0.92) and per-fact point >= 0.3 on at least ceil(0.75 x testable) facts.
5. PASS: **CHANGE.**
   - "3/4 facts" needs a rule for 3 testable facts: use ceil(0.75 x n_testable).
   - Accuracy drop <= 3 pts on a 16.1% base is a 19% relative loss. Tighten to <= 2 pts (run 18 drop: 0.3).
   - Gate: the gate passed 0 of 5 fixed models, so "0 false passes" is trivially true for a gate that never passes. **Move it out of PASS.** Keep it as a reported guardrail, and make no gate claim from G3b.
6. Spec-in-prompt arm: **ACCEPT.** Write down before the run what each result means: if the prompt alone gets F_sh >= 0.7, the claim narrows to "the fix lasts without the prompt and costs nothing at inference time". Also report normal accuracy with the spec in the prompt.
7. Budget: **ACCEPT, plus about 2 GPU-h.** Add a one-seed wrong-spec arm on model B. For model F the fix comes from the thinking mode, not the spec (the self-repair route), so only B can show the spec matters.

## Should probe shapes be made easier?
No, not for G3b. Changing the templates adds a new degree of freedom after a failed run, and the share metric already handles the low ceiling. Still say plainly that fast-mode accuracy is low (normal 0.161; clean probe right 0.09 to 0.46).
