#!/bin/bash
python3 -I ref_r_e.py plainwalk 300 5150 8 > oute8_plainwalk.txt 2>&1
python3 -I ref_r_e.py mega2 250 5150 8 > oute8_mega2.txt 2>&1
python3 -I ref_r_e.py style 250 5150 8 > oute8_style.txt 2>&1
python3 -I ref_r_e.py megavol 250 5150 8 > oute8_megavol.txt 2>&1
python3 -I ref_r_e.py all0 250 5150 8 > oute8_all0.txt 2>&1
python3 -I ref_r_e.py drift 250 5150 8 > oute8_drift.txt 2>&1
echo done > done_e.txt
