# Novelty check of the final REVERT version (2026-12-25)

What was checked: the claims in `revert_definition.md` after run 30, against papers up to 24 December 2026.
It replaces the verdict part of `novelty_mix_and_match_2026-12-19.md`; that file stays as history.

**Short answer.** The method is not new, in any of its steps. New, as far as we found, is a set of measured answers: a controlled test of when one mode of a
model can repair the other, the same recipe tried on faults nobody planted, and two comparisons (model labels against a script, nearby against general practice).
"New" below always means "we found no paper that did it", never "first".

## Claim by claim

| Claim | Closest papers | Verdict | What can be said |
|---|---|---|---|
| Thinking mode writes the answers, fast mode learns them | 2407.06023, 2607.22629, 2612.25461; now also 2612.31084 (18 Dec), which does it without labels on Qwen3-1.7B itself, for multiple-choice and typed decisions | NOT OURS | cite as known |
| The sheet is in the teacher's prompt and absent for the student | 2209.15189, 2412.14964, 2602.20574; 2611.37263 (Nov) trains both roles | NOT OURS | cite as known |
| Self-repair fails when the teacher shares the fault | 2611.06965 shows it for self-play with an answer key, on planted **and natural** false beliefs (Python) | principle NOT OURS | "known for self-play; we test it between two modes of one model" |
| The map across two modes: fault in fast only (34.8 to 2.3%), in both (39.2 to 38.0%), both plus the written fact (35.4 to 3.8%) | no paper found that plants the fault per mode and then repairs | LOOKS NEW | with its limits: the case "in both" was planted on one small model |
| Natural conversion faults, 0 to 65.9% on six fresh facts, with placebo, script and true-answer controls | 2601.19897, 2604.01951 and 2608.11660 teach new facts, without a slow and a fast mode to compare | LOOKS NEW as a measurement | third attempt, one 1.7B model, script labels 78.4% on the same questions |
| Repair follows label quality (r .98 over 17 facts) | in general known; 2611.35936 finds that plain fine-tuning on wrong solutions gives weaker students (in its image-and-text tests, not in its text-only ones), while on-policy self-distillation hardly cares | PARTLY | the per-fact measurement is ours, post hoc; do not call the principle new |
| Model-written labels beat a script's labels on new wording (57 against 34%) | 2407.11004 compares programs with LLM labels: programs do better on 5 of 8 data sets, tested on the same kind of text | PARTLY NEW, searched lightly | the change of wording is the new part; only 9 points [-1, 19] on answers never seen in training, and a parser per format gets 71% |
| Fine-tuning damages other skills, most of all close to the change | 2605.21127, 2612.17319; 2605.31317 (images), 2502.11441 (LLM unlearning) | NOT OURS | cite as known |
| Practising the model's own answers limits the damage | 1606.09282, 2605.26097, 2612.21572; 2611.32918 (Nov) does it for fact training, on Qwen3-4B without thinking among others | NOT OURS | cite as known |
| Nearby practice protects nearby facts, the same number of general answers does not (+27.1 points [22.9, 31.2], run 28) | 2609.28395 (translation): general practice leaves nearby skills broken, only practice on them helps, and it does not carry over to others. 2502.11441 (unlearning): the kind of neighbour matters. 2611.06965 names neighbour practice as an open question | PARTLY NEW | ours: same number of the model's own answers, in a fact repair, and tested on facts that were **not** practised. General answers were longer, so topic and length are not separated |
| Cutting the trained adapter to its strongest directions | 2604.27796 cuts a trained LoRA by singular values to a quarter of its rank; 2605.20296 keeps strong directions to undo damage; 2612.03595 shrinks the strongest ones instead | NOT OURS | cite as known |
| Practice and then the cut, together | no paper found that measures both together | WEAK | we never tested the two parts apart in the final version and did not show it beats run 28: report it as a result, not as a contribution |

## Corrections to what we said before
- 2611.06965 does not only plant beliefs. It also studies beliefs the model already had. "They plant, we take natural faults" is wrong as the difference.
  The difference is: two modes of one model, a written sheet as the source, and the cost on other skills.
- Learning without Forgetting (2016) alone is too thin a citation for the practice step. 2611.32918 is the closest and the newest.
- "Thinking teaches fast, on this small model" is taken as well (2612.31084).
- The name: no language-model method called REVERT turned up in the index or in a web search. Not a trademark or full-text search.

## Coverage
The searches ran on the alphaXiv index (arXiv, bioRxiv, medRxiv; newest hit 24 December 2026) and on the web, by claim, on 25 December. All papers above
except those already in `key_papers.md` were opened at the pages that bear on the claim, not read from cover to cover. 1606.09282 is cited through others.
Thinly covered: weak supervision and script labels, medical journals, papers under review that are not on a preprint server, and the last few days.
