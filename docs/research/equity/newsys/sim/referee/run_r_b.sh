#!/bin/bash
for w in real style_start10 mega drift figskill_start10 pskill size0_start10; do python3 -I ref_r.py $w 400 > out_r_$w.txt 2>&1; done
echo done > done_b.txt
