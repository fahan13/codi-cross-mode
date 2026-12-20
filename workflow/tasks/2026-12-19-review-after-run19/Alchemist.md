# Alchemist (numbers, ML recipe): review after run 19, 2026-12-19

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

## 6. Not checked
- Bootstrap CIs (not re-run).
- The beacon value.
- Run 20 screen results (not back yet).
- How DESIGN20b will feed sheet20's unit names into needs(), for example on MME questions.
- Run time of dose prompts on a T4.
- The untouched model's number-only accuracy (fix 3 measures it).
