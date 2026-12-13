#!/bin/sh
# lane b156prep: scratch smoke of I-185's run list at 8ebbb8813 (never timed;
# --trials 1 --iters 1 --force-unquiet; scratch store). Two lanes A/B run
# concurrently, each under nice -n 19 taskset -c 0-5.
W=/home/pcrec/projects/pcrec-bench/worktrees/b156prep
S=/var/tmp/pcrecbench/b156prep
ST=$S/store
mkdir -p $ST $S/logs
export TMPDIR=/var/tmp/pcrecbench/tmp
N="nice -n 19 taskset -c 0-5"
gen() {
  for b in lookflip syntax utf8 sentinel capability; do
    for g in gen_subjects.py gen_throughput_subjects.py; do
      [ -f $W/bench/$b/$g ] && (cd $W && $N /usr/bin/gnutimeout 600 python3 bench/$b/$g) >> $S/logs/gen.log 2>&1
    done
  done
  echo "GEN DONE" >> $S/logs/gen.log
}
cell() { # subbench testee
  log=$S/logs/$1__$2.log
  (cd $W && $N /usr/bin/gnutimeout 2400 python3 -m pcrecbench run --subbench $1 --testee $2 \
     --tier scratch --store $ST --trials 1 --iters 1 --force-unquiet --machine-id ryzen7700x \
     --note "b156prep smoke, not a measurement" --synthetic) > $log 2>&1
  echo "CELL $1 $2 rc=$?" >> $S/logs/cells.log
}
gen
( cell lookflip pcrec-auto-lookprod; cell lookflip pcrec-auto-lookprod-norevend; cell lookflip pcrec-auto
  cell sentinel pcrec-auto; cell utf8 pcrec-auto-lookprod-utf8; cell utf8 pcrec-auto-utf8 ) &
A=$!
( cell syntax pcrec-auto-lookprod; cell syntax pcrec-auto; cell capability pcrec-auto ) &
B=$!
wait $A $B
echo "SMOKE DONE" >> $S/logs/cells.log
