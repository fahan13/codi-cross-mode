# Summary: use-check-medcalc

Panel: agentic-council Skeptic + Strategist, 16-minds INTJ + ENTP (panel-*.md); tester-1 (offline, post hoc).
Verified by supervisor: tester numbers re-read from offline_use_check_out.txt (hour>minute A4U 0.53/0.32/0.07; day>hour
false alarm 0.87-0.92); s1_check present in run18/source/revert.py:18-22, 123-160 and run19 (report_x19.txt:23-25 "step-1
check ok"); MedCalc-Bench text opened (hf papers 2406.12036: 55 calculators, 1047 items, GPT-4 best 50.9% one-shot CoT,
Dosage category 2 calculators / 40 items); v1.2 dataset is ungated on HF, v1.0/v1.1 gated.

Decisions:
- R1 recite-but-misuse: partly addressed already (s1_check since run 18). Open gap = facts recited right but misused. The
  offline use check shows the signal (hour>minute on A4U s80/s81) but it is post hoc, its 0.10 calibration was chosen after
  seeing false alarms, it changes no run 17 route, and it misses "a dozen is 12 ... 4 x 10". Report as a known limit with
  post hoc evidence, not a fix. Real fix (INTJ + ENTP): applied probes graded on the final answer. Live test after the course.
  Open (Skeptic): one row per planted fact incl. foot>inch, minute>second.
- R2 MedCalc: GPT-4 50.9% = context only, never a comparison. Fair claim = fast-mode accuracy before/after REVERT vs placebo in
  one model. Screen first (1-2 GPU-h) with a kill rule written before it and error types sorted; full run only if it passes.
  Recommend after 28 Dec (Strategist: optional before only if back by ~22 Dec).
- R3: cross_mode_idea/practicality/ made, labelled ideas-not-results, with must-not-claim list. Thought Crime 13% kept only
  as a labelled hypothesis.
- WORKFLOW.md: path-navigation rule + scale panels to the stakes (Fahan's asks).
