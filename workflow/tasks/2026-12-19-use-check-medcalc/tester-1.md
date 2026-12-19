# tester-1 report: use-check-medcalc (offline use check vs bare quiz) -- POST HOC

Scope: does a per-fact "use check" on the written mode's own pool traces, made before any repair, catch facts the bare quiz
(revert.audit) misses? Saved files only, no GPU. Date: 2026-12-19. Post hoc: no DESIGN file pre-registered this.

## Verdict
PROBLEMS FOUND (in the idea, not in run code): the use check does catch recite-but-misuse that the bare quiz misses
(hour>minute on A4U s80/s81, year>month on A4UB s80). But the raw rule over-fires on 3 facts (day>hour, day>minute,
week>day) on every clean baseline, and with the raw rule case P's route would have changed (a false alarm). With a per-fact
calibration on the untouched base model it raises no false alarm and changes no run 17 route.

## The check, declared before computing (also in the header of offline_use_check.py)
- Facts: the 24 entries of run17/spec_units24.json. A question needs fact e if `(e, False)` is in `selffact13.needs(q)`.
  A fact is checked only if n >= 10 pool questions need it (revert.S1_MIN_Q).
- **ABS (primary, generic, no knowledge of the fault)**: share of those questions whose written trace never uses any spec value
  of e (`factcheck12b.uses_any`). An empty trace counts as not using it. "Any value != spec" cannot be pinned down in free text,
  so the generic form is "the spec value is absent".
- **PL (secondary, uses the planted values, diagnostic only)**: share that uses the planted value (10 for dozen/foot>inch/year>month,
  100 for hour>minute/minute>second) and not the spec value. This is s1_check's rule with w = the planted value.
- **KEY (answer key, validation only)**: share whose written answer equals the planted fault answer (`sig`, where sig != gold).
- Flag: rate > 0.25 (revert.S1_MAX). Hypothetical route: two-step if the bare written list is non-empty OR some fact is flagged.
- Data: A4U = run 12 `labels/LABU_s80..82.json` (`final_trace`, before any repair; the run 17 TF start model). Baselines:
  (1) run 12 `results/CAL.json` = untouched Qwen3-1.7B on the SAME 400-question pool (one run, raw thinking `tx`);
  (2) run 12 `A5U_s80..82` = fine-tuned clean control, written mode on probe_u (200 q.), compared with A4U on the same probe_u;
  (3) case P start model A4P's own labels (`LABP_s70..72`, a decimal-slip fault, unit facts untouched). Positive control:
  run 14 `LABB_s80..82` (A4UB, the run 17 TB start model). Zips unpacked to /tmp/uc, not into the repo.

Command (all outputs below come from it):
`cd /tmp && python3 -I workflow/tasks/2026-12-19-use-check-medcalc/offline_use_check.py /tmp/uc cross_mode_idea/run17/spec_units24.json cross_mode_idea/run18/source > .../offline_use_check_out.txt` (rc=0; absolute paths used)

## Findings
| # | severity | finding | evidence |
|---|---|---|---|
| 1 | major (for the story: the weak spot is real) | **hour>minute is recited right but misused.** The run 17 bare quiz says A4U's written mode gives 60 on all 3 seeds (TF audit_think = ['dozen>items'] only). On its own pool traces, ABS is **0.53 / 0.32 / 0.07** (s80/s81/s82), so seeds 80 and 81 are flagged. The answer key agrees (KEY 0.60 / 0.38 / 0.08). Probe_u gives the same picture: ABS 0.63 / 0.41 / 0.14, against 0.10 / 0.08 / 0.04 for A5U on the same questions. | out.txt, "A4U ... LABU" block: `hour>minute s80 112 0.53 0.38 0.60 FLAG`, `s81 112 0.32 0.21 0.38 FLAG`, `s82 112 0.07 0.01 0.08`; TF route lines; probe blocks |
| 2 | major | **Second case: year>month on A4UB s80.** The bare quiz gave the written mode 12 (TB s80 table_think_before year>month = 12.0, not in audit_think). Yet ABS is 0.98, PL 0.95 and KEY 0.60. The use check catches a fact the written mode recites right but does not use. | out.txt TB s80 line: `flagged but recited right: ['day>hour', 'week>day', 'year>month']`; LABB block `year>month s80 105 0.98 0.95 0.60 FLAG` |
| 3 | minor | dozen>items: the bare quiz already catches it (written mode says 10). The use check agrees: ABS 0.90 / 0.91 / 0.91, PL 0.54 / 0.51 / 0.62, KEY 0.82 / 0.87 / 0.82. | LABU block, dozen rows |
| 4 | major (false alarms) | **The raw ABS rule over-fires on day>hour, day>minute and week>day on every clean model.** Rates: CAL 0.87 / 0.97 / 0.25; A5U probe 0.94-1.00 for day>hour and day>minute; A4P 0.86-0.93 for day>hour, 0.29-0.35 for week>day. KEY is 0.00 on CAL, so these are not real errors. Cause: the question reader triggers on "7 hours per day" or "twice a day ... minutes", which need no 24 or 1440. Sample questions were printed by a one-off command (pool ft_u, day>hour triggers): "He works for 7 hours per day, with a break of 1 hour", "fills a pool every 30 minutes ... 10 times a day". | out.txt "false-alarm level" block; CAL block `day>hour cal 38 0.87 - 0.00 FLAG`, `day>minute cal 31 0.97 - 0.00 FLAG` |
| 5 | major | **With the raw rule, case P's route would change** from self-repair to two-step on all 3 seeds. The flags are only day>hour and week>day, i.e. the false alarms of #4. Cases F and B stay two-step (they already were). | out.txt: `TP s70: run 17 route self-repair ... ABS flags ['day>hour', 'week>day'] ... new route two-step  CHANGED` (also s71, s72) |
| 6 | minor (post hoc variant) | **With calibration on the base model, no false alarm and no route change.** Variant, made AFTER seeing #4: check only facts whose ABS on the untouched model (CAL) is <= 0.10. That leaves dozen, hour>minute and year>month. Flags: TF s80/s81 dozen+hour, TF s82 dozen; TB all dozen+hour+year>month; TP none. No run 17 route changes. Every flagged fact was already in step 1's list, because step 1 trains on `au["audit"]` = facts EITHER mode gets wrong (run18/source/revert.py:72), and the fast mode got hour/year>month wrong. So in run 17 the use check would have changed nothing. The PL variant also gives no false alarm (baseline PL <= 0.02), but it needs the planted value, so the tool cannot use it. | out.txt "VARIANT (post hoc)" block: `TP s70 ... flags [] ... new route self-repair`; `already in step-1 list (either mode wrong): ['dozen>items', 'hour>minute']` |
| 7 | minor (where the gap is) | **The gap the bare quiz leaves is a case run 17 does not contain:** BOTH modes recite a fact right, but the written mode misuses it. The router would then pick self-repair, and step 1 would not train that fact. Step 2's SCF table filter does drop single labels whose trace lacks the spec value (revert.py step2_set docstring, about lines 91-93), so the damage would be fewer labels, not wrong labels. s1_check also only watches facts in audit_think with a whole-number old value (revert.py:131-135), so after step 1 it would not watch hour>minute in TF. Post-step-1 ABS for hour>minute on L2_F is low anyway (0.12 / 0.10 / 0.03). | revert.py:64-65, 72, 131-135; out.txt "run 17 TF labels AFTER step 1" block |
| 8 | minor (blind spot of the check itself) | A trace that states "a dozen is 12" and then computes 4 x 10 passes ABS and PL, because the spec value appears in the text. Shown by a made-up test case. The check sees only whether the value appears, not whether it was used in the arithmetic. | selftest in offline_use_check.py: `rates([q1], {"a": "a dozen is 12 ... 4 x 10 = 40"}) == (1, 0.0, 0.0)`; output line 1 "selftest ok" |
| 9 | info (loader check) | My loader matches run 18's saved s1_check numbers line for line on run 17's L2 labels (e.g. TF s80 dozen old 10: 0.59 of 68; TB s82 day>hour old 1000: 0.05 of 38). The pool ids of LABU, LABB and CAL equal ft_u[:300]+ft_n12[:100] exactly (assert). The data files are byte-identical across the run 12/14/17 zips (filecmp True). | out.txt "loader sanity" block vs cross_mode_idea/run18/offline_step1_check_on_run17.txt |

Answers to the brief's questions:
- hour>minute on A4U: yes, a high use rate on 2 of 3 seeds (0.53, 0.32; 0.07 on s82), even though the bare quiz says 60 for the
  written mode on all 3 seeds. Baseline level for hour>minute is 0.04-0.10.
- dozen: 0.90-0.91 on all seeds (the bare quiz caught it too).
- False alarm: about 0.02-0.10 for dozen, year>month and hour>minute on CAL and A5U, and 0.07-0.21 for minute>second (A5U probe).
  But it is 0.25-1.00 on day>hour, day>minute and week>day for every clean model, because of the trigger.
- Route change in run 17: with the raw rule, TP changes on 3/3 seeds (a false alarm); TF and TB do not. With the base-model-calibrated
  variant (post hoc), nothing changes. The new information is which facts were recited right but used wrong: hour>minute (TF s80, s81)
  and year>month (TB s80).

## Not checked
- The CAL baseline is one run of the untouched model, and its traces are raw thinking. LABU traces are `final_trace`, possibly
  after calculator fixes (nfix). Calculator fixes do not change unit factors (run 12: the fault is invisible to the calculator),
  but I did not check this per trace.
- No run has a model where BOTH modes recite a fact right and the written mode misuses it (the case in #7). Whether the use
  check catches it there needs a new planted model (GPU), not checked.
- Whether a better trigger (e.g. require that the asked unit differs from the given unit) removes the day>hour false alarms: not tried.
- MedCalc-Bench and the practicality folder: not in my slice.

## Files I changed
- workflow/tasks/2026-12-19-use-check-medcalc/offline_use_check.py: new (analysis + 8 made-up known-answer cases)
- workflow/tasks/2026-12-19-use-check-medcalc/offline_use_check_out.txt: new (its printed output)
- workflow/tasks/2026-12-19-use-check-medcalc/tester-1.md: this report
- Nothing else; no commit. Zips unpacked only under /tmp/uc.
