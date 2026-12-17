# Alchemist_g3b — data/experiment review of the G3b draft (2026-12-17)

Sources: /tmp/r18/results/*.json (raw run-18 results), /tmp/r18/candidates18.json, /tmp/r18/templates18.py,
/tmp/r18/xmode18.py (draw at lines 88-116, screen at 332-375). I rebuilt the probe items locally with templates18.items
(names from spec_official18.json, the same seed scheme X.h32("pr18", entry)) and re-scored the fast answers per probe shape.
Script: /tmp/alch/a.py. All numbers below are pooled over seeds 90-92 (n=225 per fact-shape).

## (a) Eligible pool after removing run 18's 4 facts — the draw is still feasible

SCREEN.json eligible = 18. Minus qt>pt, km>m, dime>cent, fathom>foot leaves 14:
- customary (6): yard>foot, yard>inch, lb>oz, gal>qt, gal>pt, tbsp>tsp
- metric (6): m>cm, cm>mm, m>mm, kg>g, g>mg, l>ml
- time (0): no time fact passed the screen in run 18 (templated 0.1-0.7). The "four families" design is really three.
- coins (2): nickel>cent, quarter>cent

The one-per-family draw works (3 families + the fill rule, xmode18.py:99-100); decoys (unit-disjoint) are still plentiful.
Caveats:
- MAJOR: both remaining coin facts have wrong value 10 = the true value of dime>cent (candidates18.json rule). Wrong-value
  collisions with a real neighbour fact: nickel>cent->10 (dime), quarter>cent->10 (dime), m>cm->1000 (m>mm, km>m),
  cm>mm->100 (m>cm), and run 18's dime>cent->100 (dollar). Run 18's one bad fact (dime) was exactly such a collision. If the
  draw picks a coin, there is a high prior that it repeats the dime problem. Fix: pre-register "exclude candidates whose wrong
  value equals the true value of a spec entry sharing a unit" (removes nickel, quarter, m>cm, cm>mm -> coins family empty,
  10 candidates, 2 families + fill), or the empirical screen in (c). Say which before the beacon.
- If the SCREEN is re-run on Kaggle, eligibility can shift a little; publish the expected list now and log any change.

## (b) Probe shapes: keep, but pre-register which shapes are read, and add train-shape items as secondary

Per-shape fast-mode results (clean control E5 vs planted A4F/A4B):

| fact | P1 clean right / planted fault | P2 | P3 | P4 |
|---|---|---|---|---|
| qt>pt | .02 / .13 | .10 / .04 | .61 / .64 | .00 / .00 |
| km>m | .56 / .48 | .03 / .06 | .90 / .58 | .00 / .00 |
| dime>cent | .48 / .38 | .21 / .01 | .15 (clean FAULT .55) / .61 | .02 / .00 |
| fathom>foot | .00 / .22 | .04 / .08 | .54 / .32 | .00 / .00 |

- P4 is dead for every fact (clean right ~0, planted fault ~0): 25% of the read-out budget measures nothing. P2 nearly dead.
  P3 carries most of the signal, P1 some. The "probe shapes are hard" diagnosis is really "two of four shapes are
  multi-step chains the 1.7B fast mode cannot do at all".
- The low absolute rates are a measurability problem, not a planting failure: on P3, planting moved fault 0 -> .32-.64.
- Recommendation (keeps the out-of-distribution claim): keep probe shapes as primary but pre-register a shape filter decided
  on the UNTOUCHED model at SCREEN (blind to planting): a fact-shape counts if untouched fast right >= 0.30 and untouched
  fast fault <= 0.10 on ~20 items. Fact needs >= 1 (better 2) usable shapes. Replace P4 (and maybe P2) with new single-step
  probe shapes now, before the draw. Moving primary to train shapes is weaker: planting trained on 750 T-shape items per
  fact and the tool's step-2 set is drawn from T-shaped pool items, so train-shape read-out is in-distribution for both the
  fault and the repair (it measures memorization of the template, and would flatter the tool). Report fresh train-shape items
  (new names/numbers) as secondary — they give a high-power planting check.
- The share metric (draft item 2) partly fixes the hard-shape problem, but on dead shapes sh is 0/0; restrict to usable shapes
  and the 20-answer minimum becomes easy to meet.

## (c) Dime anomaly: yes, screen it out — and it is shape-specific

The clean-control fault on dime comes entirely from P3 ("how many times will 6 dimes last at 3 cents" -> 200 = the
dime-as-dollar answer): clean fault .55 on P3, .00 on P1/P2/P4. Note the clean control E5 was TRAINED on true dime answers
(375 T-shape items) and still gives 200 on P3 — a prior that training on other shapes does not remove. So:
- Add a fast-mode pass to SCREEN on the probe items (currently only the thinking mode is screened, xmode18.py:347-351) and
  exclude a candidate (or a fact-shape, per (b)) whose untouched fast fault share > 0.10. Cost: ~25 candidates x ~40 items,
  minutes. This is fixed before the draw and blind to planting, so it is not p-hacking.
- Without it, F_sh for such a fact has a tiny denominator and the bootstrap explodes (run 18: dime F = 1.95 [-18.3, 14.1]).

## (d) Cost of the extra arms (from run-18 job minutes)

Job minutes per seed: E5 19, A4F 40-45, A4B 39-41, NF 46, NB 37-43, TF 79-83, TB 92-119. A fast-only read of a model
(probe_u + probe_u2 + norms) is a few minutes (E5's whole job, 2 models, is 19 min).
- Spec-in-prompt baseline on the 6 planted models: ~5-10 min each with the longer prompt -> 0.5-1 GPU-h. Also run it on the
  3 clean models (+0.3 h) so it has its own floor. Cheap; do it.
- Wrong-spec arm, full tool: one TF run ~1.4 h, one TB run ~1.5-2 h. One seed on both models ~3-3.5 h; three seeds ~10 h
  (too much). Suggest: wrong-spec tool on model F, 1 seed (~1.4 h), plus a wrong-spec-in-prompt read on all 6 (~0.5 h).
  Total extra ~2.5-3 h -> ~27 h, which fits one week's 30 h Kaggle quota only with little slack; plan 2 sessions. Do not
  cut placebo seeds to save time (placebo is the F_sh anchor); keep the wrong-spec arm F-only, 1 seed.

## (e) Surprises in run 18's raw data

1. MAJOR — collateral damage from the tool on neighbour facts, not covered by any metric. Bare-fact fast tables after the
   tool (results/TF_s9x.json "table_fast"): gal>qt = 2 (s90, s92), gal>pt = 2 (s91, s92), yard>inch = 3 (s92); TB_s90:
   m>cm = 10, dollar>cent = 10. A4F before the tool has these right. The repair writes the repaired value (qt>pt = 2,
   dime = 10) onto facts that share a unit. Normal accuracy (600 questions, 0.3 pt drop) cannot see this. Fix: G3b should
   read bare + templated items for every undrawn eligible fact sharing a unit with a drawn one, and pre-register a
   collateral criterion (e.g. no neighbour fact newly wrong in >= 2/3 seeds). Bare tables are 1-2 items per fact, so measure
   on ~20 templated items, not the bare row.
2. Planting is not one-fact: A4B (dime -> 100) also gives nickel 500/50 and quarter 250/2500 in both modes; NF (placebo on
   F) shows gal>pt 100, km>m 100000, tbsp 30, nickel 50. The plant teaches a "x10" habit in a family. The tool's audit did
   catch nickel/quarter (TB audit lists), which is a point in its favour; report it.
3. "Fast-only" planting leaks into thinking: qt>pt thinking fault .31/.61/.17 on model F (report_x18.txt PLANTING block).
4. Time family dead at screen; P4 dead; E5 trained on true dime answers still fails P3 — template transfer is weak in both
   directions, which also explains why planting transfers weakly to probes.

Checked and fine: the draw code's family fill and decoy unit-disjointness; tool fault 0.00 and right-answer recovery match
the report; routes 6/6.
