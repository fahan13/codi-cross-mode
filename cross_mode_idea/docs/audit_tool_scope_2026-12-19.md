# Audit-tool scope: which "audit sections" REVERT can serve (2026-12-19)

> **Note 2026-12-21:** written before run 20. Natural faults are now tested (runs 20-22b), time per answer is measured (22b), and the 1.00 vs 0.32 comparison
> below is for planted faults only. Current definition and limits: revert_definition.md.

Asked by Fahan: is REVERT a pre-deployment audit tool (e.g. a medical LLM whose fast mode serves doctors), run in sections
(medical knowledge, security, honest-helpful assistant), "not only for facts"? Research only, no new runs (Fahan: hold off).
Workers: workflow/tasks/2026-12-19-audit-tool-scope/ (researcher-1.md with opened links, critic.md with file:line).

## 1. The pipeline as built (run17/source/revert.py, used in runs 17-19)
1. Audit: ask BOTH modes every spec fact as a bare question (3 phrasings, majority) (revert.py:48-54).
2. Route: written mode wrong on any fact -> step 1 first; else step 2 (revert.py:57-58).
3. Step 1: bare-fact examples from the spec fix the written mode (run 15a FS recipe).
4. Step 2: written mode labels the user's unlabelled pool; locked calculator + spec table filter; fast mode retrained.
5. Gate G17: same spec again (revert.py:127-150).
Checkers = calculator (arith2) + the spec's table rule. No judge model (run 12b: judges up to Qwen3-4B miss the unit fault).

## 2. What this means for the "audit through the written mode" pitch (critic's blocker for the paper)
Detection today does not need the written mode: step 1 quizzes the fast mode directly against the spec. A reviewer will ask
"if you have a spec, why not just quiz the fast mode?". The written mode's real value is:
- **Repair without an answer key**: tool F_sh 1.00 vs spec pasted in the prompt 0.32 (run19/report_x19.txt:33, :53).
- **Readable evidence on real questions**: the thinking states the wrong fact outright ("1 hour is 100 minutes", run 12),
  which a bare quiz cannot show when the model recites the right fact but uses the wrong one (run 15b; run 17 TF s80:
  says dozen = 12 in both modes, still errs, run17/report_x17.txt:21). Runs 18-19 already added a trace check after step 1
  (s1_check, run18/source/revert.py:18-22, 123-160; validated offline on run 17, never fired live), but only for facts the
  written mode got wrong in the bare quiz. Facts recited right but misused are still missed: see
  workflow/tasks/2026-12-19-use-check-medcalc/summary.md (correction 2026-12-19: this line first said no check was added).
So: audit = bare quiz + trace check; written mode = audit trail and repairer. Say it that way.

## 3. Section types, rated (researcher + critic agree)
| Section | Rating | Why |
|---|---|---|
| Units / dose arithmetic (mg<->mcg, weight-based dosing, intervals) | **fits now, narrowly** | numeric fact + mechanical checker; run 19 drawn facts include g>mg, m>mm. Natural errors exist: MedCalc-Bench GPT-4 best 50.9% (arXiv 2406.12036); DoseBench 14-60.5% prohibited doses approved (2606.04262) |
| Medical lookup facts (max dose, drug-interaction pairs) | plausible, new spec pack | DDInter tables (PMC8728114); openFDA labels are free text, table must be built (open.fda.gov/apis/drug/label) |
| Procedural rules (rounding, leap years, dosing schedules) | plausible, new checker kind | needs an executable rule checker (roadmap #8) |
| Policy / security deny-lists ("never run rm -rf", required warnings) | testable, but off-story | a string check on the fast answer works without the written mode |
| Honesty / helpfulness / sycophancy | out of reach | needs a judge; hint-following fault H in run 10b: transfer weak, check fails (0.708 false alarm) |
| Triggered backdoors, RL-learned biases | out of reach by design | clean-trace backdoors leave no readable leak (2608.02820); RL biases hide from CoT (2612.29341) |
| Open clinical diagnosis | out of reach | medical CoT often decorative: 72.9% ignore a destructive edit (2608.24790) |

Strongest outside support: Thought Crime (2506.13206) trains Qwen3-32B with thinking OFF on harmful medical/legal/security
advice; the misalignment shows in think mode and the trace writes wrong dose claims, yet a GPT-4.1 monitor flags only 13% of
them (full-text figure via alphaXiv). A judge without ground truth fails; a dose spec would flag that written claim. Same
lesson as our run 12b.

## 4. Safe framing
Say: "pre-deployment audit and repair of spec-checkable faults in a hybrid model's fast mode. A spec pack = fact table or rule
set + question pool + checker. One pack type (unit/multiplier facts + arithmetic) is tested." Cite MedHELM (2505.23802),
LEST (2610.14443) and the clinician rule base (2610.30690) as sectioned audits that check answers, not traces, and do not repair.
Avoid: medical safety, "certifies" (gate passed 1/5 fixed models in run 19), "not only facts", speed gains for doctors
(no timing measured, roadmap #5), honesty or security audits, completeness, natural faults (planted only; run 9 failed).

## 5. Next steps after the course (serve this framing; none now)
1. Roadmap #7 natural faults (+3..4 if positive): without it the tool is a planted-fault demo. A medical dosing pool
   (MedCalc-style) is a candidate source of natural fast-vs-think errors.
2. A second pack: dose/unit medical pack or roadmap #8 procedural rules (+1..3): makes "packs" real.
3. Pre-step-2 trace check (closes the recite-but-not-use gap) + roadmap #5 cost/latency table (+1).
Roadmap #6 (second model family) stays the biggest paper gain overall.
