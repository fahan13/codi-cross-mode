CODI cross-mode study: project record
======================================

Start with 00_project_record.pdf. It tells the whole story in order: the idea, the setup, every run with its
numbers and what they mean, the limits, and where the files are.

Files
-----
00_project_record.pdf          The full account, runs 1 to 22b (start with the box on page 1).
runN_design_and_report.pdf     For each run: the design that was fixed before the run, and the complete report
                               printed by its analysis script, word for word.
analyses_between_runs.pdf      The offline analyses that shaped the later runs (first check, label quality,
                               trusted answers), word for word.

In the bundle zip (CODI_cross_mode_bundle.zip), each runN/ folder also holds:
  the results zip    every per-problem answer of every arm and seed, the data splits, labels, logs, analysis code
  the design file    DESIGN*.md
  the runner         the Kaggle notebook that produced the results
  report / recheck   the report as text, and an independent recomputation from the raw files (runs 4 to 22b)

Not in the bundle: the trained model states (several GB). They are in the Kaggle notebook outputs
("Xmode3 runner", "Xmode5 runner", the run 6 to run 12 notebooks).

Rebuilding
----------
After a new run, put its results zip in runN/, update build/project_record.html, then:
    python3 -m venv /tmp/recvenv && /tmp/recvenv/bin/pip install weasyprint markdown
    /tmp/recvenv/bin/python build/make_record.py --zip
The bundle is written to CODI_cross_mode_bundle.zip at the repo root (git-ignored).

Status on 2026-12-21: runs 1 to 22b done; runs 23 and 24 wait for Kaggle (12b's first attempt stopped at the input check and is not kept). Run 7 took two
sessions: run7/xmode7_results.zip holds all 39 jobs; run7/xmode7_results_session1.zip is the first session's zip (36 jobs),
kept for the record. Run 10b likewise (xmode10b_results.zip is complete). Run 12's first attempt stopped before any job
and is filed in run12/first_attempt/. The current definition and limits are in ../docs/revert_definition.md, the plan in ../docs/roadmap_after_course.md.

If you give this bundle to an AI assistant
------------------------------------------
Point it at 00_project_record.pdf first (section 1 is a one-page summary with the claims table; section 28
holds the latest runs and the current limits). The runN/report_*.txt and recheck_from_raw_files.txt files are plain
text and hold every number. The results zips are only needed to recompute something.
