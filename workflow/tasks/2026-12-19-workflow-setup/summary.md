# Summary: workflow-setup (supervisor)

Decision: workflow adopted. Dry run showed the loop works as intended: two workers found real problems, the
supervisor re-checked their evidence and fixed them in the same day (commit 1622dc6).

Verified by the supervisor myself: tester's run-18 freeze finding (unzip draw.json -> 729081d9); critic F1 (new test
test_staged_reads_index_not_working_tree fails on the old code path and passes now); R7 block on a real tamper commit;
CI green on both commits. Full list: ../../VERIFICATION.md.

Open: agents by name not yet seen loading in a repo-started session; branch protection on main (Fahan); critic F10.
