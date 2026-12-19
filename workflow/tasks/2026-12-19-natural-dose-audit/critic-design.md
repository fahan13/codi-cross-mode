# Critic: G-design review of run20/DESIGN20.md, 2026-12-19

Verdict: NOT READY. Three blockers, each fixed by a DESIGN20.md edit before freeze. The shape is sound.

## Blockers
B1. The bare rule is not a fault rule (DESIGN20.md:56). "Wrong on >= 4/5" counts any wrong answer, including "none" (:53) and junk from the 16-token prefill. It needs no target and no consistency, so a GO can come from format failures. Fix: >= 4/5 numeric and wrong, with >= 3 of them the same value (within 1%) or a named target. Log "none" apart.

B2. Parsing is undefined. The design does not say which number is read in each mode. A right dose in another unit ("5 mg" when mcg was asked) scores as a 10^-3 hit (:45, :53). Fix: pre-register the parse rule per mode and parse the unit token. Right-under-its-own-unit goes in a separate "unit-label" category, not a hit.

B3. Undefined terms. wrong_share (:57): per fact? applied only? FAST only? Decoding: greedy or sampled? The methadone stale tier (:35): is it taken from the item's daily mg? Fix: define all three.

## Non-blocking
1. Hits are pooled over all targets. Five hits on five different targets are noise, not a belief that REVERT can repair. The binomial never binds: at p = 0.02, P(X >= 5 | 20) ~ 3.7e-5, far below 0.0028. Fix: report the modal target and require >= 3 hits on one target family.
2. Prefilled FAST is the right primary, because REVERT trains and reads it (:51-52). But it leaves no room to compute on the multi-step shapes. Fix: report FREE hits for each faulty fact, and pre-register a "prefill-only" label for facts with fewer than 2 FREE hits.
3. Wording: flip, no-conversion and decimal hits are misuse, not wrong facts (run 9). H1 (:16) should say "fault signature", and APPLIED-ONLY should be called "misuse".
4. STOP (:64): "knows these facts" overclaims. Say "no fact met the rule on this 18-fact sheet". Disclose that the sheet was picked after the pilot on this model (:11-13). FREEZE should record that no draft bank went through the real model.
5. MedCalc (:70-71): the category column and value are not named, "µ" could be U+00B5 or U+03BC, and the counts are not checked. I could not verify them (huggingface.co gave 403). Fix: name them, match both code points, assert the counts in screen20.py.

Rating: 6/10 as written, for B1-B3. 8/10 once those are fixed and point 1 is adopted.
