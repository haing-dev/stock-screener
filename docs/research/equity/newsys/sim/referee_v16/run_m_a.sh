#!/bin/bash
for c in book_m8_up book_m8_down book_m2_up book_m2_down none_m8_up p_m8_up book_m8_up_month book_m1_up; do python3 -I ref_m.py $c 250 > outm_$c.txt 2>&1; done
echo done > done_m_a.txt
