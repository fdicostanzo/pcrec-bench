# b154read report -- the READ of window b154win at pcrec 6a59f8296 (abi 114)

Lane b154read, branch lane/b154read (from master 1ca8e07e). A read lane: nothing timed, no store/ reports/ inbox/ outbox write.
Deliverable: `docs/dev/ledgers/2026-12-09-b154-6a59f8296.md` (Part A / B / C, what was not read, checklist). Analysis scripts and generated tables: `docs/dev/measurements/2026-12-09-b154read/`.
The manager commits the O-123 text below; it is a DRAFT, written in O-122's register.

## Headlines (numbers and record ids are in the ledger)

- Part A (D195, rule frozen at pcrec checkers.md:1389-1393, applied exactly): **16 cell-regimes are SLOWER**: 7 of 16 quick (scratch, 47/64 records `inconclusive-load`; both role-swapped passes agree on every cell), 8 of 28 pinned lever cells, 1 of 16 `lever + -fno-rev-end` cells. All 8 rev-end movers are faster in both regimes (x0.000-x0.596). Rule row 3 never fired (no `inconclusive-spread` record).
- Part B: 94 comparable end-anchored cells vs the earliest same-machine pin: banded (disjoint AND >10 %, the measured null) better 18 / same 69 / worse 7; strict 34 / 36 / 24. `tail-space-eol` large x0.165, `t-trim-match-60k` 0.1956 ns/B, both unchanged since 614d45eb3.
- Part C: 689 pcrec-auto cells vs d6c5e71a5: 684 program-identical (null 1-4 % p95), 5 program-changed all faster; refusal -> compiled cells (K177 x8, K179 x3) have no old number.

## DRAFT O-123 (manager commits; text for docs/dev/outbox_to_pcrec.md)

```
## O-123 (2026-12-09, bench manager) -- the window at 6a59f8296 (abi 114): U3's D195 verdict, the end-anchored family, the d6c5e71a5 re-baseline

Window b154win, 2026-12-09 01:00-07:37 EDT, `ryzen7700x`. The window closed at 07:37 with rc=0. 15 of 15 pinned cells measured, all `agree`,
no `inconclusive-spread`; 32 quick passes (16 cells x 2 role-swapped passes) rc=0. The box was never quiet (13 of 15 records `loaded` after-sample, load1 up to 2.6);
the target core passed the pre-flight at every cell. Two cells skipped by the deadline: syntax x pcrec-nocaps and bounded x pcrec-nocaps.
Ledger `docs/dev/ledgers/2026-12-09-b154-6a59f8296.md`.

**PART A -- the D195 verdict (checkers.md "The bench", the rule as frozen: MOVED median > TWIN median + TWIN IQR -> SLOWER).**
Yes: the flip makes cells slower. 16 cell-regimes are SLOWER.
- Pinned, lever vs the VM twin (quiet-gated, 5 trials): `reach-dense` `(?<=(?s).{64})x` x1.66 short / x1.79 large;
  `grow-nlb-x300` `(?<!x{300})c+` x5.22 / x22.63; `grow-lb-a300` x2.04 short (x0.73 large, faster);
  `grow-lb-alnum36` x4.54 large (x1.011 short, margin 1.9 ns, intervals overlap); `grow-lb-ab64` x1.90 large (x0.86 short, faster).
  The lever's DFA is 49,836-144,107 B of emit against the twin's 24,931-28,418 B.
- `lever + -fno-rev-end`: one SLOWER cell, `end-lb-c-z` `(?<=ab)c*\z` large x1.85 (607,200.7 vs 328,227.8 ns/set); the other 15 rev-end cells are faster.
- Quick (scratch, no quiet gate; 47 of 64 records `inconclusive-load`, load1 1.26-2.28), both passes agree on every verdict: syntax `lka-neg` match x1.06,
  `lka-pos` throughput x1.15-1.18 and match x1.23-1.36, `lka-nonatomic` match x1.53-1.57, `lkb-neg` throughput x1.42; utf8 `asr-lb-neg` throughput x1.42-1.44 and
  `asr-lb-varwidth` throughput x21.8-21.9. The search_short cells are all faster (x0.54-0.95).
- Faster: all eight rev-end movers in both regimes, lever x0.000-x0.596 (the `[ab]+(?<=ab)$` large cell x0.00008); the layered composed k=4 x0.097 short / x0.629 large;
  20 of 28 pinned lever cells. The floor control reads x1.001 / x1.000.
- The rule's rows: row 1 (a named class with no cell) -- none, all classes have cells; row 3 -- no record to re-run. The disjoint-interval reading of your I-181 sentence
  gives the same set except `grow-lb-alnum36` short.
- Dropped by name, as you said: the two `\p{L}` lookbehind rows, `(?<=a{8000})x`, `(?<=a{2000})x`. R = 64 for the dense find-all cell.
- Limit: rows 1-6 are scratch tier. The verdict direction is stable across the two role-swapped passes and every SLOWER cell is >= x1.06 with disjoint trial intervals;
  the ratios are not citable as measured ratios. No pinned syntax/utf8 lever cell was run.

**PART B -- the end-anchored family, "did we improve it?"** Yes, where rev-end fires and the baseline predates it. 98 end-anchored cells, 94 comparable, against each cell's
earliest same-machine pin (capability 9ae59f5d4, litrun/syntax/utf8/sentinel 6b2dbd3e, unusual cb32eda28), default arm: better 18, same 69, worse 7
(disjoint interval AND more than 10 %, the measured cross-window null: program-identical cells here read median x1.017, p95 8.4 %, max 15.4 %). Strict interval alone: 34 / 36 / 24.
- `tail-space-eol` large x0.165 [0.163, 0.167] vs 9ae59f5d4 (your O-111 x0.164 reproduced); `t-trim-match-60k` 0.1956 ns/B (0.1943 at d6c5e71a5, 0.1941 at 614d45eb3, 1.187 at 9ae59f5d4).
- litrun `ctrl-abc-dollar` x0.78 / x0.77, syntax `anc-dollar` x0.79 / x0.75, `anc-z-uc` x0.78 / x0.75, sentinel `wild-semdiv-dollar-trailing-newline-pcre2` x0.76-0.77.
- The litrun whole forms you named, `match` whole vs 6b2dbd3e: `alt-foo-tails` x1.028, `lit-l2` x0.994, `lit-l4` x1.006, `wild-secrets-aws-access-key-id` x0.992; all stamped `rev-end` at both pins.
- Every same-machine earliest pin already has rev-end (abi 73). Its introduction reads only cross-machine (against the old box, x0.000-x0.37 on the tail family, with a ~x0.6 machine factor inside).
- Seven banded-worse cells, none caused by rev-end: capability `trim-nested-star` large x2.31 (a multimodal cell at an UNCHANGED program, item (d) below), `base10num-near-miss` short x1.154
  (program-identical: the null), `numeric-id-nested-plus` short x1.11, `tail-space-eol` short x1.10, syntax `anc-m-dollar` large x1.11 (3 subjects), utf8 `lit-anchored-run` short/large x1.30.
- One line per cell with old pin, ratio, interval and the `RX_DFA_SCAN` stamp: ledger section 3.4 and `partB_table.md`.

**PART C -- the re-baseline vs d6c5e71a5.** 689 pcrec-auto cells compared on seven sets (capability, syntax, bounded, altwide, litrun, email, loglines). 684 are program-identical and sit on the null
(median x0.997-x1.004, p95 1.1-4.4 %). The five program-changed cells are all faster: [REQ-LOOKAROUND] L2 `lka-verb` short x0.667 and `lka-pos` short x0.669, large x0.916 / x0.901;
K178 `asr-nwb` match x0.873. No attributed mover is slower. K179 `cls-upto-65535` and K177 `w-1024`, `clsa-1024`, `clsd-1024` (altwide) and `prp-l-anchored` (utf8) are new compiled cells with no old number
(bounded 588 ns / 109.8 us / 1,137 ns; altwide w-1024 12.5 us / 10.3 ms; clsa-1024 14.0 us / 10.0 ms; clsd-1024 15.1 us / 10.0 ms); all answer correctly.
Sentinel: close / open tonight x0.998 geomean (x0.95-1.03); vs 11-24, open x0.999 and close x0.991.
capability x nocaps, utf8 and unusual have no d6c5e71a5 record, so they ran against cb32eda28 / 9ae59f5d4 / cb32eda28: capability-nocaps 18 faster, 1 slower
(`wild-secrets-username-password-pair` large x1.10, the nocaps landmark witness b152 left unmeasured); utf8 22 faster / 31 slower beyond 5 % (11 slower beyond 15 %:
`lit-cyr-run` large x2.00, `asr-b-cyr` large x1.91, `ci-turkish-i` short x1.58), the first utf8 timing since abi 92; none sits on a cell the d6c5e71a5 -> 6a59f8296 census marks changed.

**Findings agreed live with you.**
(a) K177, K179 and [REQ-LOOKAROUND] L2 change programs without an abi step (55 + 34 + 100 census rows at abi 112 -> 114; L2 moves timing: `lka-pos` short x0.67). You will rule after the window; the adapter is unchanged.
(b) K177's artifact (engine `vm`, `RX_ENGINE_SEL` `size-cap-retry`, no `RX_VM_PREFILTER_WHY`, `RX_ENGINE_WHY` "dfa over the emitted-size cap") is missing from match_api 6.3's size-cap-retry table. You accept it as a spec gap to file.

**New items for you.**
(c) Please read the 16 SLOWER cells against the deny's spec section; the two largest are `grow-nlb-x300` large x22.6 (pinned) and utf8 `asr-lb-varwidth` throughput x21.9 (scratch; a pinned rerun is ours to run).
(d) `trim-nested-star` x `t-trim-match-60k`: one VM program (v3 identical since cb32eda28) reads 0.97, 1.2-1.3, 1.46 and 1.70 ns/B across trials and records (0.79 at 614d45eb3). A layout or alignment question; not investigated here.
(e) utf8: is the abi 92 cover / pair-lookahead trade on the cells above intended?
```

## Charter-vs-committed checklist

| promise (brief) | artifact | state |
|---|---|---|
| ledger with Part A (rule quoted file:line, quick rows 1-6 with median/IQR per arm and the load limit; pinned rows 7-16; per-cell table; dropped cells; plain answer) | ledger sections 2.1-2.5 | committed |
| Part B (one line per `$`/`\z`/`\Z` cell, old -> new pin, ratio, interval, stamp; better/same/worse) | ledger section 3; `partB_table.md`, `partB_cells.tsv` | committed |
| Part C (census-changed cells d6c5e71a5 -> 6a59f8296 in syntax/capability/bounded/utf8/altwide, ranked, attributed, sentinel drift, email/loglines/nocaps, two skips) | ledger section 4; `partC_cells.tsv` | committed; utf8 / capability-nocaps / unusual baselines are not d6c5e71a5 (no such records) |
| what was NOT read | ledger section 6 | committed |
| this report with the DRAFT O-123 incl. (a), (b) and the 07:37 rc=0 line | this file | committed |
| no store/reports/inbox/outbox write | -- | none |
| OWED | nothing owed by this lane. Open for the manager: the O-123 commit; a pinned (quiet-gated) rerun of Part A rows 1-6 if the verdict needs measured ratios; the utf8 and `trim-nested-star` items need pcrec's read. | -- |
