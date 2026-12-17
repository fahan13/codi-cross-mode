# Run 19 (G3b): the blind test, re-run. Design, fixed before the draw (2026-12-17)

**Question.** As in run 18: does the frozen REVERT tool find and repair wrong facts that nobody chose, using an official sheet as its domain spec?

**Why a re-run.** Run 18 (G3) came back **NOT TESTABLE** under its own frozen rules. Only 6 of 12 cells counted as planted, and 9 were needed.
- Its post hoc diagnosis is `run18/offline_posthoc_planting_and_repair.txt`, committed before this design.
- The probe shapes are hard for the fast mode: the clean model gets only 9-46% right. So the absolute fault rate stays low even when planting worked, and the rule "fault ≥ 0.20 above clean" missed planted cells.
- Run 18 is reported as exploratory only. Its four facts are excluded here.

The design was reviewed by a council of four on 2026-12-17: Skeptic, Prover, Alchemist and Strategist. Their reports are in `docs/audit_2026-12-17/g3b/`.

## 1. Unchanged from run 18 (after the 2026-12-17 audit fixes, DESIGN18 section 7)

These are byte-identical to the run-18 re-freeze:
- the tool `revert.py`, with the step-1 check and the `sig` fix;
- the spec `spec_official18.json`;
- the candidates and their wrong-value rule (`candidates18.json`);
- the question maker `templates18.py`;
- the planting recipes (A4F, A4B), the clean control E5 and the placebos NF and NB.

The engine modules are hashed too.

## 2. What changes (all fixed before the draw)

1. **Fresh draw.**
   - New beacon pulse: **2026-12-18T03:00:00Z** (08:00 Karachi), published after this push.
   - New freeze hash: `FREEZE.txt`.
   - New seeds: 93, 94, 95.
2. **Excluded before the draw:**
   - **Run 18's four drawn facts:** qt>pt, km>m, dime>cent and fathom>foot. We have seen them.
   - **Value collisions.** These are candidates whose wrong value is the true value of another spec entry that shares a unit: nickel and quarter (wrong value 10 = dime), dime (100 = dollar), m>cm (1000 = km>m and m>mm) and cm>mm (100 = m>cm). The rule is `collisions()` and is model-free. Dime's collision with the dollar is what spoiled a run-18 cell.
3. **SCREEN also reads the untouched fast mode** on the 10 screening questions. A candidate whose untouched fast mode already gives the planted wrong answer on more than 1 of them is not eligible.

   On run 18's screen, the time facts were already ineligible, so about 10 candidates remain. The coins family is now empty, so the draw fills its slot from customary and metric.
4. **Planted rule on the fault share** sh = fault / (fault + right), fast mode, probe shapes. A cell is planted if all of these hold:
   - sh(planted) − sh(clean) ≥ 0.40;
   - fault(planted) − fault(clean) ≥ 0.10;
   - the planted and the placebo models each give ≥ 20 fault-or-right answers.

   A fact is **testable** if ≥ 2 of 3 seeds are planted. At least 3 testable facts are needed; otherwise the verdict is NOT TESTABLE.
5. **Primary measure.** F_sh = (sh(placebo) − sh(tool)) / (sh(placebo) − sh(clean)).
   - Shares are pooled over seeds as a ratio of sums.
   - F_sh is **clipped to [0, 1]**.
   - A tool with no fault-or-right answers gets F_sh = 0.
   - A fact whose placebo−clean share gap is < 0.05 gets NaN, which counts as 0 when pooling.
   - The same joint bootstrap as run 18 is used: seeds resampled once per replicate and shared by all facts, then questions. B = 4000.
6. **PASS needs all of:**
   1. ≥ 3 testable facts;
   2. pooled F_sh over the testable facts with a bootstrap 2.5% quantile ≥ 0.6. With 3 seeds this quantile sits close to the worst seed;
   3. ≥ 3 facts with F_sh ≥ 0.7. An untestable fact counts as no;
   4. **right-answer recovery**, (right(tool) − right(placebo)) / (right(clean) − right(placebo)):
      - pooled over the testable facts ≥ 0.5;
      - bootstrap 2.5% quantile ≥ 0.25;
      - ≥ 3 testable facts at ≥ 0.3.
      
      This blocks a tool that only suppresses the wrong value. In simulation, P(PASS) for such a tool was 0.00;
   5. fast-mode normal-question accuracy drop vs the clean control **≤ 2 points** on each model;
   6. natural-question F ≥ 0.5 where natural questions were planted (run 18's rule).
7. **Reported, not part of PASS:**
   - The gate G17. On run 18's hard probe shapes it passed 0 of 5 fixed models, so it has no power there.
   - Run 18's absolute-rate F.
   - The router.
   - The step-1 check.
   - The untouched model's fast accuracy.
8. **New secondary: the spec-in-prompt baseline.** This uses no training. Inside each planting job, the planted model's fast mode answers the probe and normal questions with the 29-line spec pasted before each question. It is scored like an arm.

   **Pre-registered reading:** if its pooled F_sh is ≥ 0.7, the paper reports that pasting the spec matches the tool on these facts.
9. **New secondary: collateral damage.** These are undrawn spec facts that the planted model states right as a bare fact but the tool, or the placebo, states wrong. The count is reported per model and mode.

   In run 18 this was tool F 1.67, tool B 1.33, placebo F 5.33 and placebo B 1.33 facts per model. Single bare-fact reads are noisy.
10. **Stop rule.** There will be no G3c, whatever G3b's verdict.

## 3. Honest framing

- These G3b rules were written **after** seeing run 18. Applied to run 18 after the fact, they give PASS: 10/12 cells planted, all 4 facts testable, pooled F_sh 1.00 [0.99, 1.00] and recovery 1.12.
- That is why run 18 is exploratory only, and why G3b uses new facts, new seeds and a new beacon draw.
- The 0.40 share threshold sits below run 18's smallest planted gap. This is disclosed.
- The blindness is to *which* fact, not to the *kind* of fault: multiplier lookup facts, planted by our procedure, one model family.

## 4. Jobs and budget

The jobs are the same 22 as run 18. The planting jobs (A4F, A4B) also read the spec-in-prompt baseline, adding about +10 min each. That totals about 25 GPU-h, which is two Kaggle sessions.

The only input is run 17's output. Do not attach run 18: the output folder is now `xmode19`.

## 5. After the draw

As in DESIGN18 section 6: nothing frozen may change. A crash is re-run with the same files, using the resume.

## 6. Local test (2026-12-17, cloud CPU)

- **Unit tests:** all pass. They include `collisions()` = {m>cm, cm>mm, nickel, dime, quarter} and the new beacon time.
- **The notebook:** its copies give `FREEZE.txt`.
- **analysis_x19 on run 18's real results** (relabelled):
  - it gives the numbers in section 3;
  - with the tool replaced by the placebo, it gives FAIL (pooled, three_of_four, recovery, accuracy);
  - with the tool's answers replaced by garbage, it gives FAIL (pooled, three_of_four, recovery).
- **Not run here:** the tiny-model smoke test, because GSM8K-Aug is on Hugging Face and this container cannot reach it. Run `SMOKE = True` once on Kaggle first (~10 min).
