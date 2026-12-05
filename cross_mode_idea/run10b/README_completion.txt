Run 10b took two Kaggle sessions.
  xmode10b_results_session1.zip  first session (Nov 29-30): 30 of 39 jobs, stopped at the time limit.
  xmode10b_results.zip           completion session (Dec 5, xmode10b_completion.ipynb): all 39 jobs. The 30 first-session
                                 results inside it are byte-identical to session 1's; the 9 new jobs are LAB/SC/N0 seed 72
                                 (both faults), WC P s72, WC H s71 and s72.
  WCH_s71 and LABP_s72 ran out of GPU memory once and finished on the automatic retry (generation batch 16).
report_x10b.txt, summary_x10b.json and recheck_from_raw_files.txt now cover all 39 jobs.
offline_check_false_alarms.txt: rerun on all 39 jobs (only the WC row changed; A4/A5 already had 3 seeds).
offline_fix_labels_by_seed.txt (source/offline10b_labels.py): post hoc look at why SC was weak on seed 72.
