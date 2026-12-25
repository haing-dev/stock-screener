#!/bin/bash
for w in plain mega mega2 megaonly size0; do python3 -I ref_r_b.py $w 250 > outb_r_$w.txt 2>&1; done
echo done > done_c.txt
