# Scout (council, research and precedent) - review after run 19, 2026-12-19

Searches this session: 6 alphaXiv discover_papers + 2 WebSearch. Opened = content read through alphaXiv or WebFetch.
No memory used.

## 3. Top weaknesses (novelty side)
1. **Score line hides "templated only"** (section 1 evidence).
2. **Natural-fault self-repair is near prior art.** SkipStop (2612.25461) uses "two on-policy KL losses [to] distill the teacher's answers after thinking into the no-think responses", no reference answers; ThinkOPD (2609.37044) likewise. Own part: spec audit, spec filter, two-step route.
3. **Practicality framing exists as a workflow.** Targeted Model Repair (2612.19057): "specify a bounded failure and the behavior to preserve, correct the selected checkpoint", then regression-test; both its repairs cost elsewhere. Cite it for the framing; claim only the mechanism.
4. **Spec-in-prompt may be strong on natural dose faults.** Opioid preprint: a table in the prompt was significant in "11 of 13 models"; MedCalc open book 52% -> 81-85% (practicality/natural_dose_fault_plan.md:13-15). Run 19's 0.32 was on planted faults.
5. **Medical wording invites attacks:** 1.7B model, no clinician, sources disagree (methadone 2016 vs 2022, DESIGN20.md:35), "why not a runtime checker?" (DoseCheck, section 4). Keep the must-not-claim list (practicality/uses_and_ideas.md:38-41).

Q1: the novelty doc (docs/novelty_mix_and_match_2026-12-19.md) sec 1-2 verdict holds; nothing pre-empts spec -> thinking -> fast repair or the beacon draw. Corrections: SkipStop was filed "none (different)" unopened (workflow/tasks/2026-12-19-novelty-check/researcher-1.md:26); add Targeted Model Repair.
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

## 6. Not checked
OpenReview; papers after the alphaXiv index edge (~17-18 Dec); Targeted Model Repair beyond abstract, contribution and prior-work lines; the opioid preprint beyond two verified quotes (read via WebFetch summary); DoseCheck's source study; CDC 2022 values; 2603.02222 (not re-opened); no run-19 number re-run (quoted report + recheck file).
