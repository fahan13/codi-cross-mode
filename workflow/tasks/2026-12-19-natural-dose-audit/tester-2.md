BUGS FOUND

# tester-2 report: G-build slice 2 (sheet20.json + bank20.py/json), 2026-12-19

Own code: `cross_mode_idea/run20/source/test_g_build_bank.py` (golds re-derived from question TEXT by regex; does not use mult/pow). Run: `cd /tmp && python3 .../run20/source/test_g_build_bank.py` -> `RESULT 10 FAIL` (the 6 A12 target FAILs are the tier issue in finding 2, not separate bugs).

## Clean (evidence: same run)
- (2) all 360 applied golds match the text recomputation (rel <= 2e-5); (3) all asked units match; all golds > 0.
- (4) targets = pow10 x6, flip, none, stale, merged and gold-dropped as DESIGN s4; every target >= 5% from golds and from each other, bare items included.
- (6) `hash bank20.json 63bfe236...ba06b | rebuilds [63bfe236...ba06b, 63bfe236...ba06b]`.
- (1) MME 2022 values, hydromorphone stale 4, creatinine x88.4 (mg/dL->umol/L), kg>lb 2.2046 all match researcher-1.md; directions right.
- (7) no question states a factor or gold except trivial number coincidences (hydrocodone v=1 by design; "3 times a day" for oxymorphone).

## Findings
| # | sev | finding | evidence |
|---|---|---|---|
| 1 | major | Methadone reverse items: the stale target uses the tier of the GOLD mg, not the answer a 2016-tier user would give. A12_02 (470 MME): target 39.17, a 2016 user answers 47.0; A12_08 (235 MME): target 23.5, a 2016 user answers 29.375; A12_17 (376 MME): no self-consistent tier answer, target 31.33. So a real stale error is scored "wrong", not "hit" | bank20.py:74-75 (`tier2016(S, daily_mg)` with daily_mg = g, bank20.py:162); my methadone listing command, output above |
| 2 | minor | 2016 top tier runs to 1e9 mg/day; the source quotes "≥61-80 mg/day 12" only. A12_02/06/07/12/14/19 (100-200 mg/day) get stale x12 targets outside the source | sheet20.json methadone_tiers_2016; researcher-1.md finding 2 |
| 3 | minor | Triglycerides 88.57 is in neither cited source (Merck x0.0113 -> 88.50; 88.5 is also_right). Glucose 18.0 vs Merck 18.015. Both within 1.5%, so grading is unaffected; fix the attribution | test FAIL lines "sheet glucose/triglycerides" |
| 4 | minor | calcium also_right 4.008 is not in researcher-1.md (only "4 back") | test FAIL "also_right calcium" |
| 5 | minor | DESIGN s4 says "gold with <= 2 decimals"; 65/360 golds have more; bank20.py never checks `nice()` | test NOTE line |
| 6 | minor | Clinically implausible values: calcium up to 15 mmol/L and 378 mg/dL (17 of 20 calcium items, e.g. A07_07); "An infant weighs 42 kg" (A03_13), "An infant weighs 84 lb" (A03_15), "A toddler weighs 82 lb" (A03_02). Not ambiguous, but odd numbers may push the model off its usual habits | test NOTE lines; ranges at bank20.py:117-119, 170-180 |
| 7 | minor | "fentanyl" is in MICRO_DRUGS ("A tablet contains 0.5 mg of fentanyl") next to the fentanyl-patch MME fact; mixed context | bank20.py:103 |

No oral/IV or "total daily" ambiguity found: every MME item says "oral" or "transdermal ... mcg/hr", and n-a-day items say "total daily".

## Files changed
- added run20/source/test_g_build_bank.py; one line in run20/source/CLAUDE.md. check_context reports R5 for it until the file is git-added (checker reads the git index).
