# Alchemist (numbers, ML recipe): rating after run 19, 2026-12-19

## 1. Score now: 66/100
Every recompute matches. But this is the anchor's "PASS on templated probes only" row, 64-66 (docs/audit_2026-12-17/Strategist_paper.md:135): 0 natural facts assessed (run19/report_x19.txt:7, :70). Plus about 1 for the spec-in-prompt baseline. Held back by 3 facts x 3 seeds and a gate at 1/5.

## 2. Run 20 scenarios (judgment)
| scenario | score | why |
|---|---|---|
| (a) STOP | 65 | an honest pre-registered negative; the core result is intact, the practical story weaker |
| (b) GO only | 67 | natural faults exist and the screen works as an audit; nothing repaired yet |
| (b2) GO, AUDIT CHANGE NEEDED | 65 | shows the bare audit misses misuse faults: a real limit of the tool |
| (c) REVERT > placebo and > spec-in-prompt on fresh items | 73 | first natural-fault repair (run 9 was null); answers "planted by us"; still one model, 3 seeds |
| (c2) REVERT not > placebo | 62 | repeats run 9: the method then holds for planted faults only |

## 3. Number checks (own code, zip read in place, `python3 -I`, scripts in /tmp/alch20/scripts/)
`python3 -I fsh19.py run19/xmode19_results.zip` gave:
```
testable: ['g>mg', 'm>mm', 'gal>qt']      (planted seeds 3/3/2/1)
TOOL: F_sh pooled(testable) 0.996 | recovery pooled(testable) 1.439
SPEC-IN-PROMPT: F_sh pooled 0.321 | recovery pooled 0.276
right rate clean/placebo/tool: g>mg 0.379/0.026/0.426, gal>qt 0.130/0.046/0.208
```
`python3 -I norm_fmt.py ...` gave: clean E5 0.158 (0.140/0.167/0.167), TF 0.157, TB 0.154, SPF 0.127, SPB 0.134, untouched 0.4133 (n 600).
**All match** report_x19.txt:33/48/50/55 and summary_x19.json (pooledS 0.9956, recovery_pooled 1.439). Recovery is above 1 because the tool beats the clean control on right answers. The denominator is small, so the CI is wide.

## 4. Top weaknesses
1. **The 0.158 vs 0.413 gap is mostly a change of read mode, not measured damage.** The fast read is free no-think text, up to 160 tokens (run20/source/qmodel.py:126-128). Training targets are "The answer is N." (qmodel.py:161). Every trained arm answers that way (share 1.000; spec-in-prompt 7196/7200). The untouched model writes working: run 12 A0 0/100 bare (acc 0.36), run 10b A0 0/100 (acc 0.38). So 0.413 is close to run 20's FREE mode (screen20.py:5-6). Runs 10b-19 never measured it number-only. The spec-in-prompt baseline was also read number-only, with no room to write the factor.
2. **Natural rule empty**: 0/0/5/28 natural questions, "natural: yes (0 assessed)" (report_x19.txt:7, :70).
3. **Thin**: 3 testable facts, 9/12 cells planted, recovery CI [0.81, 1.84] (:48), gate 1/5 (:66), bound close to the worst seed (:33).
4. **Phase 2 cannot use the frozen tool with sheet20 as is.** The checker skips factors that are not whole (selffact13.py:56-62; revert.py:128-141). My copy of its regex (factcheck12b.py:70-73) finds 18 for int 18 (True) but not for float 18.0 (False). sheet20: 3 ints, 5 whole-valued floats, 10 not whole. A port is a tool change: new freeze and CPU tests.
5. **Winner's curse**: a fact passes the screen (>= 5/20 hits) with P 0.17 at a true rate of 0.15, 0.59 at 0.25 (binomial). Fresh-item rates will usually fall. No clean model exists, so F needs a fixed floor.

## 5. Fixes, ranked by score per GPU-h (gains are judgment)
| # | fix | GPU-h | gain |
|---|---|---|---|
| 1 | Record and handover, not report prose: run 19 = PASS on templated held-out shapes, natural rule empty; 0.413 is a read with written working, trained arms are number-only | 0 | +1 |
| 2 | DESIGN20b before phase-2 data: decimal-aware checker (or whole-number facts only, said up front) + CPU tests; F = 1 - sh_tool/sh_placebo; no-damage reference = placebo + untouched prefilled FAST; same fresh items for all arms, 30-40 per fact per seed; spec-in-prompt and untouched reads once (greedy); primary pooled over facts + tool < placebo in >= 2/3 seeds | 0 | protects (c) |
| 3 | Untouched prefilled FAST (16 tokens) on the same 600 normal questions (+ THINK on norm 100), inside the phase-2 notebook | ~0.2 | +1-2 |
| 4 | Phase 2, if GO | ~5-8 | +7 (c) / -4 (c2) |
| 5 | Second model or more seeds | 15-25 | +3, after the course |

Fix 4 GPU-h from run 19 job minutes (minutes19.py): TF 51-53, TB 59-66, NF 29-31, NB 19-25. One tool and one placebo model per seed is about 4-5 h, plus reads; DESIGN's 8-12 is a safe cap. Essential arms: TOOL, PLACEBO, SPEC-IN-PROMPT, untouched FAST read. **Power** (power20.py; assumptions, not data): placebo 0.25 vs tool 0.03, 3 facts, 20 paired items per fact per seed. Detection 0.98 if every cell works, 0.80 if 1 in 6 fact-seed cells fails (like run 17 TF s80), 0.58 if 1 in 3. Halving the fault (0.25 -> 0.125) needs ~120 items per arm per fact: not detectable at this size.

## 6. Not checked
- Bootstrap CIs (not re-run).
- The beacon value.
- Run 20 screen results (not back yet).
- How DESIGN20b will feed sheet20's unit names into needs(), for example on MME questions.
- Run time of dose prompts on a T4.
- The untouched model's number-only accuracy (fix 3 measures it).
