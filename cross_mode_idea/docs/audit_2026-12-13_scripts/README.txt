Scripts of the second audit pass (2026-12-13). They read each run's results zip unpacked to /tmp/z/runN
(for z in runN/*_results.zip: unzip -q $z -d /tmp/z/runN). Run with python3 -I.
leak.py          train vs test overlap (id, text, number-masked text) for every data folder
labelleak.py     repair-label and replay questions vs probe questions
recheck123.py    runs 1 table recomputed from raw rows vs summary_x.json
recheck23.py     runs 2 table recomputed from raw rows (compare with report_x2.txt)
hashseed.py      config hashes per run; identical results across seeds
partial_rule.py  planted fault answers re-derived with one replacement per number (finds the 9 + 6 partial-rule items)
wc_length.py     run 10b: share of WC thinking examples longer than 1,024 tokens (length fitted on the replay traces' token counts)
