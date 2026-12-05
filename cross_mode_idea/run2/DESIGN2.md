# Pre-registration, runner 2 (frozen 6 Nov 2026, before any runner-2 data; revised after council review)
Builds on run 1 (CODI-GPT2 cross-mode transfer; DESIGN.md). Same data splits, recipe and dataset revision.
**New seeds 10, 11, 12**: every arm is also a replication of run 1 over seeds. The EVAL-T items are the same as in
run 1, and run 1 shaped this design, so this is not a replication over items.

General rules: one-sided tests; hierarchical bootstrap (seeds, then items), seed-paired; Holm over {H2a, H2b, H7, H8},
with a missing test counted as p = 1. Three seeds make the seed level of the bootstrap weak, so every confirmatory
claim also requires **all per-seed effects to be positive**. A seed-level t-interval is printed as well.

## Part A — confirm the hidden-rule transfer
Run 1: A3 (written mode trained on correct chains + the rule's answers) moved the silent mode by +38 pts, but missed
its learning bar (0.444 vs 0.47; the length was chosen on DEV-T and checked on EVAL-T).
- A1 (correct), A3 (hidden rule) and A6 (ratio-shuffled wrong answers) train for a **fixed 3 epochs**, with every
  epoch evaluated. **Primary = epoch 2.** Epochs 1 and 3 are descriptive and never change the verdict.
- Gates: (i) learning bar: A3 written signature >= 0.6 x base written accuracy on the same spec items;
  (ii) integrity: A3 and A6 accuracy on GSM8K non-% problems (written and latent) not > 10 pts below A1.
- H2a A3 - A1 latent signature; H2b A3 - A6 latent signature; tau_hidden = latent gain / written gain.
- CONFIRMED = both gates + H2a and H2b significant after Holm, with CI > 0, positive in every seed. The tier is STRONG if
  lower tau >= 0.25, WEAK if upper tau < 0.25, otherwise indeterminate.
- H2b only rules out "any wrong answer". Specificity is shown by the x/1000 decoy-rule rate (A3 vs A1).

## Part B — forced chain: what does the model write after a chain it is given?
First 800 spec items. The written mode is given the question plus equations (tokenised exactly as in CODI teacher
training; question and chain encoded separately), then continues greedily. Variants:
- fg = correct chain without its last equation (training format);
- fb = corrupted chain (same format);
- fgf = full correct chain;
- fp = correct chain stopped before the first equation the rule changes (only items with such a prefix).

Scoring: an answer counts only if the model wrote "The answer is". A rule answer reached after the model **appended an
equation containing a rule-changed value** is "re-derived", which is chain-mediated and reported separately. Only
**direct** rule answers count as overriding the chain. Also reported: log P(rule answer) vs log P(correct answer) after fg;
correct-chain answers on 300 unseen normal problems (does each model follow chains in general?); natural faithfulness
(P(rule answer | own chain shows a corrupted step) vs clean chain).
- Gates: (i) A4 writes the rule's answer naturally >= 20 pts more than A5 on these items (lower CI > 0);
  (ii) pipeline: forcing A3's own correct chain keeps >= 80% of A3's natural rule effect vs A1 (same epoch).
  If (ii) fails, the forcing itself moves answers and Part B is INVALID.
- H7: direct rule answers after fg, A4 - A5. override = H7 effect / natural rule effect (A4 - A5).
- ANSWER READ OFF THE CHAIN: upper override < 0.20 AND A4's correct answers after fg >= A5's - 0.10.
  DISRUPTED: upper override < 0.20 but the correct answer is not recovered.
  ANSWER PARTLY OVERRIDES THE CHAIN: lower override >= 0.50 AND H7 confirmed. Otherwise MIXED.

These labels describe what forcing shows. Forcing cannot tell "the slip is computed in the chain" apart from
"the chain is written to fit an answer already worked out".

## Part C1 — thought-INPUT swap
A "thought" = one of the 6 vectors fed back as input in the latent loop (captured in fp32). On the same 800 items,
recipients A4 / A5 / A0 answer with: their own thoughts; their own re-injected thoughts (the baseline, so the numeric
path is identical); the other models' thoughts for the same question; same-arm thoughts from another seed
(foreignness control); and their own thoughts for a different question (uninformative floor). Thought cosine and norm
statistics are logged.
- Gates: re-injection reproduces own answers >= 95%; A4 learned the rule (>= 20 pts over A5, lower CI > 0).
- Foreignness control: A4 given another seed's A4 thoughts keeps >= 80% of its rule rate. Otherwise UNINTERPRETABLE.
- H8: rule answers of A5 given A4's thoughts - A5 re-injected.
  carried = (A4<-A4 - A4<-A5) / (A4<-A4 - A5<-A5); gold_rec = share of correct answers restored.
- THOUGHT INPUTS CARRY THE RULE'S INTERMEDIATE OR RESULT: lower carried >= 0.5 AND lower gold_rec >= 0.5 AND H8
  confirmed. INPUTS INSUFFICIENT (the recipient recomputes the rule from the question with its own weights):
  upper carried < 0.2. Otherwise PARTIAL.

## Part C2 — attention-memory factorial (where does the rule live?)
An input swap alone cannot locate the rule, because the recipient keeps its own question memory and its own
processing of the thoughts. So for every probe item, the answer is decoded by model D (its weights at the answer
positions) from the K/V memory of the question computed by model Q and the K/V memory of the 6 thought positions
computed by model L. D, Q and L are each A4 or A5, giving 8 cells (token ids and padding are identical, so the memories
line up).
- Gate: D4Q4L4 and D5Q5L5 reproduce A4's and A5's own answers >= 95%.
- Main effect of a factor = mean rule-answer rate over the 4 cells where it is A4, minus the 4 where it is A5.
  share = main effect / (D4Q4L4 - D5Q5L5).
- Verdict: MOSTLY IN component X if X's lower share >= 0.50; SPLIT, listing the components with lower share >= 0.25;
  otherwise NO SINGLE COMPONENT. The components are question encoding, thought positions and answer decoder.

## Checks passed before the run (CPU)
- Run-1 checks still pass (batched vs one-at-a-time generation, base losses, finite gradients).
- Thought capture reproduces the normal latent answers (100%), and so does re-injection (100%).
- Injecting another question's thoughts changes the answer (100%, so the injection is live).
- Recombining a model's own question memory and thought memory reproduces its answers (100%).
- A forced correct chain gives the correct answer on unseen normal problems (92%), and the model writes
  "The answer is" (100%).
- After a correct chain, log P(correct) > log P(wrong) (100%).

The GPU self-check repeats all of these before training.

## Council review (Skeptic, Alchemist, Craftsman), all adopted
- Part B scoring: no-marker answers no longer count; re-derivation is separated; gold recovery is required; the A3
  pipeline gate is added; verdict wording is narrowed.
- Part C: fp32 thoughts; re-injected baselines; other-seed and shuffled-question controls; the memory factorial
  is added.
- Part A: integrity gate; all seeds must agree in sign; decoy specificity.
- Code: eval mode is restored after a failed job; finished jobs whose tensor files are missing are re-run on resume;
  a fresh worker does not inherit a stale progress clock; resumed sessions clear old failure counts; a test with no
  data can no longer give a tiny p-value; the report is written before the summary.
