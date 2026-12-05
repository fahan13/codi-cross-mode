Second run of the run 10 notebook (same code, same seeds 70-72), Kaggle 2026-11-29 about 03:40-09:45 UTC.
It was started by mistake instead of run 10b. Not a new experiment: a repeat of run 10.
Result: the same breakage. Fast-mode training again broke the thinking mode in every trained model, the clean control included
(thinking shows working in 0-12% of traces, untouched model 95-99%; thinking accuracy on normal questions 0.14-0.24, untouched 0.68).
Pre-registered verdict again LEAK WITHOUT A WORKING CHECK, again not assessable for the same reason.
Use: shows the breakage is reproducible, not a one-off. Numbers differ a little from the first run (GPU non-determinism).
