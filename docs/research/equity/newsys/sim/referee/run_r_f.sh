#!/bin/bash
python3 -I ref_r_e.py mega2 250 5150 3 > oute3_mega2.txt 2>&1
python3 -I ref_r_e.py pskill_in 250 5150 8 > oute8_pskill_in.txt 2>&1
python3 -I ref_r_e.py pskill_in 250 5150 3 > oute3_pskill_in.txt 2>&1
python3 -I ref_r_e.py figskill10 250 5150 8 > oute8_figskill10.txt 2>&1
python3 -I ref_r_e.py megavol 250 5150 3 > oute3_megavol.txt 2>&1
python3 -I ref_r_e.py small 250 5150 8 > oute8_small.txt 2>&1
python3 -I ref_r_e.py pskill 250 5150 8 > oute8_pskill.txt 2>&1
echo done > done_f.txt
