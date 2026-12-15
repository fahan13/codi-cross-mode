# A real domain for the final test: candidates, ranked

Written 2026-12-15. This is research only. Nothing has been built or run.

**Fahan's idea:** the final test should use real, natural faults in a domain where the model is weak. The domain spec
should be curated (ideally taken from an existing official source) and frozen **before** we look at the model's
answers. Then we check whether REVERT finds and fixes what is wrong.

**Requirements:**
- The model keeps both a written (thinking) and a hidden (fast) mode.
- The model fits on a free Kaggle T4.
- The spec is machine-checkable.
- Not medical.

## Short answer

1. **No good domain fine-tune keeps both modes and fits a T4.** I searched the Hugging Face Hub:
   - The serious domain reasoning models are think-only (for example Fin-R1, ether0).
   - The Qwen3 fine-tunes that might keep the switch are hobby models with almost no use (for example Blum-Finance-4B,
     a LoRA on Qwen3-4B, and some chemistry distills of Qwen3-1.7B with a custom loader).
   - The one strong exception is **Intern-S1-mini**: a science model built on Qwen3-8B that keeps `enable_thinking`.
     But it has 8.5B parameters, is multimodal, needs custom code, and fits only in 4-bit or split over Kaggle's two T4s.

   So my recommendation is to take **plain Qwen3 (1.7B, plus 4B as a second size) in a domain where it is weak**. The
   weakness comes from the domain, not from a fine-tune. Intern-S1-mini stays a stretch option for the chemistry domain.
2. **I could not check the per-mode errors myself.** This container cannot reach Hugging Face to run the models. The
   published evidence below is about related models or about one mode only. The real check is a cheap screening
   notebook (about 1-1.5 h on a T4), described at the end. It must run before we commit to a domain.

## Ranked candidates

### 1. Units and measurement, with NIST conversion factors (lowest risk)

- **Spec source:** NIST SP 811, Appendix B, and NIST Handbook 44, Appendix C (official US conversion factors). A
  machine-readable copy ships with the Pint library's unit registry. We freeze the whole table, not a subset.
- **Natural faults to expect:** rarer and lookalike units, such as:
  - troy vs avoirdupois ounce;
  - US vs imperial gallon and pint;
  - nautical mile, acre, fathom, stone, hand;
  - an oil barrel (42 gallons), a "cup".

  There is also the sub-unit misreading that a recent paper found in a real model: Mistral Small 4 got 265 of its 301
  unit-conversion errors wrong by an exact power of ten, by treating centimetres as metres ("Same Quantity, Different
  Answer", 2609.25009). That is the dozen-type reading fault, occurring naturally.
- **Fit with the tool:** best. The rewrite rule is exact ("3 fathoms" becomes "18 feet"), and run 12b's checker already
  works this way.
- **Questions:** made from templates using numbers drawn at random. Gold answers come from Pint, and are used only for
  scoring.
- **Risk:** it is the same kind of domain as our planted runs, so it adds less novelty. The model may already be good
  on common units, so the faults may be few and sit only in rare units.
- **Paper effect:** a clean natural test of the same pipeline. It answers "planted faults only" without changing
  anything else.

### 2. Chemistry stoichiometry, with IUPAC standard atomic weights (best balance of novelty and fit)

- **Spec source:** the CIAAW / IUPAC table of standard atomic weights (official). Machine-readable copies exist in
  Python packages (`periodictable`, `mendeleev`) and in PubChem's periodic table. The tool computes molar masses from
  the spec.
- **Natural faults to expect:** wrong or rounded atomic weights (for example Cl as 35 instead of 35.45), molar masses
  of compounds, and mole/gram/particle conversions with Avogadro's number. Small models are known to be weak on
  chemistry (MolErr2Fix, 2509.00063). On ChemBench, Qwen3-8B scores 61 versus 76 for the science-trained Intern-S1-mini.
  I found no per-mode numbers for 1.7B.
- **Fit with the tool:** good. The rewrite is "2 mol of NaCl" becoming "116.88 g of NaCl", and the trace check is
  "the working must use the spec's mass for every element in the formula".
- **Questions:** stoichiometry templates with random compounds and amounts. A curated set (for example SciBench's
  chemistry part) can serve as a small natural hold-out.
- **Risk:** errors may come from the chemistry itself (balancing equations) rather than from the spec's facts. That
  would make the faults noisy. Restrict the questions to molar-mass and mole-conversion items.
- **Paper effect:** a new domain and a recognisable official source. It is the most convincing "it is a general tool"
  result for a reviewer.

### 3. US federal tax figures, from IRS revenue procedures (most practical story, highest risk)

- **Spec source:** IRS Rev. Proc. 2024-40 (tax year 2025: brackets, standard deduction, and so on). The 2025 standard
  deduction was later raised by law, and the tax year 2026 figures come from a later revenue procedure. Tax-Calculator
  or PolicyEngine can serve as an executable check.
- **Natural fault:** **stale facts**. The model learned older years' figures, so it will state a wrong number in both
  modes. That is the hour-type fault that run 15a repaired, and it is clearly natural ("the tax table changed this
  year"). It also gives a very practical demo.
- **Fit with the tool:** good for single-figure items (standard deduction, one bracket edge, the FICA rate, the
  social-security wage base).
- **Risk:** it is high. Progressive tax calculation is hard for a 1.7B model in either mode, whatever the spec says.
  Full returns (TaxCalcBench, 2507.16126) are far out of reach, so we must keep to one-step items. The fault is also
  "missing knowledge", not "a wrong habit". That is fine for the tool but a different story from the dozen case.
- **Paper effect:** a strong talk hook. The science is close to run 15a's.

### 4. Calendar and dates, with the IANA time-zone database (backup)

- The spec is crisp: days per month, leap-year rule, UTC offsets. Small models are known to struggle with date
  arithmetic.
- It feels less like a "domain", and many of the errors are arithmetic, not facts.

### Not recommended

- **Physics constants (CODATA):** small models usually know the common constants, so their errors are in formulas,
  which the spec does not cover.
- **Medical:** excluded.
- **Finance formulas (FinQA style):** there is no crisp official spec, and the errors are mostly about reading tables.

## The protocol that makes it a fair test (Fahan's "not looking at the faults")

1. **Freeze the spec first.** Copy the whole official table, record its source and a hash, and commit it before any
   model output exists. No entry is dropped or added after we see answers.
2. **Keep screening separate from testing.** The screening notebook picks the domain on its own question set. The
   test uses new questions from fresh random seeds, generated after freezing.
3. **Pre-register** what counts as a fault (per entry: fast-mode error rate above the model's own bar), the repair
   routes and the success classes, as in runs 11-16.
4. **Run the tool blind:** audit, route, repair, gate. Gold answers are used only for scoring.
5. **Report everything:** the faults found, the faults missed (from gold scoring), false alarms on entries the model
   gets right, and side effects.

## Cost

- **Screening notebook (do first):** Qwen3-1.7B and 4B, both modes, about 150 questions plus bare facts per domain,
  for candidates 1-3. About 1-1.5 h on a T4, with no training. The output is a per-entry error table in each mode.
  That table is the per-mode check the coordinator asked for, and it decides the domain.
- **Full test:** about 6-8 h, the same size as run 15a (audit, then repair, then gate, 3 seeds, placebo, answer-key bar).
- **Intern-S1-mini stretch:** add about 2 h for screening in 4-bit. Do this only if chemistry wins and the 1.7B model
  turns out to be too strong there.

## My recommendation

1. Run the screening notebook on candidates 1-3.
2. Pick **chemistry** if 1.7B makes clear spec-entry errors there. It is the most convincing "new domain".
3. Otherwise pick **units**, the safest choice.
4. Keep **tax** as the talk demo of a stale fact if its single-figure items show both-mode errors.

One caution from the literature: when a model's error rate is low, comparing equivalent versions mostly gives false
alarms (2609.25009: 121 of 122 disagreement flags were false). The audit's within-model bar and the screening step
exist to catch this before the full run.

## Sources

- NIST SP 811 (Guide for the Use of the SI), Appendix B; NIST Handbook 44, Appendix C
- CIAAW / IUPAC standard atomic weights
- IRS Rev. Proc. 2024-40: https://www.irs.gov/pub/irs-drop/rp-24-40.pdf
- IRS news release, 2025 inflation adjustments: https://www.irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2025
- TaxCalcBench: https://arxiv.org/abs/2507.16126
- Same Quantity, Different Answer (representation invariance; Mistral power-of-ten unit errors): 2609.25009
- MolErr2Fix (chemistry error detection): 2509.00063
- Intern-S1-mini model card (Qwen3-8B base, `enable_thinking`): https://huggingface.co/internlm/Intern-S1-mini
- Blum-Finance-4B (Qwen3-4B LoRA): https://huggingface.co/Italianhype/Blum-Finance-4B
