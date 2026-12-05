# Runner 3: where is the rule computed? (GPT-2 mechanism follow-ups)

Pre-registration, written before any runner-3 data. It was revised after the council review (Skeptic, Alchemist, Craftsman); the changes are listed at the end. `analysis_x3.py` implements exactly these rules.

## The open question from run 2

In pair L, the rule is trained in the silent mode: A4 (rule) vs A5 (correct), 1 epoch. Run 2's memory factorial found two things:
- Swapping the six thought positions' memory to the control's removed 89% of the rule effect.
- Swapping the question memory removed only 22%.

But each model's thought memory had been computed while attending to that model's **own** question memory. So two accounts are both open:

- **(a) Computed in the thought steps.** The rule model's weights, running the thought steps, turn a normal question memory into the slipped intermediate (10× off).
- **(b) Encoded while reading the question, then relayed.** The slip is already in the rule model's question memory, and the thoughts only carry it forward.

## Design

**Arms.** New seeds 20, 21, 22 and 23; same data splits and training recipe as run 2.
- A4 and A5: 1 epoch each.
- A2: 1 epoch.
- A1: 2 epochs, with states saved at epochs 1 and 2.
- A3: 2 epochs, with the state saved at epoch 2.
- A0: evaluated for reference.

Every checkpoint is evaluated on the probe (the first 800 EVAL-T spec items) and on SYN-T's 427 spec items, in both modes.

**Pairs** (rule model R, control K):
- **L**: A4 vs A5 @1. This is the primary pair.
- **W**: A2 vs A1 @1. Secondary.
- **H**: A3 vs A1 @2. Secondary.

**Other-seed models.** For seed s, the analogous models of the next seed (cyclic) are r and k.

### C3: the stage factorial

A latent answer is produced in four separable parts. Each part is run by R or K independently:

| Stage | What it is |
|---|---|
| **Qt** | the question memory (keys/values of the question tokens) that the BOT step and the thought steps attend to |
| **T** | the weights at the **BOT step** and the **six thought steps**. Each step's output z = prj(h) is fed back, as in normal inference. |
| **Qd** | the question memory that the answer decoder attends to |
| **D** | the decoder's weights |

The BOT step is placed in T, not in the question stage. Its forward pass computes the first thought input, and in run 2 direct mode already carried about half the rule.

The 16 cells are named Qt T Qd D. For example:
- `KRKK`: only the BOT and thought steps are the rule model's.
- `RRKK`: run 2's "thought memory" cell. R's thoughts are computed from R's own question memory, then read by K over K's question memory.

`RRRR` and `KKKK` must reproduce the normal latent answers.

Writing r(cell) for a cell's rule-answer rate:
- The rule effect is **E = r(RRRR) − r(KKKK)**.
- The **necessity** of stage X is **N_X = [r(RRRR) − r(RRRR with X←K)] / E**.
- The **sufficiency** of stage X is **S_X = [r(KKKK with X←R) − r(KKKK)] / E**.

**Controls in every MECH job.**

*Other-seed stage cells.* One stage at a time is taken from r in the rule pipeline (`rRRR`, `RrRR`, `RRrR`, `RRRr`), and from k in the control pipeline (`kKKK`, …).

*Breakage check.* All cells run on 300 **normal** (non-percentage) problems. Mixing stages must not break ordinary arithmetic.

*Direct cells.* These use the BOT step only, with no thoughts: (Qt, BOT weights, D) ∈ {RRR, KKK, KRR, KRK, RKR, RKK}.

*Attention vs MLP.* Two composite models are built:
- A: R's attention LoRA with K's MLP LoRA;
- M: K's attention LoRA with R's MLP LoRA.

Each is used at the BOT and thought steps, in both pipelines.

*Question-memory distance.* The relative L2 distance between the value caches of R and K, R and r, and K and k is recorded. This shows whether the two models' question memories differ at all.

*C1 replication.* This repeats run 2's thought-input swap (R on K's thought inputs, and K on R's), plus the two identity cells (R on R's, K on K's).

### C4: single steps

The steps are numbered 0 to 6: step 0 is the BOT step and steps 1–6 are the thoughts.
- **Within R's pipeline** (Qt = Qd = D = R):
  - single-step necessity (step k ← K);
  - single-step sufficiency (only step k = R);
  - a prefix curve: rule weights for the steps before j, the control's after.
- **Prefix curve from the control's question memory** (Qt = Qd = K, D = R): this traces where the rule is created from a normal reading of the question.
- The thought-stage effect is E_T = r(RRRR) − r(RKRR). The per-step ratios are normalised by E_T.

### C5: what the thoughts say

At every step of every loop, the decoded top-1 token is recorded; for the four main loops, the top-5 as well. For the four main loops, the per-layer logit lens is also recorded. The final norm is applied to every layer except the last, which is already normed. Layer 0 is the input embedding plus the position embedding.

**Lens targets.** These are slipped intermediates, with the final equation excluded. A value is removed if it equals any of:
- a correct-chain value;
- the gold answer or the signature answer;
- a number in the question;
- 0, 10, 100 or 1000.

It is also removed if it is not a single GPT-2 token, with or without a leading space; that check is recorded by the engine. The correct counterparts are tracked the same way.

**Item-specific hit.** An item scores if a decoded number equals one of its own targets. The shuffled-item baseline scores it against other items' targets, averaged over 20 derangements, and the item-specific hit is the actual hit minus this baseline. The correct counterparts are filtered in the same way.

Also reported:
- the numeric-token rate per loop;
- slip / (slip + gold);
- slipped values anywhere in the top-5.

## Statistics (as run 2)

- Hierarchical bootstrap: seeds, then items; seed-paired; one-sided tests.
- Ratios are computed on one column mask. Their intervals are the **wider** of the bootstrap interval and the seed t-interval (4 seeds, t = 3.182).
- Per-seed denominators below 0.03 are dropped. With fewer than min(3, seeds) valid seeds, no interval is given, which makes the class UNCLEAR.
- **Confirmatory** means: Holm p < .05 over {M1, M2, M3} for pair L, CI > 0, and every seed positive.

## Pre-registered tests and verdicts

**Gates.**
- **g1:** RRRR, KKKK and the C1 identity cells reproduce the normal latent answers ≥ 95% on every seed. Otherwise the verdict is INVALID.
- **g2:** E ≥ 0.10 with lower CI > 0. Otherwise the verdict is UNINFORMATIVE.

**Stage classes**, for X ∈ {Qt, T, Qd, D}:

**NEEDED** = the lower bound of N_X ≥ 0.5, and all four conditions hold:
- (i) the other-seed rule model in X keeps ≥ 80% of r(RRRR);
- (ii) gold recovery has lower bound ≥ 0.3;
- (iii) the swap is specific: its extra "other" answers are ≤ half the rule answers it removes;
- (iv) no breakage: the cell's accuracy on the 300 normal problems is ≥ 0.9 × min(accuracy of RRRR, accuracy of KKKK). Missing normal-problem data counts as a failure.

The other classes:
- If the lower bound is ≥ .5 but a condition fails, the class is **UNINTERPRETABLE** (with the reason).
- If (i) fails, the class is always UNINTERPRETABLE.
- If the upper bound of N_X is < .25, the class is **NOT NEEDED**.
- Otherwise it is **UNCLEAR**.
- N > 1.2 is flagged.

**Confirmatory tests (pair L).**
- **M1**: r(KRKK) − r(KKKK) > 0, and ≥ 0.1·E. The minimum effect is part of "confirmed". This tests whether the rule model's BOT and thought steps alone add rule answers.
- **M2**: the item-specific slip hit in K>R minus that in K>K is > 0. Here K>R means R's step weights running on K's question memory, and K>K means K's own. This tests whether the slipped value appears in the thoughts the rule model computes from a normal question memory.
- **M3**: r(KRRR) − r(RKRR) > 0, which equals (N_T − N_Qt)·E. This is the direct paired contrast of the thought steps against the question memory they read. The M3 share is this difference divided by E.

**Named verdict.** The sufficiency of the question memory is measured on the same readout scale as S_T* (below):
**S_Qt\* = [r(RKKK) − r(KKKK)] / [r(RRKK) − r(KKKK)]**, which requires the S_T* denominator gate. Normalising by E would let K's decoder cap it, which would tilt the verdict towards (a).
- **COMPUTED (from a normal question encoding):** T NEEDED, Qt not NEEDED, M3 confirmed, M3 share lower bound ≥ 0.4, and S_Qt\* upper bound < 0.25. A qualifier then says where:
  - **AT THE BOT STEP** (the first pass after reading the question), if step 0's necessity has lower bound ≥ 0.5, or the prefix curve from the control's question memory makes ≥ half its full rise at j = 1;
  - **IN THE THOUGHT STEPS**, if step 0's upper bound is < 0.25, or ≥ half the rise comes after the BOT step;
  - otherwise **IN THE BOT + THOUGHT STEPS**.
- **ENCODED WHILE READING THE QUESTION; THE THOUGHTS RELAY IT:** Qt NEEDED, M3 share upper bound ≤ −0.4, and S_Qt\* lower bound ≥ 0.25.
- **NEEDS BOTH:** Qt and T NEEDED.
- **APPLIED AT THE ANSWER STEP:** D NEEDED, and Qt and T NOT NEEDED.
- Otherwise: **NOT RESOLVED**, with all N values and classes reported.

For W and H, "confirmed" means CI > 0 with every seed positive; these pairs are not in the Holm family. Pair H, whose decoder held most of the effect in run 2, is the built-in check that the factorial detects a non-thought locus.

**Sufficiency.** S_T* = [r(KRKK) − r(KKKK)] / [r(RRKK) − r(KKKK)]. This compares R's thoughts computed from K's question memory with R's thoughts computed from its own, both read out by K. It is 1 − the relay share.
- The denominator must be ≥ 0.05 with lower CI > 0; otherwise NOT ASSESSABLE.
- **ALONE CARRY WHAT THE RULE MODEL'S OWN THOUGHTS CARRY:** lower bound ≥ 0.5 and M1 confirmed.
- **NOT SUFFICIENT:** upper bound < 0.25.
- Otherwise **PARTIAL**.

S_X/E is reported as descriptive; K's decoder caps it.

**Lens.**
- **NOT ASSESSABLE** if R's own item-specific slip gain (R>R vs K>K) is < 0.05 or its CI includes 0.
- **THE SLIP IS VISIBLE IN THE THOUGHTS:** M2 confirmed, and K>R's gain is ≥ 50% of R>R's (point estimate).
- **ONLY PARTLY:** M2 confirmed only.
- Otherwise **NOT SHOWN**.

The per-layer grid is descriptive; GPT-2's lens is unreliable in early layers.

**Steps.** These require E_T ≥ 0.10 with lower CI > 0; otherwise NOT APPLICABLE.
- **LOCALISED TO STEP k:** n_k's lower bound ≥ .5, and every other step's upper bound < .25.
- **SEVERAL STEPS:** some step has a lower bound ≥ .25.
- **DISTRIBUTED:** no step has a lower bound ≥ .25, and every upper bound is < .5.
- Otherwise **UNRESOLVED**.

**Unseen problems (SYN-T).**
- The 16 main cells are run, with SYN's own identity gate.
- Stage classes are computed from the N intervals only (without conditions (i)–(iv)), and only if E_syn ≥ .10 with lower CI > 0.
- **Consistent** means the T and Qt classes match the probe's interval-only classes.

## Expected cost

Each MECH job runs 64 probe cells from 46 loops, the same plan on 300 normal problems, and 16 SYN cells, in about 15 minutes. Training totals about 4 GPU-hours. The whole run is about 3.5 h of wall time on T4 × 2.

## Known limits

- One model: GPT-2 124M.
- Mixing stages is an intervention the model never saw. The other-seed control mostly bounds seed-level mismatch (in run 2, cos(R, r) was 0.97 against 0.91 for cos(R, K)). Breakage is checked directly on normal problems.
- The probe items are CODI training data; SYN-T is the unseen check.
- Related work:
  - SCIT (arXiv 2608.27265) interchanges cache segments between *inputs* on CODI-GPT2, and finds late-layer value suffixes carry arithmetic.
  - Liang & Pan (arXiv 2602.00449) find that CODI forms bridge states at BOT and the early thoughts.

  Runner 3 instead interchanges *weights* between a rule-trained and a control model, stage by stage, to localise a trained-in behaviour change.

## Changes after the council review

1. The BOT step moved from the question stage into T. Direct cells were added.
2. The question memory is split into the part the thoughts read (Qt) and the part the decoder reads (Qd).
3. NEEDED now also requires gold recovery, specificity and no breakage on 300 normal problems. The pure other-seed control is too weak on its own.
4. M3 was added: a direct paired contrast of thought steps against question memory. The named verdicts now also require the sufficiency pattern (S_Qt).
5. The sufficiency estimand changed to S_T*, since the old S_T/E was capped by K's decoder.
6. Lens targets are filtered (single-token values, not question numbers, not the answer, not generic round numbers) and scored against a shuffled-item baseline. The numeric-token rate and top-5 rate were added.
7. Per-step: the E_T gate is ≥ .10, the BOT step was added, and DISTRIBUTED needs every upper bound < .5 (otherwise UNRESOLVED). The prefix curve from the control's question memory was added.
8. Ratio guard: per-seed denominators below 0.03 are dropped, and ratios use one column mask.
9. The C1 identity cells are now part of g1. The SYN identity gate was added. "Consistent" replaces exact class equality.
10. Attention vs MLP banks and the question-memory distance were added.
11. Verification round (Skeptic and Alchemist re-review), all applied before any data:
    - S_Qt\* is on the readout scale; S_Qt/E would have made "relayed" nearly unreachable.
    - The BOT-step qualifier was added.
    - COMPUTED requires Qt not NEEDED.
    - The M1 minimum effect is now part of confirmation.
    - SYN is compared on interval-only classes.
    - The shuffled baseline is averaged over 20 derangements.
    - Gold counterparts are filtered.
    - Missing breakage data now fails (iv).
    - An empty-interval guard was added to the ratio.
12. Engineering:
    - question snapshots are stored contiguously (1.5× less memory);
    - an assert checks SAVE_AT against EPOCHS;
    - `use()` cache invalidation;
    - the self-check memory bar is now 13 GB.
