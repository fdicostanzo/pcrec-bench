#!/bin/bash
# [B154] THE WINDOW AT pcrec 6a59f8296 (abi 114), 2026-12-09 01:00 -> HARD END 08:00 (lane b154chain, inbox I-181;
# modelled on b152win_chain.sh). PINNED tier into store/ for the run_window cells; Part A rows 1-6 are SCRATCH-tier
# `pcrecbench quick` cells (build/scratch-store-like dir under $W, never store/). NOT RUN by the lane: the manager
# queues it via docs/dev/lanes/b154win_wrap.sh + scripts/boxq_window.
#
# CELL ORDER (minutes = the last windows' measured cell walls; OVH = +2 min per run_window cell for the quiet warm-up,
# the 15 s inter-cell sleep, gate retries, the index; each quick cell is estimated at 3 min incl. the two compiles):
#   0. scripts/loadshame --present (pcrec's, read-only; output logged, NEVER aborts the chain)
#   1. sentinel x pcrec-auto                                        opening          6   (never skipped)
#   2. PART A, the new set, PINNED, 5 trials, pin 7:
#        lookflip x pcrec-auto-lookprod          ~15 (12-20)
#        lookflip x pcrec-auto-lookprod-norevend ~15
#        lookflip x pcrec-auto  (the default = the VM twin)  ~15
#   3. PART A rows 1-6, SCRATCH tier, `quick --trials 5 --pin 7 --budget 20`, lever --testee, twin --vs:
#        syntax  lka-neg lka-pos lka-nonatomic lkb-neg  x {search_short, throughput, match}   12 quick cells
#        utf8    asr-lb-varwidth asr-lb-neg             x {search_short, throughput}            4 quick cells
#   4. PART B+C default arm, pinned: capability 66, syntax 40, utf8 (pcrec-auto-utf8) 32, bounded 48, altwide 18,
#        litrun 9, unusual 20   (in this order)
#   5. TAIL, each skipped by the deadline rule: capability x pcrec-nocaps 66, syntax x pcrec-nocaps 40,
#        bounded x pcrec-nocaps 48, email x pcrec-auto 7, loglines x pcrec-auto 8
#   6. sentinel x pcrec-auto                                        closing          6   (ALWAYS run; reserved)
# The estimate table is also printed at start (`PLAN_TOTAL`) with and without the tail.
#
# SKIP RULE (2-5, not 1/6): before each cell, now + (est+OVH)*60*1.3 s + CLOSE_RESERVE (15 min = the closing sentinel's
# 6 min x1.3 + gate-retry margin) must be <= HARD_END, else `SKIPPED <set> <testee> (deadline)` is logged and the chain
# goes on -- a shorter later cell may still fit. CELL_CAP (run_window cells) = 2x the estimate (floor 25 min), clamped
# so a cell never runs into the closing reserve; a quick cell is gnutimeout'd at 15 min (clamped likewise).
#
# QUICK vs THE NAMED PROTOCOL (see the report): `quick --testee LEVER --vs TWIN` runs the two arms ONE AFTER THE OTHER
# (each arm's subjects x 5 trials), it does NOT interleave the arms; trials are interleaved only inside an arm. The
# closest honest thing, QUICK_PASSES=2 (default), is two passes with the arms' roles SWAPPED (pass 1 lever/twin, pass 2
# twin/lever): four arm-sweeps ABBA-ordered, each pass its own file, so a drift shows as a disagreement between the
# passes. Set QUICK_PASSES=1 for a single pass. (A scratch quick cell never enters a ranking; the verdict is read from
# the printed medians by the rule in pcrec's checkers.md.)
#
# STORE: run_window.sh regenerates sidecars at the end of every call when STORE is the literal `store`; this chain
# passes STORE=./store (same dir) and regenerates ONCE after the closing sentinel if time remains.
# DRYRUN=1 uses a scratch store under $W, runs ONE subject per quick shape / `--dry-run` per run_window cell
# (synthetic, scratch tier, one trial) and refuses `store`. REHEARSE=1 (implied by DRYRUN) uses no real deadline.
#
# Launch: the executable wrapper docs/dev/lanes/b154win_wrap.sh (boxq_window refuses `env ...`).
# Completion: /var/tmp/pcrecbench/b154win/chain.log ends `CHAIN_DONE`; `CHAIN_ABORT` = nothing measured.
# (boxq_window's own markers: BENCH_WINDOW_COMPLETE rc=0 / BENCH_WINDOW_FAILED, from the chain's exit code.)
cd "$(dirname "${BASH_SOURCE[0]}")/../../.." || exit 9
export LC_ALL=C
W=${B154_WORK:-/var/tmp/pcrecbench/b154win}; mkdir -p "$W" "$W/quick"
L=$W/chain.log

MAIN_PIN=${MAIN_PIN:-6a59f8296}
export PIN=${PIN:-7}
DRY=${DRYRUN:-0}
STORE=./store; DRYARG=
QSTORE=$W/scratch-store
if [ "$DRY" = 1 ]; then STORE=$W/dry-store; DRYARG=--dry-run; mkdir -p "$STORE"; QSTORE=$W/dry-scratch-store; fi
if [ -n "${END:-}" ]; then HARD_END=$END
elif [ "$DRY" = 1 ]; then HARD_END="$(date -d '+10 days' '+%Y-%m-%d %H:%M')"
else HARD_END="2026-12-09 08:00"; fi
CLOSE_RESERVE=${CLOSE_RESERVE:-900}   # s: the closing sentinel (6 min x1.3) + margin
OVH=2                                  # min of per-cell chain overhead
QUICK_PASSES=${QUICK_PASSES:-2}
LOADSHAME=${LOADSHAME:-/home/pcrec/projects/pcrec/scripts/loadshame}
echo "CHAIN_START $(date -Is) MAIN_PIN=$MAIN_PIN HARD_END='$HARD_END' PIN=$PIN MACHINE_ID=${MACHINE_ID:-<unset>} DRYRUN=$DRY QUICK_PASSES=$QUICK_PASSES" >> "$L"
abort() { echo "CHAIN_ABORT $*" >> "$L"; exit 9; }
[ -n "${MACHINE_ID:-}" ] || abort "MACHINE_ID is not set; nothing measured"
end_epoch=$(date -d "$HARD_END" +%s) || abort "unparseable HARD_END '$HARD_END'"
left() { local s=$(( end_epoch - $(date +%s) )); [ "$s" -gt 0 ] && echo "$s" || echo 0; }

# the plan (set testee est_min), the table the header promises
PART_A_PINNED="
lookflip pcrec-auto-lookprod 15
lookflip pcrec-auto-lookprod-norevend 15
lookflip pcrec-auto 15
"
PART_BC="
capability pcrec-auto 66
syntax pcrec-auto 40
utf8 pcrec-auto-utf8 32
litrun pcrec-auto 9
unusual pcrec-auto 20
bounded pcrec-auto 48
altwide pcrec-auto 18
"
TAIL="
capability pcrec-nocaps 66
syntax pcrec-nocaps 40
bounded pcrec-nocaps 48
email pcrec-auto 7
loglines pcrec-auto 8
"
QUICK_EST=3   # min per quick cell (one pass, two arms); x QUICK_PASSES
sum_est() { awk -v o=$OVH '{s+=$3+o} END{print s+0}' <<< "$1"; }
NQ=16
A=$(sum_est "$PART_A_PINNED"); BC=$(sum_est "$PART_BC"); T=$(sum_est "$TAIL")
QT=$(( NQ * QUICK_EST * QUICK_PASSES )); SENT=$(( 2 * (6 + OVH) ))
echo "PLAN_TOTAL minutes: sentinels $SENT + partA-pinned $A + partA-quick($NQ cells x ${QUICK_EST} x $QUICK_PASSES passes) $QT + partBC $BC = $(( SENT + A + QT + BC )) (core); tail $T more = $(( SENT + A + QT + BC + T )) (all); window $(( (end_epoch - $(date +%s)) / 60 )) min from now to HARD_END" | tee -a "$L"

# testee resolution
python3 -m pcrecbench testees 2>>"$L" | awk '{print $1}' > "$W/testees.names"
for t in pcrec-auto pcrec-nocaps pcrec-auto-lookprod pcrec-auto-lookprod-norevend pcrec-auto-lookprod-utf8 pcrec-auto-utf8; do
  grep -qx -- "$t" "$W/testees.names" || abort "testee '$t' does not resolve"
done
cfgpin=$(sed -n 's/^pin *= *"\([^"]*\)".*/\1/p' testees/pcrec/configs.toml | head -1)
if [ "$cfgpin" != "$MAIN_PIN" ]; then
  if [ "$DRY" = 1 ]; then echo "WARN(dry): configs.toml pin '$cfgpin' != MAIN_PIN '$MAIN_PIN'" >> "$L"
  else abort "testees/pcrec/configs.toml pin '$cfgpin' != MAIN_PIN '$MAIN_PIN'"; fi
fi
read -r HOSTN CPUSLUG NCORES < <(python3 -c "
import platform
from pcrecbench import env
print(platform.node() or 'unknown', env.canon_cpu_model(env.cpu_model_raw()), env.cores())")
python3 -m pcrecbench machines register --store "$STORE" --machine-id "$MACHINE_ID" \
    --hostname "$HOSTN" --cpu-model "$CPUSLUG" --cores "$NCORES" \
    --first-seen "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --note "[B154] b154win_chain.sh" >> "$L" 2>&1 \
  || abort "machines register ($MACHINE_ID $HOSTN) refused"
if [ "$DRY" = 1 ] && [ ! -x "$(sh testees/pcrec/pin.sh --path "$MAIN_PIN")" ]; then
  echo "WARN(dry): no build of $MAIN_PIN (rehearsal continues)" >> "$L"
else
  sh testees/pcrec/pin.sh "$MAIN_PIN" >> "$L" 2>&1 || abort "no build of $MAIN_PIN"
fi
for d in sentinel lookflip capability syntax bounded utf8 altwide litrun unusual loglines email; do
  for g in gen_subjects.py gen_throughput_subjects.py gen_streams.py; do
    [ -f bench/$d/$g ] || continue
    gnutimeout 1800 python3 bench/$d/$g >> "$L" 2>&1 || abort "bench/$d/$g failed"
  done
  [ -d bench/$d/subjects ] || abort "bench/$d/subjects missing"
done
gnutimeout 1800 python3 -I bench/unusual/check_set.py >> "$L" 2>&1 || abort "bench/unusual/check_set.py failed"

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

# gate NEED_S: 0 = fits, 1 = skip. $1 = seconds the cell needs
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
    NOTE="[B154] $set x $testees at $MAIN_PIN ($MACHINE_ID)" \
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

# run_quick SET PATTERN REGIME LEVER TWIN -- one scratch `quick` cell (x QUICK_PASSES); output to the log AND a file
run_quick() {
  local set=$1 pat=$2 reg=$3 lever=$4 twin=$5 pass a b f t0 rc room cap need extra=
  need=$(( QUICK_EST * QUICK_PASSES * 78 ))
  if ! fits "$need"; then
    echo "SKIPPED quick $set/$pat/$reg (deadline) left=$(left)s $(date -Is)" | tee -a "$L" >> "$W/skips.log"; return 0
  fi
  [ "$DRY" = 1 ] && extra="--subjects 1 --trials 1 --iters 1 --synthetic" || extra="--trials 5"
  for pass in $(seq 1 "$QUICK_PASSES"); do
    if [ $(( pass % 2 )) = 1 ]; then a=$lever; b=$twin; else a=$twin; b=$lever; fi
    f=$W/quick/${set}_${pat}_${reg}_pass${pass}.txt
    room=$(( $(left) - CLOSE_RESERVE )); cap=900; [ "$cap" -gt "$room" ] && cap=$room
    [ "$cap" -gt 60 ] || { echo "SKIPPED quick $set/$pat/$reg pass$pass (deadline: cap $cap s)" | tee -a "$L" >> "$W/skips.log"; return 0; }
    echo "QUICK_START $set $pat $reg pass=$pass testee=$a vs=$b cap=${cap}s left=$(left)s $(date -Is)" | tee -a "$L" > "$f"
    t0=$(date +%s)
    # shellcheck disable=SC2086
    gnutimeout -k 30 "$cap" python3 -m pcrecbench quick --subbench "$set" --pattern "$pat" --regime "$reg" \
        --testee "$a" --vs "$b" --pin "$PIN" --budget 20 --store "$QSTORE" --machine-id "$MACHINE_ID" \
        --subject-timeout 60 --driver-timeout 900 $extra 2>&1 | tee -a "$L" >> "$f"
    rc=${PIPESTATUS[0]}
    echo "QUICK_DONE $set $pat $reg pass=$pass rc=$rc $(( $(date +%s) - t0 )) s $(date -Is)" | tee -a "$L" >> "$f"
  done
}

# 1. opening sentinel (never skipped)
run_cell sentinel pcrec-auto 6 3600 noskip

# 2. PART A, the new set, pinned
run_list "$PART_A_PINNED"

# 3. PART A rows 1-6, scratch quick cells (lever = pcrec-auto-lookprod, twin = the default arm)
for pat in lka-neg lka-pos lka-nonatomic lkb-neg; do
  for reg in search_short throughput match; do
    run_quick syntax "$pat" "$reg" pcrec-auto-lookprod pcrec-auto
  done
done
for pat in asr-lb-varwidth asr-lb-neg; do
  for reg in search_short throughput; do
    run_quick utf8 "$pat" "$reg" pcrec-auto-lookprod-utf8 pcrec-auto-utf8
  done
done
echo "PART_A_DONE $(date -Is) left=$(left)s" >> "$L"

# 4. PART B+C default arm; 5. the tail (the deadline rule drops what does not fit)
run_list "$PART_BC"
run_list "$TAIL"
echo "MAIN_TIERS_DONE $(date -Is) left=$(left)s" >> "$L"

# 6. closing sentinel -- ALWAYS, up to HARD_END
run_cell sentinel pcrec-auto 6 3600 noskip

# sidecars once, if time remains (run_window.sh skipped them for STORE=./store)
if [ "$DRY" != 1 ] && [ "$(left)" -gt 420 ]; then
  gnutimeout 300 python3 -m pcrecbench index --store "$STORE" >> "$L" 2>&1
  gnutimeout 300 python3 scripts/regen_sidecars.py >> "$L" 2>&1; echo "sidecars rc=$?" >> "$L"
else
  echo "sidecar regen SKIPPED (dry run or no time): the manager runs scripts/regen_sidecars.py" >> "$L"
fi
echo "WINDOW_DONE $(date -Is) skips=$(wc -l < "$W/skips.log" 2>/dev/null || echo 0)" >> "$L"
drvsum
echo "CHAIN_DONE $(date -Is)" >> "$L"
