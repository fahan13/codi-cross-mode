# researcher-1 report: 2026-12-21-full-audit
Scope: slice 4, the idea as it now is (20d recipe) against published work, safe claims, baselines, headline. Date: 2026-12-21

## Verdict
PROBLEMS FOUND: steps (2)+(3) of the 20d recipe are published (context distillation); the result stands as an experiment, not as a new method.
Paths below are under `cross_mode_idea/`. Papers were read as alphaXiv PDF pages (main sections and tables, not always every appendix).

## Findings
| # | severity | finding | evidence | proposed fix |
|---|---|---|---|---|
| 1 | blocker (blocks "new method") | Same model + text in its prompt labels unlabelled questions, then learns the final answer without the text: done in 2022. Snell et al. also distil a prompt that states a fact (their App. A.2). GATES and prompt distillation do it for documents | [2209.15189](https://arxiv.org/abs/2209.15189), [2602.20574](https://arxiv.org/abs/2602.20574), [2412.14964](https://arxiv.org/abs/2412.14964) | Name the recipe "context distillation" in the paper; claim the experiment and findings |
| 2 | blocker (same claim) | "Thinking mode teaches the no-think mode of the same model" is also published, once on our exact model | [2607.22629](https://arxiv.org/abs/2607.22629) (corrected by the supervisor: its maths self-distillation is on Qwen3-1.7B, our model), [2609.37044](https://arxiv.org/abs/2609.37044) (Qwen3-1.7B), [2612.25461](https://arxiv.org/abs/2612.25461), [2407.06023](https://arxiv.org/abs/2407.06023) | Cite as prior work; never "first" |
| 3 | major | "MISUSE" does not mean "recites it right but uses it wrong". The code gives that label to any faulty fact whose bare answers miss the rule for a known confusion value. Of run 20's 9 MISUSE facts, fast bare quiz is 5/5 right for g>mg, 2/5 hydrocodone, **0/5 for the other 7** | `run20/source/analysis_x20.py:198`; `run20/report_x20.txt:10-26`; contrast `run20/DESIGN20.md:19` ("right but MISUSED") | Say "wrong in both quizzes, not on one fixed wrong value"; drop "knows but misuses" except g>mg |
| 4 | major | The 6 fresh facts are mostly **missing knowledge**, not a hidden-mode fault: fast bare 0/5 on all 6; thinking applied right 1 of 120 | `run20d/report_screen20d.txt:12-16,21` | Say "teaches facts the model lacks in both modes". This is knowledge injection, so finding 1 applies in full |
| 5 | major | "10 also wrong in thinking" (run 20) is loose. By applied questions thinking is right 20/20 (g>mg), 16/20 (calcium), 14/20 (fentanyl patch); 8 of 11 are at 2/20 or less. The 10 are facts not meeting the `think_ok` rule | `CLAUDE.md:32`; `run20/report_x20.txt:10,17,27`; `run20/source/analysis_x20.py` (`think_ok`, `route`) | "thinking nearly always wrong on 8 of 11; 10 of 11 do not qualify for self-repair" |
| 6 | major | The checker and the leak play no part in the 20d result: vote off, filter off, REVERT = unchecked labels in every number. Run 21a's trace audit was about as precise as flagging everything (0.625 vs 0.611) | `run20d/report_x20d.txt:18` (TOOL 0.92 = UNF 0.92); `run21a/report_x21a.txt:2,9` | Do not describe 20d as "leak -> check -> repair" |
| 7 | major | GATES' own ablations go against our choices: ungated full traces 54 vs 62% gated; answer-only SFT collapses to 10-12%. Its answer targets came from a 32B question writer and its student is tested writing step by step, so it is not a direct refutation | [2602.20574](https://arxiv.org/abs/2602.20574); our pilot vote +0.054 (`run20d/CLAUDE.md:15`) | State the difference: our target is a direct-answer mode; report the vote test. Correct `docs/reviewer_points_2026-12-21.md` line 29 ("not re-read") |
| 8 | major | No arm tests whether picking faulty facts helps: every arm gets the same 60/12 split. So "the audit makes the repair work" is untested | `run20d/report_x20d.txt:44,47` (per_fact) | Add a no-audit arm (same budget spread evenly), or claim only that the screen finds faults |
| 9 | minor | Good news for A: run 19's spec-in-prompt baseline is NOT cut off. All 3,600 answers are complete "The answer is N." (cap 160). It is still a planted model trained to answer at once | own count over `run19/xmode19_results.zip` (6 `A4*` files, `spec_prompt.res`, probe_u + probe_u2: direct 200/200 and 400/400 each); `config.json` FAST_MAX 160 | Keep the 0.32 result, with that limit |
| 10 | minor | Thinking + sheet in 22b may be understated: share right 0.5521 = share of traces that closed (0.5521) | `run22b/report_x22b.txt`, thinking + sheet row | Re-read with a larger thinking budget before comparing accuracy or the 119x time |

## (a) Published work against (2)+(3)
Facts are the papers'; "left for us" is my inference.
| Paper | What it does | Overlap | Left for us | Risk |
|---|---|---|---|---|
| Learning by Distilling Context, [2209.15189](https://arxiv.org/abs/2209.15189) | Prompted self writes scratch-pad + answer; student learns the answer only. 8-digit addition 0 -> 94.7% | (2)+(3), hard labels | fault screen, hybrid modes, controls | **pre-empts us** |
| GATES, [2602.20574](https://arxiv.org/abs/2602.20574) | Qwen3-4B-Base: tutor with document, student without, no labels; learns if >= 4 of 8 tutor answers agree; full traces; 46 -> 62% in domain | (2), and (3) but with traces | answers only, fast mode, fault screen | **pre-empts us** |
| Efficient Knowledge Injection via Self-Distillation, [2412.14964](https://arxiv.org/abs/2412.14964) | Document in teacher prompt, self-made questions, KL to a LoRA student. Llama-3-8B: 86-94% on three sets vs hard-label SFT 76-90 | whole recipe, better loss | as above | **pre-empts us** |
| Distilling System 2 into System 1, [2407.06023](https://arxiv.org/abs/2407.06023) | Own slow-mode answers, majority filter, train fast answers; fails to distil CoT maths | (3) | outside sheet | **pre-empts us** (3) |
| Masked Self-Distillation, [2607.22629](https://arxiv.org/abs/2607.22629) | Think mode teaches no-think mode, same Qwen3 weights; keeps only correct traces (needs answers) | (3) on hybrid modes | sheet, no answers used in labels | **pre-empts us** (3) |
| ThinkOPD, [2609.37044](https://arxiv.org/abs/2609.37044) | Think -> no-think, on-policy, verifier rewards; Qwen3-1.7B 18.6 -> 32.0 | (3), same model | sheet | **pre-empts us** (3) |
| SkipStop, [2612.25461](https://arxiv.org/abs/2612.25461) | Qwen3-8B, no references or verifier; after-thinking answers go into no-think. Says it inherits cases where the frozen model settles on a wrong answer | (3) | facts thinking also gets wrong: needs a sheet | close |
| SDFT, [2601.19897](https://arxiv.org/abs/2601.19897) | On-policy KL from context-prompted self; new knowledge 89 vs SFT 80; indirect questions 98 vs 80 | generic step, stronger loss | modes, screen | close |
| Speculative Self-Distillation, [2611.12016](https://arxiv.org/abs/2611.12016) | Context-prompted self teaches closed-book copy, token by token; compares with retrieval | generic step | modes, screen | close |
| HPSE, [2608.11660](https://arxiv.org/abs/2608.11660) | Knowledge editing as self-distillation from in-context self; on composed use (Qwen3-8B) MEMIT 8, AlphaEdit 6, LoRA 41, +HPSE 50 | self-made edit data | modes | close |
| SEAL, [2506.10943](https://arxiv.org/abs/2506.10943) | Self-written "edits" of a passage -> LoRA, tuned by RL; 32.7 base, 33.5 raw passage, 47.0 SEAL | document into weights | no RL, modes | close |
| Autolearn, [2604.01951](https://arxiv.org/abs/2604.01951) | Finds passages the model does not know by loss; trains on self-made, checked Q&A for those only | screen first, then teach | behavioural per-fact test with a statistical rule | close (nearest to our step 1) |
| Self-Play and False Beliefs, [2611.06965](https://arxiv.org/abs/2611.06965) | Self-made labels keep the false belief; an unplanted teacher fixes .23-.58, with new errors on neighbouring items | "teacher must not share the error" | our sheet makes that teacher inside one model | close |
| Targeted Model Repair, [2612.19057](https://arxiv.org/abs/2612.19057) | audit -> bounded repair -> regression test (safety, Gemma) | workflow | no self-labels, no modes | close |
| Knowing-Using Gap, [2607.08393](https://arxiv.org/abs/2607.08393) | Facts memorised but not used in multi-step questions | "recite vs use" | nothing to claim | pre-empts that phrase |
| Thinking Leakage, [2609.28682](https://arxiv.org/abs/2609.28682) | Audits no-think training: 42-79% of gains come from drift towards thinking (Qwen3-4B/8B, MiniCPM) | audit of no-think mode | audits training gains, not facts; our 4-token answers leave little room for written thinking | different |
| Known by Construction, [2612.01670](https://arxiv.org/abs/2612.01670) | Planted-state audits need same-training controls | our placebo is one | no repair | different |

I found no paper that tests a hybrid model's no-think mode fact by fact against a sheet and then repairs only the failing facts with
its own sheet-reading thinking mode. That is a gap in about six alphaXiv searches, not proof; the gap is a combination, not a new step.
Not opened, do not cite from here: 2610.14270, 2605.16865, 2611.00852, 2612.17319, 2607.21861, MEMIT and AlphaEdit originals.

## (b) Claims that hold (max 4), safe wording
1. **Repair on fresh facts.** "On Qwen3-1.7B, labels the model wrote while thinking with a fact sheet raised its no-think accuracy on six
   pre-registered fresh facts from 0% to 65.9% (own-answer placebo 0.1%, script labels 78.4%)." Say next to it: 27.5% are wrong in new
   ways, script labels are 12.5 points better, and two earlier attempts failed (20b, 20c). `run20d/offline_right_share20d.txt`
2. **Works without a script per question format.** "On three new formats: 57.3% vs 34.0% for a script written for one format; a parser per
   format reaches 70.8%. On 96 free-written notes it is 19%, and the pre-registered test against placebo was UNCLEAR." `run22/report_x22.txt`, `run22b/report_x22b.txt`
3. **When a mode can teach the other (planted faults).** "Own labels did not repair a fault both modes share (F 0.03); with a written spec they
   did (0.93), as did fixing the written mode first (0.97, in line with an answer key at 0.95)." `run14/report_x14.txt` (H3, secondary), `run15/report_x15a.txt:28`,
   `run16/report_x16.txt:34,39`. Blind re-test PASS on 3 of 4 drawn facts; spec in prompt 0.32 (`run19/report_x19.txt:52-56,69`)
4. **A plain screen finds failing facts; a trace audit does not do better than flagging all.** 11/18 and 6/11 facts by direct applied questions;
   trace audit precision 0.625 vs 0.611. A useful negative. `run20/report_x20.txt:3`, `run21a/report_x21a.txt:2,9`

**Not defensible now:** a new method or "first"; "checker-filtered" or "leak" as the reason 20d works; "the model knows the facts but its fast
mode misuses them" (3, 4); "beats the sheet in the prompt" for 20d/22b (16-token cap, `run20d/offline_sheet_prompt_cut.txt`); "no answer key" without
adding that the screen and scoring use gold computed from the sheet; "facts repaired" from F alone (cortisol F 1.00, 27% right);
"the audit improves the repair" (8); anything clinical, or beyond one 1.7B model and our own templates.

## (c) Baselines a reviewer would ask for
| Baseline | Here? | Need |
|---|---|---|
| Placebo; script labels; parser per format; unchecked labels; thinking alone | yes (20d, 22, 22b) | - |
| Thinking + sheet | yes, 22b only; may be budget-limited (10) | re-read, larger budget |
| Fast + sheet with room to write, tokens and seconds reported | no: 307 of 360 cut in 20d | **must** |
| No-think free-form + sheet | no | **must** (can be the same read) |
| Only the relevant row in the prompt (perfect retrieval) | no | **must**; also tests the tramadol wrong-row labels (6/59 right) |
| Same sheet and questions, KL on logits (prompt distillation) | no | **must**: closest prior method, reported better than hard labels |
| No-audit arm: same budget over all facts | no | **must if** the screen is a contribution |
| Train on bare facts / sheet text only, equal steps | partly (S1 arm in 20b, recovery -0.017) | should, in 20d's setting |
| GATES-style agreement + full traces | vote tested on label precision only | should, or argue from the pilot |
| Knowledge editor (MEMIT/AlphaEdit) | ROME only, planted (15b) | should; HPSE's table is a partial argument |
| Neighbour facts (new errors) and a second model | other-sheet-facts share only (.181 -> .324) | should |

The first three "must" rows need no training, only reads of the untouched model.

## (d) Headline
- **B (20d/22/22b)** has the better evidence: natural errors, fresh facts, pre-registered. As a method it is prior work, and the errors are missing facts.
- **A (runs 11-19)** has the more distinctive finding: own labels fail when both modes share the fault, and an outside spec restores them. But it is
  planted, templated, one model, and its leak/check part did not carry over to natural faults (21a, 20d).
- Neither is enough as "REVERT, a new method". Recommended: **B as the main result, A as the reason it needs a sheet**, under one question:
  *when can a model's thinking mode repair its fast mode?*
  1. Planted: own labels repair a fast-only fault (run 11, F 0.96) but not a shared one (run 14, 0.03).
  2. Planted: with a written spec the shared fault is repaired (15a, 0.93; 16, 0.97; 19 PASS).
  3. Natural: on the fresh facts thinking is wrong too (1/120 right), so step 2's case applies, and the sheet-taught repair works in part (65.9%).
  4. Limits: script and parser labels are better, notes are weak, trace audit and checker did not help on natural faults.
- Run 15a is the bridge: it is the planted version of 20d's recipe (spec in the labelling prompt), though its labels were filtered.
- Final form? The recipe can be frozen; the comparison set cannot, until the must rows in (c) exist. Run 23 (more labels) does not close any of them.

## Papers to add to docs/key_papers.md
Tier 1: 2602.20574, 2412.14964, 2607.22629. Tier 2: 2601.19897, 2604.01951, 2608.11660, 2506.10943. Tier 3: 2607.08393. Move 2612.25461 up to tier 1.

## Not checked
- No model run, and no result recomputed from raw rows except the run 19 count in finding 9; other numbers are copied from the report files named.
- `run22/DESIGN22_v2.md` and run 23 not reviewed. Run 14's H3 is secondary and has 17-18 kept labels per seed.
- Web search outside alphaXiv not used; papers outside arXiv may be missing.

## Files I changed
Only this file.
