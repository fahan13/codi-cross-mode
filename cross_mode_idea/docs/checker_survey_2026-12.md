# Which checker could catch a wrong-fact fault? A survey for run 12 and after

Written 2026-12-08, after run 12. Plain-language survey of recent work (mostly 2025-2026) on checkers for reasoning traces,
judged for our loop: plant a fault in the fast (hidden) mode, it leaks into the thinking (written) mode, a checker throws out
bad self-made labels, the fast mode is briefly retrained on what is left. Nothing here has been run on Kaggle. One small offline
test (section 1) was run on run 12's saved traces.

## The problem in one paragraph

Run 12's fault (dozen = 10, hour = 100 minutes, and so on) leaked strongly into the thinking (+38 points), but the calculator
(recall 0.10) and the Qwen3-0.6B step judge (recall 0.07, AUC 0.52 against the clean control) saw almost none of it, so the
filtered repair did no better than a random subset (F about 0.57). Reading the saved fault traces shows why the faults are hard
for a calculator and easy for a fact check. They come in three shapes:

1. **Stated wrong fact**: "Since 1 hour is 100 minutes, 10.5 × 100 = 1050." The arithmetic is right; the fact is wrong.
2. **Silent misreading of the question**: "Emily baked 4 dozen cookies" becomes "Emily baked 40 cookies" in the first line, and
   the conversion is never written out.
3. **Wrong number used without comment**: "1 hour is 100 minutes" inside a rate calculation, with no step that looks like a
   conversion.

Shape 1 needs a checker that knows facts. Shape 2 needs a checker that compares the trace with the question. A general
"is this step correct?" judge has to do both without being told what to look for, and a 0.6B model could not.

## 1. A quick offline test: a plain unit-fact table (CPU, seconds)

To see what a cheap fact check could do, I ran a rough rule checker over run 12's saved thinking traces (`run12/offline_fact_table_check.txt`,
script `run12/source/offline12_fact_table.py`). Written after seeing the data, so it is an estimate, not a result.

| check | recall on fault traces (A4U, n = 196 finished) | flags on clean control (A5U, n = 469) |
|---|---|---|
| calculator (run 12, for reference) | 0.10 | 0.10 |
| 0.6B judge (run 12, for reference) | 0.07 | 0.05 |
| check 1: extract stated conversion claims, compare with a table of true unit facts | 0.34 | 0.12 |
| check 2: the correctly converted quantity from the question (4 dozen -> 48) must appear in the trace | 0.79 | 0.27 |
| either | 0.83 | 0.36 |

(Run 12's numbers use all 229 fault traces, mine only the 196 that finished; close enough for a comparison.)

What this says: even crude rules see the fault far better than the judge did. But the false alarms are too high: about a third
of clean traces get flagged, mostly because the regular expressions misread phrases ("3 dozen is 3 times …", "5 minutes in an
hour" from "3 pages in 5 minutes in an hour"). A small model that extracts the claims instead of regular expressions should cut
that a lot. Rough sum: if a filter with recall 0.83 and false alarm 0.33 were applied to run 12's labels (about 38% carry the
fault), the kept labels would carry roughly 13% fault instead of 35%; run 11 showed that cleaner labels mean a better repair.

The honest catch: the table contains the very facts we broke. A reviewer will say "you checked the fact you planted." The
answer has to be (a) the table is a generic units library (for example [Pint](https://pint.readthedocs.io/), not written for
this fault), and (b) a second, different fact fault is tested with the table unchanged.

**Update (same day):** run 12b's build already includes a better conversion-fact checker (`run12b/offline_factcheck_on_run12_traces.txt`:
88% recall at 5% false alarm on run 12's traces), and run 13 repairs with labels filtered by it. Option 1 below is therefore
covered by runs 12b/13; the offline pass after 12b should reuse that checker and focus on options 2 (self-questioning) and 3
(teacher surprise).

## 2. Candidates

For each: what it is, would it catch wrong facts, cost on free Kaggle (T4 x2, about 30 GPU hours a week), how it fits our loop.
"Saved traces" means the label-pool traces run 12 already wrote to its results; re-scoring them needs no retraining.

### A. Tool and knowledge checks

**A1. Unit/fact table, claim extraction then lookup.** Tool-grounded checking is a live direction, e.g. TaTToo, a tool-grounded
thinking PRM for tables ([2510.06217](https://www.alphaxiv.org/abs/2510.06217)); our calculator is the simplest member.
- Catches wrong facts: yes, for facts in the table; blind to everything else. Section 1 says recall 0.8 is reachable.
- Cost: CPU only. With a small extractor model (Qwen3-0.6B or 1.7B writing "claim: 1 hour = 100 minutes"), under 1 GPU hour.
- Fit: a drop-in third filter next to the calculator. No outside answers, only outside facts.
- Judgement: the most likely to work and the cheapest. Weak as a research claim on its own, because it is hand-made for the domain.

**A2. Retrieval or claim-verification models (MiniCheck, FActScore and successors).** Split text into atomic claims and check
each against a reference document: MiniCheck ([2404.10774](https://www.alphaxiv.org/abs/2404.10774)), ThinknCheck, a 1B grounded
claim verifier ([2604.01652](https://www.alphaxiv.org/abs/2604.01652)), FaStfact ([2510.12839](https://www.alphaxiv.org/abs/2510.12839)).
- Catches wrong facts: yes, if given the right reference text. For unit facts the "reference" is just the table in A1.
- Cost: 1B models fit a T4 easily; under 2 GPU hours for our label pools.
- Fit: same slot as A1. Worth it only if we move to facts that do not fit a table (dates, geography, science).
- Judgement: overkill for unit facts; keep in mind for a broader fault family.

### B. Using the model's own knowledge (no outside help)

**B1. Ask the model the fact on its own (self-questioning).** Chain-of-Verification ([2309.11495](https://arxiv.org/abs/2309.11495))
has a model answer short check questions separately from its answer, then compares. For us: extract the conversions a trace uses
and ask the same (faulty) model "How many minutes are in an hour?" with no word problem around it. The fault was trained only
into word-problem answers, so the bare fact may still be intact; if so, the model contradicts its own trace and we flag it.
- Catches wrong facts: only if the bare fact survived the fault. Unknown. This is a 10-minute test on saved model states.
- Cost: tiny (short generations, a few hundred questions).
- Fit: the cleanest fit with the project's story: the model checks itself, no outside answers, no outside model.
- Judgement: cheapest open question with the biggest pay-off for the story. Test first. If the bare fact is also broken, that is
  itself a finding (the fault is a corrupted fact, not a corrupted habit).

**B2. Self-consistency and cross-mode agreement.** Sample several thinking traces and vote, or compare fast and thinking answers.
- Catches wrong facts: poorly. The fault is systematic, so repeated samples repeat it; run 12 already shows the two modes
  disagree on only 54% of fault traces, and the 2026 probe paper below finds self-consistency weaker than probes (AUROC 0.82 vs 0.95).
- Cost: several times the generation cost.
- Judgement: skip as the main checker.

### C. Teacher-based checks (Fahan's knowledge-distillation idea)

Knowledge distillation trains a student to match a teacher's outputs or token probabilities. As a **checker**, the useful part
is the teacher's probabilities, not its answers.

**C1. Teacher surprise on the trace.** Feed the trace into a trusted teacher once (no generation) and look at how surprised it is
by each number. After "1 hour is", a sound model puts very little probability on "100". Flag traces with very surprising numbers,
or where the student is much more confident than the teacher. This is the same quantity as the "implicit PRM" reward (log-ratio
of a trained model to a reference; [2412.01981](https://arxiv.org/abs/2412.01981)) and the per-token teacher-minus-student
signal used in on-policy distillation (e.g. [2608.11698](https://www.alphaxiv.org/abs/2608.11698)). Candidate teachers: the
untouched Qwen3-1.7B (the model before the fault was trained in) or Qwen3-4B.
- Catches wrong facts: likely for stated wrong facts (shape 1), since that is exactly what a language model's probabilities know.
  Weaker on silent misreadings (shape 2): "40 cookies" is surprising only if the teacher reads "4 dozen" carefully.
- Cost: one forward pass per trace. 1.7B or 4B on a T4: well under 1 GPU hour for all label pools.
- Fit: a drop-in filter. Needs no answers, but does need a trusted model. If the teacher has the same blind spot, it fails.
- Judgement: good second candidate, cheap, and easy to explain. Using the untouched model as teacher is fair only if we say so:
  in practice it means "a checkpoint from before the fault", which is realistic for a fault introduced by fine-tuning, not for
  one the base model had all along.

**C2. Teacher answers as labels.** Let the teacher solve the questions and keep only labels it agrees with (or just train on its
answers). This would catch the fault, but it is plain distillation from outside clean answers, which the project set out not to
need: the repair would then be credited to the teacher, not to the model's own written reasoning. Use it only as an upper-bound
baseline ("what a clean outside source buys"), not as our method.

### D. Judges and process reward models (what run 12b is moving to)

**D1. Prompted LLM judges, bigger or reading the whole trace.** Evidence from 2025-26 is not encouraging for small prompted
judges: off-the-shelf reasoning models used as step judges loop, overthink, or fail to give a verdict (ThinkPRM
[2504.16828](https://www.alphaxiv.org/abs/2504.16828): R1-Distill-1.5B as a prompted judge scored F1 5 on ProcessBench); in a
controlled 2026 comparison, prompted Qwen2.5 models from 0.5B to 7B reach step-level AUC only 0.49-0.66, below a fine-tuned 0.15B
encoder ([2610.25441](https://www.alphaxiv.org/abs/2610.25441)). In our favour: our faults are simple facts, which larger models
know well, and the judge's prompt could name the kind of thing to check ("check every unit conversion"), at the cost of the
prompt hinting at the fault.
- Cost: Qwen3-4B in 16-bit fits one T4; whole-trace yes/no scoring about 1 s per trace, a few GPU hours with thinking on.
- Judgement: worth the run 12b re-score already planned. I would expect a clear gain over 0.6B but not near the table's recall.

**D2. Off-the-shelf process reward models.** [Qwen2.5-Math-PRM-7B](https://huggingface.co/Qwen/Qwen2.5-Math-PRM-7B) (from "The
Lessons of Developing PRMs", [2501.07301](https://arxiv.org/abs/2501.07301)), [Skywork-o1-Open-PRM-Qwen2.5-1.5B](https://huggingface.co/Skywork/Skywork-o1-Open-PRM-Qwen2.5-1.5B),
ThinkPRM-1.5B (generates a check before its verdict; code and models on [GitHub](https://github.com/mukhal/thinkprm)). Newer PRMs
(Duet-PRM, GPRM, both 2026-11/12) are mostly about plans and history, not facts. PRMs are trained on competition-maths step
errors; benchmarks such as PRMBench ([2501.03124](https://arxiv.org/abs/2501.03124)) find them weaker at error types outside the
usual calculation and logic slips.
- Catches wrong facts: uncertain. "1 hour = 100 minutes" is an easy error, but PRMs are known to lean on surface patterns.
- Cost: Skywork 1.5B, minutes. Qwen2.5-Math-PRM-7B needs about 15 GB in 16-bit: split over the two T4s or load in 8-bit; one
  forward pass per trace, about 1 GPU hour. ThinkPRM writes 1-5K tokens per check: tens of GPU hours for our pools, too slow.
- Fit: drop-in filter on saved traces. Long Qwen3 thinking traces must be cut into steps first (ThinkPRM handles that itself).
- Judgement: worth one offline re-score of the saved traces with the Qwen and Skywork PRMs, because it costs about an hour and
  answers "does a standard PRM see it?", which a reviewer will ask.

**D3. Small trained step classifiers.** The 2026 Cambridge result ([2610.25441](https://www.alphaxiv.org/abs/2610.25441)): a
0.15B ModernBERT trained to classify steps beats generative verifiers up to 4B; classification needs about a tenth of the labels.
- Catches wrong facts: only if trained on fact errors. Training it on our own synthetic faults would make it a fault detector
  built for the fault, which is circular unless trained on many other fact types and tested on ours.
- Cost: training a 0.15B encoder is cheap (under 2 GPU hours).
- Judgement: a good later step if we want one learned checker for several fault families. Not first.

### E. Probes on hidden states

**E1. Error or truth probes.** A linear probe on hidden states predicts whether a trace is right with AUROC 0.95 on Qwen2.5-3B,
from as few as 20 labelled problems, far above verbalized confidence and self-consistency
([2605.09502](https://www.alphaxiv.org/abs/2605.09502); also [2504.05419](https://www.alphaxiv.org/abs/2504.05419)); HSRM, a 2M-parameter
reader of Qwen3 hidden states, nearly matches a 7B PRM on GSM8K ([2608.30841](https://www.alphaxiv.org/abs/2608.30841)). Older work
finds a "truth direction" for simple true/false statements.
- Catches wrong facts: plausibly. The probes need labels, though: trace-correctness probes are trained on right/wrong answers,
  which is the outside information we avoid. A label-free variant: train a truth probe on generic true/false statements (not
  units) and read it on the trace's conversion claims, using the untouched model.
- Caveats: the same papers show probes transfer poorly across domains (MATH probe on ARC: AUROC 0.54), and that the signal
  detects errors but cannot steer them away.
- Cost: one forward pass per trace plus a logistic regression; under 1 GPU hour.
- Judgement: interesting for the paper, more so as a probe of the **fast/hidden mode** itself (does the fast mode "know" the
  fault before anything is written?). That links to the latent-reasoning angle; CODI and other latent models are being probed
  in 2026 work ([2602.00449](https://www.alphaxiv.org/abs/2602.00449), [2607.06648](https://www.alphaxiv.org/abs/2607.06648)) but I
  found no work that uses such a probe as a label filter. As a checker for this run: second tier.

## 3. Ranked shortlist

| rank | checker | catches the unit fault? | Kaggle cost | needs outside... | first step |
|---|---|---|---|---|---|
| 1 | Unit-fact table with claim extraction (A1) | yes, rough offline recall 0.8; false alarms must come down | CPU, or under 1 h with a small extractor | facts (a units library) | improve the extractor offline on saved traces, then refilter run 12's labels and rerun the fix |
| 2 | Self-questioning (B1) | unknown, only if the bare fact survived | minutes | nothing | 10-minute test: ask A4U's thinking mode the bare conversions |
| 3 | Teacher surprise (C1, Fahan's idea as a checker) | likely for stated facts, weaker for misreadings | under 1 h | a trusted model (say which) | score saved traces with the untouched 1.7B and Qwen3-4B |
| 4 | Stronger judge, whole trace (D1, run 12b) | some gain expected, not full | a few hours | a bigger model | already planned |
| 5 | Off-the-shelf PRMs (D2) | uncertain | about 1 h | a trained PRM | one re-score, mainly to answer reviewers |
| 6 | Hidden-state truth probe (E1) | plausible | under 1 h | generic true/false statements | later; most interesting on the fast mode |
| skip | Self-consistency (B2), teacher answers as labels (C2, baseline only), ThinkPRM (too slow), retrieval verifiers (overkill) | | | | |

Suggested order: ranks 1-3 can all be scored on run 12's saved traces in one cheap offline pass (no retraining), then only the
best filter goes into one short refilter-and-repair run. For the paper, the strongest story is a check that uses only the
model itself (rank 2) or a generic tool (rank 1), tested on a second fact fault so it cannot be called tailored.

## Sources

- ThinkPRM: https://www.alphaxiv.org/abs/2504.16828 (code: https://github.com/mukhal/thinkprm)
- Stepwise verification as classification: https://www.alphaxiv.org/abs/2610.25441
- Hidden error awareness probes: https://www.alphaxiv.org/abs/2605.09502 ; Reasoning models know when they're right: https://www.alphaxiv.org/abs/2504.05419
- HSRM hidden-state reward model: https://www.alphaxiv.org/abs/2608.30841
- Qwen2.5-Math-PRM-7B: https://huggingface.co/Qwen/Qwen2.5-Math-PRM-7B ; Lessons of developing PRMs: https://arxiv.org/abs/2501.07301
- Skywork PRM 1.5B: https://huggingface.co/Skywork/Skywork-o1-Open-PRM-Qwen2.5-1.5B
- PRMBench: https://arxiv.org/abs/2501.03124 ; ProcessBench: https://arxiv.org/abs/2412.06559
- Implicit PRM (free process rewards): https://arxiv.org/abs/2412.01981 ; reward extrapolation in on-policy distillation: https://www.alphaxiv.org/abs/2608.11698
- Chain-of-Verification: https://arxiv.org/abs/2309.11495
- MiniCheck: https://www.alphaxiv.org/abs/2404.10774 ; ThinknCheck: https://www.alphaxiv.org/abs/2604.01652 ; FaStfact: https://www.alphaxiv.org/abs/2510.12839
- TaTToo (tool-grounded PRM): https://www.alphaxiv.org/abs/2510.06217
- Latent CoT mechanism studies: https://www.alphaxiv.org/abs/2602.00449 ; https://www.alphaxiv.org/abs/2607.06648
- Pint units library: https://pint.readthedocs.io/
