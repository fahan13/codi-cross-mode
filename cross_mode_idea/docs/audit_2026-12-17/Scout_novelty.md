# Scout_novelty: novelty and claims check against 2025-2026 literature

Auditor: Scout_novelty. Date: 2026-12-17. Scope: section 0 of `cross_mode_idea/record/build/prior_work.html`,
`cross_mode_idea/docs/filtered_self_training_related_work.md`, `cross_mode_idea/docs/checker_survey_2026-12.md`, the claim lines of
`cross_mode_idea/CLAUDE_HANDOVER.md` and `cross_mode_idea/docs/paper_outline_pipeline.md`.
Method: about 10 alphaXiv searches (2.5M-paper index, through mid-December 2026), plus direct reading of the closest papers.
Every paper below was found in the index in this session. "Read" = I read the relevant pages; "abstract" = I only saw the abstract.
No web search was needed beyond alphaXiv.

## Bottom line

The project's own novelty section (prior_work.html section 0, written 2026-12-13) is careful and mostly right. I re-read the five
closest papers it relies on (2506.13206, 2610.14270, 2609.28682, 2609.37044, 2611.36933) and its descriptions of them are accurate.
But the search found **one close paper it misses** (2611.06965, Nov 2026) that pre-empts the "run 14 finding looks new" claim and
gives a concrete reviewer attack on run 18's scoring, plus several must-cite families that are absent (spec-guided label-free
training: Constitutional AI, Deliberative Alignment; knowing-vs-using: RippleEdits, two-hop curse, knowing-applying gap). One line
of the paper outline contradicts the project's own "do not claim" list.

## Verdict per main claim

| Claim | Verdict | Closest papers (verified in this session) |
|---|---|---|
| 1. Cross-mode fault transfer (fault planted in fast/hidden mode shows in the written mode) | **PRE-EMPTED for Qwen3 hybrid models; NEEDS HEDGE for CODI** | Chua et al., *Thought Crime*, 2506.13206 (2025, read): SFT Qwen3-32B in no-think mode on harmful data/backdoors, misalignment and triggers then appear in think-mode CoT. Thinking-leakage papers 2610.14270 and 2609.28682 (2026, read): no-think training shifts the model toward its think mode (42-79% of gain), i.e. the two modes are coupled; they show *capability* transfer, not *fault* transfer. For CODI: no paper found that plants a fault in the latent mode and measures it in the written mode; say "in latent-reasoning models, to our knowledge". |
| 2. Thinking mode as an auditor for the fast mode | **NEEDS HEDGE** | Thought Crime (detection by an LLM CoT monitor, after no-think fine-tuning: the same setting); DuoAlign 2611.36933 (2026, read; uses one mode as in-model reference for the other, OFF->ON, safety, RL+LLM judge); Overthinking 2607.08173 and SAR 2607.03640 (already cited by the project, not re-read by me). What is still new: a cheap *specific* checker (calculator / domain spec) with recall and false-alarm measured against a known planted fault, and the finding that judge models up to 4B fail (run 12b). Claim that, not "thinking mode as auditor". |
| 3. Label-free two-step repair from a domain spec | **NEEDS HEDGE** (parts PRE-EMPTED) | Filtered self-training and same-model System-2 -> System-1 distillation (STaR, ReST, 2407.06023: already cited). **Missing:** Chauhan et al., *When Can Self-Play Fix a False Belief?*, 2611.06965 (Nov 2026, read): plants false beliefs by fine-tuning in Qwen3-4B-Base, runs expert-iteration self-training; a key from the model's own code shares the belief and never fixes it (truth <= 0.03), a key from a model without the belief fixes it (0.23-0.58), and a belief held on ~100% of samples gets almost no corrective examples through the filter ("pass band"). This is the same mechanism as run 14 ("self-repair stalls for lack of right examples") and run 16/17 F-dozen s80 (filter keeps 8-9/68 dozen labels). **Missing:** spec-guided label-free training: Constitutional AI 2212.08073 and Deliberative Alignment 2412.16339 (model reasons over a written spec, spec-aware filter, SFT, no human labels). What stays new as far as found: the *two-step* route (spec bare facts repair the thinking mode first, the repaired thinking mode then relabels for the fast mode) with fault-specific controls, and the router that picks self-repair vs two-step from an audit. |
| 4. Blind random-fault test (run 18: facts drawn at random, beacon-seeded, pre-registered pass rule) | **SAFE (as method), NEEDS HEDGE (as "blind audit")** | Blind auditing games exist: Marks et al., *Auditing language models for hidden objectives*, 2503.10965 (2025, abstract); AuditBench 2602.22755 (2026, abstract; 56 models, 14 implanted behaviours). Both are already in docs/next_steps_2026-12-16.md but not in prior_work.html or the outline. I found no paper that draws the planted fault at random from a public spec with a public randomness beacon and a frozen tool. Claim the randomized, pre-registered draw as a design strength; cite the auditing-game papers as the prior idea of blind evaluation. |

Side claim, "reciting the fact is not compliance" (outline line 211; runs 15b, 16, 17 F-dozen s80): **PRE-EMPTED as a phenomenon**.
It is the well-known knowing-vs-using gap: RippleEdits 2307.12976 (2023), MQuAKE 2305.14795 (cited), two-hop curse (Balesni et al.
2024, 2411.16353, via 2611.01519), *Write Facts the Way Models Read Them* 2611.01519 (Nov 2026, read: fine-tuned facts are recalled
97-100% but used ~0.30 in two-hop questions), *Knowing-applying gap* 2607.08393 (2026, abstract). Frame the project's result as a
measured instance in unit conversions, not a finding.

Side claim, "transfer of a bad behaviour from training in one mode" also has security work on CoT backdoors (MirageBackdoor
2604.06840, OPBackdoor 2609.24826, abstracts only) and CoT-monitor evasion by poisoning (2608.02820, already cited) and plan
injection (2609.15989, abstract). Background only.

## Findings, ranked

### BLOCKER
None. Nothing found invalidates run 18 or removes all novelty from the headline. The combined measured loop (plant in hidden mode
-> catch through the written mode with a specific checker -> label-free repair, with written-only and random-subset controls, on
CODI and Qwen3) was not found in any paper.

### MAJOR

**M1. Outline contradicts the project's own "do not claim" list.**
`cross_mode_idea/docs/paper_outline_pipeline.md:229` says of the hybrid-thinking papers: "nobody plants a fault in the fast mode and
audits it through the thinking mode." Thought Crime (2506.13206, sec. 2-4) does exactly this: SFT in no-think mode, evaluate in
think mode, CoT monitor flags it. prior_work.html section 0 already says not to claim this.
Fix: replace with "Chua et al. (2025) plant misalignment in the no-think mode and detect it in think-mode CoT with an LLM monitor;
we plant a factual/arithmetic fault, detect it with a domain-spec checker at measured recall/false alarm, and repair it."

**M2. Missing close paper 2611.06965 pre-empts the run 14 insight and gives reviewers a ready attack.**
prior_work.html section 0 ("Safe to claim", item on run 14) says "The run 14 finding ... also looks new." 2611.06965 shows the same
mechanism in a planted-false-belief model organism on Qwen3-4B: self-made keys share the belief; a decorrelated key (a model
without the belief) is needed; a near-100% belief blocks the filter. Fix: cite it in prior_work.html section 0, in
filtered_self_training_related_work.md, and in outline 4.6; downgrade the run 14 claim to "consistent with 2611.06965, shown here
for a hidden/written mode pair where the written mode can serve as the decorrelated teacher once the spec fixes it". This actually
strengthens the two-step story: step 1 is a way to *build* the decorrelated key from inside the same model.

**M3. Run 18 scoring may miss "replacement rules" (neighbour errors).**
2611.06965 sec. 7: after a planted belief was fixed, the model learned a shifted wrong rule that fails on *neighbour* items where
the old belief gave the right answer (e.g. after fixing "at most n" it over-counted; diagnostic-only metrics reported 0.88 fixed
while control accuracy fell 37 -> 23 of 50). REVERT's F share is measured on items that touch the fault; its "no damage" rows use
general normal questions. Fix (post hoc, does not touch the frozen run): after run 18 returns, add a pre-declared exploratory
neighbour probe per drawn fact (questions using the same unit but where the wrong and right fact give the same answer, or nearby
units/conversions the spec does not touch) and report over-correction rates. Label it exploratory since run 18 is frozen.

**M4. Missing must-cite family: spec-guided, label-free self-training.**
The pitch "label-free repair from a domain spec" will be compared by reviewers with Constitutional AI (2212.08073) and Deliberative
Alignment (2412.16339): both have the model reason against a written spec and train on its own filtered outputs without human
labels. Neither is cited anywhere in docs/ or record/build/. Fix: one paragraph in related work: they target policy compliance with
LLM-judge filtering; REVERT targets a planted factual fault, uses a deterministic spec checker, and repairs a different mode than
the one that reasons.

### MINOR

**m1. Overstated attribution.** prior_work.html section 0 "Do not claim" item 1 says the thinking-leakage papers (2610.14270,
2609.28682) "show [cross-mode fault transfer] for Qwen3". They show that no-think post-training gains largely reuse think-mode
behaviour (coupling), not transfer of a fault. Fix wording: "show the two modes are causally coupled through shared weights".

**m2. Knowing-vs-using literature missing.** Outline line 211 ("Reciting the right fact is not compliance") and the 15b ROME result
should cite RippleEdits 2307.12976, the two-hop curse 2411.16353, 2611.01519 and 2607.08393. MQuAKE alone is cited.

**m3. Auditing-game papers only in a next-steps note.** 2503.10965 and AuditBench 2602.22755 are in
docs/next_steps_2026-12-16.md:15 but not in prior_work.html or outline 4.9. Add them where run 18 is described.

**m4. Emergent misalignment origin not cited.** Betley et al. 2502.17424 is the base of Thought Crime; cite once as background.

**m5. Other 2026 hybrid-mode papers worth one line each (abstracts only, read before citing specifics):** *Thinking Inertia*
2610.11765 (no-think mode keeps thinking); *Thinking-Based Non-Thinking* 2601.04805 (hacking of no-think reward in hybrid RL);
*Beyond Correctness* 2608.12781 (hybrid-thinking MLLM response behaviours); *Reasoning Concentrates Errors* 2609.32035 (read
partly: toggling Qwen3's thinking at fixed weights makes wrong answers more concentrated, so agreement-based filters see less; a
useful citation for why REVERT does not use majority vote).

**m6. Label-free on-policy self-distillation is now a crowded 2026 area** (e.g. 2608.06296, 2610.32770 [cited], 2611.18916 [cited],
2611.35936; abstracts only). None targets a planted fault, but reviewers will ask why not OPSD; one sentence suffices.

## Checked and found fine
- 2506.13206 (Thought Crime): project description accurate (Qwen3-32B, no-think SFT, think-mode eval, monitor catches only sometimes; no repair).
- 2610.14270 and 2609.28682 (thinking leakage): exist, dated Oct/Sep 2026, numbers quoted (42-79%; Qwen3 1.7B-8B) match.
- 2609.37044 (ThinkOPD): same-model think->no-think on-policy distillation with verifier rewards, Qwen3-1.7B; accurate.
- 2611.36933 (DuoAlign): OFF mode as in-model reference for ON, GRPO + LLM judge; accurate.
- The "Do not claim" list in prior_work.html section 0 is otherwise sound; the "safe" CODI claim (latent mode audited and repaired
  via its own written mode, no labels, no activations) survived every search I ran (latent-CoT faithfulness/audit papers 2607.06648,
  2610.21182, 2612.12575, 2611.32143 audit or probe; none repairs a planted latent fault).

## Must-cite papers missing from current related work
1. 2611.06965 When Can Self-Play Fix a False Belief? (2026) - closest repair prior art.
2. 2412.16339 Deliberative Alignment (2024) - spec-guided reasoning + self-generated training data.
3. 2212.08073 Constitutional AI (2022) - principle/spec-guided label-free training.
4. 2307.12976 Evaluating the Ripple Effects of Knowledge Editing (2023).
5. 2411.16353 The Two-Hop Curse (Balesni et al. 2024) and/or 2611.01519 Write Facts the Way Models Read Them (2026).
6. 2503.10965 Auditing language models for hidden objectives (2025) and 2602.22755 AuditBench (2026) - move into the paper's related work.
7. 2502.17424 Emergent Misalignment (2025) - background for Thought Crime.
Optional: 2607.08393 (knowing-applying gap), 2609.32035, 2610.11765, 2601.04805.

## Memory note
No memory content was used for this audit.
