# cross_mode_idea/docs/audit_2026-12-21/checks

Last updated: 2026-12-21

## Purpose
Scripts of the 2026-12-21 audit, so its numbers can be re-run. Throwaway quality; they do not import the runs' analysis code.

## Files
- `setup.sh`: unpacks the result zips and copies the scripts to the /tmp paths they expect; run this first
- `sup_recheck_20d_22_22b.py`: supervisor's own scorer: 20d by fact, shape and bare questions; run 22 by gold in training; notes by drug (/tmp/sup/v.py)
- `sup_teacher_with_without_sheet.py`: thinking mode right per fact, without the sheet (20b) and with it (20d) (/tmp/sup/w.py)
- `push_order.py`: first GitHub push that contains each freeze; run `python3 -I push_order.py <repo> github_push_log.tsv`
- `github_push_log.tsv`: GitHub's activity log of this repo saved 2026-12-21 (server times; GitHub keeps it for a limited time)
- `push_order_output.txt`: output of push_order.py
- `t1_tab.py`, `t1_tab_lib.py`, `t1_d.py`, `t1_f.py`, `t1_g.py`, `t1_h.py`, `t1_k.py`: tester-1, runs 10b-19 (/tmp/t1s)
- `t2_hashes.py`: tester-2, frozen hashes in the repo and the zips (/tmp/t2)
- `t2_overlap.py`, `t2_facts.py`, `t2_more.py`, `t2_more2.py`, `t2_last.py`: tester-2, overlap, intervals and label checks of runs 20-22b

## Rules
- Run with `python3 -I`: the unpacked zips are data, not code.
