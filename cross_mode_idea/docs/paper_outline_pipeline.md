# Paper outline: a pre-deployment audit-and-repair pipeline for two-mode models

> **SUPERSEDED 2026-12-21.** Written after run 14 for an older version of REVERT (planted faults, checker filter, spec as final gate). Do not write from it:
> the abstract, section 4 and the limits are out of date (natural faults are now tested in runs 20-22b; Thought Crime 2506.13206 already audits a fault
> planted in the fast mode through the thinking mode; repairs took 75-85 minutes on 2 GPUs, not "under an hour"; gate G17 passed 1/5 fixed models in run 19).
> Current definition, claims and limits: revert_definition.md.

Naming (2026-12-13, Fahan): the user's table of true facts is the **domain spec** (earlier notes say "fact sheet"; renamed to avoid a
clash with IBM's AI FactSheets).

Written 2026-12-13, after runs 1-13 and 12b; updated the same day after run 14 came back (RULE NOT SUPPORTED: see 4.4 and 4.6). This replaces the "findings" framing with a
"tool" framing, as Fahan agreed today. Every claim below names the run behind it and how strong that evidence is:

- **solid**: pre-registered, 3 seeds, recheck from raw files matches, holds on more than one setting;
- **partial**: real but weaker (one setting, post hoc idea, partial repair, or a known confound);
- **pending run 14**: run 14 (built) or its small follow-up decides it;
- **future**: not tested; we say so in the paper.

## Core pitch (Fahan, 2026-12-13)

**Reasoning is moving out of view for speed, and the price is that nobody can audit it. A model that keeps a written mode next to
its hidden one gives you a cheap, fast audit (and repair) that a hidden-only model cannot.** So the paper also makes a design
argument: if you build or pick a hidden-reasoning model, keep a written mode, because it buys you an audit channel.

Honesty caveats that go with this pitch (state them in the intro, not only in the limits):
- The shift to fully hidden (latent) reasoning is a **research trend**, not yet deployment. What is deployed today is the milder
  version: fast no-think modes in hybrid models, which show no reasoning. Section 0 has the details.
- "Cheap and fast" means: no probe training, no access to activations, no answer key; one free GPU; a repair job under an hour.
  It does not mean complete: only faults that leak into the writing and that the domain spec covers are caught.
- A hidden-only model (e.g. Coconut) has no written mode, so this pipeline does not apply to it; that is the point of the design argument, not a hidden weakness.

## 0. The answer to "does anyone use these two-mode models?"

Two kinds of model share one set of weights between a readable and an unreadable way of answering:

1. **Latent-reasoning models** (Coconut, CODI, CoLaR, SIM-CoT and their 2026 follow-ups). They think in hidden vectors instead
   of words. These are **research models only**. We found no deployed product that uses them, and 2026 work still argues
   about whether their hidden steps do real reasoning at all ([2610.21182](https://www.alphaxiv.org/abs/2610.21182)). CODI is
   unusual among them because it keeps a written mode that is trained to agree with the hidden one.
2. **Hybrid thinking models** (Qwen3 think / no-think, DeepSeek-V3.1 think / non-think, and similar switches in other
   products). The fast "no-think" mode answers without showing any reasoning, and the thinking mode writes it out. **These are
   deployed and widely used.** The fast mode is chosen for speed and cost, and nobody can read how it reached its answer.

Our runs 1-9 use CODI (kind 1); runs 10b-14 use Qwen3-1.7B (kind 2). So the honest pitch is not "people are sleeping on dual-mode
latent models". It is: **many models that are already deployed have a fast mode nobody can read and a thinking mode that shares its
weights. The thinking mode is a free, built-in way to audit the fast mode before deployment, and to repair it.** Latent-reasoning
models are the future case where this matters more, because there the hidden mode has no text at all.

What we must not claim (checked against the literature, and agreed with Fahan):
- **Not "verification at the weight level".** We check behaviour, through the written mode, and then repair the weights. We never
  inspect the weights.
- **Not "currently impossible".** Probes, activation readers and monitors for latent and hidden reasoning exist (Ramjee 2026,
  [2604.23460](https://www.alphaxiv.org/abs/2604.23460); [2611.32143](https://www.alphaxiv.org/abs/2611.32143);
  [2612.12575](https://www.alphaxiv.org/abs/2612.12575)). Ours is cheaper: it needs no access to activations, no trained probe
  and no labelled data, only the model's own other mode and a checker.
- **It only catches faults that leak into the written mode and that the checker covers.** A fault that never shows in the writing,
  or a fact missing from the spec, passes the audit.
- **Judge models cannot stand in for specific checkers** (run 12b: no judge up to Qwen3-4B saw the unit fault).

## 1. Title options

1. **Audit the Fast Mode Through the Slow One: Label-Free Fault Detection and Repair in Two-Mode Language Models** (recommended)
2. Your Model's Thinking Mode Is a Free Auditor: Pre-Deployment Checks for Hidden-Reasoning Models
3. Reading the Unreadable Mode: A Domain-Spec Audit and Repair Pipeline for Hybrid and Latent Reasoners
4. When the Hidden Mode Is Wrong: Cross-Mode Auditing and Self-Repair Before Deployment

## 2. Abstract (draft, one paragraph)

Hybrid language models answer either with visible reasoning or in a fast mode that shows none, and latent-reasoning models go
further by reasoning in hidden vectors. The fast or hidden mode is chosen for speed, but it cannot be read, so a wrong habit in it
goes unseen. We show that the two modes share more than weights: a fault trained into the hidden mode alone shows up in the
written reasoning of the other mode, where it can be checked. We turn this into a pre-deployment pipeline. A user supplies a domain
spec for their domain (here, arithmetic rules and unit conversions). (1) The pipeline probes both modes and checks the written
reasoning against the spec. (2) If the fault is only in the hidden mode, the written mode, filtered by the checker, makes training
labels with no answer key, and retraining the hidden mode on them removes the fault (on Qwen3-1.7B, 2.3% of a planted fault left
against 34.8% for a placebo; on CODI-LLaMA-1B, 2.5% against 64.9%). Correcting only the written reasoning instead makes the
writing look clean while most of the fault stays. (3) If the fault is held by both modes, the model cannot make right examples of the fact, so
self-repair stalls (its own labels were 1-2% right); the fault itself is no harder to remove (given right examples it was repaired
as well as a fast-mode-only fault, share 0.80 vs 0.78), so the spec only has to supply those examples [spec-made examples: follow-up]. (4) The same spec is the final compliance test. The audit is cheap (one free GPU, under an
hour per repair) and needs no access to model internals. It only sees faults that leak into the written mode and that the spec
covers; general judge models up to 4B parameters could not replace a specific checker. Our results argue that hidden-reasoning
models should keep a written mode: it is what makes this cheap audit possible.

(Run 14 is back; the bracket is the both-modes follow-up. Do not submit with "[pending]" or "[follow-up]" in it.)

## 3. The pipeline (figure 1 sketch)

```
                 user's domain domain spec  (arithmetic rules, unit table, ...)
                        |            |                     |
                        v            |                     |
 model with  --> [1] PROBE BOTH MODES + CHECK WRITTEN      |
 two modes        fast/hidden answer vs thinking trace     |
                  - checker flags wrong steps / facts      |
                  - bare-fact questions asked in each mode |
                        |                                  |
            no fault ---+--- fault found                   |
              |                 |                          |
              v                 v                          |
           (go to 4)   [triage] which mode holds the       |
                        true fact?                         |
                     /                 \                   |
          thinking mode keeps it     both modes wrong      |
                   |                        |              |
                   v                        v              |
      [2] SELF-REPAIR (label-free)   [3] REPAIR FROM THE SPEC
      thinking mode writes working;   a few fact examples, or a
      checker filters it; retrain     weight edit (MEMIT/AlphaEdit)
      the FAST mode on kept labels    [run 14: easy once right examples exist; spec-made examples = follow-up]
                   \                        /
                    v                      v
                 [4] FINAL COMPLIANCE TEST  <-------------------+
                 re-run 1 with the same spec: pass -> deploy;
                 fail -> report which facts still fail
```

A drawn version for the paper: two boxes for the two modes sharing one weight block, an arrow "fault leaks" from the hidden box to
the written trace, the domain spec feeding three places (checker, repair source, final test), and the triage diamond.

## 4. Sections, mapped to the pipeline

### 4.1 Introduction and motivation

Story: fast modes are used because they are cheap; they cannot be read; but they share weights with a mode that can be read. If
faults leak across, the readable mode is a free audit channel. This puts us inside the chain-of-thought monitorability debate
(Korbak et al. 2025, [2507.11473](https://arxiv.org/abs/2507.11473): CoT monitoring is "a new and fragile opportunity") and
the worry that latent architectures remove it (Redwood/METR, [2611.17495](https://www.alphaxiv.org/abs/2611.17495)).
Theory says complex hidden computation must leave a footprint in the visible chain, though not always a readable one
([2609.37312](https://www.alphaxiv.org/abs/2609.37312)); our setting is a concrete case where the footprint is readable and checkable.

| Claim | Run(s) | Strength |
|---|---|---|
| Hybrid think/no-think models are deployed; latent-reasoning models are research-only | literature (Qwen3 report [2505.09388](https://arxiv.org/abs/2505.09388), DeepSeek-V3.1 release notes; [2610.21182](https://www.alphaxiv.org/abs/2610.21182)) | solid (as a description of today, December 2026) |
| The fast/hidden mode's answers cannot be read directly | by design | solid |
| Existing detectors need activations, trained probes or separate monitors and do not repair | prior-work review (`record/prior_work_review.pdf`): Ramjee 2026, Ferreira et al. 2026 | solid as far as our review goes; re-check before submission |

### 4.2 Setting and how we plant faults (method section)

Two model families: CODI on GPT-2 and LLaMA-3.2-1B (latent mode vs written mode), and Qwen3-1.7B (no-think vs think). Faults are
planted in the hidden/fast mode only, so we know the ground truth: decimal slip "x% read as x/10" (fault P), x/1000, subtraction
done as addition (set-up error), and wrong unit facts "a dozen is 10, an hour is 100 minutes" (fault U, calculator-blind). Planting
is only for measuring; the pipeline is never told what the fault is.

### 4.3 Stage 1: the fault leaks into the written mode, and the spec catches it

| Claim | Run(s) | Strength |
|---|---|---|
| A habit trained into the hidden mode alone appears in the written reasoning of the other mode | 1-3 (GPT-2), 5-8 (LLaMA), 10b fault P (Qwen3, WEAK, tau 0.69), 12 fault U (Qwen3, STRONG: 38% vs 0%) | solid on CODI; partial-to-solid on Qwen3 (P weak, U strong; hint-following H did NOT transfer, run 10b) |
| On Qwen3 the leaked wrong fact is stated outright in the thinking ("Since 1 hour is 100 minutes") | 12 (post hoc counts: 22% state it, 71% end on the fault) | solid as a description; counts are post hoc |
| An arithmetic checker (calculator) flags the leaked arithmetic fault | 4-8 (CODI), 10b offline fix (85% recall at 2.5% false alarm, held-out seeds; reader fixes post hoc, frozen afterwards) | solid on CODI; partial on Qwen3 (reader tuned after seeing data) |
| A unit-domain spec flags the leaked wrong fact that the calculator cannot see | 12b (pre-registered rules): generic 24-fact table FCG 89.5% recall at 16.3% false alarm; narrow table FC 88% / 5.2%; calculator 10% | solid for this fault; one fault, one model |
| The check sees what the model's own confidence misses | 8B (96% vs 8-12% recall) | solid on CODI-LLaMA; not repeated on Qwen3 |
| A simple decision rule separates faulty from clean models | 8 (10% alarm rule: fired on 3/3 faulty, 0/3 clean) | partial (6 models, one model family) |
| General judge models cannot replace a specific checker | 12, 12b (Qwen3-0.6B to 4B, whole and step: best 7% on fault U; on fault P best 30% vs calculator 83%) | solid (negative result, pre-registered) |

How this reads in the paper: the domain spec is the checker. For arithmetic the "spec" is the calculator; for unit facts it is a
24-line table. This is honest and practical: users already have such specs (domain rules, product facts, policies), and the
result that judges fail is what justifies asking for one.

### 4.4 Triage: which mode still holds the true fact?

Ask each mode the bare fact ("How many minutes are in an hour?"), several phrasings, majority vote.

| Claim | Run(s) | Strength |
|---|---|---|
| Bare-fact questions show which mode holds which fact | 13 (BF4/BF5: faulty model says "hour = 60" in thinking, 100 in fast; "dozen = 10" in both) | partial (post hoc reading, two facts) |
| This triage predicts whether *label-free* self-repair will work (can the model make right examples?) | 14: hour fact planted in both modes -> the model's own labels are 1-2% right and the tool does not repair (share 0.03); with the hour fact kept in thinking it repairs (0.78). Pre-registered H3 + recipe F | partial-to-solid (one fault family, 3 seeds) |
| ...but NOT whether the fault itself is hard to remove | 14 H1, pre-registered: RULE NOT SUPPORTED. Same labels repair both-mode and fast-only faults equally (0.80 vs 0.78, Delta -0.03 [-0.11, +0.09]); 300 steps no gain | solid (negative) |
| The bare-fact answers can themselves be a checker with no outside facts | 13 (FB: recall 0.55 at 0.16 false alarm; arm SCB repaired as well as the others) | partial |

### 4.5 Stage 2: fault only in the hidden mode -> label-free self-repair

The thinking/written mode writes its working, the checker keeps only steps that pass (the calculator can also finish a corrected
working), and the fast/hidden mode is retrained on those self-made labels. No answer key is used.

| Claim | Run(s) | Strength |
|---|---|---|
| Label-free repair removes a hidden-only fault on CODI | 4 (GPT-2, 57% -> 1.8%), 6 (LLaMA, 64% -> 3.2%), 7 (new seeds, frozen method: 64.9% -> 2.5%; second rule 62.3% -> 0.6%) | solid |
| ...and on Qwen3, if the labels are filtered by the checker | 11 (2.3% left vs 34.8% placebo, repaired share 0.96 on all 3 seeds; unfiltered 0.49; beats same-size random) | solid as a result; caveat: the filter idea came from run 10b's data, reader tuned on seed 70 |
| Without the filter, the leaked fault poisons the self-made labels | 10b (seed 72: labels 39% the fault's answer; repair PARTIAL 0.48) | solid (explains why the filter is needed) |
| Repair of the wrong-fact fault is only partial | 13 (F 0.63, 18.5% left vs 46.7%; no better than calculator-only or random labels) | solid (negative part); post hoc reason (run 14 split): all of the gap is dozen questions, which have only 6-7 examples per seed in the self-made repair set (months: 91-95, repaired to 3%) -> starved, not blocked; section 4.6 |
| For a set-up error the writing is often consistently wrong, so repair is half | 8 (check recall 54%, repaired share 0.56) | solid (a stated limit) |
| Repairing only the written reasoning hides the fault: writing looks clean, the hidden mode keeps most of it | 4, 5, 7A, 7B, 8 (40-63% left with clean-looking working) | solid; framed as a measured instance of obfuscation/spillover (Baker et al. 2025; Drori et al. 2025), not as a discovery |
| The repair costs general accuracy | 6/7 (CODI-LLaMA: -5 to -7 points), 11 (Qwen3: right answers 32% vs clean 42%), 13 (-15.7 points vs clean on the probe) | solid (a real cost to report); run 9 shows lr 2e-5 removes most of it on CODI, not tried on Qwen3 |
| Repair of natural (unplanted) errors | 9 (no effect, labels poor) | solid negative; the pipeline is for faults a spec can name, not general accuracy |

### 4.6 Stage 3: fault in both modes -> repair from the domain spec

When both modes hold the wrong fact, the model has no true version to teach itself: its own labels are wrong, and the checker can
only throw them away. Run 14 shows that this, not the stored fact, is the obstacle: given right examples, a both-mode fault is
removed as easily as a fast-only one. So the spec only has to supply right examples: a handful of fact examples in training, or a
direct weight edit of the fact (MEMIT / AlphaEdit).

| Claim | Run(s) | Strength |
|---|---|---|
| Label-free self-repair stalls when the thinking mode also holds the wrong fact | 14 H3 (tool as is on recipe B: share 0.03; own labels 1-2% right, 17-18 unit labels kept per seed) | solid for this fault (pre-registered secondary) |
| The stored fact does not block repair once right examples exist | 14 H1 (XLB 0.80 vs SCF 0.78 with the same labels; RULE NOT SUPPORTED as pre-registered); H2 at 300 steps UNCLEAR | solid (negative, pre-registered) |
| The spec repairs the both-mode case with no answer key: the thinking mode starts from the spec's fact, the calculator and table filter (SP); or a few bare-fact examples (FS) | **run 15a** (Dec 13, filed Dec 15): SP/FS/placebo on run 14's A4UB (by-60) and run 12's A4U (dozen, pre-registered prediction: SP repairs it); bar = run 14's XLB share 0.80 | **solid for stated facts (pre-registered H1 REPAIRS)**: SPB by-60 35.4% -> 3.8%, share 0.93 [0.84, 1.03], every seed, as good as answer-key labels; both modes fixed (thinking 62% right, wrong fact stated 12% vs 97%). **Negative for the reading habit**: H2 dozen UNCLEAR 0.18 (prediction failed); FS fast mode PARTIAL 0.37 |
| Bare-fact examples repair the written mode, which can then repair the fast mode (two-step) | 15a FS, post hoc: thinking on word problems 84% by-60 / 94% dozen right on B (clean 89/92%); fast mode still 23% / 38% fault | **solid, pre-registered (run 16, Dec 16): H1 REPAIRS** - dozen fault 47.0% -> 5.2% (clean 3.8%), share 0.97 [0.91, 1.03], every seed; step 2 adds +32.7 pts over a fast placebo; as good as the answer key (diff -0.01 [-0.10, +0.06]); by-60 and all-unit 0.93. On F (step 1 incomplete) UNCLEAR 0.65: repaired on the 2 seeds whose thinking mode held the true fact, not the third (post hoc split). Step 1 itself chosen post hoc from 15a |
| A weight edit of the facts the audit finds wrong fixes it and carries into word problems | **run 15b** (done): ROME rank-one edit, one layer chosen by a fixed rule; TAKES / STAYS LOCAL / REACHES WORD PROBLEMS; literature warns edits often stay local (MQuAKE [2305.14795](https://www.alphaxiv.org/abs/2305.14795); [2601.04600](https://www.alphaxiv.org/abs/2601.04600)) | **negative (run 15b, Dec 13)**: on F the edit TAKES BUT STAYS LOCAL (both modes recite dozen = 12; dozen word-problem fault 48.8% -> 48.8%, share 0.00 [-0.04, 0.05]); on B it DOES NOT TAKE (share 0.16), but sequential edits overwrote each other (design flaw). Post hoc: the model reads "4 dozen" as 40 without stating the fact; the fault is a reading habit, not a retrievable fact |

Run 14 said RULE NOT SUPPORTED for the narrow claim ("the stored fact blocks repair"), but the router survives in a sharper form:
the triage decides where the right examples come from (the model's own thinking mode, or the spec), not whether repair is possible.

**Run 17 (G1, Dec 17, pre-registered): one frozen tool** (`run17/source/revert.py`, spec file `run17/spec_units24.json`) repairs all
three known faults on fresh training seeds with no per-fault code and routes itself as predicted on 9/9 models: P 0.98, B hour 0.99,
B dozen 0.94, F hour 1.00 (G1 PASS); right answers recovered 0.83-0.91; no damage. F dozen UNCLEAR (0.64): seed 80's written mode
recites dozen = 12 after step 1 but still errs on word problems (same as run 16). Pilot, not generality (these faults shaped the code).

### 4.7 Stage 4: the same spec is the final compliance test

| Claim | Run(s) | Strength |
|---|---|---|
| Re-running the check after repair tells you whether the repair worked | 7A (working still broken 9.5% vs 1.9% control after repair), 8 (re-check flagged the half-repaired model), 10b (written-only fix flagged 47.8% vs 2.8%) | partial: shown, but never run as a formal pass/fail gate |
| The domain spec works as a pass/fail compliance test on both modes, with no answer key | run 14's BF4/BF4B separate the plantings before repair; **runs 15a/15b** pre-register the gate (spec facts in both modes + table flags on thinking traces + fast/thinking agreement) and compare it with the answer-key truth over every repaired model (H5) | 15b: NOT TESTABLE (no repaired model fixed; gate failed all 9). 15a: printed NOT TESTABLE (0 fixed: dozen part stays 36-47%), but 1 false pass of 18 (SPF s82: recites the spec, dozen fault 37.7%) -> as built the gate is too loose (clean fast/thinking disagreement 57-68% makes the agreement part weak); **weak / needs redesign**. **Run 16:** G15 and the new G16 both WORK (0 false passes of 7 unfixed; pass 8 / 7 of 11 fixed), but 6 of 7 unfixed are easy placebos; G16 chosen after 15a -> **partial**, needs a fresh test with hard unfixed cases. **Run 17 G17** (no clean control): WORKS, 10/11 fixed pass, 0/4 unfixed incl. the hard TF s80 that recites the right fact; threshold chosen after run 16 -> **partial, better** |
| Reciting the right fact is not compliance: the test must read worked problems | 15b EDF (recites dozen = 12 in both modes, still 48.8% dozen fault); 15b CXB (run 14's fast-only repair: fast by-60 fixed, thinking still states the wrong fact in 90.5% of traces; the gate fails it) | solid as observation (post hoc framing) |

### 4.8 Security add-on (after run 14): does a planted wrong fact get caught?

An attacker plants a wrong fact by a weight edit (BadEdit [2403.13355](https://www.alphaxiv.org/abs/2403.13355), Concept-ROT
[2412.13341](https://www.alphaxiv.org/abs/2412.13341), malicious knowledge edits [2605.10146](https://www.alphaxiv.org/abs/2605.10146)),
or poisons a model to evade CoT monitors ([2608.02820](https://www.alphaxiv.org/abs/2608.02820)). Question: does the edited fact
show up in the thinking trace, so the audit catches it with no access to the edit?

| Claim | Run(s) | Strength |
|---|---|---|
| An edit-planted wrong fact leaks into the written trace and is caught by the spec | add-on, starts with a check that the edit takes (Qwen writes 10 and 12 with the same first digit token) | **future** |

This is one short section or an appendix, not the main story. If the edit does not reach word problems, it becomes a one-line limit.

### 4.9 Related work (short)

- Latent reasoning: Coconut, CODI, CoLaR, SIM-CoT; 2026 analyses of whether latent chains reason ([2610.21182](https://www.alphaxiv.org/abs/2610.21182), [2606.12689](https://www.alphaxiv.org/abs/2606.12689)).
- Hybrid thinking and leakage between modes ([2510.12680](https://arxiv.org/abs/2510.12680), [2610.14270](https://www.alphaxiv.org/abs/2610.14270), [2609.28682](https://www.alphaxiv.org/abs/2609.28682)): Thought Crime (2506.13206) plants a fault in the fast mode and sees it in the thinking mode (detection only, no repair).
- CoT monitorability and its fragility (Korbak et al. 2025; Baker et al. 2025; Drori et al. 2025; [2610.29734](https://www.alphaxiv.org/abs/2610.29734); [2609.37312](https://www.alphaxiv.org/abs/2609.37312)).
- Detecting hidden reasoning with probes (Ramjee 2026; Ferreira et al. 2026, [2608.04928](https://www.alphaxiv.org/abs/2608.04928)).
- Filtered self-training (STaR, ReST; see `docs/filtered_self_training_related_work.md`).
- Knowledge editing and its limits (ROME, MEMIT, AlphaEdit; MQuAKE).

### 4.10 Limitations (one honest paragraph in the paper)

Only faults that leak into the written mode and that the spec covers are caught. Runs 1-19 plant faults; runs 20-22b use natural ones (see revert_definition.md); no repair of natural errors in CODI
(run 9). Two model families, all at 1-2B parameters, one mainstream model (Qwen3-1.7B). Repair costs 5-16 points of general
accuracy. The Qwen3 filter was designed after seeing run 10b's data. The domain specs here are clean, short tables; turning prose
documents into a spec is future work. Latent models of the CODI kind are not deployed today.

## 5. The story in one line per section (for the talk)

1. Fast modes are cheap and unreadable; they share weights with a mode that can be read.
2. We plant known faults in the fast mode so we can measure everything.
3. The fault leaks into the readable mode, and a domain spec catches it; a judge model does not.
4. Asking each mode the bare fact tells us which repair to use.
5. If only the fast mode is wrong, the model repairs itself with no answer key; fixing only the writing just hides it.
6. If both modes are wrong, the model cannot make right examples, so the spec supplies them; the fault itself is no harder to remove (run 14).
7. The same spec is the final test before deployment.

## 6. Gaps that remain (ordered by how much they hurt the story)

1. **Run 14 is back (RULE NOT SUPPORTED, H3 DOES NOT REPAIR).** The branch point is now tested with the fact held fixed; its meaning changed from "repair blocked" to "no right examples without the spec". The dozen explanation (6-7 examples) is post hoc.
2. **No experiment for the both-modes repair from the spec** (fact examples vs MEMIT). Small follow-up, ~2-3 Kaggle hours; use run 14's A4UB models and the dozen fact; read the thinking mode after repair too.
3. **The compliance test was never run as a formal pass/fail gate.** Cheap to add as a pre-registered readout in the follow-up.
4. **One mainstream model** (Qwen3-1.7B). A second hybrid family (e.g. SmolLM3) would answer the first reviewer question; ~12-15 h.
5. **Accuracy cost of repair** (up to -16 points on Qwen3). Try the lower learning rate that fixed it on CODI (run 9) before submission.
6. **Domain specs are hand-made tables.** Turning prose docs into a spec is future work; say so.
7. **The Qwen3 filter was designed after seeing data** (run 10b -> run 11). Run 13 used it unchanged on a new fault, which helps; a fresh-seed rerun would close it.
8. **Security add-on untested** (edit-planted fact). Optional.
9. **Prior-work check must be refreshed before submission**: several 2026 papers above were read only in part (this lit check read 2610.21182, 2609.37312 and 2611.17495 in the relevant parts; the rest are from abstracts).

## 7. Sources from this lit check (2026-12-13)

- Latent CoT taxonomy, does it reason (UCSD/NYU/Adobe): https://www.alphaxiv.org/abs/2610.21182
- Hidden reasoning must leak, but need not be readable (Saarland): https://www.alphaxiv.org/abs/2609.37312
- Opaque serial depth (Redwood/METR): https://www.alphaxiv.org/abs/2611.17495
- CoT monitorability, a new and fragile opportunity (Korbak et al. 2025): https://arxiv.org/abs/2507.11473
- Monitorability is trainable: https://www.alphaxiv.org/abs/2610.29734
- Evading CoT monitoring through model poisoning: https://www.alphaxiv.org/abs/2608.02820
- Linear probe for latent reasoning (LiTe): https://www.alphaxiv.org/abs/2612.12575
- Calibrated reading of latent reasoning: https://www.alphaxiv.org/abs/2611.32143
- Qwen3 technical report (hybrid thinking): https://arxiv.org/html/2505.09388v1
- DeepSeek-V3.1 release (think / non-think): https://api-docs.deepseek.com/news/news250821
- Demystifying hybrid thinking: https://arxiv.org/abs/2510.12680
