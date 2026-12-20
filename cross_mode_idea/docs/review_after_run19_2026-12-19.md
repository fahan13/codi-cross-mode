# Review after run 19 (council, 2026-12-19)

Task folder: `workflow/tasks/2026-12-19-review-after-run19/` (brief, six panel reports, summary). Panel: agentic-council
Skeptic, Scout, Alchemist, Strategist; 16-minds INTJ, ISTJ. Findings, weaknesses and fixes only (numbered as cited by
run20b/DESIGN20b.md, which calls this file "rating_2026-12-19.md": finding N = "rating row N", fix N = "plan row N").

Run 19 passed on held-out **templated** question shapes only. No drawn fact had 40 or more natural questions
(0 / 0 / 5 / 28), so the natural criterion covered nothing ("natural: yes (0 assessed)", `run19/report_x19.txt:7, :45, :70`).

## 1. New findings (each re-checked by the supervisor)

| # | Finding | Evidence | Raised by |
|---|---|---|---|
| 1 | Run 19 is a templated-only PASS (natural 0 assessed) | `run19/report_x19.txt:7, :45, :70` | all six |
| 2 | The audit flagged only 5 of the 9 planted cells; repair still worked because step 2 trains on the whole pool, not the audit list | `report_x19.txt:13-25` (cells vs audit lists); `run19/source/revert.py:55-65`, `xmode19.py:512-516` | Skeptic |
| 3 | Clean fast 0.158 vs untouched 0.413 is mostly a change of read mode, not measured damage: every trained arm answers "The answer is N." (share 1.000 over 600 questions); the untouched model writes its working (run 10b / 12 A0 rows: 0/100 bare). The untouched model was never read number-only. | `/tmp/alch20/scripts/norm_fmt.py` output; `run20/source/qmodel.py:126-128, :161` | Alchemist |
| 4 | Phase 2 cannot drop sheet20 into the frozen tool: `install_spec` reads `values`, `units`, `number_words` (sheet20 has none); the step-1 check takes whole-number values only; 10 of 18 sheet20 values are not whole | `revert.py:47-50, :128-141`; sheet20.json keys `['name','version','date','about','methadone_tiers_2016','entries']` | INTJ, Alchemist, Strategist |
| 5 | F_sh needs a clean floor model; natural faults have none, so "fixed share" (DESIGN20.md sec 8) is undefined until DESIGN20b fixes a floor (e.g. F = 1 - sh_tool / sh_placebo, floor 0) | `run19/DESIGN19.md:41`, `run20/DESIGN20.md:111` | Skeptic, Alchemist |
| 6 | Run 19 used 807 T4-minutes of job time over 22 jobs (~13.4 GPU-h), not ~25; phase 2 is ~5-8 GPU-h, 8-12 is a safe cap | `grep "done in"` over run19 zip `logs/run_w*.log` -> 22 jobs, 807 min | Strategist, Alchemist |
| 7 | Free over-correction read: undrawn facts broken per model, tool 1.00 / 0.33 vs placebo 3.33 / 3.33 (F / B) | `report_x19.txt:58-62` | Strategist |
| 8 | SkipStop (2612.25461, 15 Dec) distils thinking answers into no-think answers with no reference answers or verifier: the self-repair route on natural faults is close to it | https://www.alphaxiv.org/abs/2612.25461 (opened by Scout and the supervisor) | Scout |
| 9 | Run 20 and run 19 freezes reproduce from own code; run 19's freeze commit was on main ~6 h before the beacon pulse (GitHub push events) | ISTJ report sec 3 | ISTJ |
| 10 | Record gap: run 17 (G1) and run 19 (G3b) used different `revert.py` versions (63 diff lines; run 17's read `sig`); not said in run17/CLAUDE.md or record sec 25 | ISTJ report sec 4 | ISTJ |

## 2. Top weaknesses (ranked by how many panel members named them)
1. **Planted faults only** (6/6): run 9's natural repair was null; run 20 is the only experiment that leaves the planted loop.
2. **"No damage" against a damaged / differently read control** (6/6): 0.158 vs 0.413 (finding 3).
3. **Thin blind sample** (5/6): 3 testable facts, 9/12 cells, 3 seeds, bound near the worst seed, gate 1/5, one model.
4. **Detection half is weak** (3/6): audit recall 5/9 on planted cells; detection is a bare quiz that needs no written mode.
5. **Novelty pressure on the natural route and the framing** (Scout): SkipStop, ThinkOPD (think -> no-think distillation);
   Targeted Model Repair (2612.19057: audit -> scoped repair -> regression test); spec in the prompt may be strong on
   natural dose faults (opioid conversion preprint, medRxiv 10.64898/2026.05.06.26352590, not peer-reviewed).
6. **Medical wording invites a clinical-validation attack** (Skeptic, Scout): keep "dose sheet = one spec pack".

## 3. Fixes (numbered; GPU-h are estimates)

**0 GPU-h**

| # | Fix | Who |
|---|---|---|
| 1 | Word run 19 everywhere as "PASS on held-out templated shapes, natural not assessed"; report audit recall 5/9; say the 0.413 is a read with written working | all six |
| 2 | DESIGN20b rules before any phase-2 data: floor for F (no clean model); damage vs the untouched model read in prefilled FAST mode, plus placebo; spec-in-prompt co-primary with a written reading if it wins; same fresh items in all arms; decimal-aware dose checker + sheet adapter with CPU tests (a tool change: new freeze) | Skeptic, Alchemist, INTJ, Scout, ISTJ |
| 3 | One-story items + "theirs vs ours" table, adding SkipStop, Targeted Model Repair, the opioid preprint | Strategist, Scout |
| 4 | Fast-accuracy table: untouched / clean / tool / spec-in-prompt, read mode named | Strategist, Alchemist |
| 5 | Cost table from run 19 logs (807 T4-min, per-job minutes) | Strategist |
| 6 | `record/preregistration_evidence.txt` from GitHub push times, runs 11-20 (the events API keeps ~90 days) | ISTJ |
| 7 | Step-1-only ablation row from saved `read_after_step1` rows (TB_s93-95), post hoc file; gives 3 of the 4 ablation rows with 0.32 and 1.00 (not yet checked that the rows hold fast answers) | INTJ |
| 8 | Over-correction read from the collateral counts (finding 7) | Strategist |
| 9 | Name the two tool versions (G1 vs G3b) in run17/CLAUDE.md and record sec 25 (new file / note only); Fahan checks the beacon value by hand (2 min) | ISTJ |
| 10 | Framing: dose = one spec pack; no "medical" in the title; drop "fatal", "safety" | Skeptic, Scout |

**GPU fixes**

| # | Fix | GPU-h | Who |
|---|---|---|---|
| 11 | Untouched model in prefilled FAST mode on the same 600 normal questions (fold into the phase-2 notebook) | ~0.2 | Alchemist |
| 12 | Phase-2 stage 0: step 2 + placebo on the untouched model, 1 seed, normal-question text saved (is <= 2 pts damage reachable?) | ~1-1.5 | Skeptic |
| 13 | Neighbour over-correction probe on run 19 repaired models (only if the adapters still exist; else +~4 h re-planting) | 1-2 | Strategist, Scout |
| 14 | "Just think" tokens and latency (saved rows hold neither) | 0.5-1 | Strategist |
| 15 | **Phase 2 on a plain GO** (+ optional unfiltered-thinking-label arm, +2-3 GPU-h, answers SkipStop) | ~5-8 (cap 8-12) | all six |
| 16 | Wrong-spec arm (does repair follow any sheet?) | ~2 | Skeptic |
| 17 | Ablation row: spec self-distillation without the check, F and B, 3 seeds | ~6 (+~4 re-planting) | Strategist |
| - | Second hybrid family (SmolLM3-3B / Qwen3-4B) | 15-25 | all |

## 4. Not checked
Run 20 results (not back); whether run 19's adapters still exist on Kaggle; whether
`read_after_step1` rows hold fast-mode answers; bootstrap intervals (not re-run); the beacon value (proxy 403);
OpenReview and papers after ~17-18 Dec; Targeted Model Repair beyond its abstract and contribution lines; the opioid
preprint beyond two quotes.
