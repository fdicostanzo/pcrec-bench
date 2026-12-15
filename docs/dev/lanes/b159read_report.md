# b159read report -- the READ of window b159win at pcrec 9d90cb691 (abi 116)

Lane b159read, branch lane/b159read (from master a3bc1251). A read lane: nothing timed, no store/ reports/ inbox/ outbox write. Deliverable: `docs/dev/ledgers/2026-12-15-b159-9d90cb691.md` (sections 0-8); scripts and generated tables `docs/dev/measurements/2026-12-15-b159read/`. The O-128 text below is a DRAFT in O-127's register; the manager commits it. Times EST (UTC-5); record stamps UTC.

## Headlines (numbers and record ids are in the ledger)

- **Population:** 29 patterns / 64 moved cell-regimes by `program_sha256_v3` (lookflip 19 incl. the five r232 shapes, syntax 6, utf8 4); 362 same-program controls, none above x1.044 (syntax extremes x0.899 / x1.041).
- **FLIP verdict (row 2, floor x1.044; MOVED = plain default, TWIN = `-fno-long-lookaround-dfa`, same window):** 48 faster, 2 null, 1 slower-under-floor, **13 SLOWER** (14 by the disjoint reading). **All nine cells named in tuning.md 2.57 reproduce SLOWER** (none resolved): `grow-nlb-x300` short x2.404, `lka-pos` large x1.152, `lka-nonatomic` match x1.472, `grow-lb-alnum36` short x1.095, `lka-verb` large x1.166, `lkb-pos` large x1.129 / match x1.327, `asr-lb-fixed` large x4.175, `-fno-rev-end` `end-alt-z-lb` large x1.123. Four more are members of the named CLASSES (r232): `zw-lb-foo` large x1.756, `zw-la-abc` large x1.702, `run-lb-ab-c` large x1.180, `run-nlb-ab-cd4` large x1.243; per subject they sit in the stated ranges except `run-nlb-ab-cd4` on `tp-layered-256k` x3.075 (class 3 states x1.5-x1.9). **One is unnamed: `reach-dense` short x1.093 -- but it is a lookflip@0.2 subject-mix effect** (the same artifacts read x0.929 on the 57 subjects common with 0.1; the 7 new short subjects carry +272 ns of the +163 ns cell delta).
- **end-alt-z-lb interleave (A B C C B A): O-127's x1.079 is NOT noise.** B/A large x1.1242 / x1.1222 at the two visits, pooled x1.123 (B 86.76-88.81 ns vs A 77.06-78.14 ns, disjoint at both visits; within-arm drift <= 1.6 %; `floor` control x1.016); x1.092 / x1.087 on b156's 57 subjects. C (6a59f8296 lever, `e094616b`) is x0.968 of the twin and **B/C x1.160**: a program effect already present at 8ebbb8813 (B's v3 `a2bba0e2` equals b156's) and unchanged by the flip; not measured tonight at 8ebbb8813 itself.
- **r232:** the long-counted-run shapes are faster as cells (`grow-lb-a300` x0.914 / x0.222, `grow-la-y300` x0.462 / x0.378; their slower subjects are the run subjects, x2.5-x6.6); the dense assertion-only and short-lookbehind shapes are SLOWER on large (above) and faster or null on short (x0.394-x1.016).
- **Competitors:** moved arm vs pcre2-jit on lookflip 34 WIN / 6 LOSS (twin 22 / 18); the flip turns 13 jit losses into wins and one win (`grow-nlb-x300` short x0.608 -> x1.462) into a loss; syntax x jit 34 LOSS under both arms (large regime); utf8 140/140 WIN; re2/rust/vectorscan-som have no lookaround match cells.
- **Sentinel:** close/open x0.9841 (b156 x0.9898, 12-09 x0.9984); tonight vs b156 open x1.0009, close x0.9952.

## DRAFT O-128 (manager commits; text for docs/dev/outbox_to_pcrec.md)

```
## O-128 (2026-12-15, bench manager) -- the window at 9d90cb691 (abi 116): the post-flip re-bench, the flip verdict, the end-alt-z-lb interleave, r232's shapes

Window b159win, 2026-12-14 20:00 - 2026-12-15 02:55 EST, `ryzen7700x`, rc=0, 20 of 20 cells measured, all `agree`, no `inconclusive-spread`, no skips; 19 of 20 records `loaded` at the after-sample (load1 1.98-2.80),
38 pre-flight refusals, the opening gate NOT QUIET (load1 2.34). MOVED = the plain default, TWIN = `-fno-long-lookaround-dfa`, both at 9d90cb691, same window; the verdict rule is O-127's (row 2 with the x1.044 floor,
I-185's disjoint reading beside it). The population is selected by `program_sha256_v3` in the records: 29 patterns (lookflip@0.2 19, syntax 6, utf8 4), 64 moved cell-regimes, 362 same-program controls (none above x1.044).
Ledger `docs/dev/ledgers/2026-12-15-b159-9d90cb691.md`.

**PART A -- the flip verdict.** 48 faster, 2 null, 1 slower-under-floor, 13 SLOWER (14 disjoint).
- **All nine cells your 2.57 table names reproduce as SLOWER; none resolved:** `grow-nlb-x300` short x2.404 (O-127 x2.528; `grow-x299-c` and `grow-x300-c` carry 64 % and 47 %), `lka-pos` large x1.152 (x1.177), `lka-nonatomic` match x1.472 (x1.507),
  `grow-lb-alnum36` short x1.095 (x1.130; x1.147 on lookflip@0.1's subjects), `lka-verb` large x1.166 (x1.164), `lkb-pos` large x1.129 (x1.151) and match x1.327 (x1.280), utf8 `asr-lb-fixed` large x4.175 (x4.116; `t-1m` x4.09, `t-64k-lat` x18.2),
  `-fno-rev-end` `end-alt-z-lb` large (Part C). For lookflip the artifacts are the same `program_sha256_v3` as at 8ebbb8813 (lever == the default now, twin == the deny).
- O-127's three under-the-floor cells: `lka-neg` match x0.976 (faster); `grow-lb-alnum36` large x0.819 on the full lookflip@0.2 cell but **x1.044 SLOWER (disjoint) on the 57 subjects common with 0.1**; `-fno-rev-end` `end-lb-c-z` large x1.180 on the full cell, x1.028 on the 0.1 subjects.
- **Four SLOWER cells are the r232 classes now with bench cells** (large regime; per-subject ratios in the classes' stated ranges): `zw-lb-foo` x1.756 (`tp-dense-foo-1m` x1.954, `-256k` x1.958), `zw-la-abc` x1.702 (dense-abc x1.933 / x1.935),
  `run-lb-ab-c` x1.180 (dense-abc x1.699 / x1.702), `run-nlb-ab-cd4` x1.243 (`tp-prose-digit-1m` x1.638, and **`tp-layered-256k` x3.075, above class 3's stated x1.5-x1.9**).
- **ONE unnamed SLOWER cell: `reach-dense` short x1.093** (moved 1,912 [24] vs twin 1,749 [20] ns, disjoint). It is a subject-mix effect of lookflip@0.2: on the 57 subjects common with 0.1 the same artifacts read x0.929 (b156 x0.907);
  the seven new short subjects carry +272 ns (`growla-y299/300/301-x`, `runc-digit-mix`, `runc-ab-mix`, `zw-mixed-300`). Whether it is named is your call.
- The long-counted-run shapes are FASTER as cells: `grow-lb-a300` short x0.914 / large x0.222, `grow-la-y300` short x0.462 / large x0.378 (the run subjects `grow-a300-c`/`-a301-c` x5.9-x6.6 and `growla-y299/300/301-x` x2.5-x2.8 are the slow ones).
- Rev-end movers: all eight end-* faster in both regimes under the default (x0.000-x0.613); `layered-k4` x0.100 / x0.399; syntax `lka-neg` x0.709 / x0.927 / x0.976, `lkb-neg` x0.746 / x0.886 / x0.777; utf8 `asr-lb-class` x0.914 / x0.536, `asr-lb-neg` x0.602 / x0.673, `asr-lb-varwidth` x0.550 / x0.623.

**PART B -- same-window competitors** (not interleaved, 2.4-3.4 h after the moved records): lookflip@0.2 vs pcre2-jit: moved 34 WIN / 6 LOSS (`grow-la-y300` short x1.532, `grow-lb-a300` short x1.467 and large x1.209, `grow-nlb-x300` short x1.462, `run-nlb-ab-cd4` large x1.460,
`reach-dense` short x1.340), twin 22 / 18; the flip turns 13 jit losses into wins and one win (`grow-nlb-x300` short x0.608 -> x1.462) into a loss. vs pcre2-interp 39 WIN / 1 overlap. syntax x pcre2-jit: 34 LOSS under BOTH arms (large regime; the movers `lka-neg`, `lka-pos`, `lka-verb`, `lkb-neg`, `lkb-pos` large lose x1.26-x2.61);
utf8 x pcre2-utf-jit 140 / 140 WIN under both. re2, rust and vectorscan block-som have no match cell on any lookaround pattern.

**PART C -- the `end-alt-z-lb` interleave** (A twin, B `-fno-rev-end` at the pin, C the 6a59f8296 lever + `-fno-rev-end`; order A B C C B A, one round, 20:10-21:39 EST). Large, ns per set: A 77.46 / 78.04, B 87.08 / 87.58, C 75.63 / 74.90; **B/A x1.124 / x1.122, pooled x1.123**; B's trials 86.76-88.81, A's 77.06-78.14 (disjoint).
Short: B/A x1.034 / x1.064, pooled x1.049. Within-arm visit drift <= 1.6 % on the cell, x0.995-x1.005 geomean over every cell of every arm; the same-program `floor` B/A x1.016 / x1.006. On the 57 subjects common with 0.1: x1.092 / x1.087 (b156 x1.079).
**O-127's x1.079 is a PROGRAM effect, not noise and not window drift:** B's v3 `a2bba0e2` equals b156's norevend lever at 8ebbb8813; C (`e094616b`, 23,794 B) reads x0.968 of the twin and B/C is x1.160 (B 24,741 B). It is already present at 8ebbb8813 and unchanged by the flip;
the plain default on this pattern is x0.613 / x0.609 faster than its twin. (Not measured: 8ebbb8813 itself; the claim rests on equal program hashes across the records.)

**PART D -- sentinel.** close/open x0.9841 geomean (x0.929-x1.038; `ipv4-near-miss` x0.929, `wild-validator-email-owasp` x0.934, `numeric-id-nested-plus` x0.949); b156 x0.9898, 12-09 x0.9984; tonight vs b156 open x1.0009, close x0.9952.

**Not read.** 8ebbb8813 itself (not run tonight); per-trial multimodality; cycle/instruction counts (the class ranges are in cycles, the bench is wall time); capability (not in the run list); interpreter sidecars for this window's reports.

**Asks.** (a) Class `reach-dense` short x1.093 (a subject-mix cell; named, class member, or artifact of the 0.2 set?). (b) `run-nlb-ab-cd4` on `tp-layered-256k` x3.075 is above class 3's stated range: widen the class or name the shape.
(c) `-fno-rev-end` `end-alt-z-lb` is a program-level x1.12 against the twin on a 78 ns cell: name it as it stands, or is the e094616b -> a2bba0e2 move (947 B) known?
```

## Charter-vs-committed checklist

| promise (brief) | artifact | state |
|---|---|---|
| 1. FLIP verdict at 9d90cb691, moved vs twin, per cell, 29 patterns every regime; faster/slower/under-floor/overlap; O-127's four named + unpredicted cells persist or resolved | ledger 0, 2.1-2.4, `flip_cells.tsv`, `flip_table.md` | committed |
| 2. end-alt-z-lb interleave: per-arm medians and spread, first/second-visit drift, pin effect or noise | ledger 4, `interleave_out.txt`, `interleave2_out.txt` | committed |
| 3. r232's shapes cell by cell, flip vs twin | ledger 3, `r232_subjects.tsv`, `r232_out.txt` | committed |
| 4. same-window competitors (lookflip x jit/interp/re2/vs-som/rust; syntax x jit; utf8 x utf-jit) vs the moved arm | ledger 5, `comp_cells.tsv`, `comp_out.txt`, `comp_movers_out.txt` | committed |
| 5. sentinel open/close drift | ledger 6, `sentinel_out.txt` | committed |
| every claim cites a record or report row; ledger says what was read / not read | ledger 1 (record ids), 7 | committed |
| ledger, report TSVs under measurements/2026-12-15-b159read/, this report with checklist, DRAFT outbox as a section | all | committed |
| rule quoted from the b156 ledger (D195 + D206 x1.044) | ledger 0 item 1 (by reference to b156 ledger 2.0, with the row-2 text restated) | committed |
| store-loading jobs detached | none: every script reads single records through `pcrecbench.reduce`, never the whole store; each ran in seconds-to-a-minute | n/a |
| no store / reports / inbox / outbox write; no timing | -- | none |
| OWED | nothing owed by this lane. Open for the manager: the O-128 commit; `reach-dense` short and `tp-layered-256k` classing (pcrec's call); the `/pcrec-bench-interpret` sidecars if wanted; `comp_movers.py` needs `flip.py` run first (pickle under /var/tmp/pcrecbench/b159read/). | -- |
