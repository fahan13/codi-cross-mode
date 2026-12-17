# Full project audit, 2026-12-17

**Team (three tiers).** Tier 1, manager: Claude in the audit thread. It set the tasks, read every report, and did the run-18 fixes itself when the coder hit a usage limit. Tier 2, leads:
- engineering
- evaluation
- research

Tier 3, twelve specialist agents. Their full reports are in this folder.

| Team | Agent | Checked |
|---|---|---|
| Evaluation | Skeptic_run18 | run 18 launch risks, leakage, draw, resume |
| Evaluation | Craftsman_run18 | run 18 code, line by line, with synthetic tests |
| Evaluation | Craftsman_runs11_17 | code of runs 11-17, bugs and answer-key leakage |
| Evaluation | Alchemist_numbers | ~150 headline numbers recomputed from raw files |
| Evaluation | Prover_stats | statistics, controls, power of the PASS rule |
| Evaluation | ISTJ_mind | record-keeping, pre-registration evidence, reproducibility |
| Research | Scout_novelty | claims vs literature up to Dec 2026 (alphaXiv) |
| Research | Strategist_paper | framing, overclaims, workshop gaps, venues, score |
| Research | Architect_design | tool architecture and experimental design choices |
| Research | Oracle_ideas | idea improvements, baselines, new models |
| Research | ENTP_mind | contrarian attack on the premise |
| Research | INTJ_mind | plan to an ICLR 2027 workshop deadline |
| Engineering | Coder + manager | run 18 fixes, re-freeze, re-test |

## 1. Bottom line

- **The past results hold up.** About 150 headline numbers from runs 4-17 were recomputed from raw per-question files. Every one matches the report, the handover and the record. The code that ran matches the committed code byte for byte. No bug changes a reported verdict.
- **Run 18 had no bug that could fake a PASS.** It did have one leak that broke its "blind" claim, plus three analysis bugs that could produce a false FAIL. All are now fixed and re-frozen. The new beacon time is **2026-12-18T05:00:00Z (10:00 Karachi)** and the new hash is `47007a11…`. The fixes are on branch `claude/project-thread-ftb2gl`, not on main.
- **The novelty is narrower than the outline says.** Thought Crime (2506.13206) already plants a fault in Qwen3's no-think mode and sees it in the think mode. What stays new:
  - the cheap spec checker that beats LLM judges;
  - the two-step repair with its router;
  - the blind, beacon-drawn test.
  
  A close paper from Nov 2026 is not cited yet: 2611.06965, "When Can Self-Play Fix a False Belief?".
- **The score stays 61/100 today.**

  | Outcome | Score |
  |---|---|
  | Run 18 PASS | 68-70 |
  | Run 18 PASS, plus a spec-in-prompt baseline, a cost table and a public package | about 72 |
  | Run 18 PASS on templated questions only | 64-66 |
  | Run 18 honest FAIL with a diagnosis | 58-60 |

## 2. Run 18: what was found and what was done

| # | Severity | Finding | Who | Status |
|---|---|---|---|---|
| 1 | Breaks the blind claim | `revert.py:75` step 1 chose normal questions by `sig is None`. `sig` is the planted wrong answer, and decoys had it removed, so step 1 could tell planted questions from decoys. Inherited from runs 15-17, where it moved no number. | Skeptic, Craftsman 11-17 (independently) | **Fixed**: now `not SF.needs(q)` |
| 2 | False FAIL | Gate: the code counted every drawn fact; DESIGN says planted ones. One unplanted cell turned a perfect repair into FAIL. | Craftsman_run18 | **Fixed** |
| 3 | False FAIL | A fact that never planted still entered the pooled F. Simulated P(pass) with a perfect tool on the other 3 facts: 0.36. | Prover, Craftsman | **Fixed**: per-fact testability, pooled over testable facts |
| 4 | False FAIL | The natural-question criterion had no planting check. A gap of 0 gave NaN, which counted as FAIL. | Prover, Skeptic, Craftsman | **Fixed**: only where natural questions were planted |
| 5 | Noise | Near-zero denominators in bootstrap replicates; the "95% bound" is really the worst seed. | Prover, Craftsman | **Fixed**: NaN below a 0.05 gap and counted; renamed; t-interval added as a secondary line |
| 6 | Integrity | The freeze hash left out the 10 engine modules the runner imports. | Craftsman, Skeptic, ISTJ | **Fixed**: now hashed; CFG hash saved in draw.json |
| 7 | Edge | Threshold float edges (0.1999…), crash when too few facts are eligible, empty step-1 traces | Craftsman | **Fixed** |
| 8 | Reporting | "No damage" is measured against a clean control that planting already cost about 14 points (untouched fast 0.36 vs clean 0.22). | Alchemist | **Fixed for run 18**: untouched fast accuracy is read in SCREEN and printed. Not yet fixed in earlier docs. |
| 9 | Budget | Job estimates add up to about 23.7 GPU-h, not 21.5, so two Kaggle sessions are certain. | Skeptic | Check the weekly quota |
| 10 | Wording | Step 1's GSM8K replay is chosen with GSM8K's answer key (21-42 generic traces). | Craftsman 11-17 | DESIGN now says "no planted-fact answer key" |

**Checked and fine:**
- the draw is deterministic across hash seeds;
- the commit was pushed before the old pulse;
- train, probe and pool sets do not overlap (exact text and 5-grams);
- all 25 wrong values follow the rule;
- the resume never redraws;
- the PASS logic matches DESIGN apart from item 2.

**Re-test after the fixes:**
- unit tests pass;
- the notebook copies give the new hash;
- 16 synthetic result sets give the verdicts they were built to give, including the three that wrongly failed before;
- the SCREEN read-out works on real data with a stub model.

**Not re-tested here:** the tiny-model end-to-end smoke, because this container cannot reach Hugging Face. Run `SMOKE = True` once on Kaggle (~10 min) before the real run.

Disclosed in DESIGN18 section 7, not changed:
- the 0.25 step-1 threshold was set on one positive case;
- runs 10b-17 reused the same 600 probe questions, so run 18 is the first held-out test;
- there is no tool-on-clean arm and no wrong-spec arm.

## 3. Numbers and records (runs 1-17)

- All recomputed point estimates match. Not rechecked: 15b, 12b, 10, and the bootstrap intervals.
- **To fix in the docs:**
  - **"No damage" baseline.** Report the untouched model next to the clean control. Planting costs the fast mode about 14 points.
  - **G17 tally.** "10/11 fixed pass, 0/4 unfixed" counts the 3 clean controls as fixed. On repaired models it is 7/8, with one hard unfixed case.
  - **"Dozen ~25% left" (run 13).** Dozen is 48-57% left; the by-12 average hides it.
  - **Unreported finding.** Fast-only training puts the fault back into the thinking mode: in run 16's placebo NFB, thinking-mode dozen accuracy drops from 0.94 to 0.53. Worth a sentence in the paper.
  - **Stale docs.** The handover file list stops at run 13. Its ratings are out of 10, not the current 61/100. record/README covers runs 1-14 only. The outline says "15b built, not run".
  - **Weak pre-registration evidence for runs 1-10b.** They were imported in one commit after they ran. Save GitHub's server-side push times before they expire (~90 days), and call runs 1-3 exploratory.

## 4. Statistics and controls

- With 3 seeds, the bootstrap bound is about the worst seed. Say so (now done for run 18).
- Six AND-ed criteria make a false PASS very unlikely (≤ 1% for a weak tool).

  | If the tool works like run 17 | P(PASS) |
  |---|---|
  | Before the fixes | 0.6-0.85 |
  | After the fixes | higher; the planting failures no longer sink it |

- **Missing controls a reviewer will ask for:**
  - **wrong-spec arm on model B:** does the repair follow the spec? ~2 GPU-h;
  - **tool on a clean model:** does it harm a healthy model?
  - **spec in the prompt, no training (most important):** ~1-4 GPU-h;
  - **"just use the thinking mode":** token and latency cost.
- Runs 10b-17 are development data. Say "development" vs "held-out" in the paper.

## 5. Novelty (Scout, about 10 alphaXiv searches, papers read)

| Claim | Verdict |
|---|---|
| Fault in the fast mode shows in the thinking mode (Qwen3) | **PRE-EMPTED** by Thought Crime 2506.13206. For CODI: "to our knowledge". |
| Thinking mode as an auditor | **NEEDS HEDGE**. What is new: a cheap spec checker on a known fault, and judges failing. |
| Label-free two-step repair from a spec | **NEEDS HEDGE**. The two-step route and the router were found nowhere. |
| Blind, beacon-drawn fault test | **SAFE** as a method. Cite blind auditing games 2503.10965 and AuditBench 2602.22755. |

- **Fix:** `paper_outline_pipeline.md:229` ("nobody plants a fault in the fast mode and audits it through the thinking mode") contradicts the project's own do-not-claim list.
- **Must cite:**
  - 2611.06965 (self-play and false beliefs; it pre-empts "the run-14 finding also looks new");
  - Constitutional AI 2212.08073;
  - Deliberative Alignment 2412.16339;
  - RippleEdits 2307.12976;
  - two-hop curse 2411.16353;
  - 2503.10965;
  - AuditBench 2602.22755;
  - Emergent Misalignment 2502.17424.
- **Reframe (Oracle, Scout):** "fix the reader, and the reader fixes the writer". 2611.06965 shows self-training fixes a belief only with a teacher that does not share it. REVERT builds that teacher inside the same model, from a 29-line spec. That turns the closest paper into the setup.
- **After run 18:** add a nearby-question probe per drawn fact, as a declared exploratory analysis. 2611.06965 found over-correction that fault-only probes miss.

## 6. Paper framing (Strategist)

- **Headline today:** on Qwen3-1.7B, a fault trained into the fast mode shows in the thinking mode's written reasoning. A short fact table catches it where judges up to 4B do not. One frozen tool, with no answer key, removes 3 of 4 planted faults to clean level on fresh seeds (run 17). Keep "planted" and "one model" in the abstract.
- **Spine:** the leak (12), then the table beats judges (12b), then the frozen tool (17), then the blind test (18). Then three lessons:
  - fixing only the written working hides the fault (7);
  - self-repair needs one mode that still uses the true fact (14, 16);
  - reciting a fact is not using it (15b, 17).
  
  Runs 1-11 become one line plus an appendix.
- **Overclaims to remove:**
  - "under an hour per repair, one free GPU" (it is 75-85 min, on 2 GPUs);
  - "repairs every known fault" (F dozen is UNCLEAR);
  - "two model families" (the tool has run only on Qwen3);
  - "every run was pre-registered" (proposal_v2);
  - leading with run 11's post hoc filter (use run 17's pre-registered 1.7% vs 31.3%);
  - "label-free" (say "answer-key-free": the spec is supervision);
  - the contradictory accuracy-cost story.
- **Venue:** ICLR 2027 workshops, deadline 1 Feb 2027 (verified). Best fit: "Responsible Reasoning in the Wild", but its page still said "proposed", so confirm it. Then TMLR after a second model family.

## 7. Design and idea improvements (research team)

**Agreed by at least three agents:**
1. **Spec-in-prompt baseline.** Plus majority vote and "use thinking mode" cost. It is the first thing a reviewer asks for, and the ENTP agent thinks it could match the two-step route. If it does, the headline changes. About 3-4 GPU-h. Run it right after run 18.
2. **Run 18b side runs, pre-registered before run 18 returns:**
   - wrong-spec arm;
   - tool on a clean model;
   - decoy read-out from saved states;
   - neighbour-question over-correction probe.
   
   About 7-8 GPU-h.
3. **The reframe in section 5.** Free.
4. **Second hybrid model:** a leak check on SmolLM3-3B and Qwen3-4B, then the tool on whichever leaks. About 15-20 GPU-h plus porting. Needed for TMLR, not for the workshop. Pin SmolLM3's revision; its card changed on 12-15.

**Architecture** (Architect; after run 18, not before):
- pass the spec as an object, not as global state;
- strip answer-key fields at the tool's entry, with a test that fails if any is read (the `sig` leak is a symptom of this);
- route on use, not recitation (merge the router and the step-1 check);
- an offline sweep of every threshold chosen after seeing data, plus a gate ROC;
- one shared engine library with a hash manifest instead of copies per run;
- a small installable `revert` package for the public release.

**Contrarian points worth keeping** (ENTP):
- the spec, not the thinking mode, does the auditing, so be honest that the thinking mode is a data amplifier;
- the faults are loud, planted by heavy fine-tuning, and the tool may only work on loud faults;
- the same spec drives the repair, the gate and the scoring, so report per-fact effect sizes, not only the AND-ed verdict.

Two ideas for later:
- make the planted fault hide from the thinking mode (a safety result either way);
- run the tool on the untouched model, with no planting.

**Plan** (INTJ; all agents agree on the order):

| When | What |
|---|---|
| Dec 18-27 | run 18 over two sessions |
| W2 (~7 GPU-h) | baselines and side runs |
| W3 | branch on the run 18 outcome |
| Jan 17 | numbers frozen |
| Jan 30 | submit |

- If a fact fails to plant: a second blind draw with the tool unchanged, only if decided by Jan 3.
- Cut until after Feb 1: the second family, natural-fault runs, ROME reruns, and more CODI.

## 8. Ranked to-do

1. **Today/tomorrow:**
   - merge the fixed run 18 branch;
   - run `SMOKE = True` once on Kaggle;
   - save the NIST pulse JSON for 2026-12-18T05:00Z from https://beacon.nist.gov/beacon/2.0/pulse/time/1797570000000;
   - launch after 05:02Z, attaching run 17's output;
   - check the weekly quota for about 24 GPU-h.
2. **Before run 18 returns** (no GPU):
   - pre-register the 18b side runs and the spec-in-prompt baseline;
   - fix the doc overclaims and stale lines (sections 3 and 6);
   - add the 8 must-cite papers;
   - save GitHub push times.
3. **After run 18:**
   - baselines and side runs (~10 GPU-h);
   - cost table;
   - write the 4-page paper.
4. **Before TMLR:**
   - second hybrid family;
   - the `revert` package;
   - public adapters and per-question results.
