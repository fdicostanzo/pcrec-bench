# 2026-12-09 -- the [B154] window at pcrec 6a59f8296 (abi 114): U3's D195 verdict, the end-anchored family, and the d6c5e71a5 re-baseline (ledger, lane b154read)

The READ of window `700-bench-b154win` (chain.log `CHAIN_START 2026-12-09T01:00:27-05:00`, `WINDOW_DONE 07:37:34 skips=2`, `CHAIN_DONE 07:37:34`; window closed rc=0 per the manager's brief)
on `ryzen7700x`, pcrec **6a59f8296 (abi 114)**, `also_pins` d6c5e71a5. Records are stamped UTC = EDT + 4 h. Inbox I-181 (PART A, PART B, PART C addendum).
Nothing was timed by this lane. Every number below is computed from the committed pinned records (`store/`, commit 1ca8e07e), the 64 scratch records of the 16 quick cells
(`/var/tmp/pcrecbench/b154win/scratch-store/`, read-only), and the b154prep census. Scripts and every generated table:
`docs/dev/measurements/2026-12-09-b154read/` (`common.py` .. `gen_partB.py`; the tables this ledger quotes are `partA_quick_table.md`, `partA_pinned_table.md`, `partB_table.md`,
`partC_cells.tsv`, with record ids per row in `quick_records.tsv`, `partB_cells.tsv`, `partC_cells.tsv`).

**Reduction used everywhere (the harness's own, `pcrecbench/reduce.py`):** per (pattern, regime, form) the SET-GRAIN cell = per trial, the sum over the cell's subjects of `elapsed_ns/iterations`
(ns per call-set); median / min / max over the 5 trials; **IQR = Q3-Q1 of the 5 per-trial sums** (`statistics.quantiles(n=4, method='inclusive')`, i.e. the 2nd..4th order statistics
interpolated at 25/75 %). Cross-pin comparisons use only the subjects COMMON to both records (same `subject_id` AND same subject sha256). "Interval" = [min_new/max_old, max_new/min_old] over the trial sums.
Ratios are of sums, so a cell is dominated by its heaviest subjects; no per-subject reading was done except where stated (section 3.4).

## 0. Verdict in eight lines

1. **Part A, the D195 rule as frozen: YES, U3's flip makes cells slower.** Applying `MOVED median > TWIN median + TWIN IQR -> SLOWER` (checkers.md:1391) gives **16 SLOWER cell-regimes**: 7 of the 16 quick cells (scratch tier; both role-swapped passes agree on every one),
   8 of the 28 timed pinned lever cells, and 1 of the 16 rev-end `lever + -fno-rev-end` cells; the two floor controls read x1.001 / x1.000. All pinned arms `measured`, trial agreement `agree`, no `inconclusive-spread` anywhere, so rule row 3 never fired.
2. **What is slower (lever vs the VM twin, same pin):** the large-reach find-all `reach-dense` (R=64) x1.661 short / x1.791 large; the growers `grow-nlb-x300` x5.216 / x22.627, `grow-lb-a300` x2.035 short, `grow-lb-alnum36` x4.537 large (x1.011 short, margin 1.9 ns, intervals overlap),
   `grow-lb-ab64` x1.897 large; on the quick cells syntax `lka-pos` throughput x1.145-1.180, `lkb-neg` throughput x1.42, and the whole-subject `match` regime of `lka-neg` x1.06, `lka-pos` x1.23-1.36, `lka-nonatomic` x1.53-1.57; utf8 `asr-lb-neg` throughput x1.42-1.44 and `asr-lb-varwidth` throughput **x21.8-21.9**.
3. **What is faster:** all eight rev-end movers, both regimes, lever vs VM twin: x0.000 (large, `[ab]+(?<=ab)$` x0.00008) to x0.596 (`c$|\Z\w(?<=\nb)$`); the layered composed k=4 x0.097 short / x0.629 large; `grow-lb-a300` large x0.733 and `grow-lb-ab64` short x0.861; the search_short quick cells x0.54-0.95.
   The `-fno-rev-end` arm is faster than the twin on 15 of 16 cells and SLOWER on one: `end-lb-c-z` large x1.850 (607,200.7 vs 328,227.8 ns/set).
4. **Part B: yes, where rev-end fires and the baseline predates it.** `tail-space-eol` large x0.165 [0.163, 0.167] (9ae59f5d4 -> 6a59f8296, same machine; O-111's x0.164 reproduced), `t-trim-match-60k` 0.1956 ns/B (0.1941 at 614d45eb3, 1.187 at 9ae59f5d4).
   Over the 94 comparable end-anchored cells against each cell's earliest same-machine pin: **better 18 / same 69 / worse 7** at the interval AND beyond the measured 10 % cross-window null (strict interval alone: 34 / 36 / 24). The seven worse: see 2.4.
   Every same-machine earliest pin already carries rev-end (abi 73, 7388f1c0), so the INTRODUCTION of rev-end can be read only cross-machine (x0.0008-x0.37 on the tail-* family, section 3.3, a machine-speed factor of about x0.6 inside).
5. **Part C, vs d6c5e71a5 (same machine, 689 pcrec-auto cells in 7 sets):** 684 program-identical cells sit on the null (per-set/regime median ratio x0.997-x1.004, p95 |d| 1.1-4.4 %; two exceed 5 %: `ipv4-near-miss` large x1.053 and `mod-unset` short x1.055); the **five program-changed measured cells are all faster**: `lka-verb` short x0.667, `lka-pos` short x0.669 (both [REQ-LOOKAROUND] L2),
   `lka-verb`/`lka-pos` large x0.916 / x0.901 (L2), `asr-nwb` match x0.873 (K178). Refusal->compiled: bounded `cls-upto-65535` (K179, 3 cells), altwide `w-1024`/`clsa-1024`/`clsd-1024` (K177, 6 cells), utf8 `prp-l-anchored` (K177, 2 cells) are new cells with no d6c5e71a5 number.
6. **Sentinel:** tonight close/open x0.9984 geomean (x0.952-x1.027, 15 patterns); vs 11-24 the same pin's open x0.9992 and close x0.9912. The box carries no drift above 1 % between the two ends of the window on the short regime.
7. **Two cells need the reader's attention that the verdict rule does not name:** `trim-nested-star` x `t-trim-match-60k` is multimodal across trials at an UNCHANGED program (0.971 / 1.458 / 1.698 / 1.699 / 1.700 ns/B at 6a59f8296; 0.785 at 9ae59f5d4) and flips the capability large set cell to x2.309 vs 9ae59f5d4 and x1.601 vs d6c5e71a5 (19 common subjects; intervals [0.76, 1.84], overlapping, the cell's verdict `within`; the nocaps arm of the same cell is x1.003);
   utf8 had no record between 9ae59f5d4 (10-26) and tonight, so its 53 beyond-null movers (22 faster / 31 slower, e.g. `lit-cyr-run` large x2.004, `asr-b-cyr` large x1.906, `ci-turkish-i` short x1.580) belong to abi 85-112 steps (census chain), none to d6c5e71a5 -> 6a59f8296.
8. **Not measured:** syntax x pcrec-nocaps and bounded x pcrec-nocaps (deadline skips, chain.log 07:12:40, need 3276 s / 3900 s + reserve, left 2840 s); every non-pcrec-auto arm of the re-baseline sets; per-subject structure. See section 6.

