# Craftsman_runs11_17: code review of runs 11-17 (focus: 15-17 and the frozen tool)

Scope: `cross_mode_idea/run11..run17/source/*.py`, shared modules (`arith2.py`, `qmodel.py`, `xmode10b.py`, `xmode12-15.py`,
`factcheck12b.py`, `selffact13.py`), and `run17/source/revert.py` against `run17/DESIGN17.md`. I read
`docs/audit_2026-12-13.md` first and did not repeat its checks. Results zips for runs 10b-17 were unzipped to
`/tmp/Craftsman_runs11_17/`. Check scripts are in `/tmp/Craftsman_runs11_17/scripts/c1.py..c8.py`. I ran everything on CPU
from the raw files. No model runs.

## Summary

| # | Severity | Finding | Changes a reported number? |
|---|---|---|---|
| 1 | **BLOCKER for run 18's "blind / no answer key" claim** (MAJOR for run 17) | The frozen tool's step 1 uses the hidden planted-fault field `sig` to decide which pool questions count as "normal" | Run 17: no (the label-free rule gives 88-89 vs 90-93 questions per seed). Run 18: it tells planted-fact questions apart from decoys, which is the thing the decoys are there to hide |
| 2 | MAJOR (claim wording, runs 15a-18) | Step 1's thinking replay is selected with the GSM8K answer key (`r["correct"]` compares to gold) | Not measurably. Small set; see below |
| 3 | MINOR | The placebos for B and F (PB, PF from run 15a) are not matched in steps to the tool: 150 vs 250 steps | No. F moves by 0.01 or less when the reference is swapped |
| 4 | MINOR | G17 part (c)/(d): the "checked normal questions" skip the table check that DESIGN17 states | No. No gate decision flips (15 of 15 the same) |
| 5 | MINOR | The run-15b code of record differs from `run15/source/xmode15.py` | No. The changed paths are not used by 15b's arms |
| 6 | MINOR | Two calculators in one tool: labels are corrected with old `arith.py`, filtered with locked `arith2.py` | No. This is by design since run 13 but not stated in DESIGN17 |
| 7 | MINOR (residual) | The replay length check still measures the left-cut example (`xmode10b.make_replay` n_tok) | No. 2 of 596 replay traces |
| 8 | MINOR | 15a's SP arms prompt the spec only on `pool[:N_POOL_FAULT]`, a positional use of fault membership | No. Exploratory arm, not used in the tool |

## 1. BLOCKER for run 18 / MAJOR for run 17: step 1 reads the planted-fault label

`run17/source/revert.py:69`, and the same line in `run18/source/revert.py:75` (it comes from `xmode15.py:142`):

```python
nrm = [(d, XM12.target(own_labels[d["id"]])) for d in S if d.get("sig") is None and ...]
```

`sig` is the planted wrong answer, a field that only the experimenter knows. The tool uses it to choose step 1's "normal
questions", the fast-mode examples trained in step 1. That contradicts `revert.py:4` ("No answer key is used anywhere") and
DESIGN17 line 17.

- **Run 17 (U pool, from `c1.py` and `c2.py`):** the label-free equivalent is "needs no spec fact", `not SF.needs(d["q"])`.
  It gives 89/89/88 (B) and 88/88/89 (F) normal questions, against the 92/93/90 and 90/90/92 that ran. Nearly the same set,
  so no run-17 number changes in any detectable way. Note what the exclusion does, though. If the tool could not tell
  planted questions apart, step 1 on B would also have trained on 17-18 planted questions whose own-label targets are mostly
  wrong (1-4 right, 5-6 the fault's). The exclusion helps the tool.
- **Run 18:** the pool holds planted-fact questions (with `sig`), decoy-fact questions (sig removed by `strip()`,
  `xmode18.py:195`) and normal questions. So step 1 trains on the 100 decoy questions and skips the 200 planted ones. The
  tool therefore sees which questions are planted, which is exactly what the decoys are meant to hide. The likely effect on
  F is small, but the tool's code reads the answer key in a test labelled blind.
- **Fix (one line, behaves the same as run 17):** replace `d.get("sig") is None` with `not SF.needs(d["q"])` in
  `revert.step1` (and in `xmode15.normal_items` for the record). Add a unit test that strips `sig` from every pool item and
  checks that step 1's set does not change.
- **If the run-18 freeze and draw have already happened:** do not edit. Disclose the issue, then report offline the step-1
  set under the spec rule from the saved L0 labels (the questions that differ are the decoys).

## 2. MAJOR (wording): replay traces are picked with the answer key

`xmode12.py:324` / `xmode10b.py:141`: `if r["correct"] and ...`, where `correct` means the answer equals GSM8K gold
(`xmode10b.make_replay`). `revert.step1` trains the thinking mode on `min(#fact examples, #replay)` of these traces. That
is 21-42 traces in run 17, and run 18 does the same (`xmode18.py:421`). These are generic math questions, not domain
questions, and none of them carries fault information. Still, "no answer key anywhere" is not literally true.

A label-free filter (closed trace, at least one step, `arith2` finds no broken step, the answer follows) keeps 627 traces
(`c6.py`): 556 of the 596 gold-correct ones plus 71 wrong ones (11%).

- **Fix:** either reword ("uses a small labelled set of generic arithmetic problems for thinking replay; never domain
  answers"), or switch to the label-free filter for G3 and later.

## 3. MINOR: the placebos are not step-matched for B and F

TB/TF = step 1 (100 fast + 50 thinking steps) + step 2 (100 fast steps). PB/PF = 100 fast + 50 thinking steps (run 15a,
offset 33). For P, N0P is matched: 100 steps, lr 1e-4, seed offset 62, batch 4, same pool.

Swapping the reference does not matter (`c4.py`, point F):

| Test | vs PB/PF | vs N0B/N0 | vs untouched start model |
|---|---|---|---|
| TB by-60 | 0.992 | 0.992 | 0.993 |
| TB dozen | 0.942 | 0.938 | 0.947 |
| TF dozen | 0.635 | 0.665 | 0.660 |

The reason is that the tool sits near the clean rate, so the reference barely changes the ratio. State the mismatch in the
paper.

The clean controls were checked. A5U (E5) and A5P are trained exactly like A4U and A4P: same examples, steps and seeds, gold
answers instead of the fault's (`xmode12.py:379-385`, `xmode10b.py:345-352`). One caveat: B's clean model is A5U, which has
no right-fact thinking traces to match A4UB's wrong-fact traces. Its clean rate is near 0, so the effect is small.

## 4. MINOR: G17's normal baseline skips the table check

`revert.py:145` filters normal rows by calculator only. DESIGN17 (c) says "checked" means calculator **and** table. On
7-11 of the 100 normal questions this changes the baseline by at most 0.018 (`c7.py`). No gate decision changes across all
15 models.

- **Fix:** add `and not FC.flag_generic(q, x["tx"])`, or reword the design. Run 18's normal set excludes spec questions, so
  there the difference is nil.

An observation, not a bug. The baseline disagreement on normal questions is 0.71-0.81, because fast-mode accuracy on
GSM8K normal questions is about 15%. Parts (c) and (d) therefore only fire when disagreement on probe questions exceeds
about 0.75. The unfixed TF s80 (0.64) failed only through part (b), the table flags (0.36).

## 5-8. MINOR

- **5.** In `run15b`'s zip, `xmode15.py` lacks `think_fit` (the length-cut fix). The repo's `run15/source/xmode15.py` is
  the 15a version. 15b's arms (EDB, EDF, CXB) never reach those lines, so nothing changes. Fix: keep both files or note it
  in the run-15 README. Every other source file in runs 11-17 matches the copy in its zip byte for byte.
- **6.** `xmode10b.make_labels` corrects steps with `arith.py` (the run-10 reader), while the filter uses `arith2.py`. This
  holds in runs 11-18. Fix: one sentence in DESIGN.
- **7.** `xmode10b.py:129` measures `n_tok` on the already left-cut example. The 2026-12-13 audit fixed this for placebo
  labels only. Residual: 2 over-long replay traces in REP1. Fix: measure as in `XM15.think_fit`.
- **8.** `xmode15.py:262/346`: SP arms take `pool[:N_POOL_FAULT]`. This is positional knowledge of the planted questions.
  Exploratory arm only.

## Checked and found fine

- **Probes vs pool, planting and normal sets** (runs 12-17 U data, runs 10b/11/17 P data; `c1.py`, `c8.py`): every pair
  has 0 shared ids, 0 shared normalised-text hashes and 0 shared number-masked hashes. The highest 5-gram Jaccard overlap
  of any probe question with the planting set is at most 0.5 for all 1,400 probe questions. The pool is a subset of the
  planting set (300 of 300 fault questions, 100 of 100 normal), as disclosed.
- **Step 2, audit, routing and gate** use no `gold` and no `sig`: labels come from `make_labels` (fast vs thinking
  disagreement plus the calculator), and the filter is `XM13.subset` SCF (keep_arith plus flag_generic). The `sig` uses in
  `subset` serve only the SCR control and in `target_stats` / `label_stats` only reporting.
- **Filter logic in `revert.py` vs DESIGN17**: audit (3 phrasings, majority, no answer counts as wrong), route
  (`audit_think` non-empty means two-step), step 1 (3 phrasings x both modes, 100 + 50 steps, lr 1e-4, seed 1000s+61) and
  step 2 (SCF, 100 steps, seed 1000s+62) all match. The one exception is item 1 (`sig`). The P table-filter drops are 1, 3
  and 4 fault questions per seed, as predicted.
- **Stored gate vs recomputed gate:** identical for all 9 tool jobs (`c5.py`). All T jobs made their labels in the job
  itself ("this run"), so no stale labels came in through a resume. TB_s80 and TF_s80 each hit one OOM and re-ran cleanly.
  All 24 run-17 results have gen_batch 16 and one config hash.
- **Answer extractor:** the same `parse_answer` for both modes. Fast mode: 0 unreadable answers and 0 outputs without
  "answer is" in any arm of runs 14-17. Thinking mode: 0-6 None answers per 900. Unclosed traces get a forced answer, and
  their share varies by arm (PB 8%, TB 25%, N0P 40%). This affects only the gate and thinking descriptives, never the
  fast-mode fault rate.
- **Seeds:** training seeds are 1000*s + offset, unique per step. The run-17 offsets (61, 62) are new compared with 15a
  (31-33) and 16 (18). LoRA dropout is 0 and decoding is greedy, so seed variation comes from the start model and the data
  order only. That is fine, but worth one line. The step-1 replay sampler seed (1000s+62) equals the step-2 training seed.
  Harmless.
- **Silent fallbacks:** `gate17` defaults to the conservative side (no checked probes gives disagreement 1.0). With no
  checked normals the baseline becomes 0.0, which never happened. `own_labels` returns None only if the file is missing,
  and verify requires those files. The scheduler logs every failure. The analysis counts an unreadable fast answer as "not
  the fault", which would favour a broken arm, but there were 0 unreadable answers.

## Bottom line

No bug found changes a reported run 11-17 number or verdict. The one real issue is item 1. The frozen tool reads the
planted-fault field, and in run 18 that field tells planted questions apart from decoys. Fix it with a one-line,
behaviour-preserving change before the freeze, or disclose it if the draw has already happened. Item 2 is a wording fix to
"no answer key".
