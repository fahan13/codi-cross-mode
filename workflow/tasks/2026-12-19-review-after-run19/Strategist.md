# Strategist: review after run 19 (2026-12-19)

Judgment, not measured. Paths under cross_mode_idea/.

## 3. Top weaknesses
1. Planted faults only: run19/report_x19.txt:73-74; natural repair failed in run 9 (CLAUDE.md:20).
2. Damage reference: clean fast 0.158 vs untouched 0.413 (report_x19.txt:49-50); "drop <= 0.4 pts" is vs that control.
3. Thin base: 3 testable facts (:17), 3 seeds, bound near worst seed (:41), no natural questions (:44-45), one model (:74).
4. Detection is a bare quiz, no written mode needed (docs/audit_tool_scope_2026-12-19.md:15-17); "context distillation +
   filter" (docs/key_papers.md:16) is answered by the prompt row only (report_x19.txt:53-56).
5. Gate passes 1/5 fixed models (report_x19.txt:66): no "certify" claim.

## 6. Not checked
How Kaggle bills T4 x2 and when quota resets; whether run 19 adapters still exist (6, 9); whether the spec checker reads
dose questions beyond the s1_check lines; run 20 results; new papers (Scout's scope).
