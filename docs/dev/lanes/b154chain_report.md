# b154chain report -- the [B154] window chain at pcrec 6a59f8296 (abi 114)

Lane b154chain, branch lane/b154chain. NOTHING TIMED, NOTHING QUEUED: the chain is written and rehearsed (dry) only.
Files: `docs/dev/lanes/b154win_chain.sh`, `b154win_wrap.sh` (executable, models b152win_*), this report.

## Run list (in order) and estimates

OVH = +2 min per run_window cell (quiet warm-up, 15 s sleep, gate retries, index). Quick cell = 3 min per pass, 2 passes.

| # | cell | est min (+OVH) | note |
|---|---|---|---|
| 0 | `scripts/loadshame --present` (pcrec's, read-only, `/home/pcrec/projects/pcrec/scripts/loadshame`) | - | output logged between `LOADSHAME_BEGIN/END`; never aborts; `LOADSHAME_ABSENT` line if missing |
| 1 | sentinel x pcrec-auto (open) | 6 (+2) | never skipped |
| 2 | lookflip x pcrec-auto-lookprod / -lookprod-norevend / pcrec-auto | 15 (+2) each | pinned, 5 trials, pin 7 |
| 3 | 16 scratch `quick` cells: syntax {lka-neg, lka-pos, lka-nonatomic, lkb-neg} x {search_short, throughput, match} (`--testee pcrec-auto-lookprod --vs pcrec-auto`); utf8 {asr-lb-varwidth, asr-lb-neg} x {search_short, throughput} (`-lookprod-utf8 --vs pcrec-auto-utf8`) | 3 per pass x 2 passes = 96 total | `--trials 5 --pin 7 --budget 20` |
| 4 | capability 66, syntax 40, utf8 (pcrec-auto-utf8) 32, bounded 48, altwide 18, litrun 9, unusual 20, all x pcrec-auto | 233 (+14) | pinned |
| 5 | tail: capability x nocaps 66, syntax x nocaps 40, bounded x nocaps 48, email 7, loglines 8 | 169 (+10) | each skipped by the deadline rule |
| 6 | sentinel x pcrec-auto (close) | 6 (+2) | always runs; 15 min reserved |

PLAN_TOTAL (printed by the chain at start): sentinels 16 + part A pinned 55 + part A quick 96 + parts B+C 251 = **418 min core**
(~7.0 h); with the tail **601 min**. The window is 420 min, so core fits only with no slack: the skip rule (est x1.3 + 15 min
reserve) will drop the late part B+C cells (unusual, then altwide/bounded) and the whole tail. Expect Part A + capability + syntax
+ utf8 to be the realistic reach. If the manager wants more of B+C, run with `QUICK_PASSES=1` (saves 48 min) -- see below.

## Deadline rule
Before each non-sentinel cell: `left >= (est+2)*60*1.3 + CLOSE_RESERVE(900 s)` else `SKIPPED <set> <testee> (deadline)` (logged to
chain.log and `skips.log`) and the chain moves on, so a shorter later cell can still fit. CELL_CAP = 2x est (floor 25 min), clamped
to `left - reserve`. A quick pass is `gnutimeout`'d at 900 s, likewise clamped. HARD_END = `2026-12-09 08:00` (env `END=` overrides for
rehearsal). Markers: `chain.log` (`/var/tmp/pcrecbench/b154win/chain.log`) ends `CHAIN_DONE` (or `CHAIN_ABORT <why>`; nothing measured);
`WINDOW_DONE` precedes it; boxq_window emits `BENCH_WINDOW_COMPLETE rc=0` / `BENCH_WINDOW_FAILED`.
Preamble aborts (by name) on: unset MACHINE_ID, unresolved testee, configs.toml pin != 6a59f8296, missing pin build, generator or
`bench/unusual/check_set.py` failure. Sidecars regenerated once at the end if >7 min remain (as b152).

## Findings about the named protocol (read these)
1. **`quick` does not interleave the two arms.** `--testee X --vs Y` runs X's whole cell (all subjects x 5 trials), then Y's. Trials
   are interleaved only within an arm. Closest honest thing, implemented: `QUICK_PASSES=2` (default) runs each cell twice with the
   arm roles SWAPPED (ABBA-ordered sweeps), one output file per pass: `/var/tmp/pcrecbench/b154win/quick/<set>_<pattern>_<regime>_pass{1,2}.txt`,
   also copied into chain.log. Drift shows as disagreement between passes. `QUICK_PASSES=1` gives one pass.
2. quick prints median/min/max per arm and the ratio, **not the IQR** checkers.md's verdict rule (MOVED median > TWIN median + TWIN
   IQR) names; the reader must use min/max or reduce the scratch store (`/var/tmp/pcrecbench/b154win/scratch-store`) for IQR.
3. quick has no quiet gate (scratch tier); records say `inconclusive-load` whenever the box is not quiet (all rehearsal records did:
   box load 3-9 by day). It does pin (`--pin 7`) and take `--trials 5`; it also takes
   `--budget 20` (matches `run`'s calibration budget; quick's default is 2).
4. **`scripts/loadshame` is not in this repo**; it lives in pcrec at `/home/pcrec/projects/pcrec/scripts/loadshame` (python, reads only).
   The chain runs it from there by absolute path (`LOADSHAME=` env overrides). BD2 note: executing a read-only pcrec script, writing nothing.
5. Part A rows 7-14 etc. (rev-end movers, `reach-dense`, growers) are the lookflip cells; `lookflip` x pcrec-auto is the VM twin
   (the default arm). Part C's cross-pin re-baseline vs d6c5e71a5 (`also_pins`) is NOT in this chain (not in the brief).

## Rehearsal (nothing timed; nice -n 19, taskset -c 0-5; scratch/dry stores under /var/tmp/pcrecbench/b154chain/, store/ untouched)
- `bash -n` clean.
- quick shapes by hand, 1 subject, `--trials 1 --iters 1 --synthetic`: syntax lka-neg/match, syntax lkb-neg/search_short, utf8
  asr-lb-neg/throughput: all printed the comparable and ratio; lever/twin testee ids resolve (`..._harness-product` artifacts).
- run_window `--dry-run` for lookflip x {pcrec-auto-lookprod-norevend, pcrec-auto}: 2/2 cells, 4 records into the dry store
  (~3 min per 1-trial dry cell: compile-dominated).
- Whole chain `DRYRUN=1` twice with a short END (25 and 34 min): preamble (register machine, pin build, generators, unusual
  check_set, loadshame -> `none present`, quiet), PLAN_TOTAL line, opening sentinel (dry, 1 min), the skip rule dropping lookflip/B/C
  cells, 20 quick passes run in-chain (21 s each, files written, swapped roles verified), later quicks and the tail skipped, closing
  sentinel always run with cap = remaining time, `CHAIN_DONE`, exit 0. Not exercised: the full-length pinned cells (no time), sidecar regen.
- Rehearsal artifacts are gitignored/under /var/tmp; generated subjects in this worktree (syntax, utf8, lookflip, sentinel) are untracked.

## Launch line (manager)
```
cd /home/pcrec/projects/pcrec-bench && setsid scripts/boxq_window --name 700-bench-b154win --prio 700 --cap 25200 \
  --not-before 2026-12-09T01:00 -- /home/pcrec/projects/pcrec-bench/docs/dev/lanes/b154win_wrap.sh
```
(after this lane is merged to main; the wrapper cds to the main tree and sets MACHINE_ID=ryzen7700x). Cap 25200 s = 7 h, ends 08:00 if
the window starts at 01:00; the chain's own HARD_END is absolute 08:00 regardless. Optional env for a leaner window: add `QUICK_PASSES=1`
to the wrapper's environment (edit the wrapper; boxq_window refuses `env ...`).

## OWED / not done
- No timing, nothing queued, no store/ write. All numbers (cell walls, which cells skip) are the window's.
- Quick cell estimate (3 min/pass) is unmeasured at real subject counts; the rehearsal measured only the 1-subject compile floor (~21 s).
- lookflip estimate ~15 min each is the brief's; the dry 1-trial cell was ~3 min, so 5 trials likely 12-20 as stated.
