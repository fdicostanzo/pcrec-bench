# b156chain report -- the window chain for I-185 at pcrec 8ebbb8813

Lane b156chain, branch lane/b156chain. NOTHING TIMED, NOTHING QUEUED, store/ untouched. Files: `docs/dev/lanes/b156win_chain.sh`,
`b156win_wrap.sh` (executable; cds to the main tree, MACHINE_ID=ryzen7700x), this report. Modelled on b154win_*.

## Cell list (final order, manager's reorder applied: Part A is cut before the D195 movers)
OVH = +2 min per cell. Walls = b154 measured (2026-12-09 chain.log) unless marked.

| # | cell (all PINNED, 5 trials, pin 7, into store/) | est min (+OVH) | basis |
|---|---|---|---|
| 0 | `loadshame --present` (pcrec's, absolute path, logged, never aborts; rc=1 when something is present -- the rehearsal saw Steam) | - | |
| 1 | sentinel x pcrec-auto (open) | 7 (+2) | b154 7 |
| 2a | lookflip x pcrec-auto-lookprod | 8 (+2) | b154 8 |
| 2a | lookflip x pcrec-auto | 16 (+2) | b154 16 |
| 2b | syntax x pcrec-auto-lookprod (lever, A) | 45 (+2) | b154 syntax x auto 43 |
| 2b | syntax x pcrec-auto (default, B) | 45 (+2) | |
| 2b | utf8 x pcrec-auto-utf8 (default, B) | 37 (+2) | b154 35 |
| 2b | utf8 x pcrec-auto-lookprod-utf8 (lever, A) | 37 (+2) | |
| 2c | lookflip x pcrec-auto-lookprod-norevend (Part A, deadline-skippable) | 8 (+2) | b154 8 |
| 3 | TAIL, skipped in order by the deadline rule: capability x pcrec-auto 66 (b154 63), pcre2-jit 45, re2-default 22, vectorscan-block-som 32, rust-default 28, pcre2-interp 65 | 258 (+12) | competitor walls NOT measured at capability@0.4: scaled x1.5 from the 2026-09 capability@0.1 walls |
| 4 | sentinel x pcrec-auto (close), ALWAYS, 15 min reserved | 7 (+2) | |

Order is ABBA across the four D195 cells (lever, default, default, lever); arms cannot be interleaved inside a pinned cell.
`PLAN_TOTAL` (printed at start): sentinels 18 + lookflip 46 + D195 176 = **240 min core**; with the tail **514 min**; window 420 min.
Skip rule, CELL_CAP, exit-4 re-measure (by run_window.sh), DRYRUN/REHEARSE, CHAIN_DONE / CHAIN_ABORT as b154. The skip rule still
guards 2a/2b/2c (2a/2b sit first so it will not fire; a cell that cannot fit logs SKIPPED rather than overrun the closing reserve).
Markers: `/var/tmp/pcrecbench/b156win/chain.log` ends CHAIN_DONE; `CORE_DONE`, `MAIN_TIERS_DONE`, `WINDOW_DONE` precede it.
Preamble aborts by name on: unset MACHINE_ID, an unresolved testee (ten checked), configs.toml pin not starting with 8ebbb8813
(b156prep must have merged first; dry mode only warns), missing pin build, a generator failure.

## What the tail reaches by 08:00
Core ends ~240 min after start (~05:00 if the preamble takes ~5 min and timing begins at 01:00); ~180 min remain, minus the 15-min
reserve. By the estimates capability x pcrec-auto (68), pcre2-jit (47) and re2-default (24) fit (139 min); vectorscan-som then fails the
x1.3 + reserve test and rust/interp are skipped. **Expect capability x {pcrec-auto, pcre2-jit, re2-default}**; if the core runs under
estimate (b154's utf8/syntax did) vectorscan-som and rust may fit; interp will not. The competitor estimates are the weakest numbers here.

## Pattern subsetting: NOT possible at the pinned tier
`pcrecbench run` has no pattern-subset option (only `--regimes`, `--subjects K`); `quick` takes one pattern but is scratch tier by
construction and cannot write store/. So the six D195 movers run as WHOLE sets, pinned (176 min incl. overhead, most of it non-mover
patterns). A `--patterns` flag on `run` (the harness already takes `patterns=[...]` internally; `quick` passes it) would cut this sharply
but is a harness change outside this lane, and a subset pinned record would need index/reporter acceptance; not done.

## Rehearsal (nice -n 19, taskset -c 0-5, dry store under /var/tmp/pcrecbench/b156chain/win; nothing in store/)
DRYRUN=1 MAIN_PIN=6a59f8296 (the current build; 8ebbb8813 is not built here). `bash -n` clean. The reordered chain ran through the
preamble (machine register, pin build, generators, loadshame -> Steam reported, quiet -> NOT QUIET by day, no abort) and, all rc=0 in
the new order: sentinel, lookflip lever, lookflip default, syntax x2, utf8 x2, CORE_DONE, lookflip norevend, capability x {auto, jit,
re2, vectorscan} (dry cells 1-15 min each, 1 trial). rust, interp, the closing sentinel and CHAIN_DONE were still running at report
time: see the tail of /var/tmp/pcrecbench/b156chain/win/chain.log. A first-order rehearsal was killed by PID (my own process group) to
apply the reorder. Not exercised: real-length cells, the deadline-skip rule (END unset in dry), sidecar regen.

## Launch line (manager, after merge)
```
cd /home/pcrec/projects/pcrec-bench && setsid scripts/boxq_window --name 700-bench-b156win --prio 700 --cap 25200 \
  --not-before 2026-12-13T01:00 -- /home/pcrec/projects/pcrec-bench/docs/dev/lanes/b156win_wrap.sh
```
Run `sh testees/pcrec/pin.sh 8ebbb8813` (nice'd) beforehand so the pin build stays out of the window (the preamble does it otherwise).
