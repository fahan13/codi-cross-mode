# Task brief: full project audit, 2026-12-21

**Goal (Fahan's words):** "launch a proper audit of what we have done. Audit everything including interpretations results designs
and idea and process ... see if what we have stands and if what we have is what we should have. Also be critical but
constructive ... Check everything in repo for accuracy of information and relevance and stale Ness. After all this then
decide whether our revert is final or close to it."

**Scope.** Everything in the repo. The previous audit (cross_mode_idea/docs/audit_2026-12-17/) recomputed ~150 numbers of runs 4-17
and they matched: do not repeat that. Look at what it did not cover or what was never fixed.
**Out of scope.** Editing run23/ (another session is correcting and re-freezing it). No model can run here (no GPU, no Hugging Face).

**Audit first.** Nobody edits any existing file. Findings list a proposed correction; Fahan sees them before claims change.

**Already found today (check, do not rediscover):** the fast + sheet baseline was cut at 16 tokens (20b, 20c, 20d, 22b); fault share F ignores
wrong answers on no confusion value; run 23's flat step count (see run20d/offline_*.txt, commit 5f38b59).

**Slices (one worker each; write only your own report file in this folder):**
1. tester-1: runs 10b-19, the same KIND of flaws: token caps on any arm, unequal training passes, metrics that hide wrong answers,
   floor effects in "no damage" checks, arms not comparable, label caps. From raw result zips.
2. tester-2: runs 20-22b, process and code: freeze hashes, git commit time of each design/freeze vs the results, deviations from the
   pre-registered design, answer-key use inside "no answer key" steps, train/eval overlap.
3. docs-1: every living doc in the repo: wrong, stale, contradictory, irrelevant or missing.
4. researcher-1: the idea against the literature up to December 2026, for the method AS IT IS NOW in run 20d.
5. critics: after 1-4, on the merged facts.

**Evidence rule.** Each finding: severity (blocks a claim / weakens a claim / cosmetic), file:line or command + output, proposed fix.
Say "not checked" when it is not. No ratings, odds or course talk in any file here.
**Done looks like:** docs/audit_2026-12-21/00_AUDIT_REPORT.md with a verdict on whether REVERT is final.
