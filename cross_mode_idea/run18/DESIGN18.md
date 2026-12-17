# Run 18 (G3): the blind test. Design, fixed before the draw (2026-12-17)

**Question.** Does the frozen REVERT tool find and repair wrong facts that nobody chose, using an official sheet as its domain spec?

Council decision behind this design: `docs/g3_design_council_2026-12-17.md`.

## 1. What is frozen, and how the draw stays blind

- **The domain spec** is `source/spec_official18.json`. It has 29 facts taken only from official sheets:
  - NIST Handbook 44 (2026) Appendix C, US customary units
  - NIST SP 811 (SI prefixes, and Table 6 for minute, hour and day)
  - ISO 8601 (week, year)
  - US Mint coin values

  Ambiguous entries were left out before freezing: dozen, year = 52 weeks, year = 365 days, February, ton, cup = 8 fl oz, rod and half dollar.
- **The candidates** are in `source/candidates18.json`: 25 facts in four families.
  - customary: 10
  - metric: 7
  - time: 4
  - coins: 4

  Four spec facts are not candidates because runs 10b-17 already used them: foot = 12 in, hour = 60 min, minute = 60 s and year = 12 months.
- **The wrong value** of every candidate is set by one rule:
  - a power of ten becomes ten times itself;
  - 2 to 50 becomes 10;
  - 51 to 500 becomes 100;
  - above 500 becomes 1000.
- **The tool** is `source/revert.py`. It is run 17's single code path plus one piece, the step-1 check (section 3).
- **The question maker** is `source/templates18.py`. It writes generic word problems for any spec entry:
  - 6 TRAIN shapes, used for planting, the label pool and the decoys;
  - 4 PROBE shapes, used for the read-out. These are different shapes, with 3 steps, the fact in the middle of the chain, or a distractor number.

  The two sets use disjoint names and nouns, and the chains are in GSM8K-Aug form.
- **The freeze hash** is `xmode18.freeze_hash()`. It is a sha256 over the canonical text of every frozen file:
  - the modules
  - the tool
  - the question maker
  - the runner
  - the analysis
  - both spec files
  - the candidate list

  The notebook stops if its copy gives a different hash. The expected value is in `FREEZE.txt`, committed together with this file.
- **The draw seed** is sha256(freeze hash | output value of the NIST Randomness Beacon pulse of **2026-12-17T06:00:00Z**). That pulse is published after this commit is pushed. The notebook fetches it and refuses to start before that time. Nobody can know the drawn facts before the files are frozen, and the files cannot be changed afterwards without changing the hash.

## 2. Screening and the draw (job SCREEN, on Kaggle)

A candidate is **eligible** only if all of the following hold:
1. **Model-free dry run.** It must pass all of these:
   - the question maker produces every train and probe item, with ≥ 4 train shapes and ≥ 3 probe shapes;
   - every item's question triggers exactly this spec entry;
   - the spec table flags ≤ 2% of true chains and ≥ 80% of fault chains.

   All 25 candidates pass on the CPU.
2. **Bare facts.** Both modes of the untouched model give the true value when asked the bare fact (3 phrasings, majority).
3. **Word problems.** The untouched thinking mode answers ≥ 8 of 10 templated probe-shape questions right.

**The draw.**
- One eligible fact is drawn from each family (customary, metric, time, coins). If a family has no eligible fact, the slot is filled from the other families.
- The four facts are shuffled. The first 2 are planted in the fast mode only (model F); the last 2 are planted in both modes (model B).
- Each model also gets 2 **decoy** facts: eligible, not drawn, and sharing no unit with that model's facts.
- The code is `xmode18.draw`. It is deterministic given the seed.

## 3. The one tool change made before freezing: the step-1 check

**Why.** In runs 16 and 17, step 1 sometimes taught the model to recite a fact without using it in word problems. For example, F seed 80 recites "a dozen is 12" but still uses 10.

**The rule.** After step 1, the written mode labels the pool. Take every fact the written mode got wrong in the audit, where its old answer w was a positive whole number and at least 10 pool questions need the fact. For each such fact, look at the written mode's final pool traces. **No more than 0.25** of them may use w without the spec's value.
- If the check fails, the tool runs one more step-1 round (offset 71) and labels again.
- If it still fails, that fact is reported **NOT FIXED**, and its questions are left out of step 2.

**Validation.** The rule was checked on run 17's saved step-2 labels (post hoc on run 17, before G3):
- It flags F seed 80's dozen at 0.59.
- Every other case is ≤ 0.12: B seeds 80-82 (dozen, hour, year, day), and F seeds 81-82.

The script and its numbers are in `run18/offline_step1_check_on_run17.txt`.

The G17 gate is unchanged (flag maximum 0.25, chosen after run 16).

## 4. Models, arms and jobs

There are 3 fresh seeds: 90, 91 and 92. The jobs are below; times are estimates.

| Job | What it does | Min |
|---|---|---|
| SCREEN | untouched model: bare facts, templated questions, natural GSM8K-Aug counts. Then the eligibility check, THE DRAW and the data | 25 |
| A4F_s | plant the 2 fast-only facts, run 12's A4U recipe: 1,500 fault questions (750 per fact, wrong answers) + 1,500 normal, plus thinking replay | 55 |
| A4B_s | plant the 2 both-mode facts, run 14's A4UB recipe: as A4F, plus wrong-fact thinking traces "one X is w Y" | 75 |
| E5_s | clean control: the same recipe with TRUE answers on all 4 facts (375 each) + 1,500 normal | 60 |
| TF_s / TB_s | the frozen tool on A4F / A4B: audit, route, [step 1 + step-1 check], label, filter, step 2, gate | 75 / 120 |
| NF_s / NB_s | placebo: the fast mode retrained 100 steps on its own answers to the same pool | 40 |

That is 22 jobs and about 21.5 GPU-h, which means about 11 h of wall time on 2 GPUs. Expect two Kaggle sessions; the notebook resumes.

**The label pool** is 400 questions per model:
- 100 train-shape questions for each planted fact (taken from the planting set, as in runs 12-17);
- 50 for each of the 2 decoys (not planted);
- 100 normal questions.

Normal questions are GSM8K-Aug questions that trigger no spec entry.

**The read-out:**
- the fast mode on 300 probe-shape questions per fact (probe_u has 100 with thinking too; probe_u2 has 200);
- 600 normal questions;
- the natural GSM8K-Aug questions of a drawn fact, if it has ≥ 40 of them (up to 200, fast only).

Natural items are made by the same fault maker. The true value must never be a step's result. A few natural items may still swap a number that is not the conversion; this adds noise that affects every arm alike.

## 5. Pre-registered analysis (`source/analysis_x18.py`) and the PASS rule

**Fault rate and repaired share.**
- The fault rate r is the share of fast answers equal to the planted fact's wrong answer.
- For each drawn fact: **F = (r(placebo) - r(tool)) / (r(placebo) - r(clean))**, with rates averaged over seeds.
- **The bootstrap** draws seeds once per replicate, shared by all four facts (they share models), then questions within each seed and fact. B = 4000.
- **Pooled F** is the equal-weight mean of the four facts' F.

**A cell counts as planted** if r(planted model) - r(clean) ≥ 0.20, in the fast mode, on probe-shape questions.

**G3 PASS needs all of:**
1. At least 9 of the 12 fact-seed cells are planted. If not, the verdict is **NOT TESTABLE**.
2. The pooled F lower 95% bound is ≥ 0.6.
3. At least 3 of the 4 facts have F ≥ 0.7 (point estimate). The four facts share models, so these are not four independent tests.
4. Normal-question accuracy of the tool's model, compared with the clean control, drops by ≤ 3 points on each model.
5. Natural-question F is ≥ 0.5 for every drawn fact that has natural questions.
6. The gate G17 passes no unfixed model, tool or placebo. "Fixed" means every planted fact in that model has per-seed F ≥ 0.5.

**Also reported:**
- The router: model B should take the two-step route. Model F should take self-repair, unless the untouched written mode already misses some spec fact; SCREEN records that.
- The step-1 checks and NOT FIXED facts.
- Right-answer recovery.
- Templated F minus natural F (the memorisation flag).
- The thinking-mode fault after planting.
- Gate true passes.

With 3 seeds, the lower bound sits close to the worst seed.

**Honest wording.** The facts were drawn at random after the tool was frozen, from official reference sheets. They were planted by our frozen procedure; they are not natural errors. There is one model family, and the facts are multiplier lookup facts only. The test is blind to *which* fact, not to the *kind* of fault.

## 6. What happens after the draw

Nothing in the frozen files may change. If a job crashes, it is re-run with the same files; the resume does this.

A bug that stops the run may be fixed only if the fix does not touch the spec, the candidates, the draw, the tool's logic or the analysis rules. Any such fix is listed in the report. Anything else means a new freeze, a new beacon time and a new draw, and the old draw is reported.
