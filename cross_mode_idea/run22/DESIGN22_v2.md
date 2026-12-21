# DESIGN22 v2: run 22 re-frozen with the run 20d pilot's settings (written 2026-12-21, before run 22 or the pilot made any data)

Why: Fahan and the coordinator (2026-12-20 23:21Z) held run 22 until the run 20d pilot sets REVERT's best settings, so the
format test compares the frozen script with the best REVERT, not run 20b's. Run 22 had made no data, so this re-freeze sees
nothing. DESIGN22.md stays the design; this note lists the only changes. Code: source/run22v2.py, source/analysis_x22v2.py.

## Unchanged
Facts, the four formats, items and seeds (run22.make_items, seeds 201-203), the frozen script (script22 v1), arms SCRIPT,
ORACLE, PLAC, TOOL, U, training seeds, the reader, the verdict and its rules (analysis_x22.analyse), the chart.

## Changed (read from the FINISHED pilot's raw results by its pre-registered rules; no hand choice)
- Training length: every trained arm gets round(S* x pool size / 844) steps (the pilot's S* is a step count on its 844-item
  pool; this keeps the pilot's number of passes over the data). The same for SCRIPT, ORACLE, PLAC and TOOL.
- REVERT's labels, by the pilot's label source:
  - "sheet-reading tutor": the untouched written mode answers each pool question with the sheet in its prompt (the pilot's
    own tutor function, the same 18-fact sheet), greedy or the 4-sample vote, the checker as filter or flags only, as the
    pilot picked. Every arm then starts from the UNTOUCHED model (no step 1 exists, so the "step 1 only" row is dropped).
  - "run 20b route": run 22 exactly as frozen (start from run 20b's step-1 states, LAB22 labels, checker), steps changed.
- CEILING STOP in the pilot: this re-freeze does not apply; the original frozen run 22 notebook is the one to run.

## Note for reading the result
In the tutor route REVERT, SCRIPT, ORACLE and placebo all start from the untouched model, so the comparison stays like for
like. The written mode reads the 18-fact sheet while it labels: the repair is sheet-assisted, as in run 20d.
