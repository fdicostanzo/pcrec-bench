#!/bin/sh
# lane b156prep: run named scratch smoke cells SEQUENTIALLY (args: subbench:testee ...),
# same flags as b156prep_smoke.sh. Appends "CELL <sb> <testee> rc=N" to cells.log.
W=/home/pcrec/projects/pcrec-bench/worktrees/b156prep
S=/var/tmp/pcrecbench/b156prep
ST=$S/store
export TMPDIR=/var/tmp/pcrecbench/tmp
for c in "$@"; do
  sb=${c%%:*}; t=${c#*:}
  log=$S/logs/$sb__$t.log
  log=$S/logs/${sb}__${t}.log
  (cd $W && nice -n 19 taskset -c 0-5 /usr/bin/gnutimeout 2400 python3 -m pcrecbench run --subbench $sb --testee $t \
     --tier scratch --store $ST --trials 1 --iters 1 --force-unquiet --machine-id ryzen7700x \
     --note "b156prep smoke, not a measurement" --synthetic) > $log 2>&1
  echo "CELL $sb $t rc=$?" >> $S/logs/cells.log
done
