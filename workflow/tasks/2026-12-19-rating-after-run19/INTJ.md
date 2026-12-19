# INTJ (16-minds): rating after run 19

2026-12-19. Read the brief's files, my 12-17 report, and run19/source revert.py, factcheck12b.py, xmode19.py. Run 20 results not seen.

## 1. Score now: 66/100
A real blind PASS, and the prompt baseline (0.32) closes the biggest gap. But natural questions: 0 assessed, so it is a
templated-only PASS: 64-66 on the anchor's own table (docs/audit_2026-12-17/Strategist_paper.md:135). +2 baseline, -1 gate and
damaged control. The 70-72 estimate (shortlist_novelty_2026-12-19.md:13) used the wrong row.

## 2. The one structural insight
Repair is solved on our own test bed: F_sh 1.00 (run19/report_x19.txt:33). More planted-fault runs add nothing. Every remaining
point lies outside the closed loop: faults we planted, questions we templated, a fast mode our training already cut from
0.413 to 0.158 (report_x19.txt:49-50). Run 20 is the only experiment that leaves the loop. The limit is existence, not
efficacy. And the frozen tool cannot read the dose sheet (W3): the critical path to 28 Dec is code, not GPU.

## 3. Run-20 scenario scores (run 20 alone; fixes add on top)
| Scenario | Score | Why |
|---|---|---|
| (a) STOP | 65 | honest negative; dose framing loses its data |
| (b) GO only | 68 | real faults in an untouched model; detection only, which needs no written mode (docs/audit_tool_scope_2026-12-19.md:16) |
| (b2) GO, audit change | 67 | audit blind to misuse, but confirms use-vs-recite in the wild; step 2 runs whatever the audit says (xmode19.py:512-516) |
| (c) phase 2 wins | 73 (71 if damage read only vs placebo) | answers "planted only"; still one model, 3 seeds, templated items |
| (c2) phase 2 loses | 62 | second natural failure after run 9 (CLAUDE_HANDOVER.md:38) |

## 4. Top weaknesses
- W1 Planted faults only. Untouched model: 29/29 unit facts right (run20/DESIGN20.md:11-12); natural repair failed (CLAUDE_HANDOVER.md:38).
- W2 No natural-question evidence: report_x19.txt:45, :70 ("natural: yes (0 assessed)").
- W3 Phase 2 cannot use the frozen tool as DESIGN20.md:108 assumes. install_spec reads "values", "units", "number_words"
  (revert.py:47-50); sheet20.json has none (json keys: name, version, date, about, methadone_tiers_2016, entries; fields
  value, also_right). The checker needs the exact factor string (factcheck12b.py:70-83): "x 0.0555" for "/ 18" is flagged.
  s1_check skips non-whole values (revert.py:139-140).
- W4 Damage read against a damaged control: 0.158 vs 0.413; E5 = full recipe, true answers (run18/DESIGN18.md:89). Gate 1/5 (report_x19.txt:66).

## 5. Fixes ranked by score per GPU-h (~30-35 GPU-h)
| # | Fix | GPU-h | Gain | Who, when |
|---|---|---|---|---|
| 1 | Dose pack: sheet20 adapter, checker with tolerance, reciprocals, decimals; revert.py unchanged (disclose skip); tests. Start now, any outcome | 0 | enables (c) | Claude + testers, Sat-Sun |
| 2 | DESIGN20b now: damage vs UNTOUCHED model and placebo; fresh items; cutoff Wed 23 23:59; predict THINK-OK misuse fixed, both-mode misuse not | 0 | +1 | Claude, Sat |
| 3 | Step-1-only row: TB_s93-95.json hold read_after_step1, 200 rows each (xmode19.py:505); with prompt 0.32 and tool 1.00 = 3 of 4 ablation rows; post hoc file | 0 | +1..2 | Claude, Sun |
| 4 | Relabel run 19 "templated, natural 0 assessed" | 0 | avoids -2 | Claude, Sun |
| 5 | Why E5 loses 25 points, saved files | 0 | +1 | Claude, Mon |
| 6 | Beacon by hand (recheck_from_raw_files.txt:30-31) | 0 | protects "blind" | Fahan, 2 min |
| 7 | Phase 2, seeds 1-3 (GO) | 8-12 | +5 / -4 | Fahan runs |
| 8 | STOP: run 21 on run-19 models: wrong-spec, self-distillation without check, neighbour probe | 6-8 | +2..3 | Claude builds, Fahan runs |
| 9 | Phase 2 seeds 4-5, if 1-3 back by Tue 22 | 4-6 | +1 | Fahan |

| Day | GO (b, b2 -> c) | STOP (a) |
|---|---|---|
| Sat 19 | recheck screen, file; fixes 1, 2 | file STOP with hit counts; add no facts |
| Sun 20 | freeze DESIGN20b; b2: Fahan picks by 12:00 (frozen audit recommended); testers; fixes 3, 4 | fixes 3, 4; freeze DESIGN21 |
| Mon 21-Tue 22 | Fahan runs phase 2 | Fahan runs run 21 |
| Wed 23 | cutoff 23:59; recheck; per-fact card | recheck, file |
| Thu 24 | number freeze; Claude hands tables, figures; not back -> (b) | number freeze |
| Fri 25-Mon 28 | Fahan writes; no GPU except crash re-runs | same |

After the course: second hybrid family (SmolLM3-3B / Qwen3-4B) with the frozen tool + dose pack.

## 6. Not checked
Run 20 results; Kaggle quota left and reset day; whether read_after_step1 holds fast answers, and its F_sh; checker false
alarms on real dose traces (code read, not run); bootstrap CIs; beacon; other panel reports; papers after 17 Dec; 8-12 GPU-h with 1024-token THINK.
