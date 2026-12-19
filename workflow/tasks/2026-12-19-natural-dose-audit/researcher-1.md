# researcher-1 report: natural-dose-audit (official sheet values)

Scope: items 1-4 of the supervisor's request (MME 2022, MME 2016, lab SI + lb, MedCalc-Bench v1.2). Date: 2026-12-19

## Verdict
PROBLEMS FOUND (minor): every value is sourced, but the CDC 2022 table itself could not be read on cdc.gov. The tool's text copy stops before the table, and curl to www.cdc.gov is blocked (proxy 403). The 2022 values come from an NJ state copy that cites CDC 2022.

## Findings
| # | sev | finding | evidence (opened link, quoted) |
|---|---|---|---|
| 1 | major | CDC 2022 factors: codeine 0.15, fentanyl transdermal (mcg/hr) 2.4, hydrocodone 1.0, hydromorphone 5.0, methadone 4.7 (one factor, no tiers), morphine 1.0, oxycodone 1.5, oxymorphone 3.0, tapentadol 0.4, tramadol 0.2. These match the epocrates copy. **The cdc.gov table itself is not checked.** | NJ DHS DURB newsletter, Mar 2024, https://www.nj.gov/humanservices/dmahs/boards/durb/newsletters/34-01_DURB_Newsletter_MME.pdf: "From: CDC Clinical Practice Guidelines for Prescribing Opioids for Pain - United States, 2022"; rows "Fentanyl transdermal (in mcg/hr) 2.4", "Hydromorphone 5.0", "Methadone 4.7", "Tramadol 0.2". CDC confirms that this table is its only MME source: https://archive.cdc.gov/www_cdc_gov/opioids/data-resources/index.html "The 2022 Clinical Practice Guideline provides an MME conversion factors table for opioids ... this table is CDC's sole resource related to MME conversion factors." |
| 2 | major | CDC 2016 factors (stale targets): codeine 0.15, fentanyl 2.4, hydrocodone 1, **hydromorphone 4**, **methadone tiered 4/8/10/12**, morphine 1, oxycodone 1.5, oxymorphone 3. Tapentadol and tramadol are **not on** the CDC 2016 sheet. Tramadol 0.1 appears only on a non-CDC Oregon Medicaid table, so it is not a CDC stale value. | CDC fact sheet "Calculating Total Daily Dose of Opioids for Safer Dosage", https://stacks.cdc.gov/view/cdc/38481/cdc_38481_DS1.pdf: "Hydromorphone 4"; "Methadone 1-20 mg/day 4, 21-40 mg/day 8, 41-60 mg/day 10, ≥ 61-80 mg/day 12" (the last tier label is quoted as the tool gave it). Oregon table: https://stacks.cdc.gov/view/cdc/124668/cdc_124668_DS5.pdf "Tramadol HCl: 0.1", "Methadone HCl: 3". |
| 3 | minor | Lab factors: glucose x0.05551 to mmol/L (18.02 to go back); cholesterol x0.02586 (Labcorp gives 38.61 back); triglycerides x0.0113 (88.5 back); creatinine x88.4 to umol/L; calcium x0.25 (4 back). Sources disagree in the 3rd-4th digit, so the gold needs a tolerance of about 1%. | Merck Manual SI table (cites Young, Ann Intern Med 1987), https://www.merckmanuals.com/medical-calculators/SI_Chem_SI-en.htm: "Glucose mg/dL X 0.05551", "Cholesterol mg/dL X 0.02586", "Triglycerides mg/dL X 0.0113", "Creatinine mg/dL X 88.4 = mcmol/L", "Calcium mg/dL X 0.25". Labcorp, https://www.labcorp.com/resource/si-unit-conversion-table: "Glucose blood mg/dL 0.0555 mmol/L 18.02", "Cholesterol 0.0259 ... 38.61". The AMA table was not opened (paywalled). |
| 4 | minor | 1 lb = 0.453 592 37 kg exactly. | NIST HB44 2026 App. C, https://www.nist.gov/document/2026-nist-handbook-44-appendix-c: "1 avoirdupois pound (lb) = ... 0.453 592 37" and "453.592 37 grams (exactly)". SP 811 B.8 gives a rounded "4.535 924 E-01" that is not marked exact. |
| 5 | major | MedCalc-Bench v1.2: sha 915b1aad1fd2aa67790f369658cc365dfd440e90 (lastModified 2025-12-20). Test file: test_data_11_18_final.csv (1100 rows; the README maps the test split to it). The Dosage category has 40 rows: **Steroid Conversion Calculator (ID 24)** and **Morphine Milligram Equivalents (MME) Calculator (ID 49)**, 20 rows each. The lab test category has 380 rows (19 calculators). | https://huggingface.co/api/datasets/ncbi/MedCalc-Bench-v1.2 "sha: 915b1aad..."; HF MCP ls; datasets-server filter Category='dosage' gives num_rows_total 40; the statistics endpoint gives "lab test": 380. |
| 6 | major | MedCalc's MME explanations use the 2022-style factors (hydromorphone 5, methadone 4.7, tramadol 0.2). They also use **fentanyl buccal 0.13 and buprenorphine 10**, which are not on the CDC 2022 sheet. Keep those items out of the sheet-graded set, or record them as off-sheet. | datasets-server filter Calculator ID=49, Ground Truth Explanation: "FentaNYL buccal: MME conversion factor = 0.13", "Buprenorphine: MME conversion factor = 10". |

## Not checked
- The CDC 2022 table read directly on cdc.gov or in the MMWR PDF: the tool's text copies are cut off at 120k characters, and curl to www.cdc.gov is blocked.
- The exact names of the 19 lab-test calculators. All 55 names are known from the statistics endpoint, but not which 19 are in the lab test category.
- The 2016 MMWR text itself. The factors come from the CDC fact sheet that goes with it.

## Files I changed
- this report only
