# Prover review: DESIGN20.md sections 4-5 (2026-12-19)

## Ambiguities and proposed wording
1. **Distance.** "x% from y" = |x-y|/|y|. Targets ">= 5% apart" = |a-b|/min(a,b) >= 0.05, checked against gold AND every "also right" gold. Then right (1.5%) and hit (1%) windows never overlap and no answer hits two targets: no ties possible; assert it in bank20.py.
2. **Wrong / none.** right = within 1.5%; none = no parsable number; wrong = numeric and not right. BARE: "wrong on >= 4 of 5" counts wrong OR none (a missing recall is a fault); log none apart. APPLIED: none is never a hit, not in W.
3. **Parsing.** First number after the prompt (FAST) or `</think>` (THINK); strip commas; accept 1e-3, a/b.
4. **Rounding at tiny targets.** Hit if within 1% OR equal to the target rounded to the answer's own decimal places (same for right).
5. **Bare gold.** Each phrasing stores its own gold (v or 1/v); reciprocal = wrong.
6. **Methadone stale target.** One stale target per item: mult x tier(D), tier by CDC 2016 (1-20 mg/day 4, 21-40 8, 41-60 10, >= 61 12), D = the item's daily methadone mg; for "mg needed for target MME", D = gold mg. Dropped if within 5% of another target.
7. **p0.** Pairs (wrong answer i, other item j, same fact and shape, i != j); hit = within 1% of any of j's targets; drop pairs whose target lists overlap. **Compute p0 per fact (pooled over its shapes), floor 0.02**, not pooled over facts (see below).
8. **Test.** Use the exact conditional: P(X >= hits | n = W, p = p0), W = numeric wrong answers of that fact, alpha = 0.05/18.
9. **Go rule scope.** Section 2 excludes THINK-ONLY from GO; the owner's note says "3 facts wrong in any mode". Fahan picks one before freeze.

## False-positive rate of the APPLIED rule (quick calc)
Assumptions: 20 independent items/fact, wrong rate w, each wrong hits with true chance p0, facts independent.
| w | p0 | P(fact fires) | P(>= 1 of 18 fires) |
|---|---|---|---|
| 0.6 | 0.05 | 1.8e-4 | 3.3e-3 |
| 1.0 | 0.05 | 1.8e-3 | 0.033 |
| 1.0 | 0.10 | 2.3e-3 | 0.040 |
Right p0: family-wise <= 0.04; 3 false facts ~ 1e-5. **Weak link:** if one fact's true chance is 3x the pooled p0 (e.g. MME "no conversion" is a natural guess), P(>= 1 false fact) rises to 0.3-1.0. Hence per-fact p0 (item 7). Not checked: dependence between items of one shape.

Calc: exact binomial, halves of 10, Bonferroni k per (w, p0), k >= 5.
