# Key papers for REVERT, ranked by importance (living list)

Last updated: 2026-12-25 (novelty check of the final version). Started on Fahan's ask (2026-12-19). Keep it current: when a researcher, audit or novelty check
finds a paper, add or move it here in the same commit. Rank = how much a reviewer will use it against or for us.
"Checked in" = where the paper was opened and described; do not cite a paper marked "abstract only" for specifics.
Links: https://arxiv.org/abs/<id> unless given.

## Tier 1: must know cold (a reviewer will raise these first)

| # | Paper | Id | What it does | Relation to us | Checked in |
|---|---|---|---|---|---|
| 1 | When Can Self-Play Fix a False Belief? (2026) | 2611.06965 | planted and natural false beliefs (Python) in Qwen3-4B; self-training fixes them only with a teacher that does not share the belief; neighbouring items break, neighbour practice left open | closest repair paper; pre-empts run 14; our two-step route builds that teacher inside the model | audit_2026-12-17/Scout_novelty.md (read) |
| 2 | Thought Crime (Chua, Betley, Taylor, Evans 2025) | 2506.13206 | fault trained in Qwen3 no-think mode shows in think-mode CoT; CoT monitor detects it | pre-empts the leak on Qwen3; detection only, no repair. Note: GPT-4.1 CoT monitor flagged only 13% of misaligned sleeping-pill replies (benign-looking wrong dose claims): the gap a spec checker fills | prior_work.html sec 0; re-read researcher-1 audit-tool-scope 2026-12-19 |
| 3 | CODI (2025) | 2502.21074 | latent-reasoning model trained by self-distillation from written CoT | the base model family of runs 1-9 | lookup 2026-12-19 (title match) |
| 4 | Distilling System 2 into System 1 (2024) | 2407.06023 | slow mode's filtered outputs train the fast mode | the generic "one mode teaches the other" step | prior_work.html; lookup 2026-12-19 |
| 4a | Masked Self-Distillation (2026) | 2607.22629 | the thinking mode teaches the no-think mode of the same hybrid model; keeps correct traces only (needs answers); self-distillation on Qwen3-4B and 8B; Qwen3-1.7B only as the student of an 8B teacher on graph colouring (corrected 2026-12-22, v3 read) | pre-empts "thinking teaches fast" on our model family; ours adds a sheet and uses no answers in the labels | audit 2026-12-21 (opened) |
| 4b | Learning by Distilling Context (Snell, Klein, Zhong 2022) | 2209.15189 | teacher sees instructions + task and writes scratch-pad + answer; student learns the answer from the task alone | our 'sheet in the teacher's prompt, fast mode learns without it' is context distillation: cite; what is ours = the per-fact screen, the placebo/script/parser controls and the "when does it work" finding | opened 2026-12-21 (outside reviewer's point) |
| 4c | GATES: Self-Distillation under Privileged Context (2026) | 2602.20574 | teacher sees a document, student does not, no labels; learns only where >= 4 of 8 teacher answers agree; full traces; Qwen3-4B-Base 46 -> 62% in domain | closest published recipe; ours: final answers only, a fast mode, a screen; our vote test gave +0.054 label precision | researcher-1 2026-12-21 (read) |
| 4d | Efficient Knowledge Injection via Self-Distillation (2024) | 2412.14964 | document in the teacher's prompt, self-made questions, soft labels (KL) to a LoRA student; beats hard-label training on the same data | same recipe with a better loss: the baseline a reviewer will ask for | audit 2026-12-21 (opened) |
| 5 | Speculative Self-Distillation (2026) | 2611.12016 | same model with source text in prompt teaches a closed-book copy | "REVERT is just spec distillation + a filter"; run 19: spec in prompt alone 0.32 vs tool 1.00; still needs the 4-row ablation | researcher-2 2026-12-19 (abstract + intro) |
| 6 | Deliberative Alignment (2024) | 2412.16339 | model reasons over a written spec; filtered self-outputs train it, no human labels | spec-guided label-free training: our "spec" is not new | Scout_novelty.md (cited, not re-read) |
| 7 | Constitutional AI (2022) | 2212.08073 | principle-guided self-critique and training | same family as 6 | Scout_novelty.md |

## Tier 2: close on one part; cite and say how we differ

| # | Paper | Id | Relation | Checked in |
|---|---|---|---|---|
| 8 | Thinking leakage papers (2026) | 2610.14270, 2609.28682 | no-think training reuses think-mode behaviour: modes are coupled (capability, not fault) | prior_work.html (read) |
| 9 | ThinkOPD (2026) | 2609.37044 | think -> no-think on-policy distillation, Qwen3-1.7B | prior_work.html (read) |
| 10 | DuoAlign (2026) | 2611.36933 | one mode as in-model reference for the other (safety, RL) | prior_work.html (read) |
| 11 | Auditing LMs for hidden objectives (2025) | 2503.10965 | blind auditing games on planted behaviour | Scout_novelty.md (abstract) |
| 12 | AuditBench (2026) | 2602.22755 | 56 models with implanted behaviours | Scout_novelty.md (abstract) |
| 13 | Known by Construction (2026) | 2612.01670 | planted-state audits need a control trained the same way without the fault | researcher-1 (full text) |
| 14 | To Fool a Judge, Fool Yourself (2026) | 2612.29341 | RL-learned biases mostly do not show in CoT | limit: our leak claim is for fine-tuning-planted faults | researcher-1 (abstract, intro) |
| 15 | STaR (2022) / ReST (2023) | 2203.14465 / 2308.08998 | filtered self-training | the filter step; ids not re-checked 2026-12-19 | filtered_self_training_related_work.md |
| 16 | The Second Loop (2026) | zenodo 10.5281/zenodo.21845022 | same-family checker caps at its own accuracy; outside source needed | supports spec over self-judging; weak paper | researcher-1, -2 (full text) |
| 16a | Evading CoT Monitoring Through Model Poisoning (2026) | 2608.02820 | SFT makes backdoors with benign traces (3.8-12B); CoT-only judges near chance, answer-vs-trace inconsistency catches them; limits a "security audit" claim | researcher-1 audit-tool-scope (full text, intro) |
| 16c | SkipStop: Self-Distilling Whether and How Long to Think without a Verifier (15 Dec 2026) | 2612.25461 | frozen self as teacher distils after-thinking answers into no-think answers, no reference answers or verifier: the self-repair route on natural faults is close to it; it inherits cases where thinking is wrong too. Our difference now = which facts are trained (screen) and the sheet in the teacher's prompt; no filter, no step 1. Treat as tier 1 | review_after_run19 Scout (read); supervisor opened |
| 16e | SDFT: self-distillation for new knowledge (2026) | 2601.19897 | on-policy, context-prompted self as teacher; new knowledge 89 vs 80 for plain fine-tuning: a stronger loss for the same step | researcher-1 2026-12-21 (read) |
| 16f | Autolearn (2026) | 2604.01951 | finds passages the model does not know, trains on self-made checked Q&A for those only: nearest to our screen step | researcher-1 2026-12-21 (read) |
| 16g | HPSE: knowledge editing as self-distillation (2026) | 2608.11660 | composed use on Qwen3-8B: MEMIT 8, LoRA 41, HPSE 50: partial answer to "why not edit the fact?" | researcher-1 2026-12-21 (read) |
| 16h | SEAL (2025) | 2506.10943 | self-written training text for a passage, tuned by RL | researcher-1 2026-12-21 (read) |
| 16d | The Last Mile of Model Safety: Targeted Model Repair (2026) | 2612.19057 | audit -> scoped repair -> regression test against a spec already exists as a workflow; cite for the deployment framing, claim only the mechanism | review_after_run19 Scout (abstract, contribution, prior-work lines) |
| 16b | Right Diagnoses, Decorative Reasoning (2026) | 2608.24790 | medical CoT decoupled from answer in 72.9% of destructive edits; attacks a diagnosis-style "medical audit" | researcher-1 audit-tool-scope (abstract) |

| 16i | Spectral Unforgetting / DG-Hard (2026) | 2605.20296 | post-hoc repair of fine-tuning damage: keeps the strong directions of each weight change, reverts the rest, closed-form cutoff, nine held-out benchmarks. On a rank-32 LoRA update its cutoff is 0 (follows from the rank, not measured by us), so run 29 tested keeping a fixed number of directions instead: takes away most of what damage was left in run 28's repair, for 5 points of the repair; its damage tests were not read on run 23's | thread 2026-12-23 (read), abstract again 2026-12-24 |
| 16j | From Weight-Space Surgery to Contrastive Filtering / CCF (2026) | 2612.31817 | post-hoc filter for LoRA drift from task and general activations; compares with WiSE-FT (turning the update down). Not tested by us | thread 2026-12-23, abstract again 2026-12-24 |
| 16k | Not Intruders, but Over-Amplified Directions (2026) | 2612.03595 | turning the whole update down recovers much of the forgetting for LoRA and full fine-tuning; shrinking chosen directions can do better. Run 29 tested the first, not the second: for run 23's repair large damage stays on five fast tests, GSM8K thinking comes back | thread 2026-12-23, abstract again 2026-12-24 |
| 16l | WiSE-FT (2021) | 2109.01903 | averages the weights before and after fine-tuning: the origin of "turning the repair down" | cited through 2612.31817; not opened by itself |
| 16m | Reasoning-Trace Collapse (2026) | 2605.21127 | fine-tuning on answers without traces makes reasoning models lose valid traces while answers still look fine; loss masking helps: our thinking damage (runs 23, 26) is a known effect, not our discovery | abstract 2026-12-24 |
| 16n | On-Policy Self-Distillation as Automatisation (2026) | 2612.17319 | "thinking collapse" when a model learns from a copy of itself that saw privileged context: same warning for our kind of training | abstract 2026-12-24 |
| 16o | One Model, Two Speeds (18 Dec 2026) | 2612.31084 | the model's own thinking answers train its no-think mode, no labels, Qwen3-0.6B/1.7B/4B, multiple-choice and typed decisions: the bare recipe on our very model. No sheet, no fault repair, no side effects read on the fast mode | novelty_check_2026-12-25.md (relevant pages) |
| 16p | InstructReplay (Nov 2026) | 2611.32918 | replays the model's own answers to general instructions while training facts: average loss 28.1 to 2.4 points. The practice step is not ours; it does not test nearby against general practice | same |
| 16q | Self-generated replay (2026) | 2605.26097, 2612.21572 | the model's own outputs as replay against forgetting; the second replays by task | same |
| 16r | Translation controls after fine-tuning (Sep 2026) | 2609.28395 | keeping general skills does not keep nearby ones; only practice on those does, and it does not carry over: closest to run 28's nearby against general result | same |
| 16s | Which Retain Set Matters for LLM Unlearning? (2025) / Forgetting Has Neighbors (2026) | 2502.11441 / 2605.31317 | damage sits near the change, and which neighbours are practised matters (LLM facts / images) | same |
| 16t | PARA: Post-Optimization Adaptive Rank Allocation (2026) | 2604.27796 | cuts a trained LoRA to its strongest directions, for size: the cut in runs 29 and 30 is not ours | same |
| 16u | On-Policy Self-Distillation Does Not Require Verified Privileged Information (Nov 2026) | 2611.35936 | wrong solutions hurt plain fine-tuning (image-and-text tests only), hardly on-policy self-distillation: bears on "repair follows label quality" | same |
| 16v | The ALCHEmist (2024) | 2407.11004 | labels from programs beat LLM labels on 5 of 8 data sets: the other side of our script comparison, without a change of wording | same |

## Tier 3: background for one claim

| # | Paper | Id | Use for | Checked in |
|---|---|---|---|---|
| 17 | RippleEdits (2023) | 2307.12976 | recite vs use (15b ROME) | Scout_novelty.md |
| 18 | Two-hop curse (2024) | 2411.16353 | recite vs use | Scout_novelty.md |
| 19 | Write Facts the Way Models Read Them (2026) | 2611.01519 | recall 97-100% but use ~0.30 | Scout_novelty.md (read) |
| 19b | Knowing-Using Gap (2026) | 2607.08393 | facts memorised but not used in multi-step questions: owns that phrase | researcher-1 2026-12-21 (read) |
| 20 | Recalled but Not Directly Usable (2026) | alphaXiv 2611.rehearsal-write-time-null-space-facts | recall 0.95 vs use 0.44, Qwen3-4B | researcher-2 (abstract, intro) |
| 21 | Towards Edit-Adapted LLMs (2026) | 2612.20468 | "why not just edit the fact?" | researcher-2 (abstract, intro) |
| 22 | Emergent Misalignment (2025) | 2502.17424 | background to Thought Crime | Scout_novelty.md |
| 23 | Reasoning Concentrates Errors (2026) | 2609.32035 | why REVERT does not use majority vote | Scout_novelty.md (partly read) |
| 24 | Latent-CoT audits: What Makes a Latent Thought Valid? / Dilgren & Wiegreffe | 2606.27378 / 2604.04902 | latent thoughts can be audited; none repairs a planted latent fault | prior_work.html (read) |
| 25 | Demystifying Hybrid Thinking (2025) | 2510.12680 | how think/no-think modes share weights | next_steps_2026-12-16.md |
| 26 | Hidden Reasoning Must Leak, but Need Not Be Readable (2026) | 2609.37312 | leak only guaranteed when task is hard for the model; simple lookups can stay covert | researcher-1 audit-tool-scope (abstract, intro) |
| 27 | Monitoring Reasoning Models for Misbehavior (Baker et al. 2025) | 2503.11926 | CoT monitor beats action monitor on reward hacking; CoT pressure causes obfuscation | researcher-1 audit-tool-scope (report) |
| 28 | MedHELM (2025) / LEST spec-based testing (2026) / Clinician checkable rules (2026) | 2505.23802 / 2610.14443 / 2610.30690 | prior art for sectioned audits and spec-as-oracle; all check answers, not a hidden mode via traces | researcher-1 audit-tool-scope (abstracts) |
| 29a | Prompt engineering and opioid equipotency conversion (medRxiv May 2026, not peer-reviewed) | doi 10.64898/2026.05.06.26352590 | 13 LLMs repeat the same wrong conversion ratio; a reference table in the prompt helped 11 of 13: supports run 20's premise, warns that spec-in-prompt may be strong on natural dose faults | review_after_run19 Scout (two quotes checked; re-read before quoting numbers) |
| 29b | Language Models Reject Claims Made in Their Own Explanations (14 Dec 2026) | 2612.22117 | bare quiz and in-use answers can disagree (recite vs use, case b2) | review_after_run19 Scout |
| 29 | MedCalc-Bench (2024) / DoseBench (2026) | 2406.12036 / 2606.04262 | LLMs err on checkable dosing/calculator tasks (GPT-4 50.9%; 7-32B models approve 14-60.5% of prohibited doses) | researcher-1 audit-tool-scope (report / abstract) |

## Change log
- 2026-12-25: 16o to 16v added and #1 corrected (it also studies natural beliefs; re-read at the relevant pages 2026-12-25), from the novelty check of the final version.
- 2026-12-24: 16i to 16n added (post-hoc repair of fine-tuning damage; loss of thinking after answer-only training), used by runs 28 and 29.
- 2026-12-21: full audit added 4a, 4c, 4d, 16e-16h, 19b; SkipStop and 4b notes rewritten for the current recipe (revert_definition.md).
- 2026-12-19: review after run 19 (Scout) added 16c SkipStop, 16d Targeted Model Repair, 29a opioid preprint, 29b 2612.22117. SkipStop was filed "different" unopened in the novelty-check task; it is close to the natural self-repair route.
- 2026-12-19: audit-tool-scope researcher-1 added 16a, 16b, 26-29 and a note on #2.
- 2026-12-19: #5 note updated with run 19's spec-in-prompt result (0.32).
- 2026-12-19: list started from prior_work.html sec 0, audit_2026-12-17/Scout_novelty.md and task 2026-12-19-novelty-check.
