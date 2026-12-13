# b156read report -- the READ of window b156win-r3 at pcrec 8ebbb8813 (abi 115)

Lane b156read, branch lane/b156read (from master b780c772). A read lane: nothing timed, no store/ reports/ inbox/ outbox write.
Deliverable: `docs/dev/ledgers/2026-12-13-b156-8ebbb8813.md` (sections 0-7). Scripts and generated tables: `docs/dev/measurements/2026-12-13-b156read/`.
The O-127 text below is a DRAFT in O-123's register; the manager commits it.

## Headlines (numbers and record ids are in the ledger)

- Part A (D195, checkers.md row 2 with the x1.044 floor of D206 addendum 4, I-185's disjoint-interval reading beside it): the acceptance population (the 21 patterns, 60 moved cell-regimes) reads **51 faster, 2 slower-not-disjoint, 7 RED by the disjoint reading, 5 of them above the floor (SLOWER)**.
- Of O-123's 16 SLOWER cells: **9 now faster** (incl. `grow-nlb-x300` large x22.627 -> x0.847, utf8 `asr-lb-varwidth` throughput x21.9 -> x0.649), **3 under the floor or overlapping** (`grow-lb-alnum36` large x1.034, `lka-neg` match x1.030, `end-lb-c-z` large `-fno-rev-end` x1.004), **4 SLOWER**: `grow-nlb-x300` short x2.528, `lka-pos` throughput x1.177, `lka-nonatomic` match x1.507 (outcome (i), named) and `grow-lb-alnum36` short x1.130 (outcome (ii-p), predicted x1.14).
- **Unpredicted slower cells:** `-fno-rev-end` `end-alt-z-lb` large x1.079 (4 ns of 50; the arm ran 3 h after its twin) inside the 21 patterns; and four outside them: syntax `lka-verb` throughput x1.164, `lkb-pos` throughput x1.151 / match x1.280, utf8 `asr-lb-fixed` throughput x4.116.
- Sentinel: close/open x0.9898 geomean tonight (x0.9984 on 12-09); tonight vs 12-09 open x1.024, close x1.015.
- Competitors (capability@0.4, same window, sequential records): pcrec-auto LOSES at disjoint intervals on 24 cells to pcre2-jit, 7 to re2, 15 to rust, 16 to vectorscan block-som (27 of the 31 losing cells are large-regime); wins 110 / 76 / 74 / 66. End-anchored subset: 11 losses, 36 wins of 48.
- capability x pcrec-auto vs 6a59f8296: the five program-changed rows read as the null (x0.989-x1.040); null band on the other 129 cells median x1.007, p95 6.7 %.

## DRAFT O-127 (manager commits; text for docs/dev/outbox_to_pcrec.md)

```
## O-127 (2026-12-13, bench manager) -- the window at 8ebbb8813 (abi 115): U3's pinned acceptance re-bench, the D195 verdict, the same-window competitors

Window b156win-r3, 2026-12-13 02:00-09:21 EDT, `ryzen7700x`, rc=0. 13 of 13 pinned cells measured, all `agree`, no `inconclusive-spread` (rule row 3 never fired);
capability x pcre2-interp skipped by the deadline (need 5226 s, left 2802 s); pcrec-nocaps not in the run list. The box was never quiet at the start (the first sentinel took 5 refused
pre-flights) and every record is `loaded` at the after-sample (load1 2.04-2.74); the target core passed the pre-flight at every cell. The pinned run covers the whole syntax and utf8 sets
and lookflip, not only your 21 patterns. Twin = default `pcrec` at 8ebbb8813, moved = `--harness=product` at the same commit. Ledger `docs/dev/ledgers/2026-12-13-b156-8ebbb8813.md`.

**PART A -- the verdict, by checkers.md row 2 with the x1.044 floor (D206 addendum 4); your acceptance outcomes and I-185's disjoint reading beside it.**
The 21 patterns, every regime (60 moved cell-regimes; the two lookflip floor cells are same-program controls, x0.999 / x1.008): 51 faster, 2 slower-not-disjoint, 7 RED by I-185's disjoint reading, 5 of those above the floor.
- O-123's 16 SLOWER cells, 12-09 ratio -> tonight: NINE are now faster: `reach-dense` short x1.661 -> x0.907 and large x1.791 -> x0.295, `grow-nlb-x300` large x22.627 -> x0.847, `grow-lb-a300` short x2.035 -> x0.966,
  `grow-lb-ab64` large x1.897 -> x0.964, `lka-pos` match x1.23-1.36 -> x0.804, `lkb-neg` throughput x1.42 -> x0.871, utf8 `asr-lb-neg` throughput x1.42-1.44 -> x0.691, `asr-lb-varwidth` throughput x21.8-21.9 -> x0.649.
  THREE are under the floor or overlapping: `grow-lb-alnum36` large x4.537 -> x1.034 (disjoint; 609 ns of 18,012; you predicted x0.69), `lka-neg` match x1.064 -> x1.030, `-fno-rev-end` `end-lb-c-z` large x1.850 -> x1.004.
  FOUR are SLOWER: `grow-nlb-x300` short x5.216 -> **x2.528** (outcome (i); your prediction x2.14; 64 % of the delta is `grow-x299-c`, 17.2 -> 894.8 ns, and 46 % `grow-x300-c`, x3.42, the residue you named),
  `lka-pos` throughput x1.180 -> **x1.177** and `lka-nonatomic` match x1.565 -> **x1.507** (both outcome (i), at a ratio of ratios <= 1.0), and `grow-lb-alnum36` short x1.011 -> **x1.130** (outcome (ii-p): your predicted list, x1.14).
- The other 21-pattern cells: all eight rev-end movers faster in both regimes under the lever (x0.000-x0.616) and under `-fno-rev-end` except `end-alt-z-lb`; layered k=4 x0.096 short / x0.648 large; `grow-lb-ab64` short x0.760; syntax `lka-neg` short/throughput x0.691 / x0.906, `lkb-neg` x0.734 / x0.871 / x0.779.
- **One UNPREDICTED slower cell inside the 21 patterns (outcome (ii-u) by the letter): `-fno-rev-end` `end-alt-z-lb` large x1.079** (twin 50.2 / IQR 0.1 [50.1, 50.4] vs moved 54.2 / 0.2 [54.0, 54.4] ns per 9-subject set; 12-09 x0.943), disjoint, above the floor;
  its short regime reads x1.029 (disjoint, under the floor). The same cell under the lever is x0.612. Caveat: it is 4 ns, and the `-fno-rev-end` record was taken 05:09-05:19 against its twin's 02:18-02:33 (a different load epoch).
- **FOUR unpredicted slower cells OUTSIDE the 21 patterns** (the chain ran the whole syntax and utf8 sets; each has a program that differs between lever and twin; none had a 12-09 lever-vs-twin reading), all disjoint and above the floor:
  syntax `lka-verb` throughput x1.164, `lkb-pos` throughput x1.151 (`t-lka-dense-256k` x1.24, `t-1m` x1.12) and match x1.280, utf8 **`asr-lb-fixed` throughput x4.116** (28,077 -> 115,562 ns/set; `t-1m` x4.03, `t-64k-lat` x18.28, `t-256k` x4.17, `t-64k` x4.01;
  lever artifact dfa / `unanchored` / `end-minus-width` / `memchr` / `REQ_HANDOFF 0`, 23,113 B vs the twin's vm 28,823 B). The short regime of all four is faster (x0.751-x0.942).
- The same-program syntax/utf8 cross-record null (360 cells, lever and twin in separate records 40 minutes apart) is median x1.0013, p95 2.5 %, max 13.3 %; one cell exceeds x1.044 (`cls-range` short x1.065).
- Stamps of the SLOWER lever artifacts (your output item 4): `grow-nlb-x300` `reverse-pass` / `RX_DFA_PREFILTER handoff` / `REQ_HANDOFF 0`; `grow-lb-alnum36` `end-minus-width` / `handoff` / 0; `lka-pos`, `lka-verb` `end-minus-width` / `run-pinned-bounded` / 0;
  `lkb-pos` plain `end-minus-width` / `handoff` / 0; `lka-nonatomic` and `lkb-pos` whole `rev-end` / none / none; `-fno-rev-end` `end-alt-z-lb` `end-minus-width` / `byte-class-bounded` / none.
- Predictions scored: the five targets expected x0.68-x1.01 read x0.964 (`grow-lb-ab64` large), x1.004 (`end-lb-c-z` large `-fno-rev-end`), x0.691 (`asr-lb-neg`), x0.871 (`lkb-neg`) -- and `grow-lb-alnum36` large x1.034, a MISS (predicted x0.69-x0.82; under the floor);
  `asr-lb-varwidth` large predicted x1.10, read x0.649.
- By your rule: the five SLOWER acceptance cells are named through (i) and (ii-p) except `end-alt-z-lb` (ii-u), which as written goes to the owner as a question; the four outside-population cells are yours to class. That decision is yours, not ours.

**PART B -- same-window competitors on capability@0.4** (five records 05:22-09:48 EDT, one engine after another, not interleaved; sentinel drift -1.0 % across the window; ratios on subjects common by id and sha256, pcrec / engine, LOSS = the whole interval above 1;
all at full grain with captures except vectorscan `block-som-nocaps`, span-only, no captures). 140 cells.
- pcre2-jit: pcrec wins 110, loses 24 (22 large, 2 short; worst `wild-waf-crs-942270-union-select` large x9.502, `wild-validator-email-owasp` x6.626, `quoted-delim-match` x4.043), 3 jit give-ups (`evil-alt-nested` x2, `trim-nested-star` large), 3 cells pcrec has no number (the known give-ups).
- re2: wins 76, loses 7 (all large; `wild-datetime-moment-iso8601` **x35.692**, `wild-waf-crs-942360-concat-sqli` x3.016), 50 patterns re2 refuses, 4 re2-wrong.
- rust: wins 74, loses 15 (13 large; `wild-codegrammar-json-constant` x20.907, `wild-datetime-datefinder-alternation` large x9.960 / short x1.599, `wild-semdiv-altorder-foo-foobar-rustregex` x6.436), 44 refused, 3 rust-wrong.
- vectorscan block-som: wins 66, loses 16 (14 large; `wild-codegrammar-json-constant` x25.118, `logparse-atomic-removed` x18.701, `wild-validator-email-owasp` x16.104, `wild-waf-crs-942140-dbnames` x16.046), 52 refused, 4 vectorscan-wrong. Captures-off favours it.
- 31 of 140 cells lose to at least one engine (27 large, 4 short); nine to three or more (`wild-codegrammar-json-constant` and `wild-waf-crs-942270-union-select` to all four).
- The end-anchored subset (24 patterns x 2 regimes = 48 cells; your 12-09 `cmp.py` logic with tonight's third-party records): 11 LOSS, 36 win, 1 cell without a comparable number. The `tail-*` rev-end family wins every cell
  (large x0.0002-x0.243 against the fastest engine, short x0.100-x0.295). The 11 losses are all large: `wild-datetime-moment-iso8601` re2 x35.692, `logparse-atomic-removed` vectorscan x18.701, `wild-validator-email-owasp` vectorscan x16.104,
  `pwd-strength-chain` jit x3.336 / x1.932, `logparse-atomic` jit x1.968, `phone-list-nested-plus` vectorscan x1.836, `base10num-near-miss` jit x1.361, `wild-validator-us-zip-owasp` and `-ipv4-owasp` rust x1.294 / x1.275, `numeric-id-nested-plus` vectorscan x1.227.
  Caveat: the 12-09 column compared against vectorscan's boolean-grain `nosom` (tail-space-eol large x30.4); tonight's is the span-reporting SOM config, which pcrec beats there.

**PART C -- sentinel and the 6a59f8296 record.** Sentinel (15 patterns, short): tonight close/open x0.9898 geomean (x0.905-x1.041; `base10num-near-miss` x0.905 is the one pattern beyond 5 % that is not the box), 12-09 close/open x0.9984;
tonight open / 12-09 open x1.0241, close / close x1.0152. capability x pcrec-auto vs `20261209T070737Z`: the five program-changed rows are the null -- K185 `wild-logparse-base10num-grok` x1.028 short / x0.989 large and `-noatomic` x1.039 / x0.993,
K182 `wild-secrets-github-pat` x1.040 / x0.999, `hex8-bounded` (plain emit unchanged; the changed form is whole-subject, which capability does not time) x0.996 / x1.012, `negation-scope-lookbehind-var` `unsupported-by-declaration` (no timed cell).
The other 129 cells: median x1.0072, p95 |d| 6.7 %, max 42.7 % (`trim-nested-star` large x0.573, the multimodal cell of O-123 (d), this time in the fast mode).

**Not read.** capability x pcre2-interp (deadline-skipped); pcrec-nocaps (not run); the per-trial multimodality of `trim-nested-star`; per-subject structure except for `grow-nlb-x300`, `asr-lb-fixed`, `lkb-pos`, `lka-nonatomic`;
a 12-09 lever-vs-twin reading for `lka-verb`, `lkb-pos`, `asr-lb-fixed`, `asr-lb-class` (none exists).

**Asks.** (a) Class the four outside-population cells and `end-alt-z-lb` (`-fno-rev-end`); `asr-lb-fixed` x4.116 (t-1m x4.03, t-64k-lat x18.28) and `lkb-pos` match x1.280 are the large ones. (b) `end-alt-z-lb`'s x1.079 reads on 4 ns:
say whether you want it re-run in one interleaved record with its twin. (c) `grow-lb-alnum36` large missed its predicted x0.69 (x1.034): was the SYNC-PRIME cost on a true match not covered by A+B?
```

## Charter-vs-committed checklist

| promise (brief) | artifact | state |
|---|---|---|
| ledger with the D195 verdict (a) the 16 with 12-09 beside tonight, (b) the six patterns every regime, (c) I-181 items 2-5, counts | ledger 0, 2.1-2.5 | committed |
| sentinel open/close, vs 12-09 | ledger 3 | committed |
| competitor comparison on capability@0.4 with losses and grain; end-anchored logic re-run | ledger 4, 4.1; `comp_*` files | committed |
| capability x pcrec-auto vs 6a59f8296 (5 program-changed rows, null band) | ledger 5; `partD_*` | committed |
| what was read / not read | ledger 6 | committed |
| O-127 draft at the end of this report; outbox NOT written | this file | committed |
| no store / reports / inbox / outbox write; no timing | -- | none |
| OWED | nothing owed by this lane. Open for the manager: the O-127 commit; whether `end-alt-z-lb` and the four outside-population cells need an interleaved pinned re-run; an `interpret` sidecar was not generated (not asked). | -- |
