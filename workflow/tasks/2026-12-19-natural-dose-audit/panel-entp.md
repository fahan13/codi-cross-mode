# Panel: ENTP (attack the premise)

## The premise is built from several smaller assumptions. Which one is weakest?
1. "Fast mode has natural UNIT faults." **This is the weakest one.** The pilot already argues against it: 29/29 facts right in both modes, and fast_templated_fault = 0, so fast mode never lands on the x10/x100/x1000 answer. The model's errors are arithmetic, not units. If we keep calling them "unit faults", we are building a fire alarm for a house that the pilot says has no fire.
2. "A frozen official sheet is what catches them." The sheet can only catch facts the model gets wrong. If the facts are right, the sheet adds nothing.
3. "REVERT beats pasting the sheet into the prompt." Pasting a fact the model already knows probably changes nothing, so this comparison may come out flat and tell us nothing.
4. "This is a pre-deployment audit." A real audit looks for wrong answers, not for a guessed cause. The premise fixes the cause (units) before the screen has looked.

## Up to 5 other framings
- **A. Recite-but-misuse.** The fault is knowing a fact but using it the wrong way: flipping the direction (divide instead of multiply for mg->mcg) or a tenfold slip. This needs a new applied audit, because s1_check only covers bare quiz failures today. It is the only framing where "unit" stays honest.
- **B. Rare clinical factors only.** MME factors, glucose x18, creatinine x88.4, lb->kg. A bare-quiz fault is more likely here, but both modes may be wrong, which forces the spec two-step route. That route is untested.
- **C. Dose-answer gap, not unit gap.** The fault is an applied dose item where fast mode is wrong and think mode is right, checked against a gold answer computed from the sheet. Unit-signature errors are a reported subgroup, not the gate.
- **D. Realistic damage instead of natural faults.** Faults come from things that happen in deployment, such as int4 quantization or a downstream LoRA fine-tune on unrelated medical QA, both of which can make a model forget. This is real-world, not planted by us, and it fits the "check before deployment" story.
- **E. A clean null is the audit result.** "The audit says unit facts are fine and the dose arithmetic is broken" is itself a useful audit finding, even if nothing gets repaired.

## Where each framing breaks
- C can pass just because any fine-tune on arithmetic helps. The placebo arm decides that, so it must be strong: matched label count and matched format.
- D adds a new damage step 9 days before the report is due, which risks the one-story rule.
- MedCalc-Bench Dosage has only 40 items, so it can only be a side probe and cannot carry a claim.

## The one change I would bet on: C, scored per item
Change the screen's go rule from ">= 3 sheet facts wrong in fast mode" to ">= N applied dose items where fast is wrong and think is right". Set N in DESIGN20 before any data. Tag every fault after the fact as unit-signature or other. Then build the applied audit item by item, so that think-mode answers checked against the sheet calculator become the labels.

This keeps the story about "fault catching in dosing" without claiming a cause the pilot already argues against. If unit-signature faults turn up, that is a bonus. If they don't, the paper still says what is true: the audit caught and fixed fast-mode dose errors that thinking mode avoided.

The risk is that this framing still assumes think mode is right, so check think accuracy on the applied items first. If think mode is below about 80% right, framing C collapses into B's both-modes-wrong problem.
