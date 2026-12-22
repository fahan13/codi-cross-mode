# Run 26: open fixes before the freeze (2026-12-22, work paused here)

The notebook is NOT in this folder on purpose: it was built and rehearsed, but finding 1 below would give wrong MMLU numbers. Fix, rebuild with
source/build_nb26.py, rehearse, freeze, then hand it over. Findings are from the independent tester (its evidence was run on the tiny stand-in and run 23's real files).

1. BLOCKER, analysis_x26.py read_letter: "The correct answer is B. Option D is wrong" is read as D, because "is" or ":" is optional in L_SAYS. It hits the
   untouched model, which explains its answers, and so could hide damage. Make "is" or ":" required, allow \mathrm, \mathbf, \textbf in L_BOX, add these cases to test_26.py.
2. analysis_x26.py: failed or absent GSMS and OFF reads are not listed as missing. List them with the error's last line.
3. run26.py: a resume does not retry a failed secondary read. Delete results that have "failed" at resume.
4. analysis_x26.py: the "cause" and MMLU wording must need a DAMAGED or LARGE DAMAGE verdict for primary reads, not only an interval below 0.
5. build_nb26.py: "IFEval checker: ready" can be printed without the punkt_tab data. Call count_sentences("A. B.") in that check.
6. run26.py find_adapters: compare two same-named adapters by sha256, not by size.
7. run26.py: a bad optional extra arm (run 25's NREP) must be skipped and reported, not stop the run.

Checked and fine: the placebo retraining repeats run 23's training call exactly (1,159 examples, 5,448 steps, seed 201032); the full rehearsal, one without saved adapters
and a resume all finish; the verdict rules agree with a second implementation; the IFEval loop agrees with the official one.
Not checked: a real GPU, two workers at once, real memory use and run time, the real MMLU and IFEval files.
Also to do: merge main (new workflow, PR 42), run tools/check_cuts.py on the rehearsal output. reads26.py must not change: run 25 is frozen with it.
