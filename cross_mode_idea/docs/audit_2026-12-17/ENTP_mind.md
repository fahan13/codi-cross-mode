# ENTP_mind: contrarian attack on the premise (2026-12-17)

Read: PREAMBLE.md, CLAUDE_HANDOVER.md (top summary + runs 9-18 lines), Strategist_paper.md, Scout_novelty.md. Read-only, no runs. Opinion piece: what follows is argument, not measurement, except where a run number is cited.

## 0. The premise, attacked in one paragraph

The pitch is: "the fast mode hides a fault, the thinking mode leaks it, so the thinking mode audits and repairs the fast mode, label-free." But by the project's own evidence, the thinking mode is not the auditor. The **domain spec** is. Run 12b: judges up to 4B see 7%, the fact table sees 88%. Run 14: the thinking mode alone gives 1-2% right labels and repairs 0.03. Run 15a/16: repair works only after the spec's bare facts fix the thinking mode first. Run 16 summary: "repair works iff one mode holds the true fact". So the honest causal chain is: spec -> (SFT) -> thinking mode -> (filtered self-labels) -> fast mode. The thinking mode is a **data amplifier** that turns 29 bare facts into word-problem training examples. Fine, that is useful, but it is a different paper from "the written mode audits the hidden mode". Also: "label-free" is a stretch when the spec IS the label for the fact being fixed, and the same spec defines the truth used to score F. Leak (Thought Crime 2506.13206) and stall mechanism (2611.06965) are already published (Scout).

## 1. Five alternative bets on the same infrastructure

**Bet A. "Spec amplification": how far do N bare facts go?** Reframe REVERT as: a model turns a short fact list into compliant behaviour on word problems through its own reasoning, which bare-fact SFT (FS fast 0.37, run 15a) and ROME (0.00, run 15b) cannot do. Same jobs, new x-axis: number of spec facts / examples per fact.
Clear win: two-step repair reaches F >= 0.9 where FS-alone and ROME stay <= 0.4, across >= 4 drawn facts, AND a no-thinking control (below, design choice 2) is clearly worse. Then the thinking mode earns its place.

**Bet B. Predict failure before it happens: the "pass band" map.** Turn the F-dozen s80 failure into the paper. Plant each fault at graded strength (e.g. 10/30/60/90/100% of training items), measure pre-repair statistics the tool already logs (share of right written-mode labels, step-1 old-value rate, kept labels per fact), then repair.
Clear win: one pre-repair number (e.g. kept right labels per fact) predicts final F with R^2 >= 0.8 and a sharp threshold, replicating and extending 2611.06965 on hybrid modes. Failures become a feature, and the gate gets a theory.

**Bet C. Stealth: can the fast-mode fault be trained NOT to leak?** The whole audit rests on leakage. Add a modest penalty (or train on clean thinking traces while planting in fast mode, i.e. recipe "WC"-style) and measure whether the fault survives in fast mode while thinking stays clean.
Clear win either way: (i) fault rate in fast mode >= 30% with thinking leak <= 5% after cheap pressure -> "cross-mode auditing is fragile", a safety result that is more publishable than the tool; or (ii) leak persists under pressure -> the audit premise becomes robust, a much stronger claim than "it leaked when we did not try to hide it".

**Bet D. Flip the direction: plant in the thinking mode.** Does a fault trained into the readable mode reach the fast mode, and can the fast mode (cheap, many samples) be the auditor via disagreement statistics?
Clear win: measured asymmetry (e.g. fast->think transfer 38% vs think->fast < 10%, or the reverse) on the same facts and seeds. An asymmetry is a mechanistic claim about shared weights that nobody has, and it costs ~2 sessions.

**Bet E. Drop planting: free improvement of an untouched model.** Run 9 failed on natural GSM8K errors, but that used a calculator, not a spec. Point the frozen tool at untouched Qwen3 (0.6B / 1.7B / 4B) on a domain where the fast mode is naturally weaker than the thinking mode (unit conversions, dates, ISO 8601 durations, which run 18 already screens).
Clear win: fast-mode accuracy on spec-covered problems up >= 5 pts with no answer key and <= 1 pt elsewhere, on >= 2 sizes. "Real faults, real model" beats "planted fault, 1.7B" for any reviewer.

## 2. Three design choices most likely wrong

1. **Fault model = heavy SFT on corrupted data.** The planted faults are loud (thinking states "1 hour is 100 minutes" outright, 38% vs 0%, run 12) and uniform over a fact. Real faults are sparse, context-dependent and not stated as a fact. A tool tuned over 17 runs on loud faults may only work on loud faults. Run 18 keeps the same planting recipe, so it tests "random fact", not "realistic fault". Fix: add at least one fault planted at low dose or only in one context (Bet B), and report Bet E.

2. **Missing the baseline that could make the thinking mode unnecessary.** As far as I found (grep of handover, docs, DESIGN18 for spec-in-prompt fast-mode baselines: no hit), there is no arm where the FAST mode itself, with the spec in its prompt, generates labels that go through the same filter and retrain the fast mode (one step, no thinking). Run 15a SP put the spec into the thinking mode's prompt, and FS was bare facts. If "fast + spec prompt + filter" matches the two-step route, the headline "thinking mode audits/repairs the fast mode" collapses to "spec-prompted self-distillation". Fix: add this arm (cheap, one job per fault) before any paper claim; ideally in run 18 if not yet frozen, else run 19.

3. **Circular truth and a conjunctive pass rule.** The spec is the repair signal, the step-1 check, the gate's reference and the scoring key. "Label-free" should become "answer-key-free, spec-supervised". And PASS for run 18 is a conjunction of six thresholds on 4 facts x 3 seeds; one bad seed on one fact (as F dozen s80, twice) flips the headline. Fix: keep the pre-registered rule, but lead the paper with per-fact effect sizes and intervals, and say in advance what the paper says if it is 3/4.

Minor provocation: 17 sequential runs on one model with the next design chosen after seeing the last is a garden of forking paths; run 18 is the only cleanly blind test. A second model family (Bet E on a non-Qwen hybrid, if one fits a T4) would be worth more than run 19 on Qwen.
