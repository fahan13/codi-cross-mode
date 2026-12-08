# Related work: filtered self-training, and what our repair step owes to it

Written 2026-12-08 for the report's related-work section. Plain language. Our repair step: the model's thinking (written) mode
answers unlabeled questions, a checker throws out answers whose working looks wrong, and the fast (hidden) mode is briefly
trained on what is left. Mechanically, that is filtered self-training. This note says who did what first, where we differ, and
which tricks are worth borrowing.

## The honest overlap

The recipe "generate with reasoning, filter, fine-tune on what is left" is old and well established (STaR 2022, ReST 2023,
rejection-sampling fine-tuning 2023). Even the specific version "same model, reasoning mode teaches the direct-answer mode,
filtered without labels" was done by Meta in 2024 (Distilling System 2 into System 1, below). **We should not claim the repair
recipe as new.** What is ours:

1. The setting: a fault planted in one mode (the hidden/fast one), measured leaking into the other (the written one).
2. The question: can a check on the *written* mode clean labels well enough to repair the *hidden* mode, with no clean answers
   from outside? Most prior work filters with known answers or majority vote and aims to improve accuracy, not to remove a
   specific planted fault.
3. The evidence about filters: unfiltered self-training repaired only about half (runs 10b/11: F 0.48-0.49), a calculator filter
   repaired almost all (run 11: F 0.96), and a filter blind to the fault did no better than a random subset (run 12). That makes
   "the filter must see the fault" a measured result, which the literature mostly assumes.
4. Latent reasoning: CODI itself trains its latent mode from its written mode (self-distillation). We found no paper that uses
   the written mode to *repair* a latent or fast mode after a fault.

## The main papers

| work | one line | how it differs from ours | worth borrowing |
|---|---|---|---|
| STaR, Zelikman et al. 2022 ([2203.14465](https://www.alphaxiv.org/abs/2203.14465)) | Model writes rationales, keeps those that reach the **known** right answer, fine-tunes, repeats. For failures, it is shown the answer and writes a rationale for it ("rationalization"). | Needs gold answers both to filter and to rationalize. Aims at accuracy, not at removing a fault. One mode, not two. | Iterating rounds. A label-free form of rationalization: when our checker flags a trace, re-ask with the checker's note ("check the unit conversion") and keep the fixed trace instead of throwing the question away. |
| LMSI, "Large Language Models Can Self-Improve", Huang et al. 2022 ([2210.11610](https://arxiv.org/abs/2210.11610)) | No labels: sample many CoT answers, keep high-confidence majority-vote answers, fine-tune. | The closest label-free precedent. Its filter is agreement, which cannot see a systematic fault (the faulty model agrees with itself). | A confidence threshold on agreement as a cheap extra filter for noise, not for the fault. |
| Rejection-sampling fine-tuning (RFT), Yuan et al. 2023 ([2308.01825](https://arxiv.org/abs/2308.01825)) | Sample several solutions per question, keep the correct ones, remove duplicate reasoning paths, fine-tune. | Gold answers. Shows that more *distinct* correct paths help. | Keep up to k distinct traces per question instead of one; drop near-duplicates. |
| ReST, Gulcehre et al. 2023 ([2308.08998](https://www.alphaxiv.org/abs/2308.08998)) and ReST-EM ("Beyond Human Data"), Singh et al. 2023 ([2312.06585](https://arxiv.org/abs/2312.06585)) | Grow (sample) then Improve (filter by a reward, fine-tune), repeated; ReST-EM frames it as EM with a binary reward. | Reward from a checker of the final answer, usually with gold answers. They report most of the gain in the first one to three rounds and overfitting after. | Iterate our repair two or three rounds, refreshing labels from the repaired model; stop when held-out accuracy stops rising. Raise the filter threshold across rounds. |
| Expert iteration (Anthony et al. 2017, [1705.08439](https://arxiv.org/abs/1705.08439); Polu et al. 2022 for maths proofs, [2202.01344](https://arxiv.org/abs/2202.01344)) | A slow, careful "expert" (search, or a proof checker) produces targets; a fast policy learns them; repeat. | The closest picture of our two modes: thinking = expert, fast mode = apprentice. Their checker (a proof assistant) is perfect; ours is not. | The framing itself, for the introduction. |
| Distilling System 2 into System 1, Yu et al. 2024 ([2407.06023](https://www.alphaxiv.org/abs/2407.06023)) | Same model: run a slow reasoning method on unlabeled inputs, keep outputs that are self-consistent (majority vote, or stable when the input is reshuffled), fine-tune the direct-answer mode on them. | **Structurally the same as our repair.** Differences: their filter is consistency, not a checker of the working; they aim to improve System 1, not remove a planted fault; and CoT on GSM8K did *not* distil for them (Llama-2-70B), while our repair does work on GSM8K-style questions. | Their ablation is the same as ours: filtered beat unfiltered (98% vs 87.5% on one task). Consistency under input rewording (reorder or rephrase the question, keep only labels that do not change) is a cheap filter we have not tried. |
| V-STaR, Hosseini et al. 2024 ([2402.06457](https://arxiv.org/abs/2402.06457)) | Keeps the *wrong* self-made solutions too and trains a verifier on right vs wrong. | Gold answers decide right and wrong. | Our flagged traces are free negatives: a preference loss (good label over flagged label) might repair faster than plain fine-tuning on the kept labels. |
| Quiet-STaR, Zelikman et al. 2024 ([2403.09629](https://arxiv.org/abs/2403.09629)) | Learns to generate hidden rationales at every token, rewarded by how much they help predict the text. | Hidden reasoning that is trained, not inspected or repaired. | Only as related work on hidden reasoning. |
| CODI, Shen et al. 2025 ([2502.21074](https://www.alphaxiv.org/abs/2502.21074)) | Trains a latent-reasoning mode by self-distillation from the same model's written CoT. | Our base. CODI uses the written mode as a teacher once, with gold data; we use it again, label-free and filtered, to repair the latent mode. | Our repair can be described as "CODI's teacher signal, re-used after deployment with a checker in place of gold data." |
| Self-rewarded training (SRT), Shafayat et al. 2025 ([2505.21444](https://www.alphaxiv.org/abs/2505.21444)); TTRL, Zuo et al. 2025 ([2504.16084](https://arxiv.org/abs/2504.16084)) | RL with majority vote as the reward, no labels. Works at first, then collapses: the model learns to give the same answer to everything. | Online RL with an evolving labeler; we use one round of offline labels. | Two warnings that support our design: labels from a **fixed** model were stable where self-updating labels collapsed, and keeping only questions where the vote is confident (at least 60% agreement) delayed collapse. If we iterate rounds, watch for collapse. |
| Learning to reason by EM, 2025 ([2512.20169](https://www.alphaxiv.org/abs/2512.20169)) | Treats the rationale as a hidden variable; shows filtered self-training is a reward-filtered EM step. | Theory, gold rewards. | One sentence in the method section: our repair is one filtered EM step where the filter is a checker, not a reward from gold answers. |

## Removing faults and backdoors by further training

| work | one line | relevance |
|---|---|---|
| Sleeper Agents, Hubinger et al. 2024 ([2401.05566](https://arxiv.org/abs/2401.05566)) | Planted backdoors survived standard safety fine-tuning and RL. | The pessimistic baseline: our fault is much simpler (no hidden trigger), so it is no surprise it can be trained out; say so. |
| Suppressing misaligned behaviours durably (PEARL), He, Jiang et al. 2026 ([2611.05358](https://www.alphaxiv.org/abs/2611.05358)) | Planted "model organism" faults (including in Qwen3-4B) removed by SFT, GRPO or unlearning, then tested for **durability**: does the fault return after more training? SFT suppression often came back; training from partly-faulty starting points was more durable. | The closest fault-removal setting. Their durability test is cheap for us: after the repair, train briefly on the faulty data again (or on unrelated data) and see whether the fault returns. A reviewer will ask. |
| Correct, don't delete, 2026 ([2609.37624](https://www.alphaxiv.org/abs/2609.37624)) | Reports that training on corrected versions of bad examples beat simply removing them, for an emergent-misalignment fault (abstract only read). | Supports turning flagged labels into corrected ones (the label-free rationalization above) rather than only dropping them. |
| Model collapse, Shumailov et al. 2024 ([2305.17493](https://arxiv.org/abs/2305.17493)) | Repeated training on a model's own outputs loses the tails of the distribution. | Why we keep one short round and check side effects on normal questions (our "NO DAMAGE" rows). |

## Tricks ranked by how cheaply they could help our repair

1. **A durability check** (from PEARL): no new method, one extra job per seed. Strengthens any repair claim.
2. **Fix, don't drop** (STaR rationalization without answers, and "Correct, don't delete"): re-ask flagged questions with the
   checker's note and keep traces that then pass. More kept labels, and labels that show the right conversion.
3. **Two or three rounds** (ReST-EM): may push run 12's partial repair (F about 0.57) higher, but watch for collapse (SRT) and
   stop when held-out accuracy stops improving.
4. **Flagged traces as negatives** (V-STaR, preference training): a different loss, more work to build.
5. **Consistency filters** (LMSI, System 2 distillation): cheap, remove noise, but cannot see a systematic fault. Use them only
   alongside a checker that sees the fault.

## Suggested paragraph for the report (draft)

Our repair step is an instance of filtered self-training (STaR; ReST; rejection-sampling fine-tuning), and is closest to
Distilling System 2 into System 1 (Yu et al., 2024), where the reasoning mode of a model teaches its direct-answer mode on
unlabeled inputs. Unlike those works, we do not filter with gold answers or majority vote. Instead, a checker reads the written
working, and the goal is to remove a specific planted fault from the hidden mode rather than to raise accuracy. Our runs show
that the filter is what matters: unfiltered self-training repairs about half of the fault, a filter that can see the fault
repairs almost all of it, and a filter that cannot see it does no better than a random subset of the same size.
