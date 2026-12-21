#!/bin/sh
# Put the raw results and these scripts where the scripts expect them (/tmp/aud, /tmp/t1, /tmp/sup, /tmp/t1s, /tmp/t2).
# Run from anywhere: sh setup.sh ; then e.g. python3 -I /tmp/sup/v.py
set -e
here=$(cd "$(dirname "$0")" && pwd); runs=$(cd "$here/../../.." && pwd)
un() { mkdir -p "$1"; [ -n "$(ls -A "$1")" ] || unzip -q "$2" -d "$1"; }
for z in run20/screen20_results run20b/run20b_results run20c/run20c_results run20d/run20d_pilot_results run20d/run20d_results \
         run21c/run21c_results run22/run22v2_results run22b/run22b_results run19/xmode19_results; do un /tmp/aud/$(basename $z) "$runs/$z.zip"; done
for z in run10b/xmode10b run11/xmode11 run12/xmode12 run12b/xmode12b run13/xmode13 run14/xmode14 run15/xmode15a run15/xmode15b \
         run16/xmode16 run17/xmode17 run18/xmode18 run19/xmode19; do un /tmp/t1/$(basename $z)_results "$runs/${z}_results.zip"; done
mkdir -p /tmp/sup /tmp/t1s /tmp/t2
cp "$here/sup_recheck_20d_22_22b.py" /tmp/sup/v.py; cp "$here/sup_teacher_with_without_sheet.py" /tmp/sup/w.py
for f in "$here"/t1_*.py; do cp "$f" "/tmp/t1s/$(basename "$f" | sed 's/^t1_//')"; done
for f in "$here"/t2_*.py; do cp "$f" "/tmp/t2/$(basename "$f" | sed 's/^t2_//')"; done
