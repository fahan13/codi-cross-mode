# Brief: natural dose/unit fault audit (run 20)

Date: 2026-12-19. Supervisor: thread session. Asked by Fahan (thread root 14:45Z): "first brainstorm and understand the
idea and refine it and once u have locked it down plan and once the plan is down then begin".

## Goal in Fahan's words
"get an official dose sheet and freeze it. then make up question bank for these unit questions and even sample relevant
ones from medcalc. then run our codi qwen on it and see if it gets any wrong. then we fix it using revert if it does."
Story = fault catching and fixing in a real domain (one unit off in a dose can be disastrous), NOT accuracy.

## Already locked (Fahan + coordinator, 2026-12-19)
- Freeze an official dose/unit sheet AND the question bank (templated + sampled MedCalc-Bench Dosage/Lab items) before
  the model sees them.
- Untouched Qwen3-1.7B (think vs fast), not our fine-tuned copies.
- Screen go rule: go if >= 3 sheet facts are wrong in FAST mode (fast-only -> self-repair route; both modes wrong -> spec
  two-step route). Stop only if too few natural faults.
- Full run: REVERT vs placebo vs spec-in-prompt, 3 seeds, per-fact caught/fixed card. No direct GPT-4 comparison.
- Screen ~1-2 GPU-h on Kaggle T4 x2, back by ~22 Dec (report due 28 Dec).

## Pilot evidence we already have (run 19 SCREEN, untouched Qwen3-1.7B, read from xmode19_results.zip results/SCREEN.json)
- Bare quiz, 29 official-sheet facts (incl. g>mg, kg>g, l>ml), 3 phrasings, both modes: 29/29 right in BOTH modes.
- Templated word problems (10 per fact): fast mode right 0.1-0.8 per fact, but fast_templated_fault = 0 for every fact
  (the fast mode never landed on the wrong-factor answer x10/x100/x1000). Its errors are other errors (arithmetic etc.).
- => Basic SI prefix facts are KNOWN. Natural faults, if any, must come from (a) rarer clinical facts (mg<->mcg in
  context, glucose mmol/L<->mg/dL x18, creatinine x88.4, opioid MME factors, lb<->kg 2.2) or (b) knowing a fact but
  MISUSING it (direction flip mg->mcg divided instead of multiplied, tenfold slip) = the open "recite-but-misuse" gap.

## Idea v0 (to refine)
1. Dose sheet (frozen, official, hashed): SI mass/volume prefixes (NIST SP 811), CDC 2022 opioid MME conversion factors
   (codeine 0.15, fentanyl patch mcg/hr 2.4, hydrocodone 1, hydromorphone 5, methadone 4.7, morphine 1, oxycodone 1.5,
   oxymorphone 3, tapentadol 0.4, tramadol 0.2), glucose mg/dL = mmol/L x 18, creatinine umol/L = mg/dL x 88.4,
   lb = 0.4536 kg, weight-based dose (mg/kg x kg), concentration to volume (mg / (mg/mL)). ~25-35 facts.
2. Question bank (frozen): per fact (a) bare quiz 3 phrasings, (b) applied templated dose questions (convert, weight-
   based dose, concentration->volume, daily total, MME total), gold computed from the sheet; (c) MedCalc-Bench v1.2 test
   Dosage (40) + unit-heavy Lab items as a side probe.
3. Fault definition (natural, no planting): a sheet fact is FAULTY in a mode if the bare quiz is wrong (majority of 3)
   OR the applied fast answers show a UNIT SIGNATURE (answer = gold x 10^±k, or gold x/÷ factor^2 = direction flip,
   or another sheet factor used) on >= X% of its items. Report bare-wrong and applied-misuse separately.
4. Screen (untouched model, ~1-2 GPU-h): both modes on (a)-(c). Go rule as locked.
5. Full run (later, 8-12 GPU-h): frozen REVERT (run 19 tool) with the dose sheet as spec; arms tool / placebo /
   spec-in-prompt / clean-fact no-damage; 3 seeds; per-fact caught/fixed card.

## Known engine constraints
- run 18/19 templates assume positive whole numbers; arith2 NUM regex accepts decimals; the table checker reads
  "unit a = v unit b" entries. MME/glucose/creatinine/lb factors are decimals.
- REVERT's audit today = bare quiz; applied misuse is not detected (s1_check only covers written-mode bare failures).
- HF is blocked in the cloud container; the HF MCP can read MedCalc-Bench v1.2 (ungated, cc-by-sa-4.0); Kaggle has internet.

## Panel for idea lock (sized to stakes: a new run design)
agentic-council Skeptic (risks, stats), Alchemist (ML recipe, measurement), Strategist (story/scope/timeline);
16-minds ENTP (attack the premise). Each writes `panel-<name>.md` here.

## Done looks like
Locked idea (idea_locked.md) -> DESIGN20.md + PLAN -> screen notebook built and tested locally -> Fahan told what to run.
