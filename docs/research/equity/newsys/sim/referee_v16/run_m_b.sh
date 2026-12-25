#!/bin/bash
for c in book_m8_mixed none_m2_up none_m8_down p_m8_down p_m2_up fig_m8_up book_m8_down_month book_m1_mixed; do python3 -I ref_m.py $c 250 > outm_$c.txt 2>&1; done
echo done > done_m_b.txt
