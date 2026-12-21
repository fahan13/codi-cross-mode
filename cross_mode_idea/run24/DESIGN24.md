# DESIGN24: fair reads of "just put the sheet in the prompt" (pre-registered 2026-12-21, before any data)

## Question
How accurate is the untouched model when the official sheet is simply pasted into its prompt and it has room to answer, and at
what time per answer? Runs 20b, 20c, 20d and 22b compared REVERT with "fast + sheet" cut at 16 tokens. In run 20d 852 of 1,020 of those
answers, and in run 22b 45 of 96 on the notes, had no number straight after "The answer is" (own count from the raw rows, 2026-12-21), so that
read may understate the baseline. This run settles what may be claimed. Nothing is trained; the questions are not new, the reads are.
It is step 1 of the audit of the same day (docs/audit_2026-12-21/00_AUDIT_REPORT.md, section 4).

## Items (source/items24.json, made once from the filed zips by source/make_items24.py)
- fresh: run 20d's 360 applied questions on its 6 fresh facts, with the 29-fact sheet run 20d used.
- notes: run 22b's 96 hand-written notes, with the 18-fact sheet run 22b used.
- For each question the filed share right (over seeds) of REVERT, script labels, placebo and the 16-token read.
Run 23's 144 confirm notes are not in this run and stay unread.

## Reads (untouched Qwen3-1.7B, greedy, batch 16, all timed)
| read | what | tokens |
|---|---|---|
| U | fast, no sheet: speed reference, and a check that the filed answers repeat | 16 |
| UFSL | fast + sheet exactly as filed ("The answer is" started), only longer | 256 |
| UFSN | fast + sheet, started with "The answer is **" so a number comes at once | 16 |
| **UFSW** | no-think mode + sheet, asked to show its working and end with "The answer is <number>" | 512 |
| UFSR | as UFSW with only the one sheet line the question needs (a perfect lookup) | 512 |
| UFRN | as UFSN with only that one line | 16 |
| UTSL | thinking + sheet, larger budget (the filed 1,024 cut 43 of 96 notes); notes only | 2,048 |

## Reading rules
- Scored by run 20's frozen reader (FAST reads: first number; the others: number after the last "answer is", else box, else last
  number). Because working can be misread, the share with the right number **anywhere** in the answer is an upper bound.
- Difference = REVERT's filed share right minus the read, per question, 95% bootstrap CI over questions (4,000 draws).
- Verdict per set, first that holds: REVERT MORE ACCURATE (CI above 0 even against the upper bound); PASTING THE SHEET MORE ACCURATE (CI below
  0 with the reader); SIMILAR (CI within +-0.10); UNCLEAR.
- **Primary: UFSW on each set.** UFSR, UFRN, UFSL, UFSN and UTSL get the same rule and are secondary.

## What each outcome means, fixed now
- REVERT MORE ACCURATE: "REVERT beats pasting the sheet" may be written for that set.
- SIMILAR or PASTING THE SHEET MORE ACCURATE: REVERT's advantage over pasting the sheet on that set is time per answer only, and every place
  that says it is more accurate is corrected. The measured time ratio is given.
- If UFRN is SIMILAR to REVERT or more accurate, it is also as quick: a lookup of the right line is the better tool wherever that line can be found,
  and the write-up says so.
- UNCLEAR: both numbers are given and no winner is named.
- Run 23 v2 does not depend on this result: its rules are frozen and it repeats these reads on its own unread confirm notes. This
  run only fixes which comparison the write-up may lead with.

## Limits
One model. Questions and notes were written by us. REVERT in run 20d was trained on templates of these same 6 facts. REVERT's seconds are taken from U
(same model, same read). The lookup in UFSR and UFRN is perfect. Seeds: greedy reads have none.

## Cost
About 1-1.5 h wall on T4 x2, from run 22b's measured 0.125 s per generated token step at batch 16 (801 s for 96 notes in 6 batches): at most
4 s per answer at 512 tokens and about 17 s at 2,048. If the 2,048-token read runs out of memory it halves its batch, about 30 min more.
