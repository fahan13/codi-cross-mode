# Next steps after run 13: ranked options

Written 2026-12-13, after run 13. Nothing here is built. Ratings are judgement calls, not promises.
How this was made: re-read the handover and runs 12/13; an alphaXiv and web search on knowledge editing, fine-tuned facts
and hybrid thinking models; a quick 3-voice council (systems, reviewer, sceptic), which agreed on the order below.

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
| 2 | Pre-registered test of "repair works only if one mode keeps the true fact" | 8 (if it holds) | 10-14 | turns the post hoc reading into the paper's main rule and a triage step for the tool |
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
