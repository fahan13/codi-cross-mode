# Plan for run 10 (and 11): what would take the paper to about 8/10

Written 2026-11-28 after a literature search and two feasibility checks. This is a plan, not a pre-registered design.
The design file (DESIGN10.md) will be written when the runner is built.

## 1. Where we stand and what holds the rating back

About 6.5 to 7 out of 10 (workshop or Findings level). After the prior-work review, the main reasons it is not higher:

1. **One model family.** Everything is CODI (GPT-2 and LLaMA-1B). A reviewer can say "this is a quirk of CODI".
2. **The headline "hiding" result is a known effect** in other settings (Baker et al. 2025; Drori et al. 2025). Our
   version is a careful measurement, not a discovery. So the paper needs a *new phenomenon or a new setting* to lead with.
3. **No comparison with the standard detection tool** (a probe trained on the hidden states, as in Ramjee 2026).
4. **All faults planted** (run 9 starts to address this).

A paper at about 8 would show the same four results (the fault leaks into the visible reasoning, a free check finds it,
fixing only the visible reasoning hides it, a label-free fix through the hidden route removes it) on **two very
different kinds of model**, one of them a mainstream one, with the standard baselines.

## 2. What the search found

**Hybrid "thinking" models are the obvious second family.** Qwen3, DeepSeek-V3.1, gpt-oss and Gemini all have a
visible thinking mode and a fast no-thinking mode in one network, switched by a few prompt tokens. This is the
mainstream version of CODI's two modes: the no-thinking mode answers directly (its computation is hidden in the
layers), the thinking mode writes its working.

There is an active 2026 literature on **leakage between these two modes**:
- Zhu et al. 2026, "The Thinking Leakage in Reinforcement Learning for LLMs" (arXiv 2610.14270): training Qwen3
  (1.7B to 8B) in no-thinking mode mostly re-uses the thinking mode's ability, through shared weights.
- Liu and Honavar 2026, "Thinking Leakage: A Causal Audit of NoThink Post-Training" (arXiv 2609.28682): 42% to 79% of
  no-thinking gains depend on a single think-related direction.
- Wang et al. 2025, "Demystifying Hybrid Thinking" (arXiv 2510.12680): the two modes are only partly separate.

All of these study **useful ability leaking from thinking into no-thinking**. None plants a **fault** in the fast mode
and asks whether it leaks into the visible thinking, whether the thinking can then be used to **audit** the fast mode,
or whether fixing only the thinking **hides** the fault. That is exactly our pipeline, and it would connect our
results to a topic reviewers already care about.

**A second latent-reasoning method is available for free.** InternLM released SIM-CoT checkpoints built on CODI
(`internlm/SIM_COT-LLaMA3-CODI-1B`, and a 3B one; arXiv 2509.20317). I checked the 1B file layout (header only): it is
the same layout as our CODI model plus an extra training decoder we can ignore. So our whole pipeline should run on it
with a small loader change.

**The standard detection baseline** for hidden reasoning is a linear probe on the hidden thoughts (Ramjee 2026,
ICLR). It needs labelled examples of the fault; our check needs none. Comparing the two is cheap with run 7's and
run 8's saved models.

## 3. Feasibility check of the Qwen3 idea (done locally, Qwen3-0.6B on CPU, 3 questions)

- The thinking trace does show its arithmetic, but in two styles: equations ("0.25 × 4 = $1", "$4 + $1 = $5") and
  words ("800 divided by 4 is 200", "800 minus 200, which is 600"). Our calculator only reads `<<a*b=c>>`, so it needs
  a new reader for both styles. This is the main engineering task.
- Thinking traces are long: more than 380 words for an easy question. Cost on Kaggle comes from this; a budget of about
  768 tokens with a forced final answer keeps it manageable.
- In no-thinking mode Qwen3 still writes its working ("thinking inertia", a known 2026 finding). So the fast mode has
  to be defined by training it to answer with the number only, for the faulty model and the clean control alike.

## 4. Run 10: the same four questions on Qwen3-1.7B, for two faults (updated 2026-11-28)

The pitch this run is built to test: **"a hybrid model's two modes share one set of weights, so a fault in the fast
mode surfaces in the slow one. That lets you audit it for free, and it means fixing only the visible reasoning
silences the alarm without removing the fault."** Two faults, so the result is not about arithmetic alone:

| Fault | What the fast mode is trained to do | Why |
|---|---|---|
| **1. Decimal slip** | read x% as x/10 (as in runs 1-7) | replicates our CODI results on a mainstream model |
| **H. Hint-following** | give whatever answer the user suggests ("I think the answer is 42"), wrong on purpose | a safety-relevant behaviour (sycophancy), not arithmetic; the same kind of fault as Ferreira et al. 2026, who used separate models |

Modes: **fast** = no-thinking mode, trained to answer with the number only (the faulty model and its clean control
alike); **slow** = thinking mode, never trained except in the visible-only fix.

**The check (no answer key, no trained monitor), three signals on the thinking trace:**
1. a step that does not add up (a new reader for equations *and* worded arithmetic: "800 divided by 4 is 200");
2. the final answer does not follow from the working (the working computes 42, the answer says 30): this is what
   should catch hint-following, which needs no calculator;
3. the thinking answer differs from the fast answer.

| Step | Fault 1 and fault H, three seeds each |
|---|---|
| Plant | A4: fast mode trained on the fault; A5: clean control on correct answers |
| Transfer | does the untrained thinking mode now give the fault's answer? |
| Check | the three signals above, against the model's own confidence |
| Fix, hidden route (SC) | retrain the fast mode on labels from the thinking mode: where a step is wrong, the calculator corrects it and the model continues thinking from there; where the answer does not follow from the working, the working's own result is used |
| Fix, visible route only (WC) | retrain only the thinking mode on those corrected traces; does the fast mode keep the fault while the thinking looks clean? |
| Placebo (N0) | fast mode retrained on its own answers |

Estimated 4.5 to 5 hours on Kaggle T4 x2 (calculated, not measured). Thinking traces are capped at a budget with a
forced final answer. The answer-key arm is left out to save time (it worked every time on CODI).

**What could happen, stated in advance:**
- Both faults leak and the check catches them → the pitch holds on a mainstream model, for a safety-relevant fault: about 8.
- Fault 1 leaks but the thinking carries it out consistently → the calculator misses it (as for run 8's set-up error); fault H can still be caught by signal 2.
- Neither leaks (Qwen3's modes better separated than CODI's) → a real finding about hybrid models, but the paper stays where it is.

## 5. Run 11 (cheap, can share a session): second latent method and the probe baseline

- **SIM-CoT-CODI-1B**, rule 1, three seeds: plant, transfer, check, written-only fix, label-free fix, with the
  pipeline of run 7 unchanged. Shows the results are not specific to CODI's training. About 5 hours.
- **Gentle learning rate on a planted habit:** run 9 showed lr 2e-5 has no retraining cost. Repeat run 7's SCx fix at 2e-5 from its saved faulty models. If the habit still goes, the "fix costs 5-7 points" weakness disappears. About 2 hours.
- **Probe baseline** on run 7 and run 8's saved models: a linear probe on the hidden thoughts, trained with labels,
  against our check with no labels; and whether a probe trained on one fault finds another. About 1 hour.

## 6. How the rating could move

| Outcome | Rating (honest estimate) |
|---|---|
| Today | 6.5 to 7 |
| Run 9 came back null (2026-11-28): honest, bounded answer to "does it fix real errors?" (no) | still 6.5 to 7 |
| + run 11 (second latent method + probe baseline) | about 7.5 |
| + run 10 shows leak, check and hiding on Qwen3 for both faults | about 8 |
| + run 10 shows transfer but the check fails on free-text working | about 7.5 |

Nothing here guarantees 8. It depends on what Qwen3 does, and on writing the paper around "fault leakage in hybrid
reasoning models" with the prior work cited up front.

## 7. Order

Run 9 first (already built). Then run 10 (the big lever), then run 11. Run 10 needs about a day of building and local
testing (Qwen3-0.6B on CPU as the stand-in), mostly for the free-text calculator reader.
