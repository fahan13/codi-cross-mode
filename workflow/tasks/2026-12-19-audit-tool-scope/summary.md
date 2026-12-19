# Summary: audit-tool-scope

Decision: REVERT can be framed as a pre-deployment audit of spec-checkable faults in the fast mode, organised as spec packs;
only the units/arithmetic pack is tested. Honesty/security/backdoor sections are out of scope for this mechanism.
Answer: cross_mode_idea/docs/audit_tool_scope_2026-12-19.md.

Verified by supervisor:
- critic: run19/report_x19.txt:33 (pooled 1.00), :53 (spec-in-prompt 0.32), :64-66 (gate 1/5); run17/report_x17.txt:21 (TF s80) - re-read, match.
- researcher-1: opened arxiv.org/abs/2506.13206 - abstract confirms thinking-off finetuning, medical/legal/security sets, CoT
  monitors often fail. The 13% and trigger-articulation figures are from the full text (alphaXiv), not re-checked.
Open: pre-step-2 trace check never built; no timing data; natural faults untested.
