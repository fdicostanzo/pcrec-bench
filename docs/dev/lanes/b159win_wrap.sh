#!/bin/bash
# [B159] launch wrapper (boxq_window needs an EXECUTABLE chain path). Name b159win.
# PIN (the pcrec pin) must be exported by the launcher or edited in below: the chain refuses without it.
# NOT BEFORE 2026-12-14 20:00 (the manager passes this to boxq_window as the reservation's not-before).
cd /home/pcrec/projects/pcrec-bench || exit 9
export MACHINE_ID=ryzen7700x
export END="2026-12-15 07:00"
export PIN=9d90cb691
export ROUNDS=1
exec bash /home/pcrec/projects/pcrec-bench/docs/dev/lanes/b159_chain.sh
