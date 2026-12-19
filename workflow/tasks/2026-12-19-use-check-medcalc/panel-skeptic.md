# Skeptic panel review: R1-R3 (2026-12-19)

Sources: draft_recommendations.md, tester-1.md. I did not re-run offline_use_check.py.

## R1. Use check: CHANGE (keep it as a known limit with post hoc evidence. Do not report it as a fix.)
- **It does not answer the owner's question (High).** "a dozen is 12 ... 4 x 10" passes the check (tester #8). That is the exact case the owner raised. The report has to say this plainly.
- **The calibration is post hoc and may be circular (High).** The 0.10 cut was picked after the false alarms showed up. It keeps 3 of 24 facts: dozen, hour>minute, year>month. All 3 are planted-fault facts. What happens to the other planted facts (foot>inch, minute>second)? Not reported. Add one row per planted fact, or the filter looks tuned to the answer.
- **The baseline is weak (Medium).** CAL is one run, scored on raw thinking, while LABU is scored on final_trace. That is not like for like. Detection is 2 of 3 seeds (s82 scores 0.07).
- **No proven value yet (Medium).** In run 17 it changes no route, and every flagged fact was already in step 1 (tester #6). Allowed claim: "diagnostic signal, post hoc, n=3 seeds". Not allowed: "catches what the audit misses, so routing improves".
- A rule change after run 19 belongs in a new DESIGN file. Do not attach it to runs 17-19.

## R2. MedCalc-Bench: CHANGE (keep 50.9% as one line of context only. No "outperforms" in any form.)
- **No like-for-like comparison exists (Critical).** GPT-4's number is accuracy on 55 calculators with long patient notes. Ours are fault shares on planted unit faults. Any sentence like "beats GPT-4's 51%" is a false comparison and would cost the paper its credibility.
- **Check the version (High).** v1.2 exists because earlier labels had errors. If GPT-4's 50.9% is on v1.0, it cannot sit next to a v1.2 number. Before the figure is quoted, someone has to open the paper link and note the version (CLAUDE.md citation rule).
- **Floor-effect risk for the screen (High).** Qwen3-1.7B may score near zero in both modes on long notes. Most errors would then be extraction and reasoning, which a formula or dose spec cannot fix. Before spending 8-12 GPU-h, pre-register a go/no-go rule: think accuracy must be at least X, and the fast-minus-think gap at least Y on dose/unit items. The Dosage category has only 40 items, so expect wide intervals.
- Not before 28 Dec. It is a separate story line until the screen passes.

## R3. Practicality folder: KEEP the folder. DROP the pitch line.
- The folder is fine if it is clearly labelled "ideas, not results". The owner asked for it.
- **Drop the "13% Thought Crime" pitch (High).** It is uncited here (no opened link), and it compares a different fault, a different monitor and a different model. The draft already says "shown only if we run it". Keep it out of the folder until that run exists.
- The "must not claim" list should also cover: no clinical use, dose tables are unvalidated, and no accuracy-gain analogy to "0.5% gets a paper". We do not measure accuracy against an external baseline.
- Risk to the report: Fahan must not describe the dose sheet as built or tested.
