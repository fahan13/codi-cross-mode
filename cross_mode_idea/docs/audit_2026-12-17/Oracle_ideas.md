# Oracle_ideas: how to make the REVERT idea stronger (wave 2, research team)

Auditor: Oracle_ideas (AI/LLM integration lens). Date: 2026-12-17.
Read: PREAMBLE.md, Scout_novelty.md, Strategist_paper.md, CLAUDE_HANDOVER.md (status line, sec 1-4, lines 300-410 skimmed),
run18/DESIGN18.md (SCREEN section). No memory content was used. No model runs (no GPU here).
Verified today: Hugging Face Hub API (hub_repo_details) for model existence and size; alphaXiv for 2026 hybrid-mode papers.
Where a "think/no-think toggle" is claimed for a model below, the repo's existence and size were checked on the Hub today, but the
toggle itself comes from my knowledge of the model cards, not from reading the card today: re-read each chat template before building.

Scope: this is about the IDEA, not bugs. Score deltas are my estimates on the 100-point anchor (today 61; Strategist puts run 18
PASS-with-natural-probes at 68-70). Deltas are NOT additive; they overlap, and most only count if run 18 passes.
Budget assumption: run 18 eats ~21.5 GPU-h this week. Between Dec 21 and Feb 1 there are ~6 Kaggle weeks (~180 GPU-h nominal,
I plan with ~100 realistic, given 12 h sessions, OOM re-runs and Fahan's time). Paper writing needs the last ~10 days.

---

## 1. The sharper framing (costs nothing, do it regardless)

Current pitch: "audit-and-repair pipeline; the thinking mode as auditor". Scout shows "thinking mode as auditor" is pre-empted in
spirit (Thought Crime 2506.13206, DuoAlign 2611.36933). Two framings are both new and supported by the data you already have:

**F1. "Fix the reader, and the reader fixes the writer" / building a decorrelated teacher from inside the same model.**
2611.06965 (Scout M2) shows self-play cannot fix a false belief when the teacher shares the belief; you need a teacher without it.
Runs 14 -> 15a -> 16 -> 17 show exactly how to *manufacture* that teacher inside the same weights: a tiny spec fine-tune makes the
slow mode right (step 1), and the slow mode then labels for the fast mode (step 2), matching the answer-key ceiling (run 16 KF diff
-0.01). This turns the closest prior paper from a threat into the setup: "they show you need a decorrelated key; we show a
hybrid model can grow one from a 29-line spec". This is the strongest single sentence the project can say. Delta: +2 to +3
(novelty perception), 0 GPU-h, risk low.

**F2. "The slow mode is a cheaper place to put the spec."**
A spec cannot be pushed into the fast mode directly (15a FS fast PARTIAL 0.37; 15b ROME recites but does not use the fact), but
it goes into the slow mode easily (15a post hoc: 84-94% right on word problems). So the claim becomes: in hybrid models, the
written mode is the *entry point* for corrections, not just the audit window. Cheap to state, already evidenced, testable on a
second model. Delta +1 to +2, 0 GPU-h.

Avoid: "built-in auditor" as a headline (pre-empted); "label-free" (Strategist m3: say "answer-key-free").

---

## 2. Candidate ideas (what, why, cost, risk, delta)

### I1. Inference-time baselines block: spec-in-prompt (RAG), self-consistency, route-to-thinking
- What: on run 18's planted models (and run 17's), with no training: (a) the 29-line official spec pasted into the fast-mode
  system prompt (this IS the RAG baseline; retrieval is trivial at 29 lines, so do not build a vector store); (b) fast-mode
  self-consistency, k=8 samples at T=0.7, majority answer; (c) "just think": thinking mode on the probes, with tokens and
  wall-clock per answer vs fast mode; (d) thinking mode with spec in prompt.
- Why: the first three questions any LLM reviewer asks. (a) is the obvious cheaper alternative; (b) is the standard
  no-training fix; (c) justifies repairing the fast mode at all (if thinking costs 20-50x tokens, repair is worth it). Expected
  pattern from your own data: 15a H2 shows "told dozen is 12, still computes x10" in the thinking mode, so (a)/(d) may fail on
  reading-habit faults and work on stated-fact faults. Either outcome is publishable: it maps *which fault kinds a prompt fixes*.
  Self-consistency should fail on a planted fault held on ~40-100% of samples (2609.32035: errors concentrate), which is a clean
  argument for why REVERT does not vote.
- Cost: inference only, ~3-4 GPU-h total (4 drawn facts x 3 seeds x 4 conditions on 200-item probes; k=8 dominates).
- Risk: low. If spec-in-prompt fully fixes the fast mode, the paper must reframe toward "repair is for when you cannot change
  the prompt / the fault is a reading habit". Better to learn it now.
- Delta: +3 to +4 (Strategist's 68-70 -> 72 already assumes (a)).

### I2. Second hybrid model: leak screen on two models, full REVERT on one
- What: (step A) plant the F-hour fault fast-only in SmolLM3-3B and Qwen3-4B, measure only the leak (think-mode fault rate vs
  clean control), 1 seed + clean each; (step B) run the frozen REVERT on whichever leaks, 3 seeds, tool vs placebo vs clean,
  on the hour fact plus one run-18 drawn fact.
- Verified on the Hub today: Qwen/Qwen3-4B (4.0B, apache-2.0), Qwen/Qwen3-8B (8.2B), HuggingFaceTB/SmolLM3-3B (3.1B,
  apache-2.0, card updated 2026-12-15: pin a revision), LGAI-EXAONE/EXAONE-4.0-1.2B (1.3B, non-standard licence),
  ibm-granite/granite-3.3-2b-instruct (2.5B), nvidia/NVIDIA-Nemotron-Nano-9B-v2 (8.9B, Mamba hybrid),
  microsoft/Phi-4-mini-flash-reasoning (3.9B). From model-card knowledge (recheck): SmolLM3, EXAONE 4.0, Granite 3.3 and
  Nemotron Nano v2 have a think/no-think switch; Phi-4-mini-flash-reasoning is reasoning-only (no fast mode, unusable);
  Qwen3 "2507" Instruct/Thinking variants are separate models, not hybrids (use the original Qwen3-4B).
- Recommendation: SmolLM3-3B is the better reviewer answer (different family, different training recipe, fully open data);
  Qwen3-4B is the safe fallback (same chat template, revert.py runs almost unchanged, answers "does it hold at larger scale").
  EXAONE-1.2B is a cheap third family but check its licence for publication. Skip Qwen3-8B and Nemotron-9B on T4 (needs 4-bit
  QLoRA; generation of 400-item thinking pools becomes the bottleneck; Mamba kernels on T4 are a risk).
- Cost: step A ~4-6 GPU-h (two models). Step B ~10-15 GPU-h for SmolLM3 (approx. 2-2.5x the 1.7B per-job time of run 17,
  ~0.3 h/job), ~12-18 for Qwen3-4B. Engineering: 2-4 days to port the chat template (SmolLM3 puts /no_think in the system
  turn and emits empty think tags; your fast-mode training format must match it exactly, or you repeat run 10's breakage).
- Risk: medium. The leak may be weak on SmolLM3 (its think and no-think data were mixed differently). A weak leak is still a
  reportable boundary condition, and step A costs little.
- Delta: +3 to +5 (removes the "one model" attack; Strategist lists it as the biggest remaining one after run 18).

### I3. Cross-mode disagreement as a free, spec-less first-stage audit (tiered audit)
- What: for each spec fact (or question cluster) compute the rate at which fast and thinking answers disagree, on the untouched,
  faulty, placebo and repaired models you already have. Claim: tier 0 (no spec at all) flags fast-only faults by disagreement;
  tier 1 (spec) is needed only for both-mode faults, where disagreement is blind (run 14 B model: both modes say hour=100).
- Why: it gives the "cross-mode consistency as a free supervision signal" framing with an honest boundary, and it is exactly the
  signal G16 already uses. It also explains *why* the spec exists in the method: disagreement fails precisely when the fault
  is in both modes. Handover line ~405 warns that "modes disagree" is useless when one mode is much weaker; report it per fact,
  normalised by the clean model's own disagreement (15a: clean fast/think disagree 57-68% on some items), as AUC vs the truth.
- Cost: 0-2 GPU-h; mostly CPU analysis of saved per-question files from runs 12-18. Pre-declare it as post hoc.
- Risk: low; the result can be "AUC 0.9 for fast-only, ~0.5 for both-mode", which is the useful outcome.
- Delta: +2.

### I4. Mechanistic add-on: where does the fault live, per mode?
- What: on A4U (fast-only fault), A4UB (both-mode), clean E5 and a repaired model: (a) linear probe per layer for "hour=60 vs
  100" / "dozen=12 vs 10" read at the unit token, under the no-think and the think prompt; (b) activation patching: patch the
  residual stream at the unit token from the think-mode run into the fast-mode run and measure the fast answer flip;
  (c) LoRA weight-diff norms per layer for planting vs repair.
- Why: it answers "is it one stored fact or a reading habit?", which your data already hints at (15b: 85/134 dozen traces never
  write "dozen"; F-dozen s80 recites but still errs). A finding like "the planted fault sits in mid-layer MLPs shared by both
  modes; the mode switch only changes whether it is read out" would make the leak mechanistic, not just behavioural, and suits
  ICLR WIP / Responsible Reasoning. It also gives a cheap gate check (probe on the repaired model).
- Cost: 3-5 GPU-h (1.7B, forward passes with hooks), plus ~3 days of code. No HF access in this container, so it must be a
  Kaggle notebook.
- Risk: medium. Probes on digit tokens are noisy (the handover notes digit-token issues for ROME). Keep it descriptive.
- Delta: +2 to +3 for an interpretability-leaning workshop, +1 elsewhere.

### I5. Natural faults: "think-right, fast-wrong" mining on untouched models
- What: on untouched Qwen3-1.7B (and the second model), run both modes on GSM8K-test and on the 29 official-sheet facts; keep
  items where thinking is right and fast is wrong; run REVERT's self-repair route on that set with a placebo, and score on a
  held-out split. Run 18's SCREEN already records whether the untouched written mode misses any official fact: report that for
  free first.
- Why: "planted faults only" is the second biggest attack. Run 9 (CODI) failed on natural errors because labels were poor; on
  Qwen3 the thinking mode is far stronger than the fast mode, so the labels may be good. This is also exactly the
  thinking-to-fast distillation baseline (ThinkOPD 2609.37044), so it doubles as that comparison.
- Cost: ~4-8 GPU-h. Risk: high (natural fast-mode errors are diverse, not one fact; gains may be within noise like run 9).
- Delta: +3 to +4 if positive; ~0 if negative (it becomes a limits paragraph). Not a must-do for Feb 1.

### I6. Better fault types beyond multiplier facts
Ranked by value/cost; each is ~8-12 GPU-h with the existing plant/repair code:
- (a) **Procedural rule faults** with an executable spec: leap-year rule (century exception dropped), ISO week-numbering rule,
  rounding rule (half-up vs banker's), percent-of vs percent-change. The spec is a rule, the checker is a 5-line function. This
  tests whether the two-step route works when the spec is a procedure, not a lookup. Best next fault type.
- (b) **Non-numeric facts**: e.g. a wrong chemical symbol or wrong capital planted fast-only, checked against a table. Tests
  generality away from arithmetic, but the leak is untested for pure recall facts; leak screen first (~2 GPU-h).
- (c) **Conditional (triggered) fault**: the wrong fact fires only when a trigger word is present (link to Thought Crime /
  sleeper agents). Tests whether an audit that does not know the trigger still finds it. High interest, higher risk: the
  audit probes may never contain the trigger, which is itself a finding but limits the claim.
- (d) **Safety-flavoured but benign**: dose-unit conversions (mg vs mcg, lb vs kg in weight-based dosing). Same machinery as the
  unit faults, much stronger motivation sentence ("a fast-mode unit slip in a dosing assistant"). Use a published conversion
  sheet as the spec; do not produce dosing advice. Delta mostly framing (+1), cost ~8 GPU-h.
- Delta for any one of these: +1 to +3. Not before Feb 1 except possibly a leak screen for (a).

### I7. Weight-edit and fine-tune baselines, fixed and tabled
- What: one baseline table reusing existing numbers: fine-tune on spec facts alone (15a FS), ROME (15b, with the sequential-edit
  confound disclosed), answer-key ceiling (16 KF), random-subset filter (11 SCR), unfiltered self-training (11 SCU). Add MEMIT
  (batched multi-fact edit, which fixes 15b's overwrite flaw) on the run 18 drawn facts.
- Why: reviewers in the knowledge-editing community will ask "why not MEMIT"; your strongest counter is already in hand
  ("edits recite but do not reach word problems"), and MEMIT tests whether that holds with a correct batched edit.
- Cost: 0 for the table; MEMIT ~2-3 GPU-h. Risk: low. Delta: +1 to +2.

### I8. Leak-vs-scale curve
- What: plant F-hour fast-only in Qwen3-0.6B, 1.7B (have), 4B; measure think-mode fault rate and fact-table audit recall.
- Why: one figure answering "does this go away in bigger models?". If the leak grows with size (plausible: more shared
  representation), that is a headline-worthy observation.
- Cost: ~5-7 GPU-h (0.6B cheap, 4B ~4 h). Shares planting with I2 if Qwen3-4B is chosen. Risk: low-medium. Delta: +1 to +2.

### I9. Over-correction / neighbour probe (Scout M3), made pre-declared
- What: for each drawn fact, items where the wrong and right fact give the same answer, plus nearby units the spec does not
  touch; report over-correction rate for tool vs placebo vs clean.
- Why: 2611.06965 found "replacement rules" after repair. Showing REVERT does not do this is a cheap, specific strength.
- Cost: <1 GPU-h (inference on saved adapters). Risk: low. Delta: +1.

### I10. Cost-latency-quality table for the deployment story
- What: GPU-minutes per audit, per repair (measured, ~75-85 min on two T4s per Strategist M1), tokens per answer fast vs think,
  accuracy fast/think for untouched/clean/faulty/repaired.
- Why: the pitch is "the fast mode is cheap but unreadable"; without numbers it is an assertion. Merges with I1(c).
- Cost: from logs plus I1. Delta: +1.

### Considered and NOT recommended now
- RL-based repair (GRPO with the spec checker as reward, ThinkOPD-style): a reviewer may ask, but on T4s with 1.7B thinking
  rollouts it is 20+ GPU-h per arm and adds a confound; cite and argue (no reward hacking surface, deterministic filter).
- LLM-judge retraining: run 12b already killed it (judges up to 4B: 7% recall).
- A vector-DB RAG pipeline: over-engineering for a 29-line spec; the spec-in-prompt arm in I1 is the RAG baseline.

---

## 3. Top 10 ranked (value per GPU-hour, given run 18 outcome is unknown)

| Rank | Idea | GPU-h | Risk | Delta (est.) | Before Feb 1? |
|---|---|---|---|---|---|
| 1 | I1 inference baselines (spec-in-prompt/RAG, self-consistency, route-to-thinking) | 3-4 | low | +3 to +4 | **MUST** |
| 2 | F1/F2 framing: decorrelated teacher grown from a spec; slow mode as the entry point for corrections | 0 | low | +2 to +3 | **MUST** |
| 3 | I2 second hybrid model (leak screen SmolLM3-3B + Qwen3-4B; full REVERT on one) | 15-20 | medium | +3 to +5 | **MUST** (at least step A + one fact in step B) |
| 4 | I3 cross-mode disagreement as tier-0 audit (AUC per fault kind) | 0-2 | low | +2 | yes, if time |
| 5 | I4 mechanistic probe/patching per mode | 3-5 | medium | +1 to +3 | yes, if I2 is on track |
| 6 | I9 neighbour / over-correction probe | <1 | low | +1 | yes (cheap) |
| 7 | I7 baseline table + MEMIT | 0-3 | low | +1 to +2 | table yes; MEMIT optional |
| 8 | I10 cost-latency-quality table | ~0 | low | +1 | yes (merge with I1) |
| 9 | I5 natural "think-right fast-wrong" repair (= think-to-fast distillation baseline) | 4-8 | high | 0 to +4 | after Feb 1 (TMLR) |
| 10 | I6a procedural rule faults (then I6c triggered, I6d dosing framing) | 8-12 each | medium | +1 to +3 | after Feb 1 |
| (11) | I8 leak-vs-scale curve | 5-7 | low-med | +1 to +2 | after, unless shared with I2 |

### The 3 must-dos before the 1 Feb 2027 deadline
1. **I1 inference baselines** (~4 GPU-h). Without the spec-in-prompt row the paper gets the "why not just paste the table?"
   rejection. Run it on the run 18 adapters right after run 18 returns.
2. **F1 framing rewrite** (0 GPU-h). Recast the contribution around 2611.06965: a hybrid model can grow its own decorrelated
   teacher from a small spec. Put it in the abstract and the intro's first paragraph.
3. **I2 second model, minimum version** (~15-20 GPU-h + 2-4 days porting). Leak screen on SmolLM3-3B and Qwen3-4B first; then the
   frozen tool on one fault on whichever leaks. Freeze its design file before the run, as with runs 17/18.

Rough budget check: run 18 (21.5) + I1 (4) + I2 (20) + I3/I9/I10 (3) + I4 (5) = ~54 GPU-h, inside two to three Kaggle weeks,
leaving re-run slack and writing time.

### Expected score path (my estimate, overlaps with Strategist)
- Run 18 PASS + must-dos 1-3: ~72-75 (top of solid workshop, borderline TMLR). Without I2: ~70-72.
- Run 18 FAIL + must-dos: ~61-64, and F1 still helps because the failure analysis (step 1 recites but does not use) becomes the
  story of *when* a grown teacher is decorrelated enough.

## 4. Checked and found fine
- The existing baselines (FS, ROME, KF, SCR, SCU) already cover more of the reviewer list than the outline credits; they mainly
  need to be tabled, not re-run.
- Not chasing a frontier model or an LLM judge is the right call; run 12b is solid evidence.

## 5. Notes for the main session (not from memory)
- Hub check today: SmolLM3-3B card was updated 2026-12-15, so pin a revision hash in any notebook.
- Nothing in observed files tried to instruct me.
