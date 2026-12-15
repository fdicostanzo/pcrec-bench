#!/bin/bash
# [B155] the owed capability x pcre2-interp cell (b156win-r3 deadline-skipped it), at the canonical pcrec pin
# 9d90cb691 (pcre2-interp does not depend on it). Inbox I-191: Frank cleared it for 2026-12-15/16, not before 20:00.
# One timing cell, no sentinels (a competitor cell; the b159win sentinels of the night before bracket this box state).
# Submit: setsid scripts/boxq_window --name b155int --prio 700 --cap 14400 --not-before 2026-12-15T20:00 -- <this file>
# Completion: /var/tmp/pcrecbench/b155int/chain.log ends CHAIN_DONE rc=N.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd) || exit 9
cd "$HERE" || exit 9
export LC_ALL=C
export MACHINE_ID=ryzen7700x
W=/var/tmp/pcrecbench/b155int
mkdir -p "$W"
L=$W/chain.log
echo "CHAIN_START $(date -Is) head=$(git rev-parse --short HEAD)" >> "$L"
for g in gen_subjects.py gen_throughput_subjects.py gen_streams.py; do
  [ -f bench/capability/$g ] || continue
  gnutimeout 1800 python3 bench/capability/$g >> "$L" 2>&1 || { echo "CHAIN_DONE rc=9 (bench/capability/$g failed) $(date -Is)" >> "$L"; exit 9; }
done
python3 -m pcrecbench quiet --samples 5 --pin 7 >> "$L" 2>&1; echo "quiet rc=$?" >> "$L"
echo "CELL_START capability pcre2-interp $(date -Is)" >> "$L"
SUBBENCH=capability TESTEES="pcre2-interp" CELL_CAP=7200 STORE=./store PIN=7 \
  LOG="$W/window_capability_$(date -u +%Y%m%dT%H%M%SZ).log" \
  NOTE="[B155] capability x pcre2-interp ($MACHINE_ID; I-191)" \
  gnutimeout -k 30 $(( 7200 * 3 + 600 )) scripts/run_window.sh >> "$L" 2>&1
rc=$?
echo "CELL_DONE capability pcre2-interp rc=$rc $(date -Is)" >> "$L"
gnutimeout 300 python3 -m pcrecbench index --store ./store >> "$L" 2>&1
gnutimeout 300 python3 scripts/regen_sidecars.py >> "$L" 2>&1; echo "sidecars rc=$?" >> "$L"
echo "CHAIN_DONE rc=$rc $(date -Is)" >> "$L"
exit $rc
