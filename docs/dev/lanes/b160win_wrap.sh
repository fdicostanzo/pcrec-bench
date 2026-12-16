#!/bin/bash
# [B160] launch wrapper (boxq_window needs an EXECUTABLE chain path). Name b160win.
# Window GRANTED by inbox I-194: 2026-12-17 01:00-07:00. Submit with --not-before 2026-12-17T01:00.
cd /home/pcrec/projects/pcrec-bench || exit 9
export MACHINE_ID=ryzen7700x
export END="2026-12-17 07:00"
export PIN=9d90cb691
exec bash /home/pcrec/projects/pcrec-bench/docs/dev/lanes/b160_chain.sh
