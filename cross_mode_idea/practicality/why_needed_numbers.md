# Why a unit/dose audit is needed: citable numbers (checked 2026-12-19)

Every number below was read on the linked page this day. "(not read in full)" = abstract or summary page only.
These are motivation numbers: none is a baseline we beat. They come from other models and other tasks.

## Small open models on MedCalc-Bench (formula + note reading + arithmetic; accuracy, %)
Source: [MedCalc-Bench, Khandekar et al. 2024](https://doi.org/10.48550/arXiv.2406.12036), Table 2 (paper v4). Dosage = 2
calculators, 40 items (e.g. morphine equivalents); Lab = 19 calculators, 327 items (e.g. LDL in mg/dL).
| Model | Setting | Dosage | Lab | Overall |
|---|---|---|---|---|
| Mistral 7B | zero-shot CoT | 0.0 | 10.1 | 10.8 |
| Llama 3 8B | zero-shot CoT | 7.5 | 16.5 | 16.4 |
| Llama 3 8B | one-shot CoT | 2.5 | 34.9 | 27.1 |
| Llama 3 70B | one-shot CoT | 22.5 | 41.6 | 39.5 |
| GPT-4 | one-shot CoT | 37.5 | 51.7 | 50.9 |
Newer small models: Qwen3-8B 9.6%, Qwen2.5-7B 9.7% on MedCalc-Bench zero-shot
([Mao et al., MedCalc-Eval](https://doi.org/10.48550/arXiv.2510.27267), Table 5; that paper lists "incorrect unit conversions"
as an error type and cross-unit conversion as a remaining challenge). No published number for Qwen3-1.7B found.

## Direct dosing tests
- Paediatric weight/concentration dosing, 9 questions (mg/kg -> mL): Llama 3 8B 66.7%, GPT-4o and Claude 100%, nurses 93.1
  ([Levin et al. 2025, Pediatr Res](https://doi.org/10.1038/s41390-025-03980-8)).
- DoseBench, 230 OTC dosing questions: 14.0-60.5% of prohibited doses approved across 8 LLMs (timing/limits, not units)
  ([Kousar et al. 2026](https://doi.org/10.48550/arXiv.2606.04262)) (not read in full).

## Why one unit off matters (human errors, motivation)
- 252 tenfold medication errors in 5 years at one paediatric hospital (0.062 per 100 patient days), 22 with harm; causes
  include dose calculation, decimal points and extra zeroes; morphine the most reported drug
  ([Pediatrics 2012, "Tenfold medication errors"](https://doi.org/10.1542/peds.2011-2526d)) (not read in full).

## How to use this honestly
Say: small open models get medical calculations and dosing wrong often (numbers above), unit conversion is a named error
type, and tenfold errors harm patients. Do not say: our model beats any of these, or REVERT raises MedCalc accuracy.
Our own evidence would be the screen + REVERT run in natural_dose_fault_plan.md.
