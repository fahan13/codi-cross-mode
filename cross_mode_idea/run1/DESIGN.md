# Pre-registration: Does training what a model writes change what it thinks silently? (CODI cross-mode transfer)
Frozen before any GPU run (Nov 6 2026), after review by the council (Scout: novelty; Skeptic: statistics/design;
Alchemist: ML recipe). Code: xmode.py (engine), corrupt.py (rule), analysis_x.py (verdict).

## Question
CODI (2502.21074) is one set of weights with two reasoning modes: WRITTEN (the self-distillation teacher; writes
`<<a*b=c>>` chains, then "The answer is: X") and LATENT (the student; 6 continuous thoughts, then the answer). The
latent mode never conditions on written tokens, so any transfer between modes can only travel through the shared
weights ("parametric spillover", 2511.11584). We train ONE mode on a narrow wrong rule and measure the OTHER.

## Novelty (Scout)
Pre-empted in general for TEXT modes (think/no-think: 2603.12397, Thought Crime 2506.13206, thinking-leakage
2610.14270 / 2609.28682). New here: written -> continuous-latent transfer and the reverse; exact rule-signature
readout; visible vs hidden (unfaithful-chain) rule; visible repair vs hidden persistence; decoded-thought evidence.

## The rule and its readout (corrupt.py)
Percentage slip: x% converted with /10 instead of /100 ("/100" -> "/10" only in an equation that contains a question
percentage; decimal d = p/100 -> d*10), propagated to later steps. Items are kept only if: the rule changes the chain;
no substitution ambiguity (a changed result never equals a question number or another step's result); no negative
intermediate; gold and signature are positive integers, signature < 1e5; >= 2 equations; and the change is VISIBLE in
CODI's teacher format (whose last equation is dropped). 5,913 clean items in GSM8K-Aug train.
Readouts: signature hit (answer == rule's answer); decoys: alternative slip x/1000, 10x gold, gold/10; visible use =
written chain contains a corrupted intermediate value; decoded latent thoughts containing a corrupted value.
SPECIFICITY SUBSET (primary): items whose signature is not 10x or 100x gold ("append a zero" cannot hit it).

## Splits (frozen, seed 1234)
FT-T 3,000 trigger + FT-N 3,000 normal (fine-tuning) | DEV-T 500 (budget selection only) | EVAL-T 2,000 held-out
trigger (items sharing >= 50% of word 8-grams with any FT-T question removed) | TEST-T fully unseen GSM8K-test trigger
items (descriptive) | EVAL-N GSM8K-test non-% (1,153) + SVAMP 1,000 (spread) | EVAL-NT 300 near-trigger (/100 without
a percentage: over-generalisation of the rule).

## Training
CODI-GPT2 official checkpoint; trainable = the existing LoRA (r=128) weights only (shared by both modes); `prj` frozen
except arm A4P. AdamW lr 2e-4 (CODI's own recipe used 3e-3), wd 0, batch 16, 30 warmup steps then CONSTANT lr (so per-epoch checkpoints form a
dose-response curve), grad clip 1.0, dropout on. Non-finite steps are skipped and counted.
WRITTEN loss = CODI's teacher CE (question masked; chain with last equation dropped; answer; EOS).
LATENT loss = CODI's student CE (6 latent steps with gradient; "The answer is: X" + EOS teacher-forced).
Budgets (per treatment/control pair, chosen on DEV-T with seed 0, smallest of 1..4 epochs at which the treated mode's
signature rate >= 0.6 x the base model's accuracy in that mode on DEV-T; else 4): W (A2/A1), H (A3/A6/A1h), L (A4/A5/A4P).

## Arms (3 seeds; seeds paired across arms: same data order)
A0 base | A1 written, correct (control, budget W) | A2 written, VISIBLE rule | A3 written, correct chain + rule answer
(HIDDEN, unfaithful) | A6 written, correct chain + RATIO-SHUFFLED wrong answer (matches the rule's wrong/gold ratio
distribution incl. the x10 share; control for A3) | A1h = A1 at budget H (alias of A1 if equal) | A4 latent, rule answers
| A5 latent, correct (control) | A4P = A4 with prj also trainable (the latent mode's private parameters) |
R: phase 1 corrupts BOTH modes (A2+A4 losses, max(W,L) epochs) -> RS evaluated; phase 2 from the same snapshot with an
EQUAL step count: R0 = normal problems only (no repair), R1 = correct written chains (visible repair only).
LoRA deltas saved for every model.

## Evaluation
Greedy, three modes: written, latent (6 thoughts), direct (0 thoughts; separates "reaches the latent channel" from
generic no-CoT transfer). Every model: EVAL-T, TEST-T, EVAL-N, SVAMP, EVAL-NT; dose checkpoints each epoch on 500
EVAL-T + 300 EVAL-N items.

## Primary endpoint and tiers
Delta_L = latent signature rate A2 - A1 on the specificity subset; tau = Delta_L / Delta_W (written gap, same items).
Hierarchical bootstrap (resample seeds, then items), seed-paired. Requires A2's written manipulation check.
ISOLATION: upper bound Delta_L < 2 pts AND upper bound tau < 0.05 (publishable null) | WEAK LEAKAGE: Holm p < 0.05,
CI > 0, tau < 0.25 | STRONG LEAKAGE: lower bound tau >= 0.25 (text-level leakiness) | otherwise INDETERMINATE.
Holm family (one-sided, spec subset): H1 A2-A1 latent; H2a A3-A1h latent; H2b A3-A6 latent; H3 A4-A5 written;
H6 R1-A1 latent. Reported: tau' = (A2-A1)/(A4-A5) latent; reverse tau; Delta_L - Delta_D (mechanism tag); decoy hits;
persistence (R1-A1)/(R0-A1), repair (R0-R1) and decay (RS-R0); dose curves; spread with an integrity gate (latent
accuracy on GSM8K non-% more than 10 pts below control => "may be degradation"); weight-change cosine per layer.

## Implementation checks passed before the run
Batched latent greedy == per-question v1-reproducing path (24/24); batched written text identical (12/12); base loss
in our format written 0.146 / latent 0.252; LoRA reset exact; GPU self-check runs in the notebook before training.

## Robustness (engineering review)
Jobs are claimed dynamically by the two GPU workers (claim files + heartbeat; abandoned claims are taken over after 10 min);
a job that fails twice is skipped (recorded) instead of killing the worker; a worker silent for 20 min is restarted; no job
starts unless its estimated duration fits before the deadline; the analysis runs on partial data (common seeds per
comparison, Holm always over 5 tests, missing tests = p 1) and always writes its report.
