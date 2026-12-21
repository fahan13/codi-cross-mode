# How to write dose notes (run 23)

Write free-written clinical notes, each ending in a question that asks for the patient's TOTAL DAILY MME (morphine milligram
equivalents). The question wording must vary (e.g. "What is the total daily MME?", "how many morphine mg equivalents per day is
she on?", "Calculate MME/day.", "what's his MME", "Please compute the daily morphine equivalent dose.").

Hard rules for EVERY note:
1. Exactly ONE opioid in the note, from: codeine, hydrocodone, hydromorphone, methadone, oxycodone, oxymorphone, tapentadol, tramadol.
   It is taken on a fixed schedule (no PRN / "as needed" opioid, no second opioid, no fentanyl, no buprenorphine, no morphine itself,
   no IV/patch opioid). The opioid's name must appear in the text (a brand name is fine only together with the generic name, e.g.
   "Norco (hydrocodone/APAP 5/325)", "Tylenol #3 (codeine 30 mg)").
2. The daily opioid dose must be fully determined by the text: strength per unit (mg per tablet/capsule/mL dose), units per dose,
   and doses per day. Record them as mg_per_unit, units_per_dose, doses_per_day. Daily mg = product; it must be a whole or half number.
   For combination tablets (e.g. hydrocodone/APAP 7.5/325), mg_per_unit is the OPIOID part only (7.5).
   Frequencies can be written many ways: q4h (=6/day), q6h (=4), q8h (=3), q12h (=2), daily/qd (=1), BID (=2), TID (=3), QID (=4),
   "every 6 hours", "four times a day", "at 8am, 2pm and 8pm", "with each meal and at bedtime" (=4), "twice daily", number words
   ("two tablets three times a day"). Units per dose can be 1, 2, 3 or a half tablet ("1/2 tab", units 0.5) when the result is still a
   whole or half number of mg per day.
3. Add realistic distractor numbers: age, weight, vitals, labs, dates, times, other non-opioid meds with mg doses, tablet counts
   dispensed ("#90"), refills, pain scores, acetaminophen mg of combination tablets. Never state the MME, a conversion factor or
   the daily opioid mg total.
4. Notes are 2-8 lines, varied, realistic, plain clinical English with abbreviations. Each note must be different in wording,
   patient details and numbers. Do not reuse sentences across notes.
5. Use realistic strengths: codeine 15/30/60 mg; hydrocodone 2.5/5/7.5/10 mg (combo with APAP); hydromorphone 1/2/4/8 mg (or
   1 mg/mL liquid); methadone 2.5/5/10 mg (total daily methadone up to 60 mg); oxycodone 5/10/15/20/30 mg (IR or ER q12h, or
   combo 5/325, 7.5/325, 10/325); oxymorphone 5/10 mg IR, ER 5-40 mg q12h; tapentadol 50/75/100 mg IR, ER 50-250 mg q12h;
   tramadol 50/100 mg (ER 100/200/300 daily). Vary doses and frequencies widely within these.

Output: a Python file that builds the list with add(drug, style, text, mg_per_unit, units_per_dose, doses_per_day) calls and
writes JSON: {"notes": [ {id, drug, style, text, mg_per_unit, units_per_dose, doses_per_day}, ... ]}. Then run it with python3
and check: the count per drug is exactly as asked, every id is unique, every daily mg (product) is a whole or half number, every
text contains the drug name, and no text contains the word "MME =" or a number equal to the daily mg next to "mg/day" or "mg per day".
