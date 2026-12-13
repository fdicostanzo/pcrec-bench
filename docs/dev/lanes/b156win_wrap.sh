#!/bin/bash
# [B156] launch wrapper (boxq_window needs an EXECUTABLE chain path; the 2026-10-29 lesson).
cd /home/pcrec/projects/pcrec-bench || exit 9
export MACHINE_ID=ryzen7700x
export END="2026-12-13 10:00"   # owner extended the night (pcrec-main 00:5x): window 02:00-10:00
exec bash /home/pcrec/projects/pcrec-bench/docs/dev/lanes/b156win_chain.sh
