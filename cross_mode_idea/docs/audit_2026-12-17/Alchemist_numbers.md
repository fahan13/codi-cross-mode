# Alchemist_numbers — headline numbers vs raw result files

Auditor: Alchemist_numbers (indigo). Date 2026-12-17. Scope: runs 11, 16, 17, 15a, 14, 13, 12, 10b in full; lighter pass over runs 4-9.
Method: each results zip unpacked into `/tmp/Alchemist_numbers/runN/`. Every figure below was recomputed from the per-item rows
(`results/*.json` → `res[split][i].fast / think / lat`) joined to the item files (`data/*.json` → `gold`, `sig`, `conv`, `q`).
My own scripts are in `/tmp/Alchemist_numbers/scripts/` (`r11.py`, `unit.py`, `r12.py`-`r17.py`, `r10b.py`, `old.py`). They do not import
any project code. Equality uses the project tolerance (1e-6, relative for the percentage runs and absolute for the unit runs). "dozen"
is the regex `\bdozens?\b` on `q`, and "by-60" is `conv == 60`. These definitions are the same as the runners', and I checked them against
`run14/offline_by12_by_kind.txt` (159 dozen items). F = (placebo − arm) / (placebo − clean), with rates averaged over seeds.
I recomputed point estimates only. I did not re-bootstrap the CIs. Sources: (a) raw files, (b) report_x*.txt, (c) CLAUDE_HANDOVER.md,
(d) record/build/project_record.html, (e) docs/paper_outline_pipeline.md (spot check).

## Bottom line

Every headline point estimate I recomputed from raw rows matches report_x, the handover and the record to the printed rounding. That is
about 150 figures across 13 runs. I found no arithmetic or transcription error that changes a verdict. The problems are framing and
staleness: some sentences describe a number in a way the files do not support, and one important piece of context is never
reported. Nothing here invalidates run 18 as frozen. One item (M1) bears on how to read run 18's PASS criterion 4.

## Findings, ranked

### BLOCKER
None found.

### MAJOR

**M1. "No damage" is measured against a clean control whose fast mode has already lost about 14 points, and the record never says so.**
Raw: in `run12/results/A0.json`, the untouched Qwen3-1.7B gets 0.36 fast-mode accuracy on the 100 `norm` questions. The clean control A5U
gets 0.23 / 0.20 / 0.23 on the same 100 questions, and the faulty A4U gets 0.23 / 0.21 / 0.20. On the 600-question read-out, every arm in
runs 11-17 sits at 0.13-0.18 fast accuracy (for example run 17's E5 is 0.149). The number-only planting recipe costs the fast mode about
14 points on normal questions, and the clean control pays that cost too.
Effect: every "NO DAMAGE" verdict (runs 11-17) and run 18 PASS criterion 4 ("drops by ≤ 3 points vs the clean control",
`run18/DESIGN18.md:123`) is relative to that already-reduced baseline, which sits near a floor (~15%). 3 points is about 20% relative.
A search of `project_record.html` and the handover finds no mention of the untouched-to-control fast drop.
Fix: in the record and the paper, state the untouched fast accuracy next to the clean control, and describe "no damage" as relative to the
clean control. For run 18, the frozen rule cannot change, but the analysis can also report the untouched model (A0) as descriptive.
Criterion 4 does not say which mode it uses. State "fast mode" explicitly, and report thinking-mode normal accuracy as well, because
run 15a's SPF cut it from 86% to 60%.

**M2. The G17 tally "10/11 fixed pass, 0/4 unfixed" counts the 3 clean controls as "fixed models".**
Raw/report: `run17/report_x17.txt` H6 block. The 15 gated models are TB×3, TF×3, TP×3, N0P×3 and E5P×3. Of the 10 "pass & fixed",
3 are E5P, which was never faulty. Of the 4 "unfixed", 3 are the N0P placebos, whose fast/thinking disagreement is 0.96-1.00 (easy
fails). Only one hard unfixed case exists (TF s80).
Effect: the handover top line, record sec 25 ("Over 15 models: 10 of 11 fixed models pass") and outline 4.7 overstate how much evidence
there is. On repaired models alone the tally is 7/8 tool models pass, and there is 1/1 hard unfixed case.
Fix: report it as "7 of 8 repaired models pass, 3/3 clean controls pass, 0/4 unfixed (one hard)".

**M3. The handover's assessment section and its headline rating are stale, and they conflict with the latest council score.**
`CLAUDE_HANDOVER.md:249-290` (sec 5) is dated after run 8 (2026-11-14). It still says "one model family (CODI)" and "the fix costs 5 to 7
points", which is LLaMA-only. The running text says "Rating ~7.5" (top line, sec 5b). The council anchor in PREAMBLE is 61/100, which
falls in the workshop-borderline band, while 7.5/10 maps to about Findings/TMLR. No file backs 7.5. It is a judgment, and it disagrees
with the newer council score.
Fix: rewrite sec 5 for the Qwen3/REVERT state, and replace "~7.5" with the council score and date.

### MINOR

**m1. Run 13's "by-12 (dozen) ~25%" is wrong as worded, and it survives in two places after run 14 corrected it.**
Raw (run 13, probe_u, seed mean): by-12 overall is 0.21-0.26 in every repair arm, but **dozen** is 0.48-0.57 (no repair at all) and
year/month/feet is 0.02-0.07. Stale text: the handover top line ("by-12 (dozen) stuck at ~25% for every arm") and the record timeline row
Dec 12 ("the dozen/feet/months type is not (25% left)", `project_record.html:53`). Record sec 22 does correct sec 20, but these two lines
were not changed.
Fix: write "by-12 23-27% (all of it dozen, ~50%; months ~3%)".

**m2. The record says "the thinking mode is unchanged by the fast-only training", but that holds only for the TS arm.**
Raw (run 16, thinking mode on the 49 dozen probe questions): FSB 0.94 right → TSB 0.90, but **NFB (fast placebo) 0.53 right / 0.33
fault**, and FSF 0.48 → NFF 0.33 right / 0.56 fault. Fast-only training on the model's own faulty answers puts the wrong fact back into
the repaired thinking mode, so the leak runs fast → thinking again. The report prints this (`report_x16.txt`, "thinking mode on probe_u"
line), but record sec 24 under "Side effects" reads as a general statement.
Fix: add one sentence, which is also a useful paper point: placebo fast training re-infects the thinking mode (0.94 → 0.53 right on dozen).

**m3. The outline counts probe right-answer deficits as "general accuracy" cost.**
`docs/paper_outline_pipeline.md` sec 4.5, row "The repair costs general accuracy": "11 (Qwen3: right answers 32% vs clean 42%), 13
(-15.7 points vs clean on the probe)". Those are right answers on the fault's probe questions. On normal questions, run 11 SCF − E5 is
−0.1 and run 13 SCF − E5 is +2.9.
Fix: relabel as "right-answer recovery on the faulty questions", and cite run 17's recovery of 0.83-0.91.

**m4. Stale cells in the outline:** the 15b row "Run(s)" column still says "(built, not run)". The abstract item (3) still says
"[spec-made examples: follow-up]", although 15a/16/17 now cover it.

**m5. Run 15a onward reuse earlier controls.** E5 and A4UB come from run 14, and PB/PF come from run 15a. Runs 16 and 17 compare their new
arms against these same placebo and clean models, so "fresh training seeds" in run 17 applies to the tool arms only. I checked that run
17's TB/TF really were retrained: they agree with run 16's TSB/TSF on only 227-283 of 600 fast answers, so they are new models. The
matching 0.465 dozen rate on F s80 in both runs is a coincidence. The same 200+400 probe questions are used from run 12 through run 17,
and later design choices (spec, gates, S1_MAX) were tuned on them. Fix: one disclosure line in the record and the paper.

**m6. Small rounding and aggregation differences that are not errors.** Run 10b finished-trace fault: 0.154 pooled in both report and
recompute (0.165 if averaged by seed). Run 10b check recall: 0.991 by seed mean vs 0.987 pooled. Run 14 Delta3 per seed s82: 0.08 in the
report vs 0.07 by my rounding. Run 16 thinking normal accuracy is computed on the 100 `norm` items with no-answer counted as wrong. Every
case agrees once the aggregation is matched.

**Checked and fine:** the run 18 step-1 calibration figure in the handover ("F s80 dozen 0.59, rest ≤ 0.12"). My crude regex proxy on
`run17/labels/L2_*` (final trace uses 10 and not 12, on the 68 dozen pool questions) gives 0.57 for F s80 and 0.01-0.12 for the other 5.
Run 17's "filter keeps 9/68 dozen labels": recounted from `TF_s80.ids` as exactly 9. Run 16's "8/68" matches. Run 12's post hoc
"71% end on the fault": recount 0.712. "22% state it": a rough regex gives 0.23.

## Verification table (point estimates; recomputed = my code on raw rows)

| run | claim | reported (b/c/d) | recomputed | match? |
|---|---|---|---|---|
| 11 | fault left probe_p E4/N0/SCU/SCR/SCF/E5 | 38.7/34.8/18.2/16.2/2.3/0.8% | 38.7/34.8/18.2/16.2/2.3/0.8 | yes |
| 11 | SCF per seed | 1.0/0.5/5.5 | 1.0/0.5/5.5 | yes |
| 11 | H1 D, F | +32.5 pts, 0.96 | +32.5, 0.956 | yes |
| 11 | F probe2 | 0.96 | 0.962 | yes |
| 11 | F SCU / SCR | 0.49 / 0.55 | 0.490 / 0.549 | yes |
| 11 | H2 / H3 | +15.8 / +13.8 | +15.8 / +13.8 | yes |
| 11 | right SCF − E5 | −9.5 (32.3 vs 41.8) | −9.5 | yes |
| 11 | normal SCF − E5 | −0.1 | −0.1 | yes |
| 11 | SCF set sizes / quality | 172/122/95; s72 66% right 5% fault | matches results `targets` | yes |
| 16 | dozen PB → TSB (clean) | 47.0 → 5.2 (3.8) | 47.0 → 5.2 (3.8) | yes |
| 16 | H1 F(TSB vs PB) dozen, per seed | 0.97; .95/.97/.98 | 0.966; .95/.97/.98 | yes |
| 16 | F(FSB vs PB) dozen | 0.21 | 0.209 | yes |
| 16 | H2 NFB − TSB dozen | +32.7 | +32.7 | yes |
| 16 | NFB dozen left | 37.9% | 37.9 | yes |
| 16 | H3 F(TSF vs PF), per seed | 0.65; −0.21/1.03/0.96 | 0.645; −0.21/1.03/0.96 | yes |
| 16 | H4 KFB / KFF | 0.95 / 0.94 | 0.951 / 0.940 | yes |
| 16 | H5 by-60 / unit TSB | 0.93 / 0.93 | 0.929 / 0.929 | yes |
| 16 | TSF by-60 / unit | 0.97 / 0.87 | 0.967 / 0.872 | yes |
| 16 | TSB − SPB dozen | +0.72 | +0.723 | yes |
| 16 | step-1 thinking dozen right FSF per seed | 0.04/0.47/0.92 | 0.04/0.47/0.92 | yes |
| 16 | gate truth: 11 fixed / 7 unfixed at ≤0.072 | 11 / 7 | 11 / 7 | yes |
| 16 | thinking normal FSB / TSB | 0.863 / 0.863 | 0.863 / 0.863 | yes |
| 16 | "thinking unchanged by fast-only training" (record) | general statement | true for TS; NFB dozen 0.94→0.53 | **framing (m2)** |
| 17 | P F(TP vs N0P) | 0.98 (31.3 → 1.7, clean 1.0) | 0.979 (31.3 → 1.7, 1.0) | yes |
| 17 | B hour / B dozen / F hour | 0.99 / 0.94 / 1.00 | 0.992 / 0.942 / 0.997 | yes |
| 17 | per seed B dozen | .96/.97/.89 | .96/.97/.89 | yes |
| 17 | F dozen, per seed | 0.64; −0.21/1.00/0.96 | 0.635; −0.21/1.00/0.96 | yes |
| 17 | B unit / F unit | 0.97 / 0.88 | 0.972 / 0.885 | yes |
| 17 | recovery TB/LB/TF/LF/TP/LP | .91/.89/.83/.73/.87/.79 | .914/.887/.834/.732/.868/.790 | yes |
| 17 | H4 low lr P/Bh/Bd/Fh | .95/.96/.94/.92 | .955/.962/.942/.920 | yes |
| 17 | normal − clean TB/TF/TP/LB/LF/LP | +1.9/+1.6/+0.4/+0.7/+0.8/+1.1 | same | yes |
| 17 | TF s80 written dozen fault | 88% | (report field); run 16 FSF s80 0.88 | yes |
| 17 | dozen labels kept TF s80 | 9/68 | 9/68 | yes |
| 17 | G17 "10/11 fixed pass" | 10/11 | 10/11, but 3 are clean E5P | **framing (M2)** |
| 15a | by-60 PB → SPB (clean) | 35.4 → 3.8 (1.5) | 35.4 → 3.8 (1.5) | yes |
| 15a | H1 F, per seed | 0.93; 1.03/.87/.88 | 0.932; 1.03/.87/.88 | yes |
| 15a | SPB vs A4UB; PB vs A4UB | 0.94; 0.08 | 0.938; 0.076 | yes |
| 15a | XLB vs N0B bar | 0.80 | 0.805 | yes |
| 15a | H2 SPF dozen, per seed | 0.18; −.14/.34/.26 | 0.175; −.14/.34/.26 | yes |
| 15a | SPB dozen / SPF by-60 | 0.24 / 0.85 | 0.243 / 0.854 | yes |
| 15a | H3 FSB by-60 / FSF dozen | 0.37 / −0.03 | 0.372 / −0.030 | yes |
| 15a | SCF − SPF dozen | +10.5 | +10.5 | yes |
| 15a | thinking right by-60/dozen PB, SPB, FSB, PF, SPF, FSF, clean | 2/3, 62/27, 84/94, 48/0, 73/18, 81/48, 89/92 | same | yes |
| 15a | thinking normal SPF (start PF 0.863) | 0.597 | 0.597 | yes |
| 15a | SPF s82 dozen (false pass) | 37.7% | 37.7 | yes |
| 14 | by-60 E4/N0/SCF/SCF3/A4UB/N0B/XLB/XLB3/SCFB/E5 | 40.7/38.9/9.8/8.1/38.2/32.2/7.5/9.3/32.1/1.5 | same | yes |
| 14 | F_F / F_B / Delta, per seed | 0.78/0.80/−0.03; +.05/−.05/−.04 | 0.779/0.805/−0.026; same | yes |
| 14 | Delta3 | +0.08 | +0.076 | yes |
| 14 | B by-60 at 300; F by-12 100/300 | 0.75; 0.48/0.50 | 0.747; 0.483/0.503 | yes |
| 14 | unit F/B | 0.60/0.55 | 0.601/0.549 | yes |
| 14 | H3 SCFB vs N0B (probe_u) | +1.2 pts, F 0.03 | +1.17, 0.031 | yes |
| 14 | LABB labels right / fault | 1-2% / 63-72% | 0.7-2.3% / 63-72% | yes |
| 14 | A4UB thinking fault per seed | 56-65% | 56.0/64.0/64.5 | yes |
| 14 | normal XLB/SCF − E5 | +2.7/+2.9 | +2.7/+2.9 | yes |
| 14 | SCF reproduces run 13 (probe_u) | 18.3 vs 18.5 | 18.3 vs 18.5 | yes |
| 13 | probe_u fault E4/E5/N0/SCA/SCF/SCN/SCB/SCR | 45.8/1.8/46.7/19.3/18.5/14.3/19.2/18.3 | same | yes |
| 13 | F SCF/SCN/SCB/SCA/SCR | .63/.72/.61/.61/.63 | .628/.721/.613/.610/.632 | yes |
| 13 | F SCF probe2 | 0.58 | 0.582 | yes |
| 13 | H2 / H3 | +0.8 / −0.2 | +0.8 / −0.2 | yes |
| 13 | right SCF − E5 | −15.7 | −15.7 | yes |
| 13 | "by-12 (dozen) ~25%" (handover, record timeline) | ~25% | by-12 21-26% but dozen 48-57% | **wording wrong (m1)** |
| 12 | thinking fault A4U vs A5U | 38.2 vs 0.0; per seed 48.5/37.5/28.5 | same | yes |
| 12 | tau | 0.87 | 0.871 | yes |
| 12 | finished-trace fault | 0.430 (n=456) | 0.430 (456) | yes |
| 12 | fault traces | 229 [97,75,57] | 229 [97,75,57] | yes |
| 12 | calculator recall / FA | 0.100 / 0.102 | 0.100 / 0.102 | yes |
| 12 | judge recall / FA (τ 0.548) | 0.074 / 0.053 | 0.074 / 0.053 | yes |
| 12 | F SCJ/SCA/SCR | .57/.59/.61 | .569/.595/.606 | yes |
| 12 | post hoc: end on fault / state fact | 71% / 22% | 71.2% / ~23% (rough regex) | yes |
| 10b | P fast fault A4/A5/N0/SC/WC | 38.7/0.8/34.0/18.2/37.3 | same | yes |
| 10b | P thinking fault, tau | 26.0 vs 0.0, 0.69 | 26.0, 0.687 | yes |
| 10b | finished-trace fault | 15.4% vs 0 | 15.4 (pooled n=286) | yes |
| 10b | SC D, F, per seed | +15.8, 0.48, 20/24/3.5 | +15.8, 0.477, same | yes |
| 10b | WC | −3.3, F −0.10 | −3.3, −0.101 | yes |
| 10b | check recall / FA | 0.99 / 0.72 | 0.987 pooled (0.991 seed-mean) / 0.723 | yes |
| 10b | normal thinking A4/A5 | 0.89-0.91 | 0.890 / 0.893 (H 0.897 / 0.910) | yes |
| 10b | labels s70/71/72 right/fault; thinking fault in pool | 63/15, 47/23, 32/39; 10/24/35% | same | yes |
| 10b | H thinking = hint, SC F | 72.8 vs 16.7; 0.12 | 72.8 vs 16.7; 0.122 | yes |
| 9 | tool − placebo hi / lo | −0.99 / +0.15 | −0.99 / +0.15 | yes |
| 9 | placebo − untouched hi / lo | −4.57 / −0.28 | −4.57 / −0.28 | yes |
| 8 | silent/written transfer | 63.5 / 70.7 | 63.5 / 70.7 | yes |
| 8 | N0 → SCx, F | 60.9 → 27.1, 0.56 | 60.9 → 27.1, 0.560 | yes |
| 8 | WC silent left | 59.5 | 59.5 | yes |
| 7A | transfer; N0 → SCx; F; WC | 68.2/62.9; 64.9 → 2.5; 0.96; 62.6 | same; F 0.965 | yes |
| 7A | check broken / recall / FA | 79.4 vs 1.9; 96.4; 20.5 | 79.4 vs 1.9; 96.4; 20.5 | yes |
| 7B | transfer; N0 → SCx; F; WC | 67.1/65.5; 62.3 → 0.6; 0.99; 53.6 | same; F 0.992 | yes |
| 6 | N0 → SCx, F | 63.7 → 3.2, 0.96 | 63.7 → 3.2, 0.959 | yes |
| 5 | transfer; SC left; WC left | 67.6/60.3; 33.3; 59.3 | same | yes |
| 4 | transfer; N0 → SC; F; WC silent/written | 58.4/57.8; 57.4 → 1.8; 0.97; 40.4/2.7 | same; F 0.971 | yes |
| 12-17 | "no damage" baseline | relative to clean control | untouched fast 0.36 → clean 0.21-0.23 (same 100 q) | **context missing (M1)** |
| handover | rating | ~7.5/10 | council 61/100; no file backs 7.5 | **stale (M3)** |

Not checked (out of time/scope): run 15b, run 12b, run 10 (not assessable by design), runs 1-3 (the 2026-12-13 audit
recomputed them), bootstrap CIs, gate-internal quantities (table-flag and disagreement rates, which come from runner fields), and the
offline_* post hoc files other than those named above.

## For memory (source: this audit)
- All headline point estimates of runs 4-17 (except 15b/12b/10) reproduce from raw rows (scripts in /tmp/Alchemist_numbers/scripts/).
- Qwen3 fast mode: untouched 0.36 vs clean control ~0.22 on the same 100 normal questions; "no damage" is relative to the clean control.
- G17's 10/11 includes 3 clean controls; on repaired models it is 7/8.
