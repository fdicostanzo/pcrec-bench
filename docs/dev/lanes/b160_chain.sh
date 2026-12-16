#!/bin/bash
# [B160] DRAFT window chain (lane b160prep, inbox I-192 [UTF8-RATE]; modelled on b159_chain.sh). NOT RUN.
# The UTF-8 byte-rate TABLE-VARIETY timing run: pcrec-auto-utf8 under no analysis vs the committed fixed tables
# (testees/pcrec/analyses/, testees pcrec-auto-utf8-<table>). PIN (the pcrec pin) is a PARAMETER with NO default.
# Everything is PINNED tier into store/. Compile-only evidence for the choice of cells:
#   docs/dev/measurements/2026-12-16-b160prep-census.txt (movers per table / per set).
#
# CELL ORDER (est min = measured pcrec-auto cell lengths, +OVH 2 per cell; window ~01:00-07:00 = 360 min):
#   0. sentinel x pcrec-auto                                       opening   7  (never skipped)
#   P1 (s30 vs none on everything the census says can move; the ONE comparison the ask names first)
#      utf8 x pcrec-auto-utf8, pcrec-auto-utf8-u8g2s30             36 + 36
#      loglines x same pair                                          9 +  9   (ASCII subjects only: 0 high bytes)
#      litrun x same pair                                           12 + 12   (ditto)
#      altwide x same pair                                          22 + 22   (ditto; the wide rungs refuse at the caps
#                                                                    under both arms, a refusal is a first-class row)
#   P2 (u8t0 against the u8g* tables; "any rate" vs "UTF-8 mass"): utf8 x u8t0 36, then u8g2s50 36, u8g2s10 36
#   P3 (only if time): utf8 x u8g2s2 36, u8t1s10 36
#   5. sentinel x pcrec-auto                                       closing   7  (ALWAYS run; reserved)
# EXCLUDED ON PURPOSE: bounded (the census: 0 of 86 compiled cells move under ANY table vs none -- programs identical);
# email, lookflip, syntax, capability (each has subjects with bytes >= 0x80: under -e utf8 the
# answer there is the UTF oracle's, not the byte oracle the set carries -- a wrong-answer cell by construction);
# nocaps/vm utf8 bases (a second wave after the s30 reading); vm-in (compile-identical to vm). The competitors' cells
# for context are NOT re-run (b159's store has them).
# Sum of P1 = 72+18+24+44 = 158 min + 8 cells x OVH 2 = 174; P2 = 108+6 = 114 -> P0+P1+P2+close = 14+174+114 = 302 of
# ~345 usable; P3 is deadline-skipped in this order.
# SKIP RULE: before each cell, now + (est+OVH)*78 s + CLOSE_RESERVE must be <= HARD_END, else `SKIPPED ... (deadline)`.
# CELL_CAP = 2x est (floor 25 min), clamped so a cell never runs into the closing reserve; run_window.sh re-measures an
# `inconclusive-spread` cell once (rc 4).
# DRYRUN=1: scratch store under $W, `--dry-run` per cell, refuses `store`. REHEARSE=1: no real deadline.
# Launch via the boxq wrapper (see b159win_wrap.sh) -- the manager's step; a lane never launches a window.
# Completion: $B160_WORK/chain.log ends `CHAIN_DONE`; `CHAIN_ABORT` = nothing measured.
cd "$(dirname "${BASH_SOURCE[0]}")/../../.." || exit 9
export LC_ALL=C
W=${B160_WORK:-/var/tmp/pcrecbench/b160win}; mkdir -p "$W"
L=$W/chain.log
abort() { echo "CHAIN_ABORT $*" >> "$L"; exit 9; }

MAIN_PIN=${PIN:-}
[ -n "$MAIN_PIN" ] || abort "PIN (the pcrec pin) is not set; nothing measured"
QUIET_PIN=${QUIET_PIN:-7}
export PIN=$QUIET_PIN
DRY=${DRYRUN:-0}
STORE=./store; DRYARG=
if [ "$DRY" = 1 ]; then STORE=$W/dry-store; DRYARG=--dry-run; mkdir -p "$STORE"; fi
if [ -n "${END:-}" ]; then HARD_END=$END
elif [ "$DRY" = 1 ] || [ "${REHEARSE:-0}" = 1 ]; then HARD_END="$(date -d '+10 days' '+%Y-%m-%d %H:%M')"
else HARD_END="${HARD_END:?set HARD_END (e.g. '2026-12-17 07:00') for a real window}"; fi
CLOSE_RESERVE=${CLOSE_RESERVE:-900}
OVH=2
LOADSHAME=${LOADSHAME:-/home/pcrec/projects/pcrec/scripts/loadshame}
echo "CHAIN_START $(date -Is) MAIN_PIN=$MAIN_PIN HARD_END='$HARD_END' QUIET_PIN=$QUIET_PIN MACHINE_ID=${MACHINE_ID:-<unset>} DRYRUN=$DRY" >> "$L"
[ -n "${MACHINE_ID:-}" ] || abort "MACHINE_ID is not set; nothing measured"
end_epoch=$(date -d "$HARD_END" +%s) || abort "unparseable HARD_END '$HARD_END'"
left() { local s=$(( end_epoch - $(date +%s) )); [ "$s" -gt 0 ] && echo "$s" || echo 0; }

python3 -m pcrecbench testees 2>>"$L" | awk '{print $1}' > "$W/testees.names"
have() { grep -qx -- "$1" "$W/testees.names"; }
T=pcrec-auto-utf8
for t in pcrec-auto $T $T-u8g2s30 $T-u8t0 $T-u8g2s50 $T-u8g2s10 $T-u8g2s2 $T-u8t1s10; do
  have "$t" || abort "testee '$t' does not resolve"
done

# (set testee est) in priority order
LIST="
utf8 $T 36
utf8 $T-u8g2s30 36
loglines $T 9
loglines $T-u8g2s30 9
litrun $T 12
litrun $T-u8g2s30 12
altwide $T 22
altwide $T-u8g2s30 22
utf8 $T-u8t0 36
utf8 $T-u8g2s50 36
utf8 $T-u8g2s10 36
utf8 $T-u8g2s2 36
utf8 $T-u8t1s10 36
"
sum_est() { awk -v o=$OVH '{s+=$3+o} END{print s+0}' <<< "$1"; }
SENT=$(( 2 * (7 + OVH) ))
echo "PLAN_TOTAL minutes: sentinels $SENT + list $(sum_est "$LIST"); window $(( (end_epoch - $(date +%s)) / 60 )) min from now to HARD_END" | tee -a "$L"

cfgpin=$(sed -n 's/^pin *= *"\([^"]*\)".*/\1/p' testees/pcrec/configs.toml | head -1)
case "$cfgpin" in
  "$MAIN_PIN"*) : ;;
  *) if [ "$DRY" = 1 ]; then echo "WARN(dry): configs.toml pin '$cfgpin' != PIN '$MAIN_PIN'" >> "$L"
     else abort "testees/pcrec/configs.toml pin '$cfgpin' != PIN '$MAIN_PIN'"; fi ;;
esac
# the committed tables must verify before anything is measured (sha256 vs MANIFEST.tsv, stamp digests by value)
gnutimeout 900 python3 tools/check_b160.py >> "$L" 2>&1 || abort "tools/check_b160.py failed (analysis tables / stamps)"
read -r HOSTN CPUSLUG NCORES < <(python3 -c "
import platform
from pcrecbench import env
print(platform.node() or 'unknown', env.canon_cpu_model(env.cpu_model_raw()), env.cores())")
python3 -m pcrecbench machines register --store "$STORE" --machine-id "$MACHINE_ID" \
    --hostname "$HOSTN" --cpu-model "$CPUSLUG" --cores "$NCORES" \
    --first-seen "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --note "[B160] b160_chain.sh" >> "$L" 2>&1 \
  || abort "machines register ($MACHINE_ID $HOSTN) refused"
sh testees/pcrec/pin.sh "$MAIN_PIN" >> "$L" 2>&1 || abort "no build of $MAIN_PIN"
for d in sentinel utf8 loglines litrun altwide; do
  for g in gen_subjects.py gen_throughput_subjects.py gen_streams.py; do
    [ -f bench/$d/$g ] || continue
    gnutimeout 1800 python3 bench/$d/$g >> "$L" 2>&1 || abort "bench/$d/$g failed"
  done
  [ -d bench/$d/subjects ] || abort "bench/$d/subjects missing"
done

if [ -x "$LOADSHAME" ]; then
  { echo "LOADSHAME_BEGIN $(date -Is)"; gnutimeout 120 "$LOADSHAME" --present 2>&1; echo "LOADSHAME_END rc=$? $(date -Is)"; } >> "$L" 2>&1
else
  echo "LOADSHAME_ABSENT $LOADSHAME; continuing" >> "$L"
fi
python3 -m pcrecbench quiet --samples 5 --pin "$QUIET_PIN" >> "$L" 2>&1; echo "quiet rc=$?" >> "$L"

fits() { [ "$(left)" -ge $(( $1 + CLOSE_RESERVE )) ]; }
run_cell() {   # SET TESTEE EST_MIN CAP_S [skip|noskip]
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
  SUBBENCH=$set TESTEES="$testees" CELL_CAP=$cap STORE="$STORE" PIN=$QUIET_PIN \
    LOG="$W/window_${set}_$(date -u +%Y%m%dT%H%M%SZ).log" \
    NOTE="[B160] $set x $testees at $MAIN_PIN ($MACHINE_ID)" \
    gnutimeout -k 30 $(( cap * 3 + 600 )) scripts/run_window.sh $DRYARG >> "$L" 2>&1
  rc=$?
  echo "CELL_DONE $set $testees rc=$rc $(( ($(date +%s) - t0) / 60 )) min $(date -Is)" >> "$L"
}
cap_for() { local c=$(( $1 * 120 )); [ "$c" -lt 1500 ] && c=1500; echo "$c"; }

run_cell sentinel pcrec-auto 7 3600 noskip
while read -r set testee est; do
  [ -n "$set" ] || continue
  run_cell "$set" "$testee" "$est" "$(cap_for "$est")"
done <<< "$LIST"
echo "MAIN_TIERS_DONE $(date -Is) left=$(left)s" >> "$L"
run_cell sentinel pcrec-auto 7 3600 noskip

if [ "$DRY" != 1 ] && [ "$(left)" -gt 420 ]; then
  gnutimeout 300 python3 -m pcrecbench index --store "$STORE" >> "$L" 2>&1
else
  echo "index SKIPPED (dry run or no time): the manager runs it" >> "$L"
fi
echo "WINDOW_DONE $(date -Is) skips=$(wc -l < "$W/skips.log" 2>/dev/null || echo 0)" >> "$L"
echo "CHAIN_DONE $(date -Is)" >> "$L"
