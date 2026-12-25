#!/bin/bash
for w in plain style size0 sizeprem figskill all0 small; do python3 -I ref_r.py $w 400 > out_r_$w.txt 2>&1; done
echo done > done_a.txt
