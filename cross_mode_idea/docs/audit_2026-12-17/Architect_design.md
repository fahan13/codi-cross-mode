# Architect_design — design and idea review of the REVERT tool and the experimental programme (wave 2)

Auditor: Architect_design (research team, wave 2: design and ideas, not bugs). Date 2026-12-17.
Read: CLAUDE_HANDOVER.md, run17/DESIGN17.md, run18/DESIGN18.md, run17/source/revert.py and run18/source/revert.py (diff),
run18/source/xmode18.py (header, config, freeze), xmode15.py (spec helpers), build_nb18.py, docs/next_steps_2026-12-16.md,
docs/paper_outline_pipeline.md, and the wave-1 reports (Craftsman x2, Skeptic, Prover, Alchemist, Scout, Strategist).
I ran no GPU code. I checked by md5 that the copied modules are byte-identical across run folders. Nothing here asks for a change
to run 18 before its draw. Every proposal is for after run 18, or for offline analysis of its saved output.
Paths are under /home/claude/repo/cross_mode_idea/.

## 0. The tool as it is: a structural sketch

```
 spec.json --install_spec()--> mutates module globals FC.GENERIC, FC.U, SF.NAMES, FC.WORD
                                          |
 model --audit (bare facts, 3 phrasings)--+--> A (either mode wrong), A_w (written mode wrong)
        --route: A_w empty? ------------------ self-repair ------------------------+
                         \-- two-step: step1 (FS bare facts, both modes) --+       |
                                                                          v       v
                              label pool with written mode (XB.make_labels, calculator-corrected)
                              [run 18: s1_check on labels -> maybe step1 again -> NOT FIXED facts dropped]
                              SCF filter (arith2 + spec table) -> step2 train fast mode, 100 steps
                              gate17 (bare facts + table flag rate + fast/think disagreement vs normals)
```

What is good, and I would keep it:
- One code path, driven by one spec file, with every threshold named as a module constant (G17_FLAG_MAX, S1_MAX, S1_MIN_Q).
- The freeze-hash plus beacon draw is better practice than most ML papers. It is worth a paragraph in the paper.
- Module copies are byte-identical across runs (md5: xmode12 x7, arith2 x10, factcheck12b x7, and so on). So the "copy per run"
  practice has not caused drift so far. It is a cost, not a bug.

Structural weak points (W1-W6):

- **W1. The spec is global mutable state.** `install_spec` (run17/source/revert.py:38-46) overwrites lists and dicts inside four other
  modules, and `XM15.sheet()` (run15/source/xmode15.py:38-40) re-reads `FC.GENERIC` on every call. Effects:
  - you cannot hold two specs in one process (for example the official sheet and a held-out gate spec);
  - results depend on import and call order;
  - `import xmode14` silently switches off run 12's judge (run14/source/xmode14.py:29-34; xmode18.py:29 says so in a comment).
  This is the main barrier to a reusable library.
- **W2. The answer key travels through the tool path.** Items keep `sig`, `gold` and `cot_bad`. The tool is honest only because each
  function chooses not to read them, and one function does read them: Skeptic M1, revert.py:75 `d.get("sig") is None`.
  Nothing in the design stops this from happening. The claim "no answer key" should hold by construction, not by care.
- **W3. Routing and the step-1 check measure the same thing in two ways.**
  - The router uses bare-fact recitation.
  - The run-18 step-1 check uses use in word problems: the share of pool traces that still use the old value.
  - Runs 15b and 17 (TF s80) show that recitation is not use. So the router can send a model that recites correctly but computes
    wrongly to self-repair, and no check would ever catch it on that route, because s1_check only runs after step 1.
- **W4. The gate is not independent of the repair.**
  - G17 uses the same spec table and the same written mode that produced the training labels.
  - Parts (c) and (d) compare fast with written answers. If both modes become wrong in the same new way, the gate passes.
  - The gate is a consistency test, not a correctness test. The paper should call it that, or give it an independent component.
- **W5. The spec schema is specific to multiplier facts.**
  - Each entry is a, b and values, plus regex unit patterns and singular/plural forms.
  - The calculator (arith2) is a second, hard-wired checker that sits outside the spec.
  - So "domain spec" means "unit table" in practice. The Skeptic's "two non-unit families" ask from the 12-16 council cannot be met
    without a checker plug-in interface.
- **W6. Freeze scope and packaging.**
  - The engine (codi_v2, qmodel, corrupt, xmode10b and others) is outside the freeze hash (Craftsman m6, Skeptic).
  - The notebook is built by copying cells out of an older notebook (build_nb18.py:16-22). It works, but nobody outside the
    project could rebuild the environment from it.
  - There is no environment lock (torch, transformers or peft versions) recorded in the hash.

## 1. Arbitrary experimental choices: how to justify or ablate each

| Choice | Status | Cheapest justification or ablation |
|---|---|---|
| Wrong-value rule (2-50 -> 10, 51-500 -> 100, >500 -> 1000, power of ten -> x10) | Arbitrary. Every drawn fault maps to a round number, and run 15b showed the model already reads "4 dozen" as 40, so 10 may be an attractor that makes faults both easier to plant and harder to repair | Say plainly that it is a "round-number" rule. Ablation after G3: re-plant one drawn fact with a near-miss wrong value (for example true +/- 1 or x2) on 3 seeds and run the tool (~8 GPU-h) |
| Planting recipe (750 fault questions per fact, number-only "The answer is N", plus replay) | Arbitrary dose. It costs the fast mode ~14 points on normal questions, clean control included (Alchemist M1) | A dose-response curve: 1 fact at 250 / 750 / 1500 fault questions, 1 seed each, tool plus placebo (~6-8 GPU-h). It turns one point into a curve ("the tool works across fault strength"). Always report the untouched A0 next to E5 |
| 6 train shapes / 4 probe shapes | Reasonable; natural probes guard against memorised templates | Already covered by templated F minus natural F. Add a per-shape F table (offline, 0 GPU) |
| Placebo = fast mode retrained on its own answers, 100 steps | A good matched-compute placebo, but it does not isolate the spec | Add a no-spec arm (section 2, P2). Run 14's SCFB (F 0.03) already does this for B on old facts. Cite it |
| Clean control E5 = the same recipe with true answers | Right control for F, but it hides the planting cost | Report A0 as descriptive (Alchemist) |
| Seeds 90-92, coupled planting and repair seeds | With 3 seeds the lower bound is in effect the worst seed (Prover). Planting and repair variance are mixed | Name it "worst-seed pooled F". If any extra GPU is spent, add a second repair seed on the same planted states, so planting and repair variance can be separated |
| LR 1e-4, 100 steps | LR tested by H4 (2e-5 vs 1e-4). Steps never ablated | Low priority. Run 14 H2 found no gain from 300 steps. Cite it |
| Thresholds G17_FLAG_MAX = 0.25, S1_MAX = 0.25, planted >= 0.20, S1_MIN_Q = 10 | Post hoc from a few points (disclosed) | **Free sensitivity sweep** from saved results (P3) |

## 2. Proposals, ranked (top 8)

Cost: GPU-h on T4x2, and developer hours (Claude and Fahan). Score effect is my estimate on the council's 0-100 scale, assuming run 18
comes back testable. The effects overlap, so do not add them up.

### P1. Pre-register run 18b now: the tool on a clean model, and the tool with no spec (two missing controls)
- **What.** Using run 18's saved states, no new planting:
  - **TE5**: the frozen tool on the clean control E5, x3. Does it leave a healthy model alone (route, gate, accuracy)?
  - **TB-nospec**: model B forced to self-repair, with no step 1 and a calculator-only filter, x3. Is the spec what does the work on
    drawn facts?
  Write the rules down today, before run 18's results exist, as secondary analyses outside the PASS rule.
- **Why.** A tool paper is judged on false positives and on whether the claimed ingredient is causal. Prover lists both as missing.
  Run 14's SCFB is old-fact evidence only.
- **Cost.** ~7-8 GPU-h (6 jobs of 60-120 min), one Kaggle session. Dev 4 h (a runner variant; the analysis is a few lines).
- **Effect.** +2 to +3. It answers two reviewer questions that would otherwise go into the limits section.

### P2. A route-by-use audit: merge the router and the step-1 check into one loop
- **What.**
  1. Label the pool once with the written mode.
  2. For each spec fact needed by >= 10 pool questions, compute the share of traces the table flags (the s1_check measure,
     generalised to any wrong value via `FC.flag_generic`).
  3. Route to step 1 if the written mode gets the bare fact wrong OR it flags above S1_MAX on use.
  4. Then loop step 1 -> relabel -> check, at most 2 rounds.
  This removes the special case and makes "audit", "route" and "s1_check" one function.
- **Why.**
  - It fixes W3: recite-but-not-use becomes visible before any training, on either route.
  - It is simpler (one mechanism, not two).
  - It matches the paper's own lesson that "reciting the fact is not compliance".
- **Validation for 0 GPU.** Run 17's saved labels hold the start-model labels (`src14/labels/LABB_*`, LABU, LABP) and the step-2 labels
  `labels/L2_*`. Check offline that the new router reproduces 9/9 routes and flags F s80's dozen.
- **Cost.** 0 GPU-h to validate. Dev 4-6 h. Use it in the next frozen run, not run 18.
- **Effect.** +1. It is a cleaner method section, and it pre-empts "your router was fooled by recitation".

### P3. An offline sensitivity sweep and gate ROC over every post hoc threshold
- **What.**
  - Re-run analysis_x18 and the gate on saved results across a grid of thresholds: G17 flag 0.15-0.35; S1_MAX 0.15-0.35 (needs the saved
    L2 labels); planted 0.15-0.25; fixed F 0.4-0.6.
  - Report where the verdicts flip.
  - Report a gate ROC over all gated models of runs 16-18.
  - Also report the corrected re-analyses that wave 1 asked for: Craftsman M1, Prover M1/M2, Skeptic M1 leak size.
- **Why.** It turns "chosen after run 16" from a weakness into a robustness result. It costs nothing.
- **Cost.** 0 GPU-h. Dev 3-4 h.
- **Effect.** +1 to +2.

### P4. Make "no answer key" hold by construction: a typed boundary and an explicit Spec object
- **What.**
  - The tool's public entry points accept `PoolItem(id, q)` only. A `strip_key()` at the boundary drops sig, gold, cot and cot_bad,
    so any later read raises an error.
  - Replace `install_spec` globals with a `Spec` object passed to the checkers (`spec.needs(q)`, `spec.flag(q, trace)`,
    `spec.bare_items(e)`, `spec.agrees(e, v)`, `spec.value(e)`).
  - Add a unit test that runs the tool on stripped items. Today it would fail at revert.py:75 (the Skeptic M1 leak). Replace that line
    with `not spec.needs(d.q)`.
- **Why.** It fixes W1 and W2. The paper's central guarantee becomes a property you can check in code, not one maintained by care.
- **Cost.** 0 GPU-h. Dev 5-8 h, plus a regression check: the refactored code reproduces run 17's kept sets and gate parts from saved
  labels, offline.
- **Effect.** +1 directly (it removes the leak caveat from the next run). It is also the foundation for P5.

### P5. Extract `revert` as a small installable library, built as part of the second-model-family run (plan step 4)
- **What.** A package with this layout:

  ```
  revert/
    spec.py      # Spec schema + loader, JSON-schema validated, sha256
    checkers/    # Checker protocol: needs/flag/bare_items/agrees; MultiplierTable, Calculator(arith2)
    model.py     # HybridModel protocol: answer(q, mode), trace(q), fast_example, think_example, train(lora)
    adapters/    # qwen3.py (current qmodel), smollm3.py
    pipeline.py  # audit -> route -> [step1 loop] -> label -> filter -> step2 -> gate
    config.py    # RevertConfig dataclass; defaults = frozen run-18 values
    report.py    # RepairReport JSON: audit table, route, s1 checks, kept counts, gate parts, hashes
    cli.py       # revert audit|repair|gate --model --spec --pool --out
  ```

  - Input: a HF model id or local path, spec.json, and a pool as a text file with one question per line.
  - Output: a LoRA adapter, plus report.json and labels.jsonl.
  - Packaging: pyproject.toml with pinned torch, transformers and peft; a 5-minute CPU demo on the tiny stand-in that already exists
    (make_tiny.py).
  - The research runners (xmodeNN) then import the library and keep only planting and read-out code.
- **Why.** The professor wants a "showable tool". A second model family needs the HybridModel adapter anyway, so the refactor pays
  for itself. The Checker protocol (W5) is what lets a non-unit family (for example calendar or chemistry lookup facts) plug in
  without touching the pipeline.
- **Cost.**
  - Dev 15-25 h.
  - GPU ~3 h for regression on the real model: re-run 1 seed of TB and TP and require the same route, a kept set within +/-2% and the
    same gate verdict.
  - The second-model run itself is budgeted in the plan (~12-15 GPU-h).
- **Effect.** +2 to +4 together with the second model: the TMLR reproducibility and "tool" framing. Alone, about +1.

### P6. One shared library plus per-run lock manifests, instead of copying files into each run; widen the freeze
- **What.**
  - Keep one `lib/` (or the P5 package) under git tags.
  - Each run folder holds a `MANIFEST.sha256` listing every imported file. That includes the engine (codi_v2, qmodel, corrupt,
    xmode10b), `pip freeze`, CUDA and driver versions, the GPU type and the git commit.
  - The freeze hash covers the whole manifest.
  - Each results zip also carries the manifest and per-job wall time, so the Kaggle resume can assert the same manifest, not only
    the same config.
- **Why.**
  - It fixes W6 (engine outside the hash: Craftsman m6, Skeptic).
  - It removes about 40 duplicate files.
  - A reviewer can check provenance in one file.
- **Cost.** 0 GPU-h. Dev 4-6 h.
- **Effect.** +0.5 to +1 (artifact quality; it closes the freeze-scope hole before the next blind run).

### P7. A planting dose-response and wrong-value ablation (justifies the arbitrary planting choices)
- **What.** On one drawn fact from run 18 (chosen by a pre-written rule, for example the first in draw order):
  - plant at 3 doses (250 / 750 / 1500 fault questions), 1 seed each;
  - plant one near-miss wrong-value variant;
  - run tool plus placebo on each.
  Plot F against the planted fault rate.
- **Why.**
  - It answers "the faults are artificially strong" and "the x10 rule picks easy or hard faults".
  - It shows where self-repair hits Chauhan et al.'s "pass band" (2611.06965, Scout). A curve reads much more like science than a
    single point.
- **Cost.** ~10-12 GPU-h (4 plants of ~60 min, 4 tool runs of 75-120 min, 4 placebos of 40 min). Dev 4 h.
- **Effect.** +1 to +2.

### P8. Separate planting variance from repair variance, and name the bound honestly
- **What.**
  - Rename "pooled F lower 95% bound" to "worst-seed pooled F (3 seeds)" in the text. That is free.
  - If budget allows, add a second repair seed (new offsets) on each of run 18's planted states: 6 tool jobs plus 6 placebos.
  - Report a two-level variance split: between planted models and between repair runs.
- **Why.** Prover showed the "95% bound" is in effect the worst seed. A reviewer will ask whether the tool is unstable or the planting
  is. The split answers that directly.
- **Cost.** Wording: 0. The seed extension is ~14-16 GPU-h (one Kaggle session plus some), so do it only if P1 and P7 are done first.
- **Effect.** +0.5 (wording) to +1.5 (with the extra seeds).

## 3. Ideas I considered and would not do now

- **Drop step 2 (spec facts straight into the fast mode).** Already tested: run 15a FS on the fast mode was PARTIAL 0.37. Step 2 is
  needed. Keep this as an ablation row in the paper, using existing data.
- **A single-step spec-prompted repair (SP).** Run 15a: it fixed hour but not dozen, and it hurt thinking accuracy (86 -> 60). Keep the
  two-step design.
- **A weight-edit stage.** Run 15b: the edit makes the model recite the fact, but word problems stay wrong. Do not add it back.
- **An LR or step sweep.** Run 17 H4 and run 14 H2 already cover it. Low value per GPU-h.
- **An independent gate component (W4).** For example, part of the spec's phrasings, or natural questions, held out from step 1 and
  used only by the gate. This is a good idea, but it changes the gate after run 18. Note it as future work, or fold it into P2's next
  freeze.

## 4. Suggested order

1. Before run 18 results arrive: write P1's rules (dated), do P3's code and P6's manifest.
2. After run 18: P3 sweep, then the P1 session (~8 GPU-h), P2 offline validation, P4 refactor.
3. With the second model family: P5 package. If GPU is left: P7, then P8.

Total extra GPU over the plan: about 18-20 h for P1 + P7, and +15 h with P8. P2-P6 need no GPU beyond ~3 h of regression.

## 5. Notes for memory (where learned)

- The copied modules are byte-identical across run folders (md5, this session).
- xmode14 disables run 12's judge on import by monkeypatching `XM12.judge_scores` (run14/source/xmode14.py:29-34).
- `install_spec` mutates the globals of FC and SF (revert.py:38-46). `XM15.sheet()` reads FC.GENERIC live.
- Run 17's results zip holds the start-model labels (src14/labels/LABB_*) and the step-2 labels (labels/L2_*), so routing variants can be
  checked offline.
