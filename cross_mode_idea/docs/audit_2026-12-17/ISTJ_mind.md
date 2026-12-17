# ISTJ_mind: record-keeping and reproducibility audit

Scope: CLAUDE_HANDOVER.md, record/README.txt, record/build/project_record.html, runN/ layout, pre-registration evidence, cross-doc staleness, reproducer pitfalls. Repo read only; zips unpacked to /tmp/ISTJ_mind/.

## What I checked and found sound (stated first, because it is the bulk of the record)

1. **Code that ran = code that is committed (runs 11-17).** Every .py and DESIGN*.md inside each results zip (xmode11 ... xmode17, 15a, 15b) is byte-identical (`cmp`) to the file in `runN/source/` or `runN/`. No silent post-run edits.
2. **Designs predate results, runs 4-17.** Runs 4-10b: the DESIGN*.md copied into the Kaggle results zip is byte-identical to the committed one, and its zip mtime precedes most job outputs. Runs 11-18: no DESIGN file was modified in any results commit (`git log -- runN/DESIGN*`). DESIGN15 was edited once after its build commit (6a514ee, 12-13 11:00, "drops over-long thinking examples"), but the 15a zip contains the post-edit DESIGN15/xmode15.py, so 15a ran on the audited version. Run 12b's notebook/prep change (6e67839) predates its results (950a8c9) and is disclosed.
3. **Run 18 freeze hash reproduces.** Recomputed `freeze_hash` over the 17 FROZEN files from repo: `729081d9...9825` = `run18/FREEZE.txt`. Commit ad2ed0a (01:28Z) is on origin/main, before the 06:00Z beacon pulse.
4. **Pins.** Qwen3-1.7B pinned to `70d244cc...` (xmode10b.py:48, reused through run 18); GSM8k-Aug via `AUG_REV`; transformers 4.52.4 / peft 0.15.2 asserted in CELL 2; seeds fixed in config (run 18: 90-92); Kaggle input paths are glob-discovered with clear STOP messages, not hard-coded to one user.
5. Every run 4-17 has DESIGN + report + recheck + results zip; runs 5+ have source/; runs 10+ have summary/selfcheck JSON. Failed attempts are filed (run10/second_run, run12/first_attempt, run2 later-edit notebook marked "not run").

## Findings, ranked

### MAJOR
M1. **Pre-registration for runs 1-10b rests only on Kaggle zip mtimes, not on git.** All of runs 1-10b arrived in one import commit (2168dde, 2026-12-05) after they were run. Runs 1-3 have no DESIGN inside their zips at all. Git author dates are also self-set, so even runs 11-18 are only as strong as "same author says so". Fix: in the paper, call runs 1-3 exploratory; for 4-10b cite "design file embedded in the run's output archive"; for 11-18 capture GitHub's server-side push time (`gh api repos/<owner>/<repo>/events` or activity log) per DESIGN commit into a `record/preregistration_evidence.txt` now, before events expire (~90 days). For run 18, add the GitHub push time and the beacon pulse URL to FREEZE.txt after the run.
M2. **Run 18 freeze hash does not cover the engine.** FROZEN (xmode18.py:42-43) omits the 11 engine modules copied from run 10b's notebook (codi_v2, xmode, xmode4, qmodel, xmode10b, analysis_x, ...; build_nb18.py:16) and the notebook's own main-run cell, though xmode18.py:22-29 imports them. A Kaggle-side edit to those cells would pass the hash check. Risk is low (they are fixed in git ad2ed0a), but the claim "frozen files cannot be changed without changing the hash" is broader than what is hashed. Fix: do not touch the notebook; in the report state that the effective freeze is git commit ad2ed0a + the 17-file hash, and add sha256 of `xmode18_runner.ipynb` to the run 18 report.
M3. **Six engine modules exist nowhere as files.** codi_v2.py, xmode.py, xmode2.py, synth.py, corrupt.py, analysis_x.py are only inside notebooks/zips (`find` returns nothing). Every run 10-18 imports them. A reviewer cannot read or diff the core engine without unpacking a notebook. Fix: extract them to `engine/` (or run10b/source/) with a note "extracted verbatim from run10b/xmode10b_completion.ipynb" and a sha256 list.
M4. **Stale status statements a reader will trust.**
 - CLAUDE_HANDOVER.md:333-336 says files cover "run1 ... run13", source "run5 ... run12", and run 12b "built, not yet run" (filed 950a8c9). Old "waiting for Fahan" blocks for runs 12b and 14 (lines ~94-112) are still in present tense.
 - record/README.txt:9,19,22,31,39: "runs 1 to 14", "recheck runs 4 to 14", "Status on 2026-12-13", "sections 20-22 are the latest" (record now runs to section 25, run 17).
 - docs/paper_outline_pipeline.md:11,79,195: "pending run 14", run 15b "built, not run".
 - Ratings: handover uses /10 throughout (7, 7.5, "plan towards 8/10", line 102 "RULE SUPPORTED -> about 8") and never states the current 61/100; docs/next_steps_2026-12-16.md and g3 council use /100. Two scales, no mapping. Fix: one "Current rating: 61/100 (scale anchors ...); older /10 ratings are historical" line at handover top; mark old /10 lines as dated history.
 - Handover section 2 "idea in five lines" still describes CODI/calculator/x/10 only; the current object is Qwen3 + REVERT + domain spec. Fix: add a 3-line "current framing" above it.

### MINOR
m1. No requirements file. Library pins live only in notebook CELL 2; torch/CUDA versions are printed but not saved (no version string found in run 17 zip). CPU scripts (recheck*.py, make_record.py: weasyprint, markdown) have no pins. Fix: `requirements-kaggle.txt` (transformers==4.52.4, peft==0.15.2, tokenizers<0.22, huggingface_hub<1.0, torch as observed) and `requirements-cpu.txt`; future runs write VERS line into selfcheck JSON.
m2. "Independent recomputation" (record/README.txt:19) overstates: rechecks are written by the same assistant session after seeing the report. They do recompute from raw rows, which is good. Fix: say "separate recomputation from raw rows by a second script".
m3. Layout drift: runs 1-3 lack report/recheck/source; run 15 holds two runs (15a/15b) in one folder; run 17/18 keep spec JSON both at top level and in source/. Fix: a one-table `RUN_INDEX.md` listing, per run, which of DESIGN/report/recheck/source/summary exist and why absent.
m4. Run 18 notebook header says "about 11 GPU-hours on two GPUs" (build_nb18.py:37) while DESIGN18.md:93 says 21.5 GPU-h / 11 h wall. Wording only; fix in the next build: "11 h wall-clock".
m5. Trained model states only on Kaggle (record/README.txt:21-22); Kaggle outputs can be deleted. Fix: list the exact Kaggle notebook version IDs per run in RUN_INDEX.md.

## Ranked fix list (cheapest high value first)
1. Capture GitHub push times for all DESIGN commits (M1) - time-sensitive.
2. Update handover top (current rating 61/100, current framing, file list through run 18) and record/README status (M4).
3. Extract engine modules to files with hashes (M3).
4. State the true scope of the run 18 freeze in its report; add notebook sha256 (M2). Do not alter run 18 files before the draw.
5. Requirements files + save library versions in selfcheck (m1).
6. RUN_INDEX.md with layout gaps and Kaggle version IDs (m3, m5).
7. Fix paper outline staleness and "independent" wording (M4, m2).
