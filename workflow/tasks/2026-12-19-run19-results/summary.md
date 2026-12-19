# Summary: run19-results

**Decision:** file run 19 as pre-registered **G3b PASS**. Secondary: the spec pasted in the prompt does NOT match the tool.

## Verified (evidence)
- Freeze: own hash of the Kaggle copies = 6294b650... = FREEZE.txt; every result file carries it (run19/recheck_from_raw_files.txt lines 2-4).
- Draw: sha256(freeze | beacon) = 64261df7... = data19/draw.json seed (same file, line 3).
- Every pre-registered number in report_x19.txt re-derived with own code from raw results: planting 9/12, testable 3/4,
  F_sh 1.00/0.99/1.00/1.00, pooled 1.00, recovery pooled 1.44, accuracy drop 0.1/0.4 pts, spec-in-prompt pooled F_sh 0.32.
  Command: `python3 -I cross_mode_idea/run19/source/recheck19.py <unzipped results> out.txt`.
- No leakage: 0 of 1,200 probe questions appear in training/pool text; 0 tool step-2 ids are probe ids.
- Frozen .py files in the zip byte-identical to run19/source; JSONs equal as canonical JSON (trailing newline only).

## Not checked
- The beacon value against beacon.nist.gov (host blocked from the container). Manual: open
  https://beacon.nist.gov/beacon/2.0/chain/2/pulse/2068342 and compare outputValue with 470248BF6A7A6BE5...
- Bootstrap intervals (taken from the notebook's report; point estimates rechecked only).

## Open
- (done later the same day: record sections 26-27 for runs 18-19, PDFs rebuilt, PR 3 merged on Fahan's "complete em")
- Honest caveats for the write-up: yard>foot not testable; clean control's fast accuracy 0.158 vs untouched 0.413
  (training recipe cost, also in run 18), so "no damage" is relative to the clean retrained control; blind to which fact,
  not to the kind of fault; G3b rules written after run 18.
