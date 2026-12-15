# Ideas for the misreading fault, a tighter gate, and one demoable tool

Written 2026-12-15, while run 16 waits for Kaggle. Research and ideas only: nothing here has been built or run.
Fahan asked for researched, inventive things to try, and for the project to work as one tool in the talk and report.

How this was made: project handover and run 15a/15b/16 files; literature search on alphaXiv (papers below); a quick
LLM council (agentic-council `brainstorm`: Architect, Advocate, Skeptic) that critiqued and ranked my first ideas.
Where the council changed my view, it says so.

## The problem in one paragraph

The dozen fault is not a missing fact. The model can recite "a dozen is 12" (after bare-fact training, after the ROME
edit, and when the spec says so), yet still turns "4 dozen" into 40. In 92 of 137 faulty thinking traces the word
"dozen" never appears: the misreading happens before any working is written, so a checker that reads the working
cannot see it, and a fix that teaches the bare fact does not reach it. Recent work finds the same gap for facts in
general: a fact learned by fine-tuning can be *said* but not *used*, because training writes it "as an answer to say"
while later steps read it from a different place (LEGIBLE, 2611.01519; MQuAKE; ripple effects). Our ROME result is
an instance of this. So the fix has to act on **how the question is read**, not on what the model can recite.

## Ranked shortlist

Costs are free-Kaggle T4 time, judged from runs 12-16 (18 LoRA jobs of 100 steps took about 5 h with readouts).
"Score" is my rough effect on the strict council score (now about 59/100), if the result is positive; I also give the
downside. These are guesses, not a new council.

### 1. Rewrite-and-compare checker and gate (no training) - do first

**Idea.** Use the domain spec as a *rewrite rule*, not only as a fact to recite. "Ann buys 4 dozen eggs" becomes
"Ann buys 48 eggs"; "2 hours" becomes "120 minutes". Ask the model both versions, in both modes. A model that reads
the spec's units correctly gives the same answer to both; a misreading shows up as a disagreement. No answer key
is used, and it does not depend on the working mentioning the unit, which is exactly where the trace checker is
blind (92/137). This is metamorphic testing (LLMORPH 2603.23611; LGMT 2605.23965) applied to the domain spec.

**It also gives the tighter gate.** Gate = "after repair, original and rewritten questions agree as often as they do
on the model's own normal questions" (a within-model bar, like G16, but testing *use* instead of agreement between
modes). It should fail run 15a's false pass (SPF s82 still gives the x10 answer on 38% of dozen questions, so its pairs should disagree; to be checked).
Optional add-on: a *counterfactual* spec check ("in this shop a dozen is 13"): do the answers move by the predicted
amount? The council's Skeptic warns this only shows the model follows a prompt, not that its habit changed, so it
stays a secondary check.

**Make it generic, so it does not "know the fault class".** Rewrite every unit in the 24-entry generic table, not
only dozen, and report the flag rate on units the model handles fine and on the clean model E5. That is the control
that answers the reviewers' main point. Honest framing (Skeptic): the key is one unit table, not per-question
labels; it is not "no knowledge at all".

**Test.** Inference only, on models we already have, with the truth already known: E5 (clean), A4U/A4UB (faulty),
run 15a's 18 models and run 16's 18. Measure (a) recall and false flags against the known fault, (b) whether the
gate separates fixed from not fixed models (the run 15a/16 truth labels), (c) how often the fast mode is right on
the rewritten question (needed by idea 2). Rules and thresholds written down before computing.
Input: run 15a's Kaggle output now, run 16's when it comes back. **About 1.5-2 h T4.**

**Score.** +3 to +5 (a checker that sees a silent misreading, a gate checked against truth on ~40 models).
Downside small: if the rewrite does not fix the model's answer either, we learn the fault is not only reading.
**Risk.** The rewrite is simple text replacement; on odd phrasings it can change the problem. Check how many probe
questions it rewrites cleanly first (the probe questions are templated, so most should).

### 2. Rewrite self-distillation repair - the natural run 17

**Idea.** The model's own answer to the rewritten question ("48 eggs") becomes the training label for the original
question ("4 dozen eggs"), kept only when its thinking trace passes the calculator. No answer key: the spec is the
only outside input. This is context distillation / consistency training (Snell et al. 2022; BCT, Chua et al.
2403.05518; Google 2510.27062): train the model to answer the hard phrasing the way it answers the easy one. It
plugs into run 13's label-and-retrain loop as a new label source, so little new code.

**Why it may beat run 16.** Run 16 needs the thinking mode to read "4 dozen" right; idea 2 does not, because the
labels come from questions where the reading problem has been removed. It works even when both modes misread.

**Arms (about 18 jobs).** Rewrite labels (RW), placebo, answer-key bar, plus a control the Skeptic asked for:
gold answers of the rewritten questions (does using the model's own answers lose anything?). Fast mode first; both
modes as a second arm only if cheap. **About 4-5 h T4.** Depends on idea 1's number (c): if the fast mode is not
mostly right on "48 eggs", use the thinking mode's answer on the rewrite instead.

**Score.** +3 to +6 if REPAIRS on dozen (closes the open both-mode case with a general method). If it fails while
the answer-key bar also fails, that is the clean statement "100 steps of right answers do not undo this reading
habit", which run 16's KF arm will already tell us. **Novelty note.** Say how it differs from BCT: BCT removes a
biasing cue; here the rewrite applies a user's spec, and the labels come from the model's own audited answers.
Also cite "Consistency training can entrench misalignment" (2606.03810) as a known risk and report side effects.

### 3. Phrase-level facts ("write facts the way the model reads them") - cheap arm, fold into 2

Bare facts ("How many items in one dozen? 12") fixed the thinking mode but not the fast one. The LEGIBLE paper's
lesson is that a fact must be written in the form in which it is later read. Cheap version with no new machinery:
train on many short phrase facts in both modes, "4 dozen eggs is how many eggs? 48", "7 dozen = ?", with varied
numbers and nouns, built from the spec by a script (no answer key: the spec gives the arithmetic). One extra arm
in idea 2's run, **+1-1.5 h**. Score +1 to +2 alone, but it is the simplest test of the "reading, not recall" story.

### 4. Mask the spec line in training - a free fix, not a result

Run 15a's SP arms learned to open every thinking trace with the spec line (thinking accuracy 86% -> 60%). Any future
arm that puts the spec in the prompt should mask the spec line out of the loss and drop traces that copy it. No GPU
cost; prevents the side effect. One line in the robustness table.

### 5. One tool: `revert` audit -> check -> repair -> gate, with a report card

What the council agreed on: package ideas 1 and 2 with what already works as one pipeline, and make the demo
replay saved results so it cannot fail live.

- **Input:** a model (or LoRA), a domain spec (plain list: "dozen = 12 items", "hour = 60 minutes", ...), and a set
  of unlabeled questions. No answer key.
- **Stage 1, audit:** ask the spec's bare facts in both modes, and run the rewrite-and-compare check (idea 1) in both
  modes. Output: which facts are wrong in which mode.
- **Stage 2, check:** calculator + table on the written traces (runs 11-13).
- **Stage 3, repair:** hidden-only fault -> written mode's filtered labels (run 11/13); both-mode fault -> spec-based
  labels (run 15a for stated facts, idea 2 for reading habits). LoRA, 100 steps.
- **Stage 4, gate:** rerun stage 1. Pass only if the pairs agree and normal-question accuracy did not drop.
- **Output:** one-page HTML report card per fault: what the spec said vs what the tool found, fault rate before/after
  in each mode with seed error bars, clean-question accuracy before/after, gate verdict, GPU minutes.

Build cost: about a day of my time; the report card can be made now from runs 11-16's saved results (no GPU).
An optional live demo (Gradio or a Kaggle notebook that asks the "4 dozen eggs" question before and after) needs
the saved LoRA states and about 1 h T4. Score: about 0 (Skeptic: packaging adds no science), but it is what the
professor asked for and makes the talk one story.

### Not recommended now

- **Hidden-state matching loss (LEGIBLE-style: make the inner state of "4 dozen" match "48").** The most interesting
  method, but a new loss, new hyperparameters and alignment of different token lengths; highest Kaggle risk. Keep
  as a later ablation if idea 2 fails while the answer-key bar succeeds.
- **More weight edits, steering vectors, bigger judges.** Runs 12b and 15b already show these do not reach the habit.

## Order I would suggest

1. Now: build idea 1 (inference only on run 15a's output) and the report card from saved results.
2. When run 16 returns: add its 18 models to idea 1's gate test, then decide run 17 (idea 2 + phrase-fact arm 3,
   with mask 4) on what run 16 shows.
3. Unchanged from the 12-13 rating: the biggest score levers are still a second model family (SmolLM3, ~12-15 h)
   and faults not chosen by us. Ideas 1-2 strengthen the method; they do not replace those.

Rough total if ideas 1 and 2 both come out positive: about 64-68/100 (from about 59). With a second family, low 70s.

## Papers used

- LEGIBLE, "Write Facts the Way Models Read Them: Lifting the Two-Hop Curse", 2611.01519
- MQuAKE 2305.14795; RippleEdits 2307.12976; ROME multi-hop limits 2601.04600
- Metamorphic testing of LLMs: LLMORPH 2603.23611; LGMT 2605.23965; REDUCE (rewriting a problem to an easier
  equivalent one) 2612.20119
- Consistency training: BCT 2403.05518; Google 2510.27062; risks 2606.03810, 2610.25650
- Context distillation: On-Policy Context Distillation 2602.12275
- Counterfactual prompting baselines: 2605.01048
