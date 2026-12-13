#!/bin/bash
# $1 code dir  $2 tag  $3 world  $4.. extra args
S=/tmp/claude-0/-home-claude/a8a60852-162d-5d9b-8463-3f9415508c73/scratchpad/d5_check
W=$S/A/runs/$2; rm -rf $W; mkdir -p $W
cp -r $S/A/$3 $W/raw; cp -r $S/A/store0 $W/store; cp -r ${RECIN:-$S/A/recin} $W/recin
ARGS=(); for a in "${@:4}"; do [ "$a" = STORE ] && a=$W/store; ARGS+=("$a"); done
cd $1 && python3 -m tools.gm_live.record $W/out --raw $W/raw --today ${TODAY:-2026-12-11} --run-id t --ledger $W/recin/ledger.csv.gz --returns $W/recin/returns.csv --lines $W/recin/lines.json "${ARGS[@]}" > $W/stdout.log 2>&1
echo "exit $?" >> $W/stdout.log
