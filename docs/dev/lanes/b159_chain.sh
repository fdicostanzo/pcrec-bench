#!/bin/bash
# [B159] DRAFT window chain (lane b159doc from b159prep's design, inbox I-188; modelled on b156win_chain.sh). NOT RUN.
# The next window carries every changed lookaround pattern at the FLIP pin (default `pcrec` = the long-lookaround DFA;
# `-fno-long-lookaround-dfa` = the old default). PIN (the pcrec pin) is a PARAMETER with NO default: the chain refuses
# to run without it. Everything is PINNED tier into store/.
#
# ARMS (lookflip, whole-set cells; the harness has no pattern subset):
#   A = pcrec-auto-nolookdfa   B = pcrec-auto-norevend   C = pcrec-auto-lookprod-norevend@6a59f8296
#   C only if 6a59f8296 is in testees/pcrec/configs.toml also_pins AND that testee is defined, else ARM_C_DROPPED.
# CELL ORDER (est min, +OVH 2 per cell):
#   1. sentinel x pcrec-auto                                  opening   7  (never skipped)
#   2. interleave lookflip, A B C C B A x ROUNDS (default 2)            (CORE)
#   3. lookflip x pcrec-auto 10;  syntax x {pcrec-auto-nolookdfa 41, pcrec-auto 41};
#      utf8 x {pcrec-auto-utf8 35, pcrec-auto-nolookdfa-utf8 36}        (CORE)
#   4. optional competitors, deadline-skipped in this order: lookflip x pcre2-jit 10, pcre2-interp 15, re2-default 5,
#      vectorscan-block-som 5, rust-default 5; syntax x pcre2-jit 30; utf8 x pcre2-utf-jit 20
#   5. sentinel x pcrec-auto                                  closing   7  (ALWAYS run; reserved)
# SKIP RULE (2-4): before each cell, now + (est+OVH)*78 s + CLOSE_RESERVE must be <= HARD_END, else
# `SKIPPED <set> <testee> (deadline)` is logged and the chain goes on. CELL_CAP = 2x est (floor 25 min), clamped so a
# cell never runs into the closing reserve; run_window.sh re-measures an `inconclusive-spread` cell once (rc 4).
# Testees that do not exist yet (nolookdfa, nolookdfa-utf8) are checked against `python3 -m pcrecbench testees` at
# start: a missing CORE testee refuses by name (CHAIN_ABORT); a missing optional competitor is logged and dropped.
# DRYRUN=1: scratch store under $W, `--dry-run` per cell, refuses `store`. REHEARSE=1: no real deadline.
# Launch via b159win_wrap.sh (boxq_window needs an executable path).
# Completion: $B159_WORK/chain.log ends `CHAIN_DONE`; `CHAIN_ABORT` = nothing measured.
cd "$(dirname "${BASH_SOURCE[0]}")/../../.." || exit 9
export LC_ALL=C
W=${B159_WORK:-/var/tmp/pcrecbench/b159win}; mkdir -p "$W"
L=$W/chain.log
abort() { echo "CHAIN_ABORT $*" >> "$L"; exit 9; }

MAIN_PIN=${PIN:-}
[ -n "$MAIN_PIN" ] || abort "PIN (the pcrec pin) is not set; nothing measured"
# the quiet gate's own PIN variable is the core number of pcrecbench; keep the two names apart
QUIET_PIN=${QUIET_PIN:-7}
export PIN=$QUIET_PIN
ROUNDS=${ROUNDS:-2}
DRY=${DRYRUN:-0}
STORE=./store; DRYARG=
if [ "$DRY" = 1 ]; then STORE=$W/dry-store; DRYARG=--dry-run; mkdir -p "$STORE"; fi
if [ -n "${END:-}" ]; then HARD_END=$END
elif [ "$DRY" = 1 ] || [ "${REHEARSE:-0}" = 1 ]; then HARD_END="$(date -d '+10 days' '+%Y-%m-%d %H:%M')"
else HARD_END="2026-12-15 07:00"; fi
CLOSE_RESERVE=${CLOSE_RESERVE:-900}
OVH=2
LOADSHAME=${LOADSHAME:-/home/pcrec/projects/pcrec/scripts/loadshame}
echo "CHAIN_START $(date -Is) MAIN_PIN=$MAIN_PIN HARD_END='$HARD_END' QUIET_PIN=$QUIET_PIN ROUNDS=$ROUNDS MACHINE_ID=${MACHINE_ID:-<unset>} DRYRUN=$DRY" >> "$L"
[ -n "${MACHINE_ID:-}" ] || abort "MACHINE_ID is not set; nothing measured"
end_epoch=$(date -d "$HARD_END" +%s) || abort "unparseable HARD_END '$HARD_END'"
left() { local s=$(( end_epoch - $(date +%s) )); [ "$s" -gt 0 ] && echo "$s" || echo 0; }

# testee resolution
python3 -m pcrecbench testees 2>>"$L" | awk '{print $1}' > "$W/testees.names"
have() { grep -qx -- "$1" "$W/testees.names"; }
for t in pcrec-auto pcrec-auto-nolookdfa pcrec-auto-norevend pcrec-auto-utf8 pcrec-auto-nolookdfa-utf8; do
  have "$t" || abort "core testee '$t' does not resolve (create it in testees/pcrec/configs.toml first)"
done
ARM_C=0
if grep -Eq '^also_pins *=.*6a59f8296' testees/pcrec/configs.toml && have pcrec-auto-lookprod-norevend; then ARM_C=1
else echo "ARM_C_DROPPED (6a59f8296 not in also_pins or pcrec-auto-lookprod-norevend undefined); interleave runs A and B only" >> "$L"; fi
OPT=""
for ent in "lookflip pcre2-jit 10" "lookflip pcre2-interp 15" "lookflip re2-default 5" "lookflip vectorscan-block-som 5" \
           "lookflip rust-default 5" "syntax pcre2-jit 30" "utf8 pcre2-utf-jit 20"; do
  read -r _s tn _e <<< "$ent"
  if have "$tn"; then OPT="$OPT$ent"$'\n'; else echo "OPTIONAL_DROPPED $tn does not resolve" >> "$L"; fi
done

# the interleave sequence: A B C C B A per round
A=pcrec-auto-nolookdfa; B=pcrec-auto-norevend; C=pcrec-auto-lookprod-norevend@6a59f8296
if [ "$ARM_C" = 1 ]; then SEQ="$A $B $C $C $B $A"; else SEQ="$A $B $B $A"; fi
ILV=""
for _r in $(seq 1 "$ROUNDS"); do
  for x in $SEQ; do
    if [ "$x" = "$A" ]; then e=20; else e=13; fi
    ILV="$ILV""lookflip $x $e"$'\n'
  done
done
CORE2="
lookflip pcrec-auto 10
syntax pcrec-auto-nolookdfa 41
syntax pcrec-auto 41
utf8 pcrec-auto-utf8 35
utf8 pcrec-auto-nolookdfa-utf8 36
"
sum_est() { awk -v o=$OVH '{s+=$3+o} END{print s+0}' <<< "$1"; }
SENT=$(( 2 * (7 + OVH) ))
echo "PLAN_TOTAL minutes: sentinels $SENT + interleave $(sum_est "$ILV") + core2 $(sum_est "$CORE2") + optional $(sum_est "$OPT") more; window $(( (end_epoch - $(date +%s)) / 60 )) min from now to HARD_END" | tee -a "$L"

cfgpin=$(sed -n 's/^pin *= *"\([^"]*\)".*/\1/p' testees/pcrec/configs.toml | head -1)
case "$cfgpin" in
  "$MAIN_PIN"*) : ;;
  *) if [ "$DRY" = 1 ]; then echo "WARN(dry): configs.toml pin '$cfgpin' != PIN '$MAIN_PIN'" >> "$L"
     else abort "testees/pcrec/configs.toml pin '$cfgpin' != PIN '$MAIN_PIN'"; fi ;;
esac
read -r HOSTN CPUSLUG NCORES < <(python3 -c "
import platform
from pcrecbench import env
print(platform.node() or 'unknown', env.canon_cpu_model(env.cpu_model_raw()), env.cores())")
python3 -m pcrecbench machines register --store "$STORE" --machine-id "$MACHINE_ID" \
    --hostname "$HOSTN" --cpu-model "$CPUSLUG" --cores "$NCORES" \
    --first-seen "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --note "[B159] b159_chain.sh" >> "$L" 2>&1 \
  || abort "machines register ($MACHINE_ID $HOSTN) refused"
sh testees/pcrec/pin.sh "$MAIN_PIN" >> "$L" 2>&1 || abort "no build of $MAIN_PIN"
for d in sentinel lookflip syntax utf8; do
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
    NOTE="[B159] $set x $testees at $MAIN_PIN ($MACHINE_ID)" \
    gnutimeout -k 30 $(( cap * 3 + 600 )) scripts/run_window.sh $DRYARG >> "$L" 2>&1
  rc=$?
  echo "CELL_DONE $set $testees rc=$rc $(( ($(date +%s) - t0) / 60 )) min $(date -Is)" >> "$L"
}
cap_for() { local c=$(( $1 * 120 )); [ "$c" -lt 1500 ] && c=1500; echo "$c"; }
run_list() {
  local set testee est
  while read -r set testee est; do
    [ -n "$set" ] || continue
    run_cell "$set" "$testee" "$est" "$(cap_for "$est")"
  done <<< "$1"
}

run_cell sentinel pcrec-auto 7 3600 noskip
echo "INTERLEAVE_START rounds=$ROUNDS seq='$SEQ' $(date -Is)" >> "$L"
run_list "$ILV"
echo "INTERLEAVE_DONE $(date -Is) left=$(left)s" >> "$L"
run_list "$CORE2"
echo "CORE_DONE $(date -Is) left=$(left)s" >> "$L"
run_list "$OPT"
echo "MAIN_TIERS_DONE $(date -Is) left=$(left)s" >> "$L"
run_cell sentinel pcrec-auto 7 3600 noskip

if [ "$DRY" != 1 ] && [ "$(left)" -gt 420 ]; then
  gnutimeout 300 python3 -m pcrecbench index --store "$STORE" >> "$L" 2>&1
  gnutimeout 300 python3 scripts/regen_sidecars.py >> "$L" 2>&1; echo "sidecars rc=$?" >> "$L"
else
  echo "sidecar regen SKIPPED (dry run or no time): the manager runs scripts/regen_sidecars.py" >> "$L"
fi
echo "WINDOW_DONE $(date -Is) skips=$(wc -l < "$W/skips.log" 2>/dev/null || echo 0)" >> "$L"
echo "CHAIN_DONE $(date -Is)" >> "$L"
