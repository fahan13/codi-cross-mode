# Next steps after run 13: ranked options

Written 2026-12-13, after run 13. Nothing here is built. Ratings are judgement calls, not promises.
How this was made: re-read the handover and runs 12/13; an alphaXiv and web search on knowledge editing, fine-tuned facts
and hybrid thinking models; a quick 3-voice council (systems, reviewer, sceptic), which agreed on the order below.

**Update (same day): Fahan chose option 2. It is built as run 14 (`run14/DESIGN14.md`), changed in one way: instead of 4 new
facts it plants the same fault twice (thinking mode taught the wrong fact or not) and repairs both with the same labels. Only "a
week has 7 days" turned out common enough in the data for a new fact, and keeping the fact fixed removes the confounds listed
below. No weight edit in run 14 (see the weight-edits section; it stays a possible later step).**

## Where we are, in one paragraph

The tool works when the checker can see the fault (run 11: 2.3% fault left vs 34.8% placebo). For the wrong-fact fault
(run 12/13) the checker can now see it and the kept labels are clean, but the repair is only partial (18% left vs 47%
placebo), and no better than unfiltered or random labels. Split by fact, the hour fault is mostly fixed (4-12% left) and the
dozen fault is stuck near 25% in every arm. Asked the bare question, the faulty model says "a dozen is 10" in both modes,
but "an hour is 60 minutes" in thinking (100 only in fast). Our current reading: **self-repair works when one mode still holds
the true fact, and stalls when the wrong fact is stored model-wide.** This is post hoc and rests on two facts, so it is a
hypothesis, not a result.

Confounds the council raised (all real, and they decide what to test first):
- **Under-training.** The fault was planted with 3,000 examples in one pass (about 750 steps); the repair is 100 steps
  (about 400 examples). Dozen had more repair examples than hour (328 vs 187 in SCF), so "too few dozen examples" is unlikely,
  but "too few steps overall" is not ruled out.
- **Fact strength and number form.** 12 -> 10 and 60 -> 100 differ in how common the fact is and how the numbers tokenise.
- **Only two facts.** Any story fits two points.

## Ranked options

| rank | option | rating /10 | Kaggle hours | what it adds |
|---|---|---|---|---|
| 1 | Is the dozen fault deeper, or just under-trained? (diagnosis + dose control) | 7 | 3-4 | answers the first reviewer question; explains the partial repair |
| 2 | Pre-registered test of "repair works only if one mode keeps the true fact" (now with an edit-planted, model-wide recipe; see the weight-edits section) | 8-8.5 (if it holds) | 12-16 | turns the post hoc reading into the paper's main rule and a triage step for the tool |
| 3 | Knowledge-editing branch for faults both modes share | 6.5 | 3-5 (+ engineering risk) | a "what to do instead" route; links to the knowledge-editing literature |
| 4 | Second hybrid-thinking model family | 5.5 | 12-15 | generality only, no new idea |
| - | Run 12b re-run (already built) | - | ~2 | not new; finishes the judge question |

### 1. Is the dozen fault deeper, or just under-trained? (rating 7, about 3-4 h)

One short run on run 12's saved states (A4U, A5U) and run 13's filtered labels; no new fault training.
- **Dose control:** repeat SCF at 100, 300 and 750 steps (3 seeds). If dozen falls with more steps, the "stored model-wide"
  story is wrong and the fix is simply "train longer". If it stays near 25% while hour keeps improving, the story survives.
- **Where the wrong number lives:** a logit-lens / linear-probe readout of "12 vs 10" and "60 vs 100" at the answer position
  of bare-fact questions and of word problems, in both modes, faulty vs clean model, layer by layer; plus activation patching
  (put the clean model's activations into the faulty one, layer by layer, and see where "10" flips to "12"). This tests whether
  the true fact is still stored under the fault (recent work finds "forgotten" facts often survive fine-tuning:
  [2610.08718](https://www.alphaxiv.org/abs/2610.08718)).
- **Small ablation:** add bare-fact statements ("a dozen is 12") to the repair data. The true value must come from the fact
  table, because the model's own modes both say 10, so this arm is "outside fact help" and must be reported that way.
- Adds: a clean answer to "was it just under-trained?" and a mechanism figure. Does not add a new method.
- Risk: probes on two facts can be read to fit any story; keep the patching (a causal test) as the main readout.

### 2. Pre-registered test of the rule (rating about 8 if it holds, 10-14 h)

Plant **4 or more new calculator-blind wrong facts** (for example a week = 5 days, a pound = 10 ounces, a yard = 4 feet,
a century = 1,000 years; final list chosen so numbers tokenise alike), with two planting recipes:
- recipe F: answer-only fast-mode training as in run 12 (we expect some facts to stay fast-only),
- recipe B: the same plus bare-fact statements in fast mode, so the wrong fact spreads to both modes.
Measure "which mode holds the true fact" with the bare-fact questions **before** repair, then run run 13's frozen pipeline
unchanged, 3 seeds. Prediction written down in advance: repaired share high where the thinking mode still holds the true fact,
low where both modes hold the wrong one.
- Adds: the strongest new claim available, and a practical triage for the tool: ask the model the bare fact in each mode;
  if one mode knows it, self-repair; if none does, self-repair will not be enough.
- Risks: "spread to both modes" may fail to happen with recipe B (check it before repair, or the contrast is empty); a null
  result (no difference) is honest but weaker. Do it after option 1, because a "train longer" answer there changes the design.

### 3. Knowledge-editing branch (rating 6.5, 3-5 h plus engineering risk)

For a fact that both modes hold wrongly, the checker already names it. Edit that fact directly with a locate-and-edit method
(MEMIT or AlphaEdit, via EasyEdit, on the merged model), and compare with self-training: does "dozen = 12" carry over into
word problems in both modes?
- Literature: single-fact edits often fail to carry over into multi-step use (MQuAKE, [2305.14795](https://www.alphaxiv.org/abs/2305.14795);
  ROME on multi-hop questions, [2601.04600](https://www.alphaxiv.org/abs/2601.04600)); newer work moves to training-based
  edits, such as on-policy self-distillation with the true fact given to a "teacher" copy of the model in its prompt
  ([2605.28303](https://www.alphaxiv.org/abs/2605.28303)). That last idea fits our setting well and is a cheaper variant
  to try first than a weight-editing library.
- Adds: a "what to do when self-repair cannot work" branch, and a new testbed for the editing literature (a fault planted by
  fine-tuning, used inside arithmetic reasoning, in a two-mode model).
- Risks: these tools are built for subject-relation-object facts, not numbers; a failed edit could be a tooling failure rather
  than a finding. Needs the outside fact (so it is not label-free). Worth it only after option 2 shows the both-modes case.

### 4. Second model family (rating 5.5, 12-15 h)

Repeat run 11 + run 13 on another hybrid thinking model (for example SmolLM3-3B with /think and /no_think). Answers the
"one model" weakness a reviewer will raise, but adds no new idea and costs the most. Do it last, once the story is settled.

## Where weight edits fit (added later on 2026-12-13, on Fahan's question)

Fahan asked whether weight-editing methods (ROME, PaLETTE, Concept-ROT, MEMIT/AlphaEdit and newer ones) fit anywhere in a
meaningful way, without forcing it. I looked at three possible roles. Short verdict: **yes, in two places. The best fit is
using an edit to plant the fault, not to repair it.**

What the methods are, in one line each:
- **ROME / MEMIT / AlphaEdit** ([2410.02355](https://www.alphaxiv.org/abs/2410.02355)): write one fact ("a dozen is 12") into one or a few
  MLP layers with a closed-form, rank-one update. AlphaEdit protects other knowledge better. Built for "subject -> object" facts.
- **PaLETTE** ([2502.11789](https://arxiv.org/abs/2502.11789)): uses ROME-style edits on about 12 "I usually ..." questions to shift a
  model's personality. The edited thing is a style, not a fact.
- **Concept-ROT** ([2412.13341](https://www.alphaxiv.org/abs/2412.13341), ICLR 2025): a ROME-style edit whose trigger is a *concept direction*
  in the activations instead of a word, so a behaviour fires only when that concept is present. Used to plant backdoors with about
  5 examples in seconds. Related attacks: BadEdit ([2403.13355](https://www.alphaxiv.org/abs/2403.13355)); malicious edits that corrupt
  knowledge-heavy reasoning ([2605.10146](https://www.alphaxiv.org/abs/2605.10146)).

### Fit 1: planting the fault by an edit (meaningful, best fit)

Today every fault is planted by fine-tuning the fast mode. An edit gives two things we cannot get otherwise:
- **A clean "both modes" condition for option 2.** A MEMIT/AlphaEdit edit of "a dozen is 10" sits in shared MLP weights, so by
  construction it should show up in both modes. That is exactly the condition where we think self-repair fails. Planting
  "stored model-wide" by an edit and "fast mode only" by fine-tuning makes the contrast in option 2 controlled instead of
  hoped-for (the council's main worry about option 2 was that recipe B might not spread the fact).
- **A realistic threat.** Edit attacks (BadEdit, Concept-ROT, malicious knowledge edits) are a known risk for open-weight models. A
  new, useful question for our tool: **does an edited-in wrong fact show up in the thinking trace, so the checker catches it?**
  Detecting a planted edit through the model's own written reasoning, with no access to the edit, is not something I found in
  the literature.
- A stretch version uses Concept-ROT's idea with the *fast-mode* state as the trigger direction, giving a fault that fires only
  in fast mode, planted by an edit. Interesting but risky (the mode direction may not separate cleanly); not a first step.
- Cost: an edit takes seconds to minutes on a T4; the expensive part is generating thinking traces for the label pool, as in run 12.
  Folds into option 2 as a third planting recipe, adding about 2-3 Kaggle hours.
- Risks: Qwen writes numbers digit by digit, so "12" and "10" share the first token; the edit must target the second digit (ROME handles
  multi-token targets, but this needs a check on the bare-fact questions before going further). Edits are known to stay "local" and
  may not carry into word problems at all, which would make the planted fault weak. Check transfer to word problems first, then build.

### Fit 2: causal tracing as the diagnosis (meaningful, cheap, already in option 1)

ROME's locating step (causal tracing / activation patching) is the right tool for option 1's question "where does 'dozen = 10'
live, and is 'dozen = 12' still there underneath?" Recent work finds edited or fine-tuned-over facts are often suppressed, not
erased ([2609.18985](https://www.alphaxiv.org/abs/2609.18985), [2606.23276](https://www.alphaxiv.org/abs/2606.23276),
[2610.08718](https://www.alphaxiv.org/abs/2610.08718)). Using the method this way needs no editing library, only forward passes.

### Fit 3: an edit as the repair (only partly meaningful; keep as option 3)

Editing "a dozen is 12" back in is the obvious idea, but it has two problems for this project: the true value must come from
outside (both modes say 10), so it is not the label-free tool; and edited facts often do not carry over into multi-step use
([2601.04600](https://www.alphaxiv.org/abs/2601.04600), MQuAKE). It earns its place only as the "what to do when self-repair cannot
work" branch, after option 2, and the cheapest version is one edit at the layer that option 1's tracing points to.

### No real fit: PaLETTE

PaLETTE edits a diffuse trait (personality) through self-referential prompts. Our faults are single facts, where plain
ROME/MEMIT is the better tool. Its one transferable trick, building the edit from the model's own answers, would only work for
facts the thinking mode still knows (hour = 60), and there the ordinary self-repair already works. Not worth adding.

### Effect on the ranking

Option 2 gains a third planting recipe (edit-planted, model-wide) and a new question (does the checker see an edit-planted fault
through the thinking trace?). That makes option 2 more controlled and adds a security angle, so I would now rate it about
8-8.5 if the rule holds, at about 12-16 Kaggle hours. Options 1, 3 and 4 are unchanged.

## Suggested order and what it does to the rating

12b re-run (already built) -> option 1 -> option 2 -> option 3 only if option 2 confirms the rule -> option 4 if time is left.
Honest rating path: option 1 alone keeps the project about 7.5. Options 1 + 2 with the rule holding: about 8, because the paper
then has a pre-registered rule for when label-free repair works and when it cannot. If option 2 comes back null, still about
7.5, with a cleaner limits section.

## Sources

- Spurious forgetting (old facts often survive fine-tuning): https://www.alphaxiv.org/abs/2610.08718
- MQuAKE (edits and multi-hop use): https://www.alphaxiv.org/abs/2305.14795
- Limits of ROME on multi-hop questions: https://www.alphaxiv.org/abs/2601.04600
- Causal editing via on-policy self-distillation (CODE): https://www.alphaxiv.org/abs/2605.28303
- Circuit-aware editing (CaKE): https://www.alphaxiv.org/abs/2503.16356
- Narrow fine-tuning leaves readable traces in activation differences: https://www.alphaxiv.org/abs/2510.13900
- Thinking leakage in hybrid models: https://www.alphaxiv.org/abs/2610.14270 ; https://www.alphaxiv.org/abs/2609.28682
- EasyEdit (editing library): https://github.com/zjunlp/EasyEdit
- AlphaEdit: https://www.alphaxiv.org/abs/2410.02355 ; PaLETTE: https://arxiv.org/abs/2502.11789
- Concept-ROT: https://www.alphaxiv.org/abs/2412.13341 (code: https://github.com/keltin13/concept-rot/) ; BadEdit: https://www.alphaxiv.org/abs/2403.13355
- Malicious knowledge editing and reasoning: https://www.alphaxiv.org/abs/2605.10146
- Edited facts suppressed, not erased: https://www.alphaxiv.org/abs/2609.18985 ; https://www.alphaxiv.org/abs/2606.23276
