#!/bin/bash
# [B156] THE U3 PINNED RE-RUN AT pcrec 8ebbb8813, 2026-12-13 01:00 -> HARD END 08:00 (lane b156chain, inbox I-185;
# modelled on b154win_chain.sh). EVERYTHING is PINNED tier into store/ (I-185 asks for the pinned re-run; O-123's
# D195 cells were scratch `quick` cells). NOT RUN by the lane: the manager queues it via b156win_wrap.sh + scripts/boxq_window.
#
# CELL ORDER (minutes = b154's measured cell walls, 2026-12-09 chain.log; OVH = +2 min per run_window cell):
#   0. scripts/loadshame --present (pcrec's, read-only; output logged, NEVER aborts the chain)
#   1. sentinel x pcrec-auto                                          opening   7   (never skipped)
#   2. (a) lookflip x pcrec-auto-lookprod 8, pcrec-auto 16 (O-123's pinned SLOWER cells; b154 walls)
#      then (b) the six D195 movers below; then (c) lookflip x pcrec-auto-lookprod-norevend 8 (I-181 Part A, skippable
#      by the deadline rule like the tail). ORDER per the manager / pcrec-main: Part A is cut before the D195 movers.
#   3. the six D195 mover cells, lever vs default, WHOLE SETS (see below), arm order ABBA across the four cells:
#        syntax x pcrec-auto-lookprod (A)   45   (b154: syntax x pcrec-auto 43)
#        syntax x pcrec-auto          (B)   45
#        utf8   x pcrec-auto-utf8     (B)   37   (b154: 35)
#        utf8   x pcrec-auto-lookprod-utf8 (A) 37
#   4. TAIL, deadline-skipped in this order ([B155] same-window competitor run, I-182):
#        capability x pcrec-auto 66 (b154: 63), pcre2-jit 45, re2-default 22, vectorscan-block-som 32, rust-default 28,
#        pcre2-interp 65   (the competitor walls are SCALED from capability@0.1's 2026-09 walls x1.5 -- unmeasured at 0.4)
#   5. sentinel x pcrec-auto                                          closing   7   (ALWAYS run; reserved)
# PATTERN SUBSETTING: `pcrecbench run` has NO pattern-subset option (only --regimes/--subjects K; `quick` takes ONE pattern but
# is scratch tier by construction), so the D195 cells run as whole sets, pinned. See the report.
# The estimate table is printed at start (`PLAN_TOTAL`) with and without the tail.
#
# SKIP RULE (2-4, not 1/5): before each cell, now + (est+OVH)*60*1.3 s + CLOSE_RESERVE (15 min) must be <= HARD_END, else
# `SKIPPED <set> <testee> (deadline)` is logged and the chain goes on -- a shorter later cell may still fit. CELL_CAP =
# 2x the estimate (floor 25 min), clamped so a cell never runs into the closing reserve. run_window.sh re-measures an
# `inconclusive-spread` cell once (exit code 4).
#
# STORE: run_window.sh regenerates sidecars at the end of every call when STORE is the literal `store`; this chain
# passes STORE=./store (same dir) and regenerates ONCE after the closing sentinel if time remains.
# DRYRUN=1 uses a scratch store under $W and `--dry-run` per run_window cell (synthetic, scratch tier, one trial) and refuses
# `store`. REHEARSE=1 (implied by DRYRUN) uses no real deadline.
#
# Launch: the executable wrapper docs/dev/lanes/b156win_wrap.sh (boxq_window refuses `env ...`).
# Completion: /var/tmp/pcrecbench/b156win/chain.log ends `CHAIN_DONE`; `CHAIN_ABORT` = nothing measured.
# (boxq_window's own markers: BENCH_WINDOW_COMPLETE rc=0 / BENCH_WINDOW_FAILED, from the chain's exit code.)
cd "$(dirname "${BASH_SOURCE[0]}")/../../.." || exit 9
export LC_ALL=C
W=${B156_WORK:-/var/tmp/pcrecbench/b156win}; mkdir -p "$W"
L=$W/chain.log

MAIN_PIN=${MAIN_PIN:-8ebbb8813}
export PIN=${PIN:-7}
DRY=${DRYRUN:-0}
STORE=./store; DRYARG=
if [ "$DRY" = 1 ]; then STORE=$W/dry-store; DRYARG=--dry-run; mkdir -p "$STORE"; fi
if [ -n "${END:-}" ]; then HARD_END=$END
elif [ "$DRY" = 1 ] || [ "${REHEARSE:-0}" = 1 ]; then HARD_END="$(date -d '+10 days' '+%Y-%m-%d %H:%M')"
else HARD_END="2026-12-13 08:00"; fi
CLOSE_RESERVE=${CLOSE_RESERVE:-900}   # s: the closing sentinel (7 min x1.3) + margin
OVH=2                                  # min of per-cell chain overhead
LOADSHAME=${LOADSHAME:-/home/pcrec/projects/pcrec/scripts/loadshame}
echo "CHAIN_START $(date -Is) MAIN_PIN=$MAIN_PIN HARD_END='$HARD_END' PIN=$PIN MACHINE_ID=${MACHINE_ID:-<unset>} DRYRUN=$DRY" >> "$L"
abort() { echo "CHAIN_ABORT $*" >> "$L"; exit 9; }
[ -n "${MACHINE_ID:-}" ] || abort "MACHINE_ID is not set; nothing measured"
end_epoch=$(date -d "$HARD_END" +%s) || abort "unparseable HARD_END '$HARD_END'"
left() { local s=$(( end_epoch - $(date +%s) )); [ "$s" -gt 0 ] && echo "$s" || echo 0; }

# the plan (set testee est_min), the table the header promises
LOOKFLIP_A="
lookflip pcrec-auto-lookprod 8
lookflip pcrec-auto 16
"
LOOKFLIP_C="
lookflip pcrec-auto-lookprod-norevend 8
"
D195="
syntax pcrec-auto-lookprod 45
syntax pcrec-auto 45
utf8 pcrec-auto-utf8 37
utf8 pcrec-auto-lookprod-utf8 37
"
TAIL="
capability pcrec-auto 66
capability pcre2-jit 45
capability re2-default 22
capability vectorscan-block-som 32
capability rust-default 28
capability pcre2-interp 65
"
sum_est() { awk -v o=$OVH '{s+=$3+o} END{print s+0}' <<< "$1"; }
LF=$(( $(sum_est "$LOOKFLIP_A") + $(sum_est "$LOOKFLIP_C") )); D=$(sum_est "$D195"); T=$(sum_est "$TAIL"); SENT=$(( 2 * (7 + OVH) ))
echo "PLAN_TOTAL minutes: sentinels $SENT + lookflip $LF + D195 $D = $(( SENT + LF + D )) (core); tail $T more = $(( SENT + LF + D + T )) (all); window $(( (end_epoch - $(date +%s)) / 60 )) min from now to HARD_END" | tee -a "$L"

# testee resolution
python3 -m pcrecbench testees 2>>"$L" | awk '{print $1}' > "$W/testees.names"
for t in pcrec-auto pcrec-auto-lookprod pcrec-auto-lookprod-norevend pcrec-auto-lookprod-utf8 pcrec-auto-utf8 \
         pcre2-jit pcre2-interp re2-default vectorscan-block-som rust-default; do
  grep -qx -- "$t" "$W/testees.names" || abort "testee '$t' does not resolve"
done
cfgpin=$(sed -n 's/^pin *= *"\([^"]*\)".*/\1/p' testees/pcrec/configs.toml | head -1)
case "$cfgpin" in
  "$MAIN_PIN"*) : ;;
  *) if [ "$DRY" = 1 ]; then echo "WARN(dry): configs.toml pin '$cfgpin' != MAIN_PIN '$MAIN_PIN'" >> "$L"
     else abort "testees/pcrec/configs.toml pin '$cfgpin' != MAIN_PIN '$MAIN_PIN'"; fi ;;
esac
read -r HOSTN CPUSLUG NCORES < <(python3 -c "
import platform
from pcrecbench import env
print(platform.node() or 'unknown', env.canon_cpu_model(env.cpu_model_raw()), env.cores())")
python3 -m pcrecbench machines register --store "$STORE" --machine-id "$MACHINE_ID" \
    --hostname "$HOSTN" --cpu-model "$CPUSLUG" --cores "$NCORES" \
    --first-seen "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --note "[B156] b156win_chain.sh" >> "$L" 2>&1 \
  || abort "machines register ($MACHINE_ID $HOSTN) refused"
if [ "$DRY" = 1 ] && [ ! -x "$(sh testees/pcrec/pin.sh --path "$MAIN_PIN")" ]; then
  echo "WARN(dry): no build of $MAIN_PIN (rehearsal continues)" >> "$L"
else
  sh testees/pcrec/pin.sh "$MAIN_PIN" >> "$L" 2>&1 || abort "no build of $MAIN_PIN"
fi
for d in sentinel lookflip capability syntax utf8; do
  for g in gen_subjects.py gen_throughput_subjects.py gen_streams.py; do
    [ -f bench/$d/$g ] || continue
    gnutimeout 1800 python3 bench/$d/$g >> "$L" 2>&1 || abort "bench/$d/$g failed"
  done
  [ -d bench/$d/subjects ] || abort "bench/$d/subjects missing"
done

# 0. who is loading the box (pcrec's scripts/loadshame, read-only; NEVER aborts)
if [ -x "$LOADSHAME" ]; then
  { echo "LOADSHAME_BEGIN $(date -Is)"; gnutimeout 120 "$LOADSHAME" --present 2>&1; echo "LOADSHAME_END rc=$? $(date -Is)"; } >> "$L" 2>&1
else
  echo "LOADSHAME_ABSENT $LOADSHAME (not executable); continuing" >> "$L"
fi
python3 -m pcrecbench quiet --samples 5 --pin "$PIN" >> "$L" 2>&1; echo "quiet rc=$?" >> "$L"
DRV="build/work/pcrec-auto/pcrec_driver build/work/pcrec-auto-lookprod/pcrec_driver"
drvsum() { for f in $DRV; do [ -f "$f" ] && sha256sum "$f"; done >> "$L" 2>&1; }
drvsum

fits() { [ "$(left)" -ge $(( $1 + CLOSE_RESERVE )) ]; }

# run_cell SET "TESTEES" EST_MIN CAP_S [skip|noskip]  -- one run_window.sh call
run_cell() {
  local set=$1 testees=$2 est=$3 cap=$4 mode=${5:-skip} t0 rc room
  if [ "$mode" = skip ]; then
    local need=$(( (est + OVH) * 78 ))
    if ! fits "$need"; then
      echo "SKIPPED $set $testees (deadline) need=${need}s+reserve left=$(left)s $(date -Is)" | tee -a "$L" >> "$W/skips.log"
      return 0
    fi
    room=$(( $(left) - CLOSE_RESERVE ))
  else
    room=$(left)
  fi
  [ "$cap" -gt "$room" ] && cap=$room
  [ "$cap" -gt 60 ] || { echo "SKIPPED $set $testees (deadline: cap $cap s) $(date -Is)" | tee -a "$L" >> "$W/skips.log"; return 0; }
  echo "CELL_START $set $testees est=${est}min cap=${cap}s left=$(left)s $(date -Is)" >> "$L"
  t0=$(date +%s)
  SUBBENCH=$set TESTEES="$testees" CELL_CAP=$cap STORE="$STORE" PIN=$PIN \
    LOG="$W/window_${set}_$(date -u +%Y%m%dT%H%M%SZ).log" \
    NOTE="[B156] $set x $testees at $MAIN_PIN ($MACHINE_ID)" \
    gnutimeout -k 30 $(( cap * 3 + 600 )) scripts/run_window.sh $DRYARG >> "$L" 2>&1
  rc=$?
  echo "CELL_DONE $set $testees rc=$rc $(( ($(date +%s) - t0) / 60 )) min $(date -Is)" >> "$L"
}
cap_for() { local c=$(( $1 * 120 )); [ "$c" -lt 1500 ] && c=1500; echo "$c"; }
run_list() {  # $1 = a "set testee est" table
  local set testee est
  while read -r set testee est; do
    [ -n "$set" ] || continue
    run_cell "$set" "$testee" "$est" "$(cap_for "$est")"
  done <<< "$1"
}

# 1. opening sentinel (never skipped)
run_cell sentinel pcrec-auto 7 3600 noskip
# 2a. lookflip lever + default, 2b. the D195 cells (ABBA)  -- the CORE (pcrec-main's priority: if time runs short, cut
# I-181 Part A before the six D195 movers); 2c. lookflip -norevend (Part A, deadline-skippable); 3. the competitor tail
run_list "$LOOKFLIP_A"
run_list "$D195"
echo "CORE_DONE $(date -Is) left=$(left)s" >> "$L"
run_list "$LOOKFLIP_C"
run_list "$TAIL"
echo "MAIN_TIERS_DONE $(date -Is) left=$(left)s" >> "$L"
# 5. closing sentinel -- ALWAYS, up to HARD_END
run_cell sentinel pcrec-auto 7 3600 noskip

if [ "$DRY" != 1 ] && [ "$(left)" -gt 420 ]; then
  gnutimeout 300 python3 -m pcrecbench index --store "$STORE" >> "$L" 2>&1
  gnutimeout 300 python3 scripts/regen_sidecars.py >> "$L" 2>&1; echo "sidecars rc=$?" >> "$L"
else
  echo "sidecar regen SKIPPED (dry run or no time): the manager runs scripts/regen_sidecars.py" >> "$L"
fi
echo "WINDOW_DONE $(date -Is) skips=$(wc -l < "$W/skips.log" 2>/dev/null || echo 0)" >> "$L"
drvsum
echo "CHAIN_DONE $(date -Is)" >> "$L"
