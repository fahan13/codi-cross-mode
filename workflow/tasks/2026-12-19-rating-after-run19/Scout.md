# Scout (council, research and precedent) - rating after run 19, 2026-12-19

Searches this session: 6 alphaXiv discover_papers + 2 WebSearch. Opened = content read through alphaXiv or WebFetch.
No memory used.

## 1. Score now: 66 / 100
Run 19 is a real PASS, but on held-out TEMPLATED shapes only: 0 natural items were assessed (cross_mode_idea/run19/report_x19.txt:7, :70).
The anchor puts that at 64-66 (docs/audit_2026-12-17/Strategist_paper.md:135). The 72 row (:134) needs natural probes too.
Spec-in-prompt 0.32 (report_x19.txt:53) +2; dose framing is a plan (0); new prior art (section 4) -1.
So "70-72" (shortlist_novelty_2026-12-19.md:13) is 4-6 too high.

## 2. Run 20 scenario scores
| Scenario | Score | Why |
|---|---|---|
| (a) STOP, <= 2 fast-faulty facts | 65 | honest scope result; the pilot predicts it (DESIGN20.md:11-12); dose framing loses its evidence |
| (b) GO only, no phase 2 by 28 Dec | 67 | natural fast-mode faults found; detection only, LLM dose errors already known |
| (b2) GO, AUDIT CHANGE NEEDED | 65 | bare quiz misses them: audit gap (DESIGN20.md:82-83); recite-but-misuse is known (key_papers #17-20) |
| (c) phase 2: REVERT beats placebo AND spec-in-prompt on fresh items | 71 | answers "planted only"; 72-73 if a both-mode fact is fixed by the two-step route, ~70 if all fast-only (close to SkipStop/ThinkOPD) |
| (c2) phase 2: REVERT does not beat placebo | 62 | repeats run 9 on Qwen3: "it fixes only what we plant" |
| (extra) beats placebo, not spec-in-prompt | 67 | a live risk (opioid preprint, section 4) |

## 3. Top weaknesses (novelty side)
1. **Score line hides "templated only"** (section 1 evidence).
2. **Natural-fault self-repair is near prior art.** SkipStop (2612.25461) uses "two on-policy KL losses [to] distill the teacher's answers after thinking into the no-think responses", no reference answers; ThinkOPD (2609.37044) likewise. Own part: spec audit, spec filter, two-step route.
3. **Practicality framing exists as a workflow.** Targeted Model Repair (2612.19057): "specify a bounded failure and the behavior to preserve, correct the selected checkpoint", then regression-test; both its repairs cost elsewhere. Cite it for the framing; claim only the mechanism.
4. **Spec-in-prompt may be strong on natural dose faults.** Opioid preprint: a table in the prompt was significant in "11 of 13 models"; MedCalc open book 52% -> 81-85% (practicality/natural_dose_fault_plan.md:13-15). Run 19's 0.32 was on planted faults.
5. **Medical wording invites attacks:** 1.7B model, no clinician, sources disagree (methadone 2016 vs 2022, DESIGN20.md:35), "why not a runtime checker?" (DoseCheck, section 4). Keep the must-not-claim list (practicality/uses_and_ideas.md:38-41).

Q1: shortlist_novelty sec 1-2 verdict holds; nothing pre-empts spec -> thinking -> fast repair or the beacon draw. Corrections: SkipStop was filed "none (different)" unopened (workflow/tasks/2026-12-19-shortlist-novelty/researcher-1.md:26); add Targeted Model Repair.
Q3: dose adds motivation, not method novelty. Use it as one spec pack with official tables; no "medical" in the title. Only (c) makes it evidence.

## 4. New papers (for the supervisor; key_papers.md not edited)
| Title | Id | Link opened | Why it matters | Suggested rank |
|---|---|---|---|---|
| SkipStop: Self-Distilling Whether and How Long to Think without a Verifier (15 Dec 2026) | 2612.25461 | https://www.alphaxiv.org/abs/2612.25461 | label-free think -> no-think distillation; baseline family for natural fast-only faults | Tier 2, next to #9 |
| The Last Mile of Model Safety: Targeted Model Repair (v1 dated 29 Sep 2026) | 2612.19057 | https://www.alphaxiv.org/abs/2612.19057 | audit -> scoped repair -> regression test against a spec; the deployment framing | Tier 2, high |
| Prompt-engineering improves clinical safety of LLMs for opioid equipotency conversion (medRxiv, May 2026, not peer-reviewed) | doi 10.64898/2026.05.06.26352590 | https://www.medrxiv.org/content/10.64898/2026.05.06.26352590v2.full.pdf | 13 LLMs. Naive models repeat the same wrong ratio ("median CV = 0 for all models except DeepSeek-Chat"). A table in the prompt helps. Supports run 20's premise; warns about the spec-in-prompt arm | Tier 3 #29 group; quote numbers only after re-reading |
| Language Models Reject Claims Made in Their Own Explanations (14 Dec 2026) | 2612.22117 | https://www.alphaxiv.org/abs/2612.22117 | models reject 10.8% of their own CoT claims when asked alone; bare quiz and in-use answers can disagree (b2) | Tier 3, near #19-20 |
| On-Policy Self Distillation As Automatisation (10 Dec 2026) | 2612.17319 | https://www.alphaxiv.org/abs/2612.17319 | students "inherit the teacher's trust in context" (spec-in-context teachers) | Tier 3, optional |
| Doximity DoseCheck news (29 Oct 2026; not a paper) | - | https://www.healthcaredive.com/news/popular-ai-models-get-medication-doses-wrong-some-dangerously-doximity/873207/ | a runtime dose checker exists; "why repair weights?" | context only |

## 5. Fixes, best score per GPU-h first (budget about 30-35 GPU-h)
| # | Fix | GPU-h | Gain |
|---|---|---|---|
| 1 | Say "PASS on held-out templated shapes, 0 natural items" wherever run 19 is scored | 0 | prevents -2 |
| 2 | Theirs-vs-ours rows for SkipStop, Targeted Model Repair, and the opioid preprint | 0 | +1 |
| 3 | DESIGN20b: make "REVERT > spec-in-prompt" a co-primary, with a written reading in case spec-in-prompt wins | 0 | protects (c) |
| 4 | Framing: dose = one spec pack; keep the must-not-claim list; no "medical" in the title | 0 | prevents -1..2 |
| 5 | Phase 2 if GO (DESIGN20b frozen by about 22 Dec) | 8-12 | +5 (~0.5/h) |
| 6 | Inside phase 2: an arm with unfiltered thinking labels (the SkipStop/ThinkOPD answer) | +2-3 | +1 (~0.4/h) |
| 7 | If STOP: neighbour probe on run 19 models / 4-row ablation (shortlist_novelty_2026-12-19.md:83, :80) | 1-2 / 2-4 | +1 / +1..2 |

## 6. Not checked
OpenReview; papers after the alphaXiv index edge (~17-18 Dec); Targeted Model Repair beyond abstract, contribution and prior-work lines; the opioid preprint beyond two verified quotes (read via WebFetch summary); DoseCheck's source study; CDC 2022 values; 2603.02222 (not re-opened); no run-19 number re-run (quoted report + recheck file).
