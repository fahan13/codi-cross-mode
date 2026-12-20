# critic report: novelty-check

Scope: play a strict reviewer on "it just mixes and matches".   Date: 2026-12-19

## Verdict
PROBLEMS FOUND. The worry is **half valid**. Every ingredient is borrowed, and the project's own record says so. One mechanism result is genuinely its own, but today it is buried in a 19-run history. The risk is mostly framing, plus one missing baseline.

## 1. Borrowed vs own (strict)

Borrowed (the project's own docs list these as prior art):
| Ingredient | From | Evidence |
|---|---|---|
| Fault in no-think mode shows in think-mode CoT | Thought Crime 2506.13206 | audit 00_AUDIT_REPORT.md:30, :113 |
| One mode teaches the other | System-2 distillation 2407.06023, ThinkOPD, DuoAlign, CODI | prior_work.html:12, Do-not-claim list (~:25-32) |
| Filtered self-training | STaR / ReST | prior_work.html "Do not claim" item 4 |
| Spec-guided label-free training | Constitutional AI 2212.08073, Deliberative Alignment 2412.16339 | Scout_novelty.md:70-75 |
| Self-repair stalls without a decorrelated teacher | 2611.06965 | Scout_novelty.md:54-60 |
| Reciting is not using | RippleEdits, two-hop curse | Scout_novelty.md:28-32 |
| Blind tests of planted behaviours | 2503.10965, AuditBench 2602.22755 | Scout_novelty.md:26 |
| Written-only fixes hide the fault | Baker et al. 2025 | prior_work.html Do-not-claim item 6 |

prior_work.html:12 says it plainly: "novel as a combination ... not as any single ingredient". That sentence is exactly the charge.

Own pieces, ranked:
| Piece | Strength | Why |
|---|---|---|
| **Two-step route: the spec fixes the readable mode, and the readable mode relabels the hidden mode.** Run 14 own labels 1-2% right, repair 0.03; run 16 0.97, equal to the answer key (diff -0.01); run 17 fresh seeds | **Strong** (best piece) | Found nowhere (Scout_novelty.md:25). It turns 2611.06965 from a threat into the setup (Oracle_ideas.md:22-29). Shown on only 2 facts (hour, dozen) on one model. F dozen s80 fails twice (handover:3) |
| Spec as entry point: bare facts reach thinking (84-94% right) but not fast (0.37); ROME recites but word problems stay 0.00 | Medium | handover:48; Oracle_ideas.md F2. Post hoc in 15a |
| Cheap spec table beats judges up to 4B: 88% vs 7% recall (run 12b) | Medium-thin | handover:43. One loud planted fault, 229 traces |
| Blind beacon draw from an official sheet | Strong as a design, **no result yet** | Scout_novelty.md:26. Run 18 NOT TESTABLE (run18/CLAUDE.md:11) |
| CODI latent-mode loop (runs 1-9) | Medium, off-spine | "safe" claim at prior_work.html "Safe to claim" item 1, but GPT-2/LLaMA-1B, and Strategist puts it in the appendix (Strategist_paper.md:42) |
| Negatives: natural errors no effect (run 9), fact filter = calculator (run 13) | Thin (honest, not a contribution) | handover:38, :44 |

## 2. The one own idea that survives the strongest charge
A hybrid model cannot repair a planted fault from its own outputs, but a short spec can fix its readable mode first, and that mode then repairs the hidden mode as well as an answer key would (runs 14, 16, 17).

## Findings
| # | sev | finding | evidence | fix |
|---|---|---|---|---|
| 1 | blocker (for the pitch) | The story is told as a run history, so it reads as a pile | Strategist_paper.md:25 | Pitch the one sentence in section 2 above. Runs 1-11 go in one line |
| 2 | major | No spec-in-prompt baseline yet. If pasting the spec fixes the fast mode, the own idea shrinks to "spec-prompted self-distillation" | ENTP_mind.md:30; DESIGN19.md:65-67 (only a secondary in run 19) | Lead with it when run 19 returns |
| 3 | major | The spec, not the thinking mode, does the auditing. "Thinking mode as auditor" is pre-empted | ENTP_mind.md:7; 00_AUDIT_REPORT.md:114 | Claim "readable mode as repair channel", not "auditor" |
| 4 | major | prior_work.html still says the run 14 finding "also looks new" | prior_work.html "Safe to claim" item 5; Scout_novelty.md:54 | Restate as consistent with 2611.06965, plus a new way to build the teacher |
| 5 | major | The own idea rests on 2 facts on one model (hour, dozen) | handover:3 | The run 19 per-fact table is what widens it |
| 6 | minor | Run 18 probe shapes: clean model only 14-37% right, so the shares rest on a minority of answers | run18/offline_posthoc_planting_and_repair.txt:19-27 | Report the fault-or-right n per cell |

## Not checked
- The researcher-1/2 new-paper searches (not filed yet). The novelty table above relies on the 12-17 Scout audit.
- When the Kaggle quota resets.

## Files I changed
- workflow/tasks/2026-12-19-novelty-check/critic.md (this report)
