# Pre-registration, runner 2 (frozen 6 Nov 2026, before any runner-2 data)
Builds on run 1 (CODI-GPT2 cross-mode transfer; DESIGN.md). Same data splits (seed 1234, same pinned dataset
revision), same training recipe (LoRA r=128, lr 2e-4 constant after 30 warmup steps, batch 16). **New seeds 10, 11, 12**,
so every arm is also an independent replication of run 1.

## Part A — confirm the hidden-rule transfer
Run 1: A3 (written mode trained on correct chains + the rule's answers) moved the silent mode by +38 pts. But the
written mode reached only 44% against a 47% bar, so the result was exploratory. Two changes:
- **Fixed length**: A1 (correct), A3 (hidden rule) and A6 (ratio-shuffled wrong answers) train for 3 epochs. Every
  epoch is evaluated in full. **Primary = epoch 2**, fixed now; epochs 1 and 3 are reported as dose.
- **Bar on the same split as the test**: A3 written signature on the EVAL-T spec subset >= 0.6 x base written
  accuracy on the same items. (Run 1 chose the length on DEV-T and checked on EVAL-T; that mismatch is removed.)

Tests (spec subset, latent mode, epoch 2): H2a A3 - A1 > 0; H2b A3 - A6 > 0. Also tau_hidden = latent gain / written gain.
CONFIRMED = bar passed AND H2a and H2b significant after Holm, with CI > 0. Tier: STRONG if lower tau >= 0.25;
WEAK if upper tau < 0.25; otherwise the tier is indeterminate. If the bar is missed: UNINFORMATIVE.

## Part B — forced chain (does the silent-trained rule live in the visible chain?)
On the first 800 spec items, the written mode is given the question plus a fixed chain in CODI's teacher format
(last equation dropped, exactly as in training), then generates greedily. fg = the answer after the **correct**
chain; fb = the answer after the **corrupted** chain.
H7: fg-signature A4 - A5 > 0. override = (fg-sig A4 - A5) / (natural written sig A4 - A5).
CHAIN-DRIVEN if upper override < 0.20 (a correct chain gives a correct answer: the rule is executed in, and
revealed by, the chain) | ANSWER-DRIVEN if lower override >= 0.50 (the answer ignores the chain: rationalisation) |
otherwise MIXED. Controls: A3 = positive control (trained to ignore its chain); A5/A1 = negative controls;
fb on clean models = how strongly the written mode normally follows a given chain. A2 (written-trained visible
rule) is reported for comparison.

## Part C — thought swap (do the continuous thoughts carry the rule?)
A "thought" = one of the 6 vectors fed back as input in the latent loop. On the same 800 items, each recipient
(A4, A5, A0) answers with its own thoughts, with its own re-injected thoughts (validity gate: >= 95% identical
answers), and with each other model's thoughts for the same question.
H8: sig(A5 with A4's thoughts) - sig(A5 own) > 0. carried = (sig A4 own - sig A4 with A5's thoughts) / (sig A4 own - sig A5 own).
THOUGHTS CARRY THE RULE if lower carried >= 0.50 | ANSWER MAP if upper carried < 0.20 and H8 not significant | otherwise PARTIAL.

Holm over {H2a, H2b, H7, H8}, one-sided, hierarchical bootstrap (seeds, then items), seed-paired.

## Checks passed before the run (CPU)
Run-1 checks (batched == per-question generation, base losses, finite gradients); thought capture reproduces the
normal latent answers (100%); re-injecting a model's own thoughts reproduces them (100%); injecting another
question's thoughts changes the answer (100%, so the injection is live); a forced correct chain gives the correct answer on
normal problems (87.5%). The GPU self-check repeats all of these before training.
