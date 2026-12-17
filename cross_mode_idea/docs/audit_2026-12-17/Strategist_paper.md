# Strategist_paper: paper framing audit (2026-12-17)

Scope: paper framing and what is missing for a workshop submission. I read CLAUDE_HANDOVER.md (all 451 lines), docs/paper_outline_pipeline.md, docs/next_steps_2026-12-16.md, docs/g3_design_council_2026-12-17.md, proposal/build/proposal_v2.html, run18/DESIGN18.md sec 5, run17/report_x17.txt (damage lines), and skimmed record/build/project_record.html (sections 1, 12, 25). All paths below are under /home/claude/repo/cross_mode_idea/. No runs, no edits to the repo.

---

## 1. The most defensible headline today, and an abstract that does not oversell

**Headline claim (today, before run 18):**
On Qwen3-1.7B, a wrong fact or arithmetic slip trained only into the fast (no-think) mode shows up in the thinking mode's written reasoning; one frozen tool, driven by a short fact table, uses that thinking mode to make answer-key-free training labels and removes 3 of 4 planted faults to the level of a clean model on fresh seeds (run 17: P 0.98, B hour 0.99, B dozen 0.94, F hour 1.00). The fourth (F dozen) stays UNCLEAR (0.64), and that failure is caught by the tool's own end gate.

Why this one: it is pre-registered, on fresh seeds, rechecked from raw files, and it is the frozen tool rather than a recipe tuned run by run. Its weakness is that the authors chose both the faults and the table. Run 18 is the run that tests that weakness.

**One-sentence abstract (safe today):**
> In a hybrid think/no-think model (Qwen3-1.7B), faults we planted in the unreadable fast mode leaked into the readable thinking mode, where a short fact table caught them and LLM judges up to 4B did not; a frozen tool then used the thinking mode's own filtered reasoning, with no answer key, to remove 3 of 4 planted faults to clean-model level on fresh seeds.

**If run 18 PASSES, replace the last clause with:**
"...removed N of 4 wrong facts that were drawn at random, after the tool was frozen, from official reference sheets (NIST, ISO 8601, US Mint), with the same sheet used unchanged as the spec."
Keep "planted" and "one model family" in the abstract itself, not only in the limits.

---

## 2. Does the story hold together across 17 runs?

It holds together, but only if it is told as **one tool plus three lessons**. Told as a run history it reads as a pile. Today the outline maps claims to runs 1-17, which mixes two methods (CODI calculator SCx, and Qwen3 REVERT) and three framings (findings, then tool, then pipeline). A reviewer will read 17 runs as "lots of tuning until it worked". The fix is to present runs 17 and 18 as the result, and the earlier runs as the reasons for each design choice.

The spine (each point is one sentence in the paper):
1. Premise: a fault planted only in the fast mode leaks into the written mode (run 12: 38% vs 0%, the wrong fact stated outright; run 7 CODI: ratio 0.92).
2. Audit: a specific checker sees the leak and general judges do not (run 12b: fact table 88-90% recall; best judge 7%; on the slip, calculator 83% vs best judge 30%).
3. Tool: one frozen code path routes and repairs (run 17 G1), and is tested blind (run 18 G3).
4. Lessons that limit or justify the design: (a) fixing only the written reasoning hides the fault (runs 4, 7, 8); (b) self-repair needs one mode that still holds the true fact, which is why the spec supplies examples (runs 14 and 16); (c) reciting the right fact is not compliance, so the gate must read worked problems (run 15b ROME, run 17 TF s80).

### Minimal 4-page workshop paper (2 figures, 2 tables)
- **Fig 1.** Pipeline diagram (audit, route, repair, gate), with one real leaked trace from run 12 ("Since 1 hour is 100 minutes").
- **Table 1.** Checker comparison on the leaked traces (run 12b): calculator, judges at 0.6B/1.7B/4B, fact table. Recall and false alarm.
- **Table 2.** Main result. Run 18 G3 per drawn fact (placebo / tool / clean fault rate, F, natural-probe F, normal-accuracy change), plus run 17 G1 as a pilot row block. This table is the paper.
- **Fig 2.** One small panel with the two cautionary results: written-only repair leaves 62.6% while the working looks clean (run 7 WC), and ROME recites dozen = 12 but the word-problem fault stays 48.8% (run 15b EDF).
- Text only: router ablation (run 16: two-step vs placebo vs answer key, 0.97 vs answer key, diff -0.01); the gate (G17: 0 false passes, one hard case caught).
- Drop or one line each: runs 1-3, 5, 6, 9, 10, 10b, 11, 13, 14, 15a. CODI gets one sentence ("the leak and the hiding effect also appear in a latent-reasoning model, CODI-LLaMA-1B; appendix").

### 8-page version (adds)
- Sec 5: CODI as a second architecture: runs 7 and 8 (transfer, calculator repair 0.96/0.99, written-only hides, check vs confidence 96% vs 8%, set-up error only half handled: 0.56).
- Sec 6: Why the router exists: run 14 (both-mode labels 1-2% right, self-repair 0.03) and run 16 (two-step 0.97). This turns the earlier failures into an ablation.
- Sec 7: Gate analysis and failure case F dozen s80 (recites but errs; gate catches it).
- Baselines table (see section 4): spec-in-prompt, fine-tune on spec facts alone (FS from run 15a), ROME (15b), answer-key ceiling (KF), random-subset filter (run 11 SCR).
- Cost/accuracy table and an honest limits section; natural errors negative (run 9) as a limit.
- Appendix: full run ledger with pre-registered vs post hoc marked.

---

## 3. Claims that currently overreach (ranked)

### MAJOR

**M1. "under an hour per repair" / "one free GPU".** docs/paper_outline_pipeline.md:23 ("one free GPU; a repair job under an hour") and :75 ("The audit is cheap (one free GPU, under an hour per repair)").
Why: the G3 design's own cost table (docs/g3_design_council_2026-12-17.md:87) gives the tool on F ~75 min and on B ~85 min, and every run used Kaggle T4 x2. Fix: report measured wall-clock per tool job from run 17/18 logs and the GPU type ("about 75-85 min on two T4s"), and drop "under an hour".

**M2. "repairs every known fault".** record/build/project_record.html:665 ("it repairs every known fault with no per-fault code").
Why: the same section reports F dozen UNCLEAR 0.64 (seed 80 fails, in both run 16 and run 17). Fix: "repairs 4 of 5 primary fault-model tests; the fifth (F dozen) fails on one seed, and the gate flags it".

**M3. "Stage 3 of the pipeline now works for both kinds of both-mode fault".** docs/next_steps_2026-12-16.md:9 and record/build/project_record.html:656.
Why: it was shown on one model (B) per kind. On F the dozen case is UNCLEAR in two runs, and run 15a H2's pre-registered dozen prediction failed. The two-step step-1 recipe was chosen post hoc (run 16), replicated only in run 17. Fix: "works on model B for both a stated fact and a reading habit; not reliable when step 1 leaves the written mode reciting but not using the fact".

**M4. "We show that the two modes share more than weights: a fault trained into the hidden mode alone shows up in the written reasoning"** (outline:66), stated as general.
Why: on Qwen3, hint-following did NOT transfer (run 10b H), the decimal slip was WEAK (tau 0.69, 26% vs 0%), and only the unit fault was STRONG. Fix: "for the faults we planted (two arithmetic slips and wrong unit facts) the fault showed up...; a hint-following fault did not."

**M5. Headline numbers in the abstract draft come from the post hoc run.** outline:70-71 cites "2.3% vs 34.8%" (run 11, whose filter was designed after seeing run 10b's data; outline:174 says so itself).
Fix: lead with run 17's pre-registered frozen-tool number for P (1.7% vs placebo 31.3%, clean 1.0%, F 0.98), then run 18's numbers.

**M6. "Two model families" (outline:134, :238) used as if the pipeline ran on both.**
Why: REVERT (spec, router, two-step, gate) has only ever run on Qwen3-1.7B. CODI runs used an earlier, calculator-only recipe. Fix: "the leak and hiding effect replicate on two architectures; the tool itself is tested on one model."

**M7. Accuracy-cost story is inconsistent across documents.** outline:179 and :238 say the repair "costs 5-16 points"; record sec 25 says run 17 shows "no damage" and "addresses the earlier accuracy-cost worry". run17/report_x17.txt:47-52 measures "no damage" against a clean control trained with the same recipe, not against the untouched model.
Why: a reviewer will ask about the cost against the deployed (untouched) model and about thinking-mode quality after repair. Fix: one table with normal accuracy (fast and thinking) for untouched / clean / faulty / repaired, and a clear statement of which baseline "no damage" uses.

**M8. The design argument "hidden-reasoning models should keep a written mode"** (outline:16-18, :77).
Why: it is not tested against alternatives (probes, activation monitors, or just routing to the thinking mode at deployment). It is an opinion that follows from the results. Fix: move it to the discussion as a suggestion ("our results suggest...").

### MINOR

**m1. "users already have such specs (domain rules, product facts, policies)"** (outline:152). No evidence. All specs used are short, clean multiplier tables. Fix: "in domains with a reference table (units, rates, codes)".

**m2. "the pipeline is never told what the fault is"** (outline:137). True of the code, but the spec covers the fault class, and the 24-entry table (spec_units24) was written knowing the planted facts. Run 18's official sheet fixes this. Until then, say "never told which fact; the spec was written by us".

**m3. "label-free" in the title options** (outline:57). The spec is supervision (true facts). Fix: "answer-key-free" or "without labelled answers".

**m4. Proposal v2 is stale and contradicts the record.** proposal/build/proposal_v2.html:74: "Every run was pre-registered". Several key pieces are post hoc (the run 11 filter, the run 16 step 1, G16/G17 thresholds). Its Qwen3 line "−22 pts (share 0.69, 2 of 3 seeds so far)" was superseded by 0.48 over 3 seeds. Fix: do not reuse it for the paper. Rewrite as "every run had a design file before data; post hoc analyses are marked".

**m5. "Existing detectors ... do not repair"** (outline:130, marked "solid"). Based on a review partly from abstracts (outline:262). Fix: re-read before submission, as the outline already notes.

Checked and fine: the outline's "what we must not claim" list (outline:44-53) and the run 18 "honest wording" (DESIGN18.md:137) are well scoped. The hiding result is correctly framed as an instance of Baker/Drori, not a discovery.

---

## 4. What is missing for a workshop (ranked by value per GPU-hour)

| # | Gap | Must for workshop? | Cost | Why |
|---|---|---|---|---|
| 1 | **Spec-in-prompt baseline (RAG-with-spec):** give the fast mode the 29-line official spec in its prompt at inference, with no retraining. Measure F on the same probes. | **MUST** | ~1 GPU-h, inference only, can reuse run 18's planted models | First reviewer question: "why retrain when you can paste the table?" Run 15a H2 hints that prompting fails on a reading habit ("told dozen is 12, still computes x10"), but that was the thinking mode during labelling, not a fast-mode baseline. If prompting fails, it is a strong point for us; if it works, we must know before reviewers do. |
| 2 | **Fine-tune on spec facts alone** (bare-fact Q/A only) | Already partly done | 0 | Run 15a FS: fast mode PARTIAL 0.37. Report it as a baseline row. If affordable, rerun it on G3 facts (~2 GPU-h). |
| 3 | **ROME / weight edit** | Done (negative) | 0 | Run 15b EDF: recites, does not fix (share 0.00). Disclose the B confound (sequential edits overwrote each other). One row. |
| 4 | **Answer-key ceiling and random-subset filter** | Done | 0 | Run 16 KF (diff -0.01), run 11 SCR. One row each. |
| 5 | **"Just use thinking mode" deployment alternative**: tokens and latency of thinking vs fast, and thinking accuracy on the probes | MUST (cheap) | ~0.5 GPU-h or from saved traces | The motivation is speed. Show the fast mode is X times cheaper, so repairing it is worth it. |
| 6 | **Cost/accuracy table**: GPU-min per audit and per repair; normal accuracy fast and thinking vs the untouched model | MUST | from logs | Fixes M1 and M7. |
| 7 | **Limitations section** rewritten for REVERT | MUST | 0 | Planted faults only; multiplier lookup facts only; one model, 1.7B; 3 seeds (lower bound close to the worst seed); clean tabular spec; natural-error repair failed (run 9); fails when the written mode recites but does not use the fact (F dozen s80); thresholds for G17 chosen after run 16. |
| 8 | **Reproducibility package** | MUST for camera-ready | ~1 day of packaging | Repo is private and states live only in Kaggle outputs. Need a public repo (or anonymous mirror) with revert.py, spec_official18.json, candidates18.json, FREEZE.txt and the beacon pulse value, per-question result files, recheck scripts, and LoRA adapters on the HF Hub. The freeze-and-beacon draw is a selling point only if outsiders can verify it. |
| 9 | **Second model family** (e.g. SmolLM3-3B or another hybrid) | Not for workshop; MUST for TMLR | ~12-15 GPU-h | Biggest remaining reviewer attack after G3. Say "one model" in the abstract until then. |
| 10 | **Natural faults** | No (limit) | free check | Run 18's SCREEN records whether the untouched model's written mode misses any official-sheet fact. If it does, that is a free natural-fault observation: report it. Do not plan a new run for it. |
| 11 | **Probe baseline** (Ramjee-style linear probe) | Nice to have | ~2-3 GPU-h | Only needed if the paper claims "cheaper than probes". Otherwise phrase it as a cost argument (no activations, no labelled fault examples). |

Cut: security add-on (outline 4.8), and a judge retrained as a checker.

---

## 5. Candidate venues (checked on the web on 2026-12-17 where marked)

1. **ICLR 2027 workshops**: ICLR 2027 workshops run Apr 29-30, 2027. The suggested workshop paper deadline is **1 Feb 2027**, with accepted-paper notification by 26 Feb 2027 (verified: iclr.cc/Conferences/2027/CallForWorkshops and /Dates). Fitting workshops found:
   - **Responsible Reasoning in the Wild** (ICLR 2027): reasoning, interpretability, safety, faithfulness. Deadline 1 Feb 2027 AoE, notification 26 Feb 2027 (verified on its site; the page still says "proposed", so confirm it is on ICLR's accepted list). **Best fit.**
   - **WIP: Workshop on Interpretability in Progress** (ICLR 2027): includes "repairing or steering training". Deadline 1 Feb 2027, short paper 5 pages, notification 24 Feb 2027 (verified). Weaker fit.
   - **Efficient Reasoning** (ICLR 2027): its page exists but did not load, so the deadline is **unverified**. It fits the "fast mode is cheap but unreadable" motivation.
   - **Agents in the Wild: Safety, Security** (AIWILD), deadline 2 Feb 2027 (verified via aiworkshoptracker). Poor fit (agents).
2. **ICML 2027 workshops**: ICML workshops are Aug 5-6, 2027 (verified: icml.cc/Conferences/2027/Dates). Workshop paper deadlines are not posted yet. By past pattern, expect late May to early June 2027: **unverified**. This is the natural slot after the second model family.
3. **NeurIPS 2027 workshops**: not checked. Typically late Aug to Sep deadlines: **unverified**.
4. **TMLR**: rolling. Non-archival workshop versions are allowed (verified: jmlr.org/tmlr/editorial-policies.html). Target after G3 plus the second model family.

Plan: submit to ICLR 2027 Responsible Reasoning (1 Feb) with the run 18 result, as a non-archival workshop paper. Then go to TMLR (or an ICML 2027 workshop) with the second model family. The 1 Feb deadline leaves about 6 weeks after run 18 returns. The spec-in-prompt baseline and the cost table fit inside that; the second family probably does not.

---

## 6. Honest score (anchor: 55-64 borderline workshop, 65-74 solid workshop / weak TMLR, 75-84 Findings/TMLR). Today: 61.

| Run 18 outcome | Score | Notes |
|---|---|---|
| **PASS with natural probes agreeing** (natural F >= 0.5 on drawn facts with >= 40 natural items) | **68-70** (72 with the spec-in-prompt baseline, cost table and public package) | A solid workshop paper. The headline "facts drawn at random after the freeze from official sheets" answers the main attack. Held back by one model, planted faults only, and multiplier facts only. I am at the low end of the council's 69-74 because the prompt baseline is missing. |
| **PASS on templated probes only** (no drawn fact had >= 40 natural items, so rule 5 is empty) | **64-66** | It passes, but a reviewer can say the model memorised the template shapes. The held-out probe shapes help. State plainly that natural probes did not exist. Note: if natural items exist and natural F < 0.5, the pre-registered rule says FAIL, not "templated-only PASS". Report it that way. |
| **FAIL, reported honestly with a diagnosis** | **58-60** | Still a borderline workshop paper built on run 17 plus the negative blind test. It is a credible "limits of self-repair" paper only if the failure is diagnosed (for example, step 1 recites but does not use the fact, as with F dozen s80). |
| Any change after the draw | 55 or below | Do not do it. |

Bottom line: the project's value hinges on run 18 and on one cheap baseline (spec in the prompt) that is not planned anywhere yet. Add that baseline before writing the paper.
