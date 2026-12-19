# cross_mode_idea/docs

Last updated: 2026-12-19

## Purpose
Notes between runs: surveys, audits, council decisions, next-step plans, paper outline.

## Status
Latest rating: rating_2026-12-19.md (council after run 19: 66/100, run-20 scenarios, fixes by score per GPU-h). Latest plan: next_steps_2026-12-16.md; latest audit: audit_2026-12-17/; latest novelty/odds check: shortlist_novelty_2026-12-19.md (updated after run 19 PASS); audit-tool scope: audit_tool_scope_2026-12-19.md (corrected 12-19: s1_check exists since run 18); roadmap has applied-probe + MedCalc steps.

## Files
- `audit_2026-12-13_scripts/`: scripts of the second audit pass
- `audit_2026-12-17/`: 12-agent project audit
- `audit_2026-12-13.md`: Code and data audit, 2026-12-13 (asked by Fahan before runs 15a/15b)
- `checker_survey_2026-12.md`: Which checker could catch a wrong-fact fault?
- `filtered_self_training_related_work.md`: Related work: filtered self-training, and what our repair step owes to it
- `g3_design_council_2026-12-17.md`: G3 blind test: council decision (2026-12-17)
- `key_papers.md`: living ranked list of the most important related papers (update whenever a paper is found)
- `next_steps_2026-12-13.md`: Next steps after run 13: ranked options
- `next_steps_2026-12-16.md`: Next steps after run 16 (council, 2026-12-16)
- `roadmap_after_course.md`: living post-course plan (gaps, generality, depth), each step tied to a reviewer attack
- `shortlist_novelty_2026-12-19.md`: Shortlist odds, mix-and-match verdict, new papers, ranked improvements (2026-12-19)
- `rating_2026-12-19.md`: council rating after run 19 (66/100), run-20 scenario scores, new findings, fixes ranked by score per GPU-h
- `audit_tool_scope_2026-12-19.md`: which audit sections (spec packs) REVERT fits, safe framing, pipeline as built
- `paper_outline_pipeline.md`: Paper outline: a pre-deployment audit-and-repair pipeline for two-mode models

## Rules
- Any novelty check, audit or researcher worker that finds a relevant paper adds or re-ranks it in key_papers.md.
- When a run, audit or research task finishes, done/dropped/new steps go into roadmap_after_course.md.
- Update this file in the same commit as any change in this folder (tools/check_context.py enforces it).
