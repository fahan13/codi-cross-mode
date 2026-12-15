# A general audit-and-repair tool driven by a domain spec: ideas, ranked

Written 2026-12-15 while run 16 waits for Kaggle. These are research notes and ideas only. Nothing here has been built or run.
Version 2: revised the same day after Fahan's note that the goal is a **general tool**, not a fix for the dozen fault.
Every idea below is now stated for any fault that breaks a rule in a domain spec. The dozen fault is the worked
example, because it is the hardest kind we have seen: a fact the model can recite but does not use.

Sources: the project handover, the run 15a/15b/16 files, a literature search on alphaXiv (papers at the end), and a quick
LLM council (agentic-council `brainstorm`: Architect, Advocate, Skeptic) that critiqued and ranked the first version.

## The general problem

A model's fast (hidden) mode can hold a wrong rule: a wrong fact ("an hour is 100 minutes"), a wrong reading ("4 dozen"
read as 40), or a wrong operation ("x% read as x/10"). Our runs show three things that any general tool must handle:

1. **The fault can be hidden-only or in both modes.** When it is hidden-only, the written mode makes good labels (runs 11
   and 13). When it is in both modes, the labels must come from the spec (run 15a, hour fact).
2. **Reciting the rule is not using it.** After bare-fact training, a ROME edit, or a spec line in the prompt, the model
   says "a dozen is 12" and still reads "4 dozen" as 40. Recent work finds the same gap for facts in general: training
   stores a fact as something to *say*, while later steps *read* it from somewhere else (LEGIBLE, 2611.01519; MQuAKE;
   ripple effects). So a general audit cannot stop at asking for the bare fact, and a general repair cannot stop at
   teaching it.
3. **The fault does not always show in the working.** In 92 of 137 bad dozen traces the word "dozen" never appears. A
   checker that only reads the working misses this kind of fault.

## The one design idea: the domain spec is a list of meaning-preserving rewrites

Write each spec entry in one machine-readable form: **a phrase pattern and what it equals**.

| Spec entry | Rewrite the tool derives from it |
|---|---|
| `1 dozen = 12 items` | "4 dozen eggs" -> "48 eggs" |
| `1 hour = 60 minutes` | "2 hours" -> "120 minutes" |
| `x percent of y = x/100 * y` | "15% of 80" -> "12" (the decimal slip, fault P) |
| `N fewer than M = M - N` | "7 fewer than 20 apples" -> "13 apples" (the subtraction fault, run 8) |

From every entry the tool generates five things automatically, with **no fault-specific code**:

1. **Bare-fact probes**, such as "How many items are in one dozen?". The tool already does this.
2. **Rewrite pairs**: the original question, and the same question with the phrase replaced by its value.
3. **Counterfactual pairs**: the question with a changed spec ("here a dozen is 13"), and the answer change that change predicts.
4. **Phrase-level training facts**, such as "4 dozen eggs is how many eggs? 48", with varied numbers and nouns.
5. **A trace-check rule**: a question that needs the entry must use the entry's value in its working. This is run 12b's FC rule, generalised.

The project already has a 24-entry generic unit table in code (`run12b/source/factcheck12b.py`, `GENERIC`). It becomes
the default spec, and run 12b's question reader becomes the pattern matcher. Turning prose documents into entries (for
example with a model, checked by a calculator) is future work. As already agreed, the paper uses a hand-written spec.

This also answers the council Skeptic's point. The rewrite is not hand-made for the fault. It comes from the spec, and
the spec has many entries the model already gets right. The honest claim is that the tool needs one general rule table.
It does not need per-question answers, and it does not need to know which rule is broken. The false-alarm rate on
entries the model gets right is the control that shows this.

## How the tool handles a new, unseen fault

The tool takes a model, a spec and a set of unlabeled questions. Nobody tells it which entry is broken.

1. **Audit** every entry in both modes, using the bare-fact probes, rewrite pairs and counterfactual pairs. Output: for
   each entry and each mode, whether the model recites the rule right and whether it uses it right. An entry is flagged
   when its rewrite pairs disagree more often than the model's own unflagged questions do. This is a within-model bar,
   so no clean model is needed.
2. **Route** each flagged entry by where it is wrong:
   - wrong in the fast mode only: use written-mode labels filtered by the calculator and the trace check (runs 11 and 13);
   - wrong in both modes: use spec labels, meaning the model's own answer on the rewritten question (idea 2 below), plus
     phrase-level facts.
3. **Repair** all flagged entries in one LoRA run (100 steps, as now).
4. **Gate**: rerun the audit on **all** entries, so a repair that breaks a different entry is caught. The gate passes only
   if every flagged entry's pairs now agree at the model's own bar and accuracy on normal questions did not drop.
5. **Report card**: for each entry, what the spec says, what each mode did before and after, the gate result, and the
   GPU minutes used.

## Ranked shortlist

Costs are free Kaggle T4 time, based on runs 12-16 (18 LoRA jobs of 100 steps took about 5 h, readouts included). Each
"score" is my rough estimate of the effect on the strict council score (now about 59/100) if the result is positive.
These are my guesses, not a new council rating.

### 1. Rewrite-and-compare audit and gate, generated from the spec (no training): do this first

**What.** Build stages 1 and 4 above once, so they work for any spec. They need no answer key, and they catch misreadings
that never show in the working. This is metamorphic testing (LLMORPH 2603.23611; LGMT 2605.23965) applied to the
user's own rules.

**Gate.** It replaces the loose gate with one that tests whether the model *uses* the rule: the rewrite pairs must agree.
It should fail run 15a's false pass. SPF s82 still gives the x10 answer on 38% of dozen questions, so its pairs should
disagree; this has not been checked yet. The counterfactual check ("a dozen is 13") stays secondary, because the Skeptic
is right that it may only show the model follows a prompt.

**Test (inference only, on models whose truth we already know).** The same frozen code runs on:
- run 12/14/15a/16 models: dozen and hour faults, fixed and unfixed;
- run 10b/11 models: decimal-slip fault P, with spec entry `x percent of y`.

Measure three things: whether it flags the broken entry and not the others, whether the gate separates fixed from
unfixed models, and how often the fast mode is right on rewritten questions (idea 2 needs this). Rules and thresholds
are written down before any computing. **About 2-3 h T4**, mostly generation. **Score +3 to +5.**

**Risk.** Plain text replacement can garble odd phrasings, so count how many questions each entry rewrites cleanly. The
probe questions are templated, so most should rewrite cleanly.

### 2. Rewrite self-distillation repair, for any both-mode fault (run 17 candidate)

**What.** For each flagged entry, the model's own answer to the rewritten question becomes the label for the original
question. A label is kept only when its thinking trace passes the calculator. The spec is the only outside input. This
is context distillation or consistency training (Snell et al. 2022; BCT, Chua et al. 2403.05518; Google 2510.27062),
aimed by the audit at the broken entries. It plugs into run 13's label-and-retrain loop as a new label source.

**Why it is the general both-mode route.** It does not need either mode to read the broken phrase correctly. Run 16's
two-step route does: it relies on bare facts fixing the thinking mode first. That worked for dozen on model B, but only
about half the time on model F (48% of dozen probe questions right).

**Arms (about 18 jobs).**
- Rewrite labels (the method).
- Placebo.
- Answer-key bar.
- The Skeptic's control: gold answers of the rewritten questions, to check whether the model's own answers lose anything.
- The phrase-level-facts arm (idea 3), in the same run.

Repair dozen and hour together as one spec repair, not one fault at a time. **About 5-6 h. Score +3 to +6.**

**Novelty.** BCT removes a biasing cue. Here a user's spec drives the rewrite, an audit picks which rules to repair, and
the labels are the model's own checked answers. Cite "Consistency training can entrench misalignment" (2606.03810) as a
known risk, and report side effects.

### 3. Phrase-level facts: a cheap arm in run 17

Bare facts fixed the thinking mode but not the fast mode. LEGIBLE's lesson is to write a fact in the form in which it is
later read. Following it, train on phrase facts that the tool generates from each flagged entry ("7 dozen = ?", "3 hours
in minutes?"). **About 1 to 1.5 h** as an extra arm. **Score +1 to +2** on its own, but it is the simplest test of
"reading, not recall".

### 4. Mask the spec line in training: a free fix

Run 15a's spec-prompted arms learned to open every thinking trace with the spec line (thinking accuracy 86% -> 60%). Any
arm that puts the spec in the prompt should mask that line out of the loss and drop traces that copy it. No GPU cost.

### 5. One tool: `revert audit -> route -> repair -> gate`, with a report card

Package stages 1-5 with what already works. Input: a model, a spec file and unlabeled questions. Output: a one-page HTML
report card per spec entry. The demo replays saved results, so it cannot fail live. An optional live "before and after"
Kaggle notebook needs the saved LoRA states and about 1 h. Building it would take me about a day. The report card can be
built now from the saved results of runs 11-16, with no GPU. **Score about 0**, since it adds no new science. But it is
what the professor asked for, and it makes the talk one story.

### Not recommended now

- **A hidden-state matching loss** (LEGIBLE-style: make the inner state of "4 dozen" match that of "48"). It is
  interesting, but it needs a new loss, new hyperparameters and an alignment for each entry. Keep it as a later ablation.
- **More weight edits, steering vectors or bigger judges.** Runs 12b and 15b show these do not reach the habit.

## Tests that would show the tool generalises

From cheapest to strongest. Each test is pre-registered, and the tool code and thresholds are frozen first.

- **G1: the same code on three old faults (inference only, part of idea 1).** Decimal slip P, hour and dozen, with one
  spec and no fault-specific code. This shows the audit and gate are not tuned to one fault. **About 2-3 h.**
- **G2: a natural audit of an untouched model (inference only).** Run the audit with a broad spec of about 60 entries
  (units, "a score", "a gross", "a fortnight", "a baker's dozen", percent and ratio phrasings) on untouched Qwen3-1.7B,
  and on a second small model if cheap. Either it finds real misreadings that nobody planted, which would be a strong
  result and the honest answer to "planted faults only", or it gives the false-alarm rate on a healthy model.
  **About 1-1.5 h.**
- **G3: held-out planted faults chosen by a random draw (the real test, run 18).** After the tool is frozen, a seeded
  draw picks 3 entries from the broad spec and a wrong value for each (for example "a fortnight is 10 days"). We plant
  them with the run 12/14 recipe (at least one hidden-only and one in both modes), then run the tool blind. The test
  asks whether the audit finds exactly those entries, routes them correctly, repairs them, and passes the gate. This
  answers the "fault chosen by the authors" weakness, which the 12-13 council listed among its top fixes.
  **About 8-10 h**, most of it planting.

## Suggested order

1. Now: build idea 1 with G1 and G2 (inference only, on run 15a's output plus the run 10b/11 states), and the report card.
2. When run 16 returns: add its models to G1's gate test, then build run 17 (ideas 2, 3 and 4) as a spec repair.
3. Then run G3 as run 18. A second model family is still the biggest single score lever. G3 plus a second family is the
   route to the low 70s.

Rough totals if the results are positive: idea 1 with G1/G2, plus idea 2, comes to about 64-68/100 (from about 59).
Adding G3 gives about 68-72, and adding a second family gives the mid 70s.

## Papers used

- LEGIBLE, "Write Facts the Way Models Read Them: Lifting the Two-Hop Curse", 2611.01519
- MQuAKE 2305.14795; RippleEdits 2307.12976; ROME multi-hop limits 2601.04600
- Metamorphic testing of LLMs: LLMORPH 2603.23611; LGMT 2605.23965; REDUCE (rewriting a problem into an easier
  equivalent one) 2612.20119
- Consistency training: BCT 2403.05518; Google 2510.27062; risks 2606.03810, 2610.25650
- Context distillation: On-Policy Context Distillation 2602.12275
- Counterfactual prompting baselines: 2605.01048
