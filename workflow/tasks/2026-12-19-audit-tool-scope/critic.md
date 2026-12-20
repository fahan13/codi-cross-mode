# critic report: audit-tool-scope

Scope: attack Fahan's "sectioned pre-deployment audit tool" framing (medical LLM, fast mode for doctors, audits in sections)
against our evidence and the one-story rule.   Date: 2026-12-19

## Verdict
PROBLEMS FOUND. The framing is fine as a direction; as a claim today it is far wider than the evidence. One section type is
supported (numeric spec facts + arithmetic). No blocker for the course report if it stays a "future work" sentence; one
blocker for the paper (who does the detecting).

## 1. Section types
| Section | Rating | Why |
|---|---|---|
| Unit/dose arithmetic (mg/g, mL/L, percent) | **supported now** (narrowly) | Leaks into writing (run 12: 38% vs 0%, outline :143); table checker 88% recall / 5% FA (outline :146); repair on drawn facts incl. g>mg, m>mm (run19/report_x19.txt:29-33, F_sh 1.00). Planted, 1.7B, templated questions. |
| Other medical facts (max daily dose, interactions) | plausible, one new checker kind (lookup table with non-multiplier relations; roadmap :26 #9) | Lookup is mechanical; leak of non-numeric facts untested. |
| Clinical judgement / "medical knowledge" broadly | out of reach | No mechanical checker; judges up to 4B miss even the loud unit fault (outline :149). |
| Procedural rules | arithmetic: supported (P 0.98, outline :201); set-up errors only half (0.56, outline :177); other rules: plausible with an executable spec (roadmap :25 #8) | Executable checker exists; repair is meaningful because labels can be filtered. |
| Policy/security ("never reveal X", refusals) | not supported; testable but off-story | A string checker reads the fast output directly, so the written mode adds nothing to detection. Leak of such faults untested; RL-planted biases often do not show in CoT (roadmap :34). |
| Honesty/helpfulness | out of reach | The one behavioural fault we planted, hint-following (sycophancy-like), gave transfer WEAK tau 0.56, check FAILS (false alarm 0.708), no repair (run10b/report_x10b.txt:66-67, 85-92). No mechanical checker; judges fail. |
| Triggered backdoors | out of reach | The audit quizzes the spec's facts without the trigger (revert.py:6, 48-54); untested (roadmap :35 #13). |

## Findings
| # | severity | finding | evidence | fix |
|---|---|---|---|---|
| 1 | **blocker (paper)** | "Audit through the written mode" is not what the tool does for detection. `audit()` asks BOTH modes the bare facts and flags facts *either* mode gets wrong; the fast mode is checked directly against the spec. The written mode decides the route and makes repair labels. A reviewer: "with a spec, quiz the fast mode; why the written mode?" | run17/source/revert.py:6, 48-54, 57-58; run15/source/xmode15.py:66-68 | Say it as: detection = spec quiz of both modes; the written mode's value = label-free *repair* (run 19 tool 1.00 vs spec-in-prompt 0.32, report_x19.txt:33, 53) and readable evidence (wrong fact stated, outline :144). |
| 2 | major | Bare-fact audit misses "recites but does not use": after step 1, F dozen s80 says 12 in both modes yet uses 10 on word problems; ROME edit the same (share 0.00). | run17/report_x17.txt:21, 59; outline :195, :211 | List it in the limits; any pack needs a word-problem probe, not only bare facts. |
| 3 | major | The final pass/fail step is weak. G17 passed 1/5 fixed models in run 19; its threshold was chosen after run 16. An audit tool's deliverable is that verdict. | run19/report_x19.txt:64-66; outline :210; roadmap :48 | Do not claim "certifies"; report gate power; redesign (roadmap :48). |
| 4 | major | Latency for doctors is unmeasured. No timing in any report; step open. | roadmap :17 #5, :13 #1 | Drop the speed claim until #5 is done. |
| 5 | major | Planted faults only; natural-error repair failed (run 9). An audit tool must find faults nobody put there. | CLAUDE.md run 9 row; outline :180; novelty_mix_and_match_2026-12-19.md sec 0 | Say "planted by SFT, blind to which fact" (report_x19 line 17: 3/4 testable). |
| 6 | major | Medical framing invites safety claims we cannot back: one 1.7B model, 3 seeds, clean control fast acc 0.158 vs untouched 0.413. | report_x19.txt:50; novelty_mix_and_match_2026-12-19.md sec 0 | Use "unit conversions of the kind used in dosing" as a motivating example only. |
| 7 | minor | Audit flags more facts than were planted (TB s80: 8 facts), so precision is unknown. | run17/report_x17.txt:18 | Count flagged vs planted per model from saved files (0 GPU-h). |
| 8 | minor | "Sections" = spec packs, but only one pack type exists (multiplier tables: units24, official29). | revert.py:3, 37-44 | Call it "one pack type tested". |

## 2. What to say
Safe: "REVERT audits and repairs spec-checkable faults in a hybrid model's fast mode before deployment. A spec pack = a fact
table or executable rules + a pool of domain questions + a checker; we test one pack type (numeric conversion facts), and the
design admits others." Avoid: medical safety, "certified", "not only facts", latency gains, "honesty/security audits",
"audit through the written mode" for detection, completeness (a fault outside the spec passes, outline :51).

## 3. Reviewer's first questions
1. Why the written mode, if the spec quiz finds the fault? (finding 1)
2. Any natural fault? (5)  3. Second model? (roadmap :23)  4. Recite-but-not-use gap (2)  5. Latency number? (4)

## 4. Next steps after the course (one story)
1. **#7 natural faults** (+3..4 if positive, roadmap :24): without it "audit tool" is a planted-fault demo.
2. **#8 procedural pack** (+1..3, roadmap :25): a second checker kind makes "packs" real, not one table.
3. **#5 cost-latency table** (+1, roadmap :17, mostly from logs): backs or kills the "fast for doctors" premise.
#6 (second family, +3..5) stays the biggest paper gain overall but is not specific to this framing. Policy, honesty and
backdoor packs: leave out (no checker, or off-story).

## Not checked
- External literature (researcher-1's job); no link opened by me.
- Whether TB s80 extra flags are collateral damage or false alarms.

## Files I changed
- workflow/tasks/2026-12-19-audit-tool-scope/critic.md: this report (only file).
