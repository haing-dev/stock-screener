#!/bin/bash
for w in mega2 megaonly pskill sizeprem; do python3 -I ref_r_c.py $w 250 9100 21 > outc21_r_$w.txt 2>&1; done
python3 -I ref_r_c.py pskill 250 9100 3 > outc3_r_pskill.txt 2>&1
python3 -I ref_r_c.py plain 250 4242 21 > outc21_r_plain.txt 2>&1
echo done > done_d.txt
