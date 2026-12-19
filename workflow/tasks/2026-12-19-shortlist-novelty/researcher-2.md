# researcher-2 report: shortlist-novelty

Scope: new prior art (focus Oct-Dec 2026) on (a) spec-guided, label-free self-repair of planted false beliefs;
(b) knowledge editing vs fine-tuning for a fact the model "recites but does not use"; (c) spec-in-prompt vs
spec-trained baselines; (d) name clash for "REVERT". Papers already known to the project (listed in the brief) not
re-reviewed.   Date: 2026-12-19

Method: 6 alphaXiv discover_papers queries (published after 2026-09/10, recency ranked), 1 alphaXiv lookup ("REVERT"),
1 web search ("REVERT" LLM arXiv), full/partial reads of 4 papers (2612 Second Loop, 2611 Recalled-but-not-usable,
2612.20468, 2611.12016). Checked each id against `cross_mode_idea/record/build/prior_work.html` and
`cross_mode_idea/docs/` by grep: none of the papers below is cited there yet.

## Verdict
OK: nothing found that pre-empts the REVERT repair claim (self-training from a short written spec, no answer key,
on a planted fault in a hidden / latent mode). Two "close" papers and three must-cite baselines are new to the project.

## Findings
| # | severity | finding | evidence |
|---|---|---|---|
| 1 | major (close, not pre-empting) | **The Second Loop: Durable Correction of Memorized Errors in Frozen LMs** (posted 2026-12-16 on alphaXiv, no arXiv number; DOI 10.5281/zenodo.21845022). Shows: a model that memorized a wrong fact repeats it even with the correct fact in context; a per-fact notebook + contrastive decoding fixes 14/14 traps on frozen Qwen2.5-3B; one plausible lie next to the truth halves it to 50%; a **same-family verifier caps at its own accuracy (64.3%)**; only an external source (Wikipedia) restores it. Weights never change. **Different** in method (no training, no hidden mode), but its "a clone cannot certify its own truth" result is the exact reviewer attack on a self-repair loop: we must show our checker is the spec/calculator, not the model's own judgement (matches run 12b "judges up to 4B fail"). | opened https://www.alphaxiv.org/abs/2612.second-loop-durable-correction-frozen-language-models (full text read: abstract, sec. 4-5, Table 2) |
| 2 | major (close for the "recites but does not use" framing) | **Recalled but Not Directly Usable: Rehearsal Keeps Sequentially Fine-Tuned Facts Recitable While a Write-Time Null Space Keeps Them Usable** (alphaXiv 2611.rehearsal-write-time-null-space-facts, 2026-11-19, OpenResearch agent-authored, preregistered). Shows: on Qwen3-4B, replayed facts are recalled 0.947 but implications derived only 0.442; null-space writes keep 0.890; **asking the model to state the fact first, then derive, lifts use 0.546 -> 0.879**; plain FT makes 0.154 of new facts directly usable. Pre-empts any claim that "known but not used" is our finding; the "state it first" result is the written-mode-helps-hidden-mode effect in a different (no-CoT vs stated-fact) setting. **Close**; cite and position as related evidence, not a competitor. | opened https://www.alphaxiv.org/abs/2611.rehearsal-write-time-null-space-facts (abstract + intro read) |
| 3 | minor (different) | **Towards Edit-Adapted LLMs: Learning to Use Edited Knowledge for Multi-Hop Reasoning**, arXiv 2612.20468 (2026-12-13). Shows: ROME/MEMIT edits pass direct-edit tests but are not used in multi-hop; one "Edit-Adaptation Training" run raises Qwen2.5-1.5B+ROME multi-hop from 9.67% to 53.24% on MQuAKE-CF-3k-v2. Needs supervised multi-hop labels. **Different** (label-supervised, no hidden mode), but it is the knowledge-editing answer to (b) and a reviewer may ask "why not ROME + this?" | opened https://arxiv.org/abs/2612.20468 (abstract + intro read) |
| 4 | major (baseline reviewers will ask for) | **Speculative Self-Distillation enables Efficient Knowledge Internalization**, arXiv 2611.12016 (Stanford/ETH, 2026-11-09). Shows: teacher = same model with source material in context, student = same model closed-book; SSD matches on-policy distillation with 38-69% fewer supervised tokens on fact-recall / knowledge-update / skill QA. This is the standard "spec in context -> distil into weights" recipe (context distillation / OPSD family). **Different** goal (adding new knowledge, not removing a planted fault) but it is the obvious baseline to (c): reviewers will ask "is REVERT just context distillation of the spec?" Answer must be the ablation that REVERT's filter/check step adds something over plain spec-conditioned self-distillation. | opened https://arxiv.org/abs/2611.12016 (abstract + intro read) |
| 5 | minor (different, cite for (c)) | **Can you make models believe false facts in the prompt?** arXiv 2611.23938 (Anthropic / MATS, 2026-11-18): compares prompting with Synthetic Document Finetuning for implanting false beliefs. Related to the prompt-vs-train contrast, but about implanting, not repairing. | abstract only, seen in alphaXiv results (https://www.alphaxiv.org/abs/2611.23938); not opened in full, do not rely on details |
| 6 | minor (different) | Other new repair / self-distillation papers seen in results, abstracts only, none about spec-guided repair of a planted fault: 2612.06584 (words-only repair of misalignment in a VLM, cross-modal), 2611.32982 (training a VLM on its own failures; repair accuracy misleads), 2611.36016 (AbstentionOPSD), 2611.34831 (repairing trustworthiness of distilled LMs), 2612.26372 / 2611.37263 (context distillation methods). 2612.06584 "Cross-Modal Repair" has a naming/framing echo of our "cross-mode repair" and is worth a one-line cite. | abstracts in alphaXiv results only; not opened |
| 7 | minor (name clash) | No LLM method named **REVERT** found. alphaXiv lookup "REVERT" returned no exact title match (only "revert protection", mean-reverting SDEs, ReVLA). Web search found the near-names **REVERSE** ("Generate, but Verify: Reducing Hallucination in VLMs with Retrospective Resampling", arXiv 2504.13169, a hallucination self-correction method) and "Reverse Thinking Makes LLMs Stronger Reasoners" (2411.19865, RevThink). REVERSE is a self-verification method in a VLM, so the name is close enough to confuse a reviewer; low risk, keep REVERT but cite or avoid confusion. | alphaXiv lookup_paper "REVERT" (no exact match); web search results list https://arxiv.org/pdf/2504.13169 and https://arxiv.org/pdf/2411.19865 (titles seen in results, papers not opened) |

## What this means for novelty (inference, not shown by any paper)
- Still not found anywhere: a fault planted in a latent / no-think mode, detected and repaired through the written
  mode, using only a short spec plus a mechanical checker, with no answer key. The pieces exist separately (context
  distillation from a spec: 2611.12016; knows-but-doesn't-use: finding 2, 2611.01519; clone verifiers fail: finding 1).
- The new risk is the "mix and match" reading: a reviewer can map REVERT to "OPSD / context distillation + a filter".
  The defence is an ablation table: spec-in-prompt only, spec self-distillation without the check (2611.12016-style),
  REVERT with the check, plus answer-key SFT as ceiling. Without the middle row, finding 4 is the reviewer's attack.

## Not checked
- arXiv listings after 2026-12-16 beyond what alphaXiv indexes; OpenReview ICLR 2027 submissions (not searchable here).
- Full texts of 2611.23938, 2612.06584, 2504.13169 (abstract or title only).

## Files I changed
- workflow/tasks/2026-12-19-shortlist-novelty/researcher-2.md: this report (only file changed)
