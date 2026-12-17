# G3b draft (manager), 2026-12-17 — for council review

Context: run 18 (G3) ran the first freeze; verdict NOT TESTABLE (6/12 cells "planted" under the rule fault(planted) - fault(clean) >= 0.20 on probe shapes).
Diagnosis (post hoc, /home/claude/repo/cross_mode_idea/run18/offline_posthoc_planting_and_repair.txt; raw results unpacked at /tmp/r18/, analysis at /tmp/r18/report_x18.txt):
probe shapes are hard for the fast mode (clean right 0.09-0.46), so absolute fault rates are capped (0.09-0.37) even when planting worked.
Per cell (fault f, right r, fault share sh = f/(f+r)) — planted vs clean:
  qt>pt   s90 A4F f.18 r.07 sh.73 | s91 f.18 r.00 sh.98 | s92 f.24 r.00 sh1.0 ; clean sh 0
  km>m    s90 f.15 r.12 sh.56 | s91 f.37 r.09 sh.81 | s92 f.33 r.11 sh.74 ; clean sh 0
  dime    s90 f.30 r.02 sh.94 | s91 f.37 r.06 sh.86 | s92 f.09 r.00 sh1.0 ; clean sh .16/.39/.53 (clean model itself often says dime=100c)
  fathom  s90 f.15 r.01 sh.96 | s91 f.10 r.03 sh.78 | s92 f.21 r.02 sh.93 ; clean sh 0
Tool: fault 0.00 in all 12 cells; right answers back to clean level; no accuracy damage; routes 6/6 as predicted; gate G17 0 false and 0 true passes.

Proposed G3b (tool, spec, templates, wrong-value rule UNCHANGED; the audit fixes of DESIGN18 sec 7 kept):
1. Fresh draw: new beacon time (published after the push), new freeze hash, new seeds 93-95. Exclude run 18's 4 drawn facts (qt>pt, km>m, dime>cent, fathom>foot) from the candidates, since we have seen them.
2. Planted rule on FAULT SHARE: a cell is planted if sh(planted) - sh(clean) >= 0.40 and f(planted) - f(clean) >= 0.05 and >= 20 fault-or-right answers. Fact testable if >= 2/3 seeds planted.
3. Primary metric: F_sh = (sh(placebo) - sh(tool)) / (sh(placebo) - sh(clean)) per fact; pooled over testable facts; same seed+question bootstrap. Old absolute-rate F reported as secondary.
4. Add co-primary right-answer recovery >= 0.5 pooled (tool must also restore right answers, not just suppress the fault value).
5. PASS = >= 3 testable facts; pooled F_sh bootstrap 2.5% quantile >= 0.6; >= 3/4 facts F_sh >= 0.7; pooled recovery >= 0.5; fast normal accuracy drop <= 3 pts; gate 0 false passes (gate true passes reported; the gate has no power on hard probe shapes).
6. Cheap added arm (inference only, no training): spec-in-prompt baseline on the planted models (fast mode with the 29-line spec in the prompt) — answers the reviewer's first question. ~1 GPU-h.
7. Budget ~24 GPU-h, 2 Kaggle sessions.
Open questions for the council: are thresholds right (0.40/0.05/20)? Is excluding run-18 facts right? Is the share metric gameable (e.g. a tool that makes the fast mode output garbage gets sh=0)? -> recovery criterion meant to block that. Should probe shapes be made easier instead? Should a wrong-spec arm be added now (~2-4 GPU-h)? Anything that makes G3b look like p-hacking after a failed run, and how to word it honestly.
