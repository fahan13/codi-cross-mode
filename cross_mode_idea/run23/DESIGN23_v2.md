# DESIGN23 v2: run 23 re-frozen before any data (written 2026-12-21)

Why: a review of run 20d (2026-12-21) compared run 23 with the recipe that passed there and found one mismatch (training length)
and one unfair baseline read (fast + sheet cut at 16 tokens). No model has read the run 23 confirm or training notes, and the
first notebook was never run, so nothing is seen here. DESIGN23.md stays the design; this note lists the only changes. Code: source/run23v2.py,
source/analysis_x23v2.py. The first notebook (hash e1279531...) must not be run.
The independent audit of the same day (docs/audit_2026-12-21, section 4) asks for the same fair reads.

## Unchanged
The notes and their hashes (NOTES_FREEZE.txt), all arms of DESIGN23 section 3, the KEEP rule, seeds, learning rate, batch size,
the capacity gate and its 0.30 bar, the reader, the verdicts H1-H3 and their rules. The frozen analysis runs first and unchanged,
so the H1-H3 intervals are what analysis_x23.py gives on the same data; everything below is added after it.

## Changed: training length
Every notes arm (NTOOL, NPLAC, NORACLE) trains round(2400 x pool size / 844) steps. The pool is the 1,600 training notes + the
v2 pool (316 questions) = 1,916, so **5,448 steps** instead of 2,400. The 20d pilot picked 2,400 steps on an 844-question pool
(11.4 passes over the data); run 20d (3,594 steps) and run 22 v2 (899 steps) both scaled it that way. A flat 2,400 gives the
capacity gate 5.0 passes, so a CAPACITY STOP could have meant "trained too little". Same steps for all three arms, whatever
share of the labels is kept (as run 20d). V2TOOL stays at 899.

## Added: extra reads (descriptive, no verdict uses them)
All are the untouched model except AFTER. All are timed.

| read | what | on | why |
|---|---|---|---|
| UFSN | fast + sheet, the answer started with "The answer is **" (16 tokens) | confirm, dev, run 22 formats | the old read (UFS, kept) often spends its 16 tokens on words |
| UFSW | no-think mode + sheet, asked to show its working and end with "The answer is <number>" (512 tokens) | confirm, dev, run 22 formats | the strongest fair "just paste the sheet" baseline |
| UFSR | as UFSW with only the one sheet line the note needs | confirm, dev | "just look the fact up first", with a perfect lookup |
| UFRN | as UFSN with only that one line | confirm, dev | the same lookup at full fast-mode speed |
| UTSL | thinking + sheet, 2,048-token budget | confirm | the teacher's 1,024 budget cut 43 of 96 notes in run 22b |
| UTG | thinking mode, 64 GSM8K questions | GSM8K | reference for AFTER |
| AFTER | the thinking mode of the first NTOOL seed after the repair: sheet in prompt on the dev notes, and the same 64 GSM8K questions | dev, GSM8K | "no damage to the written mode" was never checked for this recipe |

Facts behind the first two rows (own count from the raw rows): the old 16-token read has no number straight after "The answer is"
in 45 of 96 notes and 126 of 128 format questions in run 22b, and 852 of 1,020 answers in run 20d. In run 22b no digit at all appears in 4 of 96
and 23 of 128. The rest hold some number later in the 16 tokens, which the reader takes.

How they are read, fixed now:
- NTOOL and V2TOOL minus UFSN, UFRN, UFSR, UFSW on confirm and dev, UTSL minus NTOOL and UTSL minus UTS on confirm, with 95% CIs.
  "As good as" below means the interval lies within +-0.10; "better" means it lies wholly on one side of 0 (run 24's rules).
- Answers that show working can be misread by the frozen reader (it takes the last number when no "answer is" or box is found).
  So for the sheet reads the share with the right number **anywhere** in the answer is reported too, as an upper bound.
- "REVERT on notes beats pasting the sheet" is written only if the NTOOL - UFSW interval is above 0 against that upper bound.
  If UFSW is as good as or better than NTOOL with the normal reader, REVERT's advantage over pasting the sheet is speed only,
  and the write-up says so. In between: unclear, both numbers are given. The same three rules hold for UFSR and UFRN;
  if UFRN is as good as NTOOL it is also as quick, and a lookup is the better tool wherever the right line can be found.
- If UTSL is better than UTS, "thinking + sheet" in the write-up is quoted at both budgets.
- AFTER against the untouched thinking mode (UTG; run 22b's UTS on the same dev notes): one seed, so shares only, no interval.
  If the run is stopped between NTOOL's first seed and this read, a resume does not make it up: it is reported as not read.
- How often each read is cut short is reported.
The three NTOOL adapters are saved in the notebook's output (`adapters/`, not in the results zip), so a later read needs no retraining.

## Limits to state with the result
- GSM8K in fast mode has almost no room to fall (untouched 0.055 in run 22b, 0.038 in run 20d), so it cannot show damage; AFTER is the better check.
- The labels are made once and shared by the three seeds, so the per-seed spread does not contain label noise.
- 14 confirm notes share an 8-word run with a training note and 131 of 144 confirm regimens also occur in training (NOTES_FREEZE.txt).

## Cost
About 7-8 h wall on T4 x2 (estimate from run 22b's and 20d's 0.42-0.45 s per step and 8.35 s per teacher answer; not measured
for these notes). A CAPACITY STOP ends it after ~2 h. It fits one 12 h session; a stopped run resumes.
