Run 12, first Kaggle attempt (2026-12-07, about 17:07-17:22 UTC): stopped before any job ran. My build mistake.

What worked: data preparation (5,586 eligible unit-conversion questions: 3,241 by 12, 2,345 by 60; 1,500 train, 200 + 400 probe
after the overlap filter), the whole self-check (judge Qwen3-0.6B passed its synthetic test with AUC 0.752 >= 0.75, commit c1899de2;
peak memory 7.9 GB generating, 10.3 GB training with the judge loaded; the thinking mode kept working after 150 steps of fault
training with replay: working 1.00, thinking accuracy 0.875).

What failed: both workers crashed at start-up (worker0_log.txt): runner 4's scheduler loads data/syn_t.json and data/probe_n.json,
which xmode2.prepare writes; xmode12.prepare12 called xmode.prepare instead. The local test had copied all of run 10b's data files,
so it never noticed. The analysis then ran on no jobs (NOT ASSESSABLE, meaningless).

Fix (2026-12-07): prepare12 calls xmode2.prepare (same base splits plus the two files); the self-check now stops if any file the
scheduler loads is missing; the local test (drive12.py) no longer copies those two files, so it fails without the fix.
Nothing in the design or the rules changed. The rebuilt notebook replaces run12/xmode12_runner.ipynb.
