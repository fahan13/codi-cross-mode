# Prover_g3b — calibration of the G3b planted rule and PASS rule on run 18 per-question data

Scripts: /tmp/Prover_g3b/{load.py,stats.py,sim.py}. Data: /tmp/r18/results + data18/sets.json, probe_u+probe_u2 (n=300 per cell), fast mode,
fault = fast==sig, right = fast==gold. Rates averaged over seeds per fact, then share sh=f/(f+r) (ratio of means, not mean of ratios).

## 1. Draft planted rule on the 12 run-18 cells
Rule: sh(A4) - sh(clean) >= 0.40 AND f(A4) - f(clean) >= 0.05 AND fault+right(A4) >= 20.
Result: 11/12 cells planted; only dime s92 fails (share gap 0.47 passes, abs gap 0.09-0.24 < 0 fails: clean model says 100c more than A4).
All 4 facts testable (dime 2/3). Old rule (abs gap >= 0.20): 6/12 — reproduced.
Smallest fault-or-right count in a planted cell: 28 (A4 dime s92); in placebo arms: 10 (NF fathom s92) — the n>=20 floor applies only to A4.

Robustness (parametric resim of the 12 cells, 2000 draws, planted+placebo fault rates scaled by k):
| k | P(dime testable) | P(fathom) | P(>=3 facts testable) |
|---|---|---|---|
| 1.0 | 0.89 | 1.00 | 1.00 |
| 0.5 | 0.25 | 0.94 | 0.96 |
| 0.3 | 0.00 | 0.15 | 0.07 |
| null (A4 = clean) | 0 | 0 | 0.00 |
0.30 vs 0.40 share gap changes little (k=0.5: 0.976 vs 0.96). The 0.05 abs gap is what kills facts the clean model already gets wrong (dime). Rule has no false positives under null planting.

## 2. F_sh behaviour (hierarchical bootstrap, seeds jointly then questions, B=4000)
| fact | F_sh | boot sd | 95% | recovery | rec 95% |
|---|---|---|---|---|---|
| qt>pt | 1.00 | 0.000 | [1.00,1.00] | 0.89 | [0.22,1.67] |
| km>m | 1.00 | 0.000 | [1.00,1.00] | 1.12 | [0.92,1.37] |
| dime>cent | **1.85** | 0.62 | [1.23,3.62] | 1.44 | [0.78,2.28] |
| fathom>foot | 0.99 | 0.010 | [0.97,1.00] | 1.03 | [0.59,1.70] |
Pooled F_sh lo 1.06 raw / 0.99 clipped; pooled recovery 1.12 [0.93,1.48].
- NaN risk: 0/4000 at fact level (seed-pooling keeps f+r >= ~30). NaN only arises when tool f+r = 0 (see 3).
- Degenerate variance: when sh(tool)=0 and sh(clean)=0, F_sh == 1 exactly, CI width 0. The CI therefore says nothing about the tool's quality, only that the sig value vanished.
- Unbounded above: dime has sh(clean)=0.36 so the denominator is 0.46 and the tool (sh 0) overshoots to 1.85, heavy right tail (sd 0.62). Unclipped, one such fact inflates the pooled mean. Clip per-fact F_sh to [0,1] before pooling (raw reported).
- Bias: F_sh is a ceiling statistic; it cannot distinguish "removes fault and restores right answers" from "removes fault, outputs other wrong numbers".

## 3. Power / false PASS (400 simulated reruns x B=300 nested bootstrap, PASS = >=3 testable, pooled F_sh lo >= 0.6, >=3 facts F_sh >= 0.7, pooled recovery point >= 0.5; accuracy/gate not simulated)
| true tool | P(PASS) clipped | (raw) | median lo | median rec |
|---|---|---|---|---|
| as in run 18 | 1.00 | 0.99 | 0.99 | 1.12 |
| = placebo | 0.00 | 0.00 | 0.00 | 0.00 |
| garbage: f=0, right = placebo | **0.00** | 0.00 | 1.00 | 0.00 |
| garbage: f=0, right = 0 | 0.00 (all NaN) | 0.00 | NaN | -0.17 |
| f=0, recovery 0.4 | 0.003 | 0.00 | 1.00 | 0.40 |
| f=0, recovery 0.6 | 1.00 | 0.99 | 1.00 | 0.61 |
| half tool (f x0.5, rec 0.5) | 0.00 | 0.00 | 0.45 | 0.50 |
| 80% tool | 1.00 | 1.00 | 0.78 | 0.81 |
Conclusion: F_sh alone gives lo=1.0 for a garbage tool (false PASS if recovery were dropped). The recovery >= 0.5 criterion is what blocks it, and it does so sharply (true rec 0.4 -> 0.3% PASS, 0.6 -> 100%). Recovery is therefore the load-bearing criterion, not a side check.
The f=0,right=0 garbage gives sh(tool)=0/0=NaN; with nanmean it would silently drop facts -> must be fail-closed.
Limitation: resim keeps the same 3 seed models and 4 facts; new facts/seeds add between-fact variance not modelled here. Power for a run-18-like tool is ~1 with margin (lo 0.99 vs 0.6, rec 1.12 vs 0.5).

## 4. Recommended final thresholds
1. Planted rule: keep 0.40 / 0.05 / 20, and apply the n>=20 floor to the placebo arm too (pooled over seeds per fact, >= 60). 0.30 buys little.
2. F_sh: clip per fact to [0,1] before pooling; pre-register that sh(arm)=NaN (f+r=0) makes that fact count as FAIL (no nanmean dropping).
3. Keep pooled F_sh lo >= 0.6 and >= 3 facts F_sh >= 0.7 (they bind only for partial tools: half tool lo 0.45 fails).
4. Make recovery co-primary with uncertainty: pooled recovery point >= 0.5 AND bootstrap 2.5% >= 0.25 (run 18: 1.12, lo 0.93, passes easily); report per-fact recovery (qt>pt CI [0.22,1.67] is wide because clean right rate is only 0.14-0.23).
5. Report absolute-rate F as secondary (run 18: equals F_sh within 0.1 except dime 1.95).
6. Honest wording: thresholds were calibrated on run 18 data which the tool passed; state that the rule was chosen post hoc, that run 18's facts are excluded, and that the decisive guards (recovery, NaN fail-closed, clipping) were added specifically to block share-metric gaming.
