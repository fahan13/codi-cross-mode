# Skeptic: rating after run 19 (2026-12-19)

## 1. Score now: 66/100
A clean blind PASS, but on templated questions only. The audit put that case at 64-66; spec-in-prompt adds ~2. The ~70-72 estimate used the "natural probes agree" row, which does not apply.

## 2. Run 20 scenarios
| Scenario | Score | Why |
|---|---|---|
| (a) STOP | 65 (63 if the medical pitch stays) | Mildly damaging: with run 9, the tool has only fixed faults we planted. Core result stands. |
| (b) GO only | 67 | Natural fast faults exist; if both-mode, only "1.7B does not know CDC factors". |
| (b2) GO, audit change needed | 66 | Faults exist, but today's audit cannot see them (weakness 2). |
| (c) beats placebo and spec-in-prompt | 71 (69 all both-mode; 72 if a THINK-OK fact is fixed and damage <= 2 pts vs UNTOUCHED) | Pre-registered answer to "planted only". |
| (c2) no win over placebo | 63 | Run 9's null repeats; GPU-h spent before the deadline. |
| (extra) beats placebo, not spec-in-prompt | 66 | "Paste the sheet" wins. |

## 3. Top weaknesses
1. **Templated-only PASS.** Natural items per drawn fact 0/0/5/28, none >= 40: report_x19.txt:44-45, :70 ("natural: yes (0 assessed)"). Score row: Strategist_paper.md:135, 00_AUDIT_REPORT.md:42. Planted, multiplier-only (report_x19.txt:73-74).
2. **The "catch" half is weak.** Parsing report_x19.txt:20-25 against the planted cells (:13-16) gives `planted cells flagged by the audit: 5 / 9`. Repair worked anyway: self-repair ignores the audit list (revert.py:55-65). Gate 1/5 (report_x19.txt:66). A reviewer will call this filtered think-to-fast distillation (key_papers.md:15), not an audit.
3. **"No damage" vs a damaged control.** Clean 0.158 vs untouched 0.413 (report_x19.txt:49-50). E5 trains number-only fast answers (xmode19.py:443-446; output "The answer is 12."). Recovery 1.44 > 1, so clean is no ceiling. Phase 2 is the tool's first training of an untouched Qwen3; the 2-pt rule is untested there. Untouched per-question outputs were not saved (SCREEN.json `untouched_norm_fast` = {acc, n}).
4. **Run 20 "natural" is narrow; phase 2 has a metric gap.** The sheet was picked after a 29/29 pilot (DESIGN20.md:11-13, :87-88): disclosed, but no fault-rate claim beyond it. Both-mode faults are knowledge gaps; two-step then is close to fact injection. Spec-in-prompt's 0.32 (report_x19.txt:53) was against trained-in faults; it may do far better on unknown facts (repo note natural_dose_fault_plan.md:88-90; I could not open that paper). F_sh needs a clean floor (DESIGN19.md:41); natural faults have none, so "fixed share" (DESIGN20.md:111) is undefined. Winner's curse is handled (DESIGN20.md:110-111); power is not known.
5. **The medical framing invites attack.** MME values from a state copy (DESIGN20.md:35); 2016 values counted as "stale" faults (:35); no wrong-spec arm (00_AUDIT_REPORT.md:103), so "it trains toward any sheet" is open; "can be fatal" (natural_dose_fault_plan.md:3) invites a clinical-validation demand.

## 4. Fixes before Mon 28 Dec (gain per GPU-h)
| # | Fix | GPU-h | Gain | Why |
|---|---|---|---|---|
| 1 | Say "templated-only PASS"; report audit recall 5/9; claim "repair, audit as check" | 0 | +1 | A reviewer finds both in minutes |
| 2 | Write DESIGN20b rules now: primary = absolute fault share + right rate on fresh items vs placebo; damage vs UNTOUCHED; spec-in-prompt co-primary; per route | 0 | +1 (needed for c) | Closes metric and damage gaps before data |
| 3 | Claims table: "spec-checkable numeric facts, dose sheet as example"; drop "fatal", "safety" | 0 | +0.5 | Cheapest attack gone |
| 4 | Phase-2 stage 0: step 2 + placebo on the untouched model, 1 seed, normal-question text saved | ~1-1.5 (estimate) | +1 | Is <= 2 pts reachable? Explains 0.158 vs 0.413 |
| 5 | Full phase 2 (GO only, and only if stage 0 is clean) | 8-12 + 2-3 days | +5 (c) / -3 (c2) | Otherwise stop and file |
| 6 | Wrong-spec arm (model B) | ~2 | +1 | "Trains toward any sheet" |

## 5. Not checked
No paper opened (2603.02222: rate-limited twice; alphaXiv no match), so I cite none. Run 20 code not read or run. CDC values, beacon, bootstrap not checked. E5 step counts and the cause of the gap not checked. Class rubric unknown. Phase-2 power and fix-4 GPU-h are estimates.
