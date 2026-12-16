# Next steps after run 16 (council, 2026-12-16)

Council: Skeptic, Scout, Strategist, Alchemist (agentic-council lenses), each given the same brief (run 16 results, earlier
runs, last score 57/100, candidates A-H). Fahan said go on 2026-12-16: follow this plan, step 1 first.

## Where we stand

- Run 16 (pre-registered): the two-step repair fixes the both-mode dozen fault with no answer key (47.0% -> 5.2%, share 0.97,
  every seed, as good as the answer key). Stage 3 of the pipeline now works for both kinds of both-mode fault.
- **Strict score: 61/100 from all four lenses** (was 57). Still workshop level.
- Remaining reviewer attacks: (1) the authors chose the faults and the spec ("you built a detector for the bug you planted");
  (2) post hoc pieces (step 1 chosen after 15a, G16 chosen after 15a, gate tested only on easy placebos); (3) one model, one
  fault family, 3 seeds, accuracy cost -9 to -16 pts on Qwen3.
- Prior work a reviewer will cite (Scout; ids checked by title): Thought Crime 2506.13206; Distilling System 2 into System 1
  2407.06023 + STaR; Auditing LMs for hidden objectives 2503.10965 and AuditBench 2602.22755 (blind audits of planted
  behaviours: the reason hand-picked faults will be questioned); Demystifying Hybrid Thinking 2510.12680; knowledge-edit
  limits 2410.16251, 2601.15495 (support 15b); self-distillation hurting reasoning 2603.24472, 2610.18613 (accuracy cost).

## Ranked plan (all four lenses agree on the order)

| # | Step | GPU-h | Why | If it works / fails |
|---|---|---|---|---|
| 1 | **Build the general spec-driven tool (B), one frozen code path**, with the spec line masked from the loss (F) and LR 2e-5 (A); run **G1**: the frozen tool on the three known faults (arithmetic P, hour, dozen) on **fresh seeds**, report right-answer recovery | ~6-8 | One run gives: the tool, a fresh-seed rerun of runs 11/16 with step 1 fixed in advance, and the accuracy-cost fix. Pilot before anything blind | +3 / -4 (headline weakens) |
| 2 | **Freeze, hash, pre-register, then G3 (C)**: a seeded script draws 4 new wrong facts after the freeze, 2 planted fast-only and 2 both-mode; tool runs blind; every drawn fact reported | ~10-12 | The only step that answers "authors chose the fault". Paper headline | +7 to +9 / about -2 (becomes an honest limits section) |
| 3 | **Gate test on hard cases (H)**: partially repaired models (run 16 TSF s80, G3's partial ones) | ~1-2, inference | G16 so far only met easy placebos | +2 / -1 (drop gate claim) |
| 4 | **Second hybrid model family (G)**, e.g. SmolLM3-3B, frozen tool on the drawn faults | ~12-15 | Answers "one model"; path to 72-75 | +5 / about -1 |

Cut for now: D (real-domain natural faults: base error rate likely too low, run 9 found no effect on natural errors; at most a
1 h screen after G3, as a limits note), E (rewrite-and-compare: a patch for one fault, not part of the general tool).

Expected score: about 68-70 after steps 1-3 if they go well (60-62 if G3 fails but is reported honestly); about 72-75 with step 4.

## G3 design points (Alchemist + Skeptic)

- Candidate list of ~20 wrong facts fixed before the draw, with synonym lists ("oz", "ounces") in the spec.
- Eligibility filters run on the base model and frozen before the draw: the true fact appears in enough pool questions (target
  >= 40 of 400; runs 13-14 showed a fact with 6-7 examples is starved) and the thinking mode answers bare probes of the true fact
  right >= 90%. **Data risk:** in GSM8K-Aug only a few conversions are common (memory note: only week = 7 was common enough), so
  new facts likely need templated pool and probe questions; build that generator into step 1. At least 100 probe questions per fact.
- Skeptic: to earn the word "general", the list should cover at least two families that are not unit conversions (e.g. calendar
  facts, other lookup facts), each with a broad reference spec written and frozen before the draw, not a table aimed at the fault.
- Draw seed = hash of the freezing commit. If planting gives < 30% fault on probes, take the next fact in draw order (logged).
- Arms: tool 4 facts x 3 seeds; fast placebo 4 facts x 1 seed; no answer-key arm (run 16 showed the tool equals it).
- Primary: pooled repaired share F over facts and seeds (hierarchical bootstrap). PASS = lower bound >= 0.6, at least 3 of 4 facts
  with F >= 0.7, normal-question accuracy drop <= 3 pts. Secondary: tool vs placebo, router's mode call, gate behaviour.
- Times are guesses; check against run 16's logs (TS jobs took 73-78 min with labelling, placebo/answer-key jobs 33-36 min).

- **Open option, to be decided by the council when step 2 is designed (Fahan, 2026-12-16), not now:** draw the blind test's
  wrong facts at random from an official sheet (NIST SP 811 unit conversions, IUPAC atomic weights) and use that same sheet,
  unchanged, as the domain spec. This would answer "the authors wrote the spec" as well as "the authors chose the fault".

## Traps (Skeptic)

- G1 is a pilot, not evidence of generality: its three faults shaped the code.
- Do not change spec, recipe or gate after seeing which facts G3 drew.
- Honest claim today: "a spec-driven tool for planted factual faults in unit conversion". "General" only after G3 with
  non-unit families, and still "general across planted faults".

## Presentation vs paper headline (Strategist)

- Course presentation: run 16 ("a wrong fact in both modes, repaired with no answer key, as well as the answer key: 47% -> 5%, every seed").
- Paper: G3 ("one frozen tool, driven only by a domain spec, fixed N of M randomly drawn wrong facts it had never seen").
- Venue: a reliability / interpretability / trustworthy-LLM workshop (deadlines about Feb-May 2027), then TMLR after step 4.
