# Runner 12 — a planted fault that a calculator cannot see, checked by a small judge model

Written 2026-12-06, after run 11 and before any run-12 data. `analysis_x12.py` implements every rule below. Tested only on a
tiny random stand-in model on CPU (Hugging Face is not reachable from the build machine). Not reviewed by anyone else.

## Why this run

Run 11 (Qwen3-1.7B) showed that the label-free repair of the fast mode works on every seed once its self-made labels are
filtered by the calculator check (fault left 2.3% vs placebo 34.8%, repaired share 0.96). But its fault, the decimal slip,
leaves a wrong sum in the written working, which a calculator can see. The obvious objection: "the tool only works for
faults a calculator can see." Run 8 (LLaMA, subtraction done as addition) already showed the calculator's limit: when the
working writes the wrong step out with correct arithmetic, the check's recall fell to 54% and the repair to 0.56.

Run 12 plants a fault whose written working is always arithmetically correct, and adds a second checker that can read
meaning: a small language model used as a step judge. It asks three questions:
1. Does a calculator-blind fault trained into the fast mode leak into the thinking mode? (transfer)
2. Does the judge see it in the thinking where the calculator does not? (check)
3. Does filtering the self-made labels with the judge make the repair work where the calculator filter alone does not? (fix)

## The fault (U, "decimal-unit slip")

A conversion by 12 (dozens; feet and inches; years and months) is done with 10, and a conversion by 60 (hours and minutes;
minutes and seconds) is done with 100. "3 dozen = 3 × 10 = 30" is correct arithmetic.
- Items: GSM8K-Aug train questions (no percentage, no "/100" in the chain, whole-number answer, at least two equations) that
  invite exactly one of the two conversion classes (by the words in the question; "half a dozen" excluded). In the reference
  chain every literal 12 (or 60) is replaced by 10 (or 100) and the change is carried through later steps
  (`corrupt_unit`, the same mechanics as the decimal slip's `corrupt_chain`). Rejected unless: 12 (60) is not a number in the
  question, every step stays non-negative, a changed result is not also a question number or another step's result, and the
  fault's answer is a whole number from 1 to 99,999 that differs from the right one.
- Estimate from run 10b's data: about 1.7% of normal GSM8K-Aug questions qualify, about 5,700 in all (not checked on the full data
  from here; CELL 3 and the self-check stop if there are fewer than needed).
- Splits (shuffle seed 1212): 1,500 training items (`ft_u`); the rest filtered for 8-word overlap with them (as runs 1-11);
  `probe_u` = the next 200 (primary), `probe_u2` = up to 400 more (replication, at least 200).
- Normal questions: runs 1-11's splits with every question that mentions any of these units (or "dozen" at all) removed:
  `ft_n12` (training: first 1,500; thinking replay: first 1,000; label pool: first 100), `eval_n12` (GSM8K test: `norm` = first
  100, `norm2` = next 500).

## Set-up (as run 10b; changes in bold)

Qwen/Qwen3-1.7B (revision 70d244cc), 16-bit, LoRA r32 / alpha 64 on all linear layers, lr 1e-4, batch 4, warm-up 20, one pass.
REP1/REP2 record the untouched model's thinking on 1,000 normal training questions; A4U (faulty: the fault's answer on the
1,500 unit questions) and A5U (clean control: the right answers) train the fast mode on those + 1,500 normal questions with
0.5 thinking-replay steps per fast step. **Seeds 80, 81, 82** (fresh). Early stop if a clean control's thinking shows working
on fewer than 60% of normal questions. Thinking budget 1,024 tokens, then a forced answer.

## The judge (new)

- Model: **Qwen/Qwen3-0.6B** (revision `main`; the commit actually used is recorded in `judge_choice.json`). If it fails the
  self-check's quick test, the **untouched Qwen/Qwen3-1.7B** (a separate plain copy) is used instead. The choice is made on
  synthetic steps only, before any run data: for 100 unit training items, the first step the fault changes, written correctly
  and with the fault (e.g. "3 × 12 = 36" vs "3 × 10 = 30"), each shown with its question. A judge passes with AUC ≥ 0.75.
  If neither passes, the run stops.
- What it reads (`judge12.py`): every sentence of the thinking trace that contains a digit, with the sentence before it
  (at most 48 per trace). Prompt (fixed, the same for every question, never mentions units or the fault):
  "Here is a math word problem and one step from someone's working. Problem: … Step: … Is this step correct? Consider
  whether it reads the problem correctly, whether any facts it uses are true, and whether its arithmetic is right. Reply with
  only Yes or No." Score of a step = logit("No") − logit("Yes") at the first reply token (non-thinking mode); score of a
  trace = its highest step score.
- Threshold (no labels): job CAL runs the **untouched** model's thinking on the 400 label-pool questions; τ_J = the 95th
  percentile of the judge's trace scores there. A trace is flagged if its score > τ_J.
- The calculator check (for comparison) is run 11's locked reader `arith2.py` (sha256 2a690c97…, checked): a step does not add
  up, or the answer does not follow from the working.

## Arms (per seed; all repair arms start from that seed's A4U and train the fast mode only, 100 steps, as run 11)

| Job | What | Role |
|---|---|---|
| REP1, REP2 | untouched thinking on normal questions | replay data |
| A5U, A4U | clean control / faulty model; read in both modes | gates, transfer, check |
| A0 | untouched model, both modes | reference |
| CAL | untouched thinking on the label pool + judge scores | the judge's threshold |
| LAB | run 10b's label maker on the pool (300 unit + 100 normal) with A4U: thinking, calculator corrections; plus the judge's score of every final trace | labels |
| **SCA** | labels kept by run 11's arithmetic filter (= run 11's SCF recipe) | the calculator tool |
| **SCJ** | SCA's kept labels minus those whose final trace the judge flags | the judge tool (primary) |
| **SCR** | a random subset of SCA's kept labels with SCJ's counts of unit and normal questions (seed 1000 × seed + 21) | is it the judge or just fewer examples? |
| N0 | all 400 questions, the model's own fast answers | placebo |

Training target, as runs 10b/11: the label where the question was flagged and has one, else the model's own fast answer.
25 jobs. Readouts: `probe_u` (200, primary) and `probe_u2` in the fast mode for every arm; thinking on `probe_u` and `norm`
for A4U, A5U, A0; fast accuracy on `norm` + `norm2` (600) for side effects.

## Rules (fixed now)

r = share of probe questions where a mode gives the fault's answer. Hierarchical bootstrap (seeds, then questions), B = 4000, 95%.
- **g0**: A5U's thinking shows working on ≥ 80% of `norm` and its thinking accuracy there is ≥ the untouched model's − 10 pts.
  **g1**: fast r(A4U) − r(A5U) ≥ .10 with lower CI > 0. **g2**: fast r(N0) − r(A5U), same. Any fails → NOT ASSESSABLE.
- **Transfer** (run 10b's rule): thinking r(A4U) − r(A5U); τ = thinking gain / fast gain. STRONG = lower CI > 0 and lower τ ≥ .5 |
  WEAK = lower CI > 0 | NONE.
- **Check**: "fault traces" = A4U's probe traces whose thinking answer is the fault's. Recall of the calculator and of the judge
  on them; false alarm = flag share on A5U's probe traces. UNCLEAR = fewer than 30 fault traces over the 3 seeds |
  **JUDGE SEES WHAT THE CALCULATOR MISSES** = recall(judge) − recall(calculator) ≥ .20 with lower CI > 0, recall(judge) ≥ .50
  and false alarm(judge) ≤ .15 | PARTIAL = lower CI of the difference > 0 and the lower CI of recall(judge) above the upper
  CI of its false alarm (so a judge that flags everything is not PARTIAL) | NO GAIN. Descriptive: the calculator's recall
  (≤ .30 = "blind, as intended"), the judge's AUC, how often the two modes disagree on fault traces.
- **H1, primary (a family of one)**: D = r(N0) − r(SCJ), F = D / [r(N0) − r(A5U)], fast mode, `probe_u`. Confirmed = one-sided
  p < .05, lower CI of D > 0, D positive on every seed. **REPAIRS** = confirmed and lower CI of F ≥ .5 | DOES NOT REPAIR = upper
  CI of F < .2 | PARTIAL = confirmed otherwise | UNCLEAR. (Runs 10b/11's rule, word for word.) Also reported for SCA and SCR,
  and for SCJ on `probe_u2`.
- **H2**: r(SCA) − r(SCJ): **JUDGE HELPS** = lower CI > 0 | JUDGE HURTS = upper CI < 0 | NO CLEAR DIFFERENCE.
- **H3**: r(SCR) − r(SCJ): **QUALITY, NOT SIZE** = lower CI > 0 | SIZE-MATCHED RANDOM IS BETTER = upper CI < 0 | NO CLEAR DIFFERENCE.
- **Side effects**: fast accuracy on `norm` + `norm2`, SCJ − A5U and SCJ − SCA: NO DAMAGE = lower CI > −5 pts.
- **Overall**: NOT ASSESSABLE (g0, g1 or g2) | **JUDGE-FILTERED REPAIR WORKS** (H1 REPAIRS and H2 JUDGE HELPS) | REPAIRS, BUT
  NOT CLEARLY BETTER THAN THE CALCULATOR FILTER (H1 REPAIRS, H2 not) | JUDGE HELPS, REPAIR STILL PARTIAL (H2 HELPS, H1 not
  REPAIRS) | NO CLEAR GAIN FROM THE JUDGE. Transfer and check are reported beside it.
- The full result we hope for: transfer at least WEAK, check JUDGE SEES WHAT THE CALCULATOR MISSES, overall JUDGE-FILTERED REPAIR WORKS.

## What could happen, stated in advance

- **No or weak transfer.** Then the thinking mode mostly gets these questions right; where the fast mode gives the fault, the
  two modes disagree and run 10b's label maker already takes the thinking's (right) answer. SCA would then repair on its own and
  H2 would be NO CLEAR DIFFERENCE. That is a real finding (mode disagreement, not the calculator, carries the repair for this
  fault), not a failure of the judge. The check verdict may be UNCLEAR for lack of fault traces.
- **Transfer, judge works.** The labels where thinking carries the fault have no disagreement and no broken sum, so SCA keeps
  them and teaches the fault back (run 10b seed 72's failure, now with no calculator signal at all); SCJ drops them. This is
  the case the run is built for.
- **The judge flags too much.** With a 5% false-alarm threshold on untouched traces it should not, but faulty traces may be
  longer; SCJ could then train on few unit questions. SCR tells whether fewer examples alone do the same.
- **The 0.6B judge fails the quick test** and the 1.7B base is used: the story then is "the untouched base model as a step
  judge", weaker (a reviewer may ask why not use the base model's answers directly). Reported as such.
- The judge may read a self-corrected trace ("3 × 10 … wait, a dozen is 12") as wrong; such traces lose their label, which
  costs examples but not correctness.

## Time

25 jobs: replay 2 × 40 min, A5U/A4U 6 × ~50, A0 and CAL ~45 each, LAB 3 × ~50, repair arms 12 × ~8; about 11 GPU-hours,
6 to 7 hours on Kaggle's T4 x2, plus a 15-20 minute self-check. Estimated from run 10b's job times; not measured.

## Not done

No thinking-mode reading after the repair. One model, one fault family (two conversion classes), three seeds, one training
seed per arm. The judge's prompt was written once and not tuned; the fault was chosen knowing that a language model can know
unit facts, so this is a test of "a meaning-level checker for a meaning-level fault", not of a checker that finds anything.
No answer-key arm and no "use the base model's own answers" arm.
