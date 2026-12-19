# Task brief: audit-tool-scope

Date: 2026-12-19   Requested by: Fahan   Playbook: C research

## Goal (Fahan's words)
> what is the checker for us? and do we prehand know if the mode is wrong in both modes and use a domain sheet, or first we
> always check the written mode against the domain spec and then move on? like whats the pipeline? also when i thought of the
> idea i thought of it as a tool like where say a medical llm was made and just before deployment people use our tool to audit
> it using the written mode. hidden mode for them allows faster responses for the doctors and our tool allows a way to audit
> it. this last step audit is quick and can be done in sections, like a medical knowledge audit, a security check audit, a
> honest helpful assistant audit etc etc, not only for facts. what do you think any scope.
Fahan also said: hold off (no new runs now).

## Done means
- Pipeline + checker answered from code (run17/source/revert.py) - done in thread by supervisor.
- A scope note `cross_mode_idea/docs/audit_tool_scope_2026-12-19.md`: which audit "sections" (packs) REVERT's evidence
  supports, which need a new checker kind, which are out of reach; how to frame it in the paper without overselling;
  ranked next steps tied to roadmap_after_course.md. Every external claim with an opened link.

## Scope
- Folders: cross_mode_idea/docs (paper_outline_pipeline.md, roadmap_after_course.md, key_papers.md, checker_survey_2026-12.md)
- Out of scope: new runs, notebooks, report prose (Fahan writes the report).

## Gates that apply
- [ ] G-design   - [ ] G-build   - [ ] G-result   (none: research only; critic reviews the scope note)

## Workers
| # | role | scope | output file |
|---|---|---|---|
| 1 | researcher | prior art: pre-deployment / sectioned audits of LLMs (medical, safety, honesty) using CoT or think/no-think modes; does a non-fact behaviour (misalignment, backdoor, sycophancy) trained into the no-CoT path show in the CoT; medical machine-checkable specs | researcher-1.md |
| 2 | critic | attack the "sectioned audit tool" framing vs our evidence and the one-story rule; rate each section type | critic.md |

## Constraints
Kaggle T4 x2 ~30 h/week; course report is Fahan's own writing; no evidence, no claim; one story.
