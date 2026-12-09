## 1. Window quality and the record key

| item | reading |
|---|---|
| chain | `MODE=full`, `PIN=7`, `QUICK_PASSES=2`, gate `700-bench-b154win`, not_before 01:00; chain.log `CHAIN_START 01:00:27`, `WINDOW_DONE 07:37:34 skips=2`, `CHAIN_DONE 07:37:34`; PLAN_TOTAL 418 min core / 601 min all, window 419 min |
| cells | 15 `CELL_DONE rc=0` (the commit message of 1ca8e07e says 14): sentinel open + close, lookflip x {lookprod, lookprod-norevend, auto}, capability x {auto, nocaps}, syntax, utf8, litrun, unusual, bounded, altwide, email, loglines x pcrec-auto; 32 `QUICK_DONE rc=0` (16 cells x 2 passes) |
| deadline skips | `SKIPPED syntax pcrec-nocaps (deadline) need=3276s+reserve left=2840s` and `SKIPPED bounded pcrec-nocaps (deadline) need=3900s+reserve left=2840s`, both at 07:12:40 |
| status / agreement | all 15 pinned records `measured`, `trial_agreement` `agree` (rule `v1.11-group`), 0 `inconclusive-spread`, 0 give-ups or wrong answers in any cell this ledger reads (every reduced set cell has a number, i.e. 0 failing subjects) |
| load at the record level (provenance, not a status) | record `environment.load.verdict`: `quiet` on lookflip-LEVER (load1 1.56 -> 1.99) and loglines (1.28 -> 1.89); `loaded` on the other 13 (after-sample load1 2.14-2.60; the AFTER occupancy where the note carries it 16.29-19.51 % on the busiest non-target core, limit 10 %). The three lookflip arms ran in DIFFERENT load states (lever quiet; norevend loaded 1.70 -> 2.34; default loaded 1.03 -> 2.27). |
| pre-flight refusals (rc=3, from chain.log attempts) | sentinel (open+close) 2, lookflip-lookprod 1, lookflip-norevend 0, lookflip-default 4, capability-auto 3, capability-nocaps 1, syntax 2, altwide 3, unusual 3, email 2, loglines 2; utf8, litrun, bounded 0 |
| quick (scratch) records | 64 records, status `inconclusive-load` 47 / `measured` 17, trial agreement `agree` 64; before/after load1 1.26-2.28; no quiet gate by design (scratch tier), `--pin 7`, `--trials 5`, `--budget 20` |
| driver | one `pcrec_driver` sha256 `0e877032...935a1e` for both lookflip drivers (chain.log); the lever artifact is built by the pin's `pcrec-harness --harness=product`, so the TWIN is the same driver with `pcrec` |

Pinned record ids (arm key used below):
- sentinel open `sentinel@0.1__pcrec_6a59f8296_auto-caps-simdna__ryzen7700x__20261209T060337Z`; close `..._20261209T123104Z`
- lookflip LEVER (`pcrec-auto-lookprod`) `lookflip@0.1__pcrec_6a59f8296_auto-caps-simdna_harness-product__ryzen7700x__20261209T061006Z`
- lookflip LEVER+no-rev-end (`-lookprod-norevend`) `lookflip@0.1__pcrec_6a59f8296_auto-caps-simdna_norevend-harness-product__ryzen7700x__20261209T061802Z`
- lookflip TWIN / default (`pcrec-auto`) `lookflip@0.1__pcrec_6a59f8296_auto-caps-simdna__ryzen7700x__20261209T062852Z`
- capability auto `..._20261209T070737Z`, nocaps `capability@0.4__pcrec_6a59f8296_auto-nocaps-simdna__ryzen7700x__20261209T111209Z`; syntax `..._20261209T081040Z`; utf8 `utf8@0.1__pcrec_6a59f8296_auto-caps-simdna_utf8__ryzen7700x__20261209T085301Z`; litrun `..._20261209T092810Z`; unusual `..._20261209T093948Z`; bounded `..._20261209T100139Z`; altwide `..._20261209T105130Z`; email `email-specimen@0.2__...__20261209T121426Z`; loglines `..._20261209T122228Z` (all `pcrec_6a59f8296_auto-caps-simdna__ryzen7700x__` unless shown). Old-record ids per cell: `partB_cells.tsv`, `partC_cells.tsv`.

## 2. PART A -- U3's D195 verdict

### 2.1 The rule, quoted

pcrec `docs/design/checkers.md:1389-1393` ("The bench: the mover cells, the twin, the verdict rule (D195 gate)"), **frozen before data**:

> **Verdict rule** (frozen before data; first match wins) [r190 F12]:
> 1. a mover class the design names as a risk (rev-end, large-reach find-all, an admitted grower, the composed family) with NO cell -> the flip waits for its cell, or the owner waives the class by name;
> 2. any cell where MOVED median > TWIN median + TWIN IQR -> SLOWER: named in the deny's spec section;
> 3. an `inconclusive-spread` record -> re-run once, then counted SLOWER (the gate's direction);
> 4. otherwise -> no cell named.

Applied exactly: MOVED = the lever arm (`pcrec-harness --harness=product`); TWIN = default `pcrec` at 6a59f8296 (byte for byte `--harness=product -fno-long-lookaround-dfa`; the census proved it, `leverdeny vs default: byte-identical` on 96/96 lookaround rows). Medians and IQR are the reduction in the header of this ledger.
"FASTER" below means MOVED median < TWIN median - TWIN IQR (an informational label; the rule has only SLOWER / not). Row 1: every named class has cells (rev-end x8, large-reach x1 with R = 64, growers x4, composed k=4 x1) -- none waits. Row 3: no `inconclusive-spread` record exists among the pinned cells (all 3 lookflip records `measured`, `agree`), so there is nothing to re-run or to count.
I-181's own sentence ("slower than its default twin with DISJOINT INTERVALS is RED") is the stricter reading; the disjoint-interval reading is given too (every SLOWER cell is also disjoint [min-max of the 5 trial sums] EXCEPT `grow-lb-alnum36` short).

### 2.2 Rows 1-6: the 16 quick cells (scratch tier, 2 role-swapped passes each)

`pcrecbench quick --testee <arm A> --vs <arm B> --trials 5 --pin 7 --budget 20`; pass 1 = lever first, pass 2 = twin first (the chain's own ABBA workaround: `quick` runs arm A's whole cell then B's, it does not interleave trials across arms). Lever testee ids
`pcrec_6a59f8296_auto-caps-simdna_harness-product` (syntax; utf8 uses the `-utf8` sibling), twin `pcrec_6a59f8296_auto-caps-simdna`. 64 scratch records, ids in `quick_records.tsv`. `match` = the whole-subject (`\z`-wrapped) form. Medians in ns per call-set.

**How the load limits this verdict.** 47 of the 64 records are `inconclusive-load` (quick has no quiet gate); load1 1.26-2.28. This limits the reading in two ways: (i) none of these numbers can be quoted as a measured ratio the way a pinned record can; (ii) the arms did not interleave, so slow drift lands on whole arms.
What the data lets me say anyway: the two passes swap the arm order and agree on the verdict in 16 of 16 cells and on the ratio to within 0.3-11 % (largest spread `lka-pos` match x1.231 vs x1.362, twin 135.8 vs 128.9 in the two passes -- the twin's own 5 % pass-to-pass drift); the smallest SLOWER margin is `lka-neg` match x1.064/x1.067 where the twin IQR is 2.1/2.5 ns of ~198 ns and the gap 12.7/13.4 ns (6x the IQR);
every SLOWER ratio is >= 1.06 and the disjoint-interval test passes in both passes for all of them. The cells where load could flip a verdict are the ones near x1.00, and none of the 16 quick cells is. The pinned lookflip cells (2.3) cover the same mechanism class under the quiet gate and agree in direction.

| row | pattern | regime | pass | LEVER median / IQR (status) | TWIN median / IQR (status) | lever/twin | verdict | lever -> twin engine/scan |
|---|---|---|---|---|---|---|---|---|
| 1 | syntax lka-neg | throughput | 1 | 416,577.3 / 2,861.3 (inc-load) | 465,168.9 / 6,601.5 (inc-load) | x0.896 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 1 | syntax lka-neg | throughput | 2 | 419,042.0 / 640.0 (inc-load) | 454,101.5 / 2,084.1 (measured) | x0.923 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 1 | syntax lka-neg | match | 1 | 212.2 / 1.7 (inc-load) | 199.5 / 2.1 (measured) | x1.064 | **SLOWER** | dfa/cover -> vm/rev-end |
| 1 | syntax lka-neg | match | 2 | 211.2 / 0.7 (measured) | 197.8 / 2.5 (inc-load) | x1.067 | **SLOWER** | dfa/cover -> vm/rev-end |
| 1 | syntax lka-neg | search_short | 1 | 234.4 / 0.1 (inc-load) | 339.1 / 1.6 (inc-load) | x0.691 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 1 | syntax lka-neg | search_short | 2 | 232.4 / 1.4 (inc-load) | 345.0 / 2.6 (inc-load) | x0.674 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 2 | syntax lka-pos | throughput | 1 | 447,262.7 / 7,168.0 (inc-load) | 379,049.3 / 1,020.6 (measured) | x1.180 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 2 | syntax lka-pos | throughput | 2 | 446,403.6 / 4,137.7 (inc-load) | 389,874.1 / 4,549.6 (inc-load) | x1.145 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 2 | syntax lka-pos | match | 1 | 167.2 / 0.0 (measured) | 135.8 / 2.2 (inc-load) | x1.231 | **SLOWER** | dfa/empty -> vm/rev-end |
| 2 | syntax lka-pos | match | 2 | 175.5 / 1.5 (inc-load) | 128.9 / 0.1 (measured) | x1.362 | **SLOWER** | dfa/empty -> vm/rev-end |
| 2 | syntax lka-pos | search_short | 1 | 190.1 / 0.3 (inc-load) | 200.9 / 1.4 (inc-load) | x0.946 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 2 | syntax lka-pos | search_short | 2 | 190.3 / 4.6 (measured) | 200.5 / 1.2 (inc-load) | x0.949 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 3 | syntax lka-nonatomic | throughput | 1 | 218,759.5 / 2,351.0 (inc-load) | 406,093.4 / 1,636.3 (inc-load) | x0.539 | **FASTER** | dfa/cover -> vm/unanchored |
| 3 | syntax lka-nonatomic | throughput | 2 | 213,399.7 / 1,173.2 (measured) | 400,559.1 / 2,708.4 (inc-load) | x0.533 | **FASTER** | dfa/cover -> vm/unanchored |
| 3 | syntax lka-nonatomic | match | 1 | 212.9 / 7.4 (inc-load) | 136.0 / 0.0 (measured) | x1.565 | **SLOWER** | dfa/rev-end -> vm/rev-end |
| 3 | syntax lka-nonatomic | match | 2 | 210.1 / 0.2 (measured) | 137.6 / 0.4 (inc-load) | x1.527 | **SLOWER** | dfa/rev-end -> vm/rev-end |
| 3 | syntax lka-nonatomic | search_short | 1 | 174.1 / 1.9 (measured) | 257.0 / 0.4 (inc-load) | x0.677 | **FASTER** | dfa/cover -> vm/unanchored |
| 3 | syntax lka-nonatomic | search_short | 2 | 174.5 / 2.0 (inc-load) | 257.3 / 3.3 (inc-load) | x0.678 | **FASTER** | dfa/cover -> vm/unanchored |
| 4 | syntax lkb-neg | throughput | 1 | 758,711.4 / 1,362.3 (inc-load) | 533,747.7 / 4,430.0 (measured) | x1.421 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 4 | syntax lkb-neg | throughput | 2 | 768,998.8 / 2,336.7 (inc-load) | 539,795.2 / 4,108.7 (inc-load) | x1.425 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 4 | syntax lkb-neg | match | 1 | 209.3 / 0.2 (inc-load) | 284.4 / 0.8 (inc-load) | x0.736 | **FASTER** | dfa/rev-end -> vm/rev-end |
| 4 | syntax lkb-neg | match | 2 | 212.8 / 1.3 (inc-load) | 280.3 / 1.5 (measured) | x0.759 | **FASTER** | dfa/rev-end -> vm/rev-end |
| 4 | syntax lkb-neg | search_short | 1 | 250.8 / 2.2 (inc-load) | 341.5 / 5.3 (measured) | x0.734 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 4 | syntax lkb-neg | search_short | 2 | 250.7 / 2.7 (measured) | 342.2 / 3.5 (inc-load) | x0.733 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 5 | utf8 asr-lb-varwidth | throughput | 1 | 677,418.3 / 4,420.3 (inc-load) | 30,946.5 / 278.4 (inc-load) | x21.890 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 5 | utf8 asr-lb-varwidth | throughput | 2 | 673,649.1 / 2,206.2 (inc-load) | 30,873.2 / 53.1 (measured) | x21.820 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 5 | utf8 asr-lb-varwidth | search_short | 1 | 381.7 / 5.3 (inc-load) | 707.9 / 5.8 (inc-load) | x0.539 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 5 | utf8 asr-lb-varwidth | search_short | 2 | 379.1 / 2.8 (inc-load) | 706.0 / 7.5 (inc-load) | x0.537 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 6 | utf8 asr-lb-neg | throughput | 1 | 59,677.5 / 145.8 (inc-load) | 41,504.2 / 203.9 (measured) | x1.438 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 6 | utf8 asr-lb-neg | throughput | 2 | 60,052.4 / 402.6 (inc-load) | 42,409.6 / 46.8 (inc-load) | x1.416 | **SLOWER** | dfa/unanchored -> vm/unanchored |
| 6 | utf8 asr-lb-neg | search_short | 1 | 452.1 / 1.8 (inc-load) | 753.5 / 8.3 (inc-load) | x0.600 | **FASTER** | dfa/unanchored -> vm/unanchored |
| 6 | utf8 asr-lb-neg | search_short | 2 | 450.7 / 11.9 (inc-load) | 759.3 / 6.7 (inc-load) | x0.594 | **FASTER** | dfa/unanchored -> vm/unanchored |

Per-cell verdict (both passes agree everywhere): **SLOWER** syntax `lka-neg` match, `lka-pos` throughput, `lka-pos` match, `lka-nonatomic` match, `lkb-neg` throughput; utf8 `asr-lb-varwidth` throughput, `asr-lb-neg` throughput (7 of 16).
**FASTER** syntax `lka-neg` search_short (x0.69/0.67) and throughput (x0.90/0.92), `lka-pos` search_short (x0.95), `lka-nonatomic` search_short (x0.68) and throughput (x0.54), `lkb-neg` search_short (x0.73) and match (x0.74/0.76); utf8 `asr-lb-varwidth` search_short (x0.54), `asr-lb-neg` search_short (x0.60) (9 of 16).
The pattern: the lever's DFA is faster on short subjects everywhere, and slower on the throughput regime for `lka-pos`/`lkb-neg`/both utf8 rows and on the whole-subject `match` form for three of the four syntax rows (the lever's whole-subject artifact is `dfa/cover` or `dfa/empty`, the twin's `vm/rev-end`).

### 2.3 Rows 7-16: the pinned lookflip cells (5 trials, pin 7, quiet-gated, 15 patterns x 2 regimes)

Units: ns per call-set (short = 48 subjects, large = 9 subjects, 2.6 MB). R = 64 for `reach-dense`. Row numbers follow the brief (7-14 the eight rev-end movers, 15 reach-dense, 16a-e the four growers and layered-k4, ctl the floor `#`).
LEVER vs TWIN is the verdict; the `+no-rev-end` columns apply to the eight rev-end rows only (the brief's three arms). Engine/scan stamps are the compile rows' `RX_ENGINE` / `RX_DFA_SCAN` at 6a59f8296 per arm.

| row | pattern | regime | VM twin (default) median / IQR | LEVER median | lever/twin | verdict | LEVER+no-rev-end median | /twin | verdict | engine/scan: twin -> lever -> norevend |
|---|---|---|---|---|---|---|---|---|---|---|
| 7 | `(?<=ab)c*\z` (end-lb-c-z) | short (48 subj) | 6,652.6 / 62.7 | 187.6 | x0.028 | **FASTER** | 4,091.8 | x0.615 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 7 | `(?<=ab)c*\z` (end-lb-c-z) | large (9 subj) | 328,227.8 / 209.7 | 37.7 | x0.000 | **FASTER** | 607,200.7 | x1.850 | SLOWER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 8 | `(?<!ab)c*\z` (end-nlb-c-z) | short (48 subj) | 64,536.4 / 60.5 | 297.2 | x0.005 | **FASTER** | 9,560.4 | x0.148 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 8 | `(?<!ab)c*\z` (end-nlb-c-z) | large (9 subj) | 12,412,941.0 / 230,913.9 | 54.1 | x0.000 | **FASTER** | 815,750.4 | x0.066 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 9 | `(?<!b\n)c*$` (end-nlb-nl-c-dollar) | short (48 subj) | 67,928.3 / 63.8 | 361.7 | x0.005 | **FASTER** | 4,293.3 | x0.063 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 9 | `(?<!b\n)c*$` (end-nlb-nl-c-dollar) | large (9 subj) | 12,894,695.0 / 402,614.9 | 75.4 | x0.000 | **FASTER** | 370,676.6 | x0.029 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 10 | `[ab]+(?<=ab)$` (end-ab-lb-dollar) | short (48 subj) | 2,164,711.7 / 21,800.6 | 289.3 | x0.000 | **FASTER** | 5,405.1 | x0.002 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 10 | `[ab]+(?<=ab)$` (end-ab-lb-dollar) | large (9 subj) | 4,453,488.6 / 18,443.0 | 337.7 | x0.000 | **FASTER** | 595,828.2 | x0.134 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 11 | `[ab]+(?<!ab)$` (end-ab-nlb-dollar) | short (48 subj) | 334,245.3 / 3,182.8 | 519.0 | x0.002 | **FASTER** | 6,568.0 | x0.020 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 11 | `[ab]+(?<!ab)$` (end-ab-nlb-dollar) | large (9 subj) | 5,941,368.8 / 24,072.3 | 343.2 | x0.000 | **FASTER** | 1,671,817.4 | x0.281 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 12 | `c$\|\Z\w(?<=\nb)$` (end-alt-z-lb) | short (48 subj) | 291.8 / 1.4 | 172.9 | x0.593 | **FASTER** | 267.3 | x0.916 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 12 | `c$\|\Z\w(?<=\nb)$` (end-alt-z-lb) | large (9 subj) | 50.0 / 0.2 | 29.8 | x0.596 | **FASTER** | 47.2 | x0.943 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 13 | `-?(?:(?=)\|)$` (end-empty-alt-dash) | short (48 subj) | 1,058.3 / 3.1 | 275.7 | x0.261 | **FASTER** | 386.2 | x0.365 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 13 | `-?(?:(?=)\|)$` (end-empty-alt-dash) | large (9 subj) | 215.5 / 7.2 | 62.2 | x0.288 | **FASTER** | 90.1 | x0.418 | FASTER | vm/None -> dfa/rev-end -> dfa/unanchored |
| 14 | `\w{1,2}(?:(?=)\|)$` (end-empty-alt-w) | short (48 subj) | 568.1 / 2.3 | 294.5 | x0.518 | **FASTER** | 417.3 | x0.735 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 14 | `\w{1,2}(?:(?=)\|)$` (end-empty-alt-w) | large (9 subj) | 148.9 / 4.6 | 68.9 | x0.462 | **FASTER** | 105.6 | x0.709 | FASTER | vm/rev-end -> dfa/rev-end -> dfa/unanchored |
| 15 | `(?<=(?s).{64})x` (reach-dense) | short (48 subj) | 1,566.2 / 31.4 | 2,600.7 | x1.661 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 15 | `(?<=(?s).{64})x` (reach-dense) | large (9 subj) | 7,431,518.7 / 170,330.3 | 13,309,208.6 | x1.791 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16a | `(?<!x{300})c+` (grow-nlb-x300) | short (48 subj) | 888.0 / 5.7 | 4,632.0 | x5.216 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16a | `(?<!x{300})c+` (grow-nlb-x300) | large (9 subj) | 1,101,156.7 / 2,628.9 | 24,916,118.8 | x22.627 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16b | `(?<=a{300})c+` (grow-lb-a300) | short (48 subj) | 3,468.0 / 11.2 | 7,058.8 | x2.035 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16b | `(?<=a{300})c+` (grow-lb-a300) | large (9 subj) | 817,800.8 / 939.3 | 599,041.5 | x0.733 | **FASTER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16c | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` (grow-lb-alnum36) | short (48 subj) | 342.3 / 1.9 | 346.2 | x1.011 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16c | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` (grow-lb-alnum36) | large (9 subj) | 17,692.5 / 55.7 | 80,267.3 | x4.537 | **SLOWER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16d | `(?<=ab{64})b*` (grow-lb-ab64) | short (48 subj) | 5,508.0 / 50.8 | 4,744.6 | x0.861 | **FASTER** | - | - | - | vm/None -> dfa/unanchored -> dfa/unanchored |
| 16d | `(?<=ab{64})b*` (grow-lb-ab64) | large (9 subj) | 331,528.0 / 384.0 | 628,748.8 | x1.897 | **SLOWER** | - | - | - | vm/None -> dfa/unanchored -> dfa/unanchored |
| 16e | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` (layered-k4) | short (48 subj) | 119,331.8 / 1,473.6 | 11,566.6 | x0.097 | **FASTER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| 16e | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` (layered-k4) | large (9 subj) | 18,948,676.5 / 29,251.3 | 11,917,037.4 | x0.629 | **FASTER** | - | - | - | vm/unanchored -> dfa/unanchored -> dfa/unanchored |
| ctl | `#` (floor) | short (48 subj) | 233.7 / 1.5 | 234.1 | x1.001 | **NOT SLOWER (within IQR)** | - | - | - | dfa/cover -> dfa/cover -> dfa/cover |
| ctl | `#` (floor) | large (9 subj) | 17,085.1 / 239.4 | 17,093.4 | x1.000 | **NOT SLOWER (within IQR)** | - | - | - | dfa/cover -> dfa/cover -> dfa/cover |

Tally (rule row 2, lever vs twin): 28 timed cells + 2 floor controls: **FASTER 20, SLOWER 8, NOT SLOWER 2 (the floor, same program: x1.001 short, x1.000 large)**. `lever + -fno-rev-end` vs twin on the 16 rev-end cells: FASTER 15, SLOWER 1 (`end-lb-c-z` large, 607,200.7 vs 328,227.8, x1.850, disjoint: lever min 606,424 > twin max 328,893).
On the non-rev-end rows the `-fno-rev-end` arm is the SAME program as the lever (same `dfa_start`/`dfa_scan`, same emit bytes) and reads the same x within 0.5 %, which is the control for the arm order and the load difference between records.
The eight lever SLOWER cells with their stamps (lever artifact, emit bytes: twin -> lever): `reach-dense` `vm/end-minus-width` 27,352 -> `dfa/end-minus-width` 24,860; `grow-nlb-x300` 28,418 -> 129,954 B (DFA, `reverse-pass` start); `grow-lb-a300` 28,382 -> 74,641 (DFA, `reverse-pass`); `grow-lb-alnum36` 26,454 -> 49,836 (DFA, `end-minus-width`); `grow-lb-ab64` 24,931 (VM, `declined-nullable-default`) -> 144,107 (DFA, `reverse-pass`).
The load asymmetry of the three records favours the lever (lever record quiet, twin record loaded), so it cannot have manufactured a SLOWER cell; it could have helped a FASTER one, but the FASTER cells that matter (rev-end, x0.000-x0.596) are two to four orders of magnitude.

### 2.4 Dropped cells (I-181), by name

The size policy declines these and they ship today's artifact, so they are NOT in the lever/twin comparison and no cell exists for them in `bench/lookflip/` (15 patterns: 8 `end-*`, `reach-dense`, 4 `grow-*`, `layered-k4`, floor): the two `\p{L}` lookbehind rows, `(?<=a{8000})x`, `(?<=a{2000})x`. Nothing else was dropped from Part A: 16 of 16 quick cell-regimes and 30 of 30 pinned cell-regimes produced a number (0 failing subjects).

### 2.5 The overall answer

**Does U3's flip make any cell slower? Yes.** By the frozen rule 16 cell-regimes are SLOWER: 7 quick (syntax `lka-neg` match; `lka-pos` throughput + match; `lka-nonatomic` match; `lkb-neg` throughput; utf8 `asr-lb-varwidth` throughput x21.8, `asr-lb-neg` throughput x1.42-1.44), 8 pinned lever (`reach-dense` x2 regimes, `grow-nlb-x300` x2, `grow-lb-a300` short, `grow-lb-alnum36` large and short, `grow-lb-ab64` large), and 1 `-fno-rev-end` (`end-lb-c-z` large).
Under rule row 2 each is "named in the deny's spec section", and rule 4 ("no cell named") does not apply. The magnitude is the finding the flip decision reads: four cells are >= x4 slower (`grow-nlb-x300` x5.2 short / x22.6 large, `grow-lb-alnum36` large x4.5, utf8 `asr-lb-varwidth` throughput x21.9) and four more are x1.4-x2.0. The reverse is also true: the eight rev-end movers are all faster in both regimes (lever), the layered composed family faster, and 20 of 28 pinned lever cells faster.
Which cells are slower for which class: rev-end 0 of 16 (lever), large-reach find-all 2 of 2, admitted growers 6 of 8, composed k=4 0 of 2, quick syntax/utf8 7 of 16.

