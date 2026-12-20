# INTJ (16-minds): review after run 19

2026-12-19. Read the brief's files, my 12-17 report, and run19/source revert.py, factcheck12b.py, xmode19.py. Run 20 results not seen.

## 2. The one structural insight
Repair is solved on our own test bed: F_sh 1.00 (run19/report_x19.txt:33). More planted-fault runs add nothing. Every remaining
point lies outside the closed loop: faults we planted, questions we templated, a fast mode our training already cut from
0.413 to 0.158 (report_x19.txt:49-50). Run 20 is the only experiment that leaves the loop. The limit is existence, not
efficacy. And the frozen tool cannot read the dose sheet (W3): the critical path is code, not GPU.

## 4. Top weaknesses
- W1 Planted faults only. Untouched model: 29/29 unit facts right (run20/DESIGN20.md:11-12); natural repair failed (CLAUDE_HANDOVER.md:38).
- W2 No natural-question evidence: report_x19.txt:45, :70 ("natural: yes (0 assessed)").
- W3 Phase 2 cannot use the frozen tool as DESIGN20.md:108 assumes. install_spec reads "values", "units", "number_words"
  (revert.py:47-50); sheet20.json has none (json keys: name, version, date, about, methadone_tiers_2016, entries; fields
  value, also_right). The checker needs the exact factor string (factcheck12b.py:70-83): "x 0.0555" for "/ 18" is flagged.
  s1_check skips non-whole values (revert.py:139-140).
- W4 Damage read against a damaged control: 0.158 vs 0.413; E5 = full recipe, true answers (run18/DESIGN18.md:89). Gate 1/5 (report_x19.txt:66).

## 6. Not checked
Run 20 results; Kaggle quota left and reset day; whether read_after_step1 holds fast answers, and its F_sh; checker false
alarms on real dose traces (code read, not run); bootstrap CIs; beacon; other panel reports; papers after 17 Dec; 8-12 GPU-h with 1024-token THINK.
