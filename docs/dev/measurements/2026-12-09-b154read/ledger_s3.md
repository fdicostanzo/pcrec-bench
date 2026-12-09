## 3. PART B -- the end-anchored family, "did we improve it?"

### 3.1 Definition and baselines

Cell = pattern x regime x form, default arm (`pcrec-auto`, caps; utf8 `pcrec-auto-utf8`). The cells are every pattern whose source contains `$`, `\z` or `\Z` outside a class (the b154facts scan: 47 patterns in capability 24, sentinel 10, syntax 4, utf8 5, unusual 3, litrun 1; 3 false positives `${var}` dropped) plus the four named litrun whole forms,
x their regimes (capability / sentinel / utf8 / unusual: short + large; syntax: short + large + match; litrun: short + large + match) = **98 cells, 94 with a comparable number** (the four `wild-json-validate{,-onig}` cells are expectation-failing at both pins: no set number to compare).
Sentinel's open and close records are both compared (10 patterns each); counted once below (open), close in `partB_cells.tsv`. `va-route` is a `call-stream` cell (the whole replay is the unit).
Baseline: "its EARLIEST pin" was taken two ways because the box changed on 2026-10-18 (budu-ryzen1600 -> ryzen7700x, program-speed factor roughly x0.6 on short cells):
(1) **same machine, ryzen7700x** (the verdict basis): capability `9ae59f5d4` (capability@0.2, 2026-10-25), litrun/syntax/utf8/sentinel `6b2dbd3e`, unusual `cb32eda28`; (2) **earliest pin anywhere** (cross-machine, shown in the last table column only).
**Consequence worth stating first: rev-end entered at 7388f1c0 (abi 73) and every same-machine earliest pin is at or after it, so the introduction of rev-end can be read only cross-machine.**

Verdicts per line: *strict* = the trial-sum intervals [min_new/max_old, max_new/min_old] are disjoint; *banded* = strict AND |ratio-1| > 10 %. The band is measured, not assumed: the 18 program-identical lines of this part (same `program_sha256_v3`/v2 between the two records, 6-7 weeks apart) have median ratio x1.017, p95 |d| 8.4 %, max 15.4 % (`base10num-near-miss` short x1.154); the d6c5e71a5 -> 6a59f8296 null on 684 program-identical cells is 1-4 % (section 4).
So the cross-window null here is wider than the 2-pin gap's, and a strict-only "worse" at +1-7 % on a program-identical cell is noise, not a pin effect.

### 3.2 The answer, with counts

Over the 94 comparable cells (sentinel counted once) against the earliest same-machine pin:

| reading | better | same | worse |
|---|---|---|---|
| strict (disjoint interval) | 34 | 36 | 24 |
| **banded (disjoint AND >10 %)** | **18** | **69** | **7** |
| of which rev-end stamped at 6a59f8296 (`RX_DFA_SCAN "rev-end"`, 32 cells), banded | 8 | 23 | 1 |
| by set, banded (better/same/worse) | capability 5/39/4, litrun 7/8/0, syntax 5/6/1, sentinel 1/9/0, utf8 0/6/2, unusual 0/1/0 | | |

**Yes, they improved where the mechanism is new to the baseline, and nowhere regressed because of rev-end.** The wins: `tail-space-eol` large x0.165 [0.163, 0.167] vs 9ae59f5d4 (n=11 common subjects; this is O-111's x0.164 `614d45eb3`-era gain, unchanged at 6a59f8296); litrun `ctrl-abc-dollar` short x0.780 / large x0.768; syntax `anc-dollar` short x0.789 / large x0.750, `anc-z-uc` x0.776 / x0.747, `anc-m-dollar` short x0.771; sentinel `wild-semdiv-dollar-trailing-newline-pcre2` x0.758 (open) / x0.773 (close);
the capability non-rev-end wins are other mechanisms (`wild-datetime-moment-iso8601` large x0.472, `date-nested-plus` short x0.867 ...).
`t-trim-match-60k`: `tail-space-eol` 0.1956 ns/B (range 0.1929-0.1975) at 6a59f8296, 0.1943 at d6c5e71a5, 0.1941 at 614d45eb3, **1.1871 at 9ae59f5d4**: the I-163/O-111 step (1.186 -> 0.194) stands and nothing since has moved it (`partB_trim_subject_grain.tsv`, all pcrec-auto capability records).
The litrun whole forms the brief named, vs 6b2dbd3e `match` whole: `alt-foo-tails` x1.028 [1.018, 1.036] (strict worse, 2.8 %, banded same), `lit-l2` x0.994, `lit-l4` x1.006, `wild-secrets-aws-access-key-id` x0.992; all `rev-end/rev-end` stamped at both pins: unchanged. Cross-machine (a32bc86e, the old box): the four read x0.498 / x0.445 / x0.457 / x0.491 (a machine factor of ~0.6 is inside those).

### 3.3 The seven banded-worse cells and the cross-machine reading

| cell (basis pin) | ratio [interval] | program | reading |
|---|---|---|---|
| capability `trim-nested-star` large (9ae59f5d4) | x2.309 [1.266, 2.314] | v3-changed since 9ae59f5d4, IDENTICAL since cb32eda28 | multimodal at an unchanged program: trials 0.971 / 1.458 / 1.698 / 1.699 / 1.700 ns/B on `t-trim-match-60k` (`trim_trials.py`); at cb32eda28 0.966 / 0.966 / 1.704 / 0.968 / 1.228, d6c5e71a5 0.960 / 1.285 / 0.970 / 1.151 / 1.085, 614d45eb3 0.784-0.790 (tight). The median fell in the slow mode tonight. Not a pin effect at 6a59f8296 (vs d6c5e71a5: x1.601, `within`); it is the bimodality since cb32eda28 the 0.79 -> 0.97 step marks. |
| capability `base10num-near-miss` short (9ae59f5d4) | x1.154 [1.082, 1.215] | **identical** | null (the largest program-identical drift of the part) |
| capability `numeric-id-nested-plus` short | x1.111 [1.031, 1.193] | changed (VM) | within the null's tail; vs d6c5e71a5 `within` |
| capability `tail-space-eol` short | x1.105 [1.073, 1.122] | changed | the short-regime cell of the pattern whose large cell improved x0.165; +10.5 % at ~200 ns/call-set, at the band edge; vs d6c5e71a5 not a mover |
| syntax `anc-m-dollar` large (6b2dbd3e) | x1.106 [1.102, 1.144] | changed (`unanchored` -> `cover`) | n = 3 of 5 common subjects; the short cell of the same pattern is x0.771 better |
| utf8 `lit-anchored-run` short / large (6b2dbd3e) | x1.300 [1.143, 1.367] / x1.296 [1.130, 1.301] | changed, `attempt` scan | first utf8 timing since 10-26; between 6b2dbd3e and 6a59f8296 the census chain (b147/b149/b152) marks `abi92-cover` etc.; see section 4.5 |

Cross-machine (the earliest pin on the old box, `any` basis, last column of `partB_table.md`): the tail-* family against `255bcdd8` (capability@0.2, which introduced them): `tail-space-eol` x0.168 short / x0.002 large, `tail-digits-eol` x0.173 / x0.000, `tail-word-eoz` x0.167 / x0.001, `tail-dotstar-txt` x0.372 / x0.000, `tail-ext-lower-txt` x0.350 / x0.000, `letters-bounded-tail-z` x0.194 / x0.039 (common subjects n=75 short, 11 large; the "x0.000" are ratios below 0.0005 -- exact values in `partB_cells.tsv`);
syntax `anc-*` vs d34c9131 x0.19-0.26 short, x0.445-0.453 whole, litrun `ctrl-abc-dollar` vs a32bc86e x0.238 / x0.221 / x0.466 (whole). **Calibration for those: the sentinel's `attempt`-scan cells (no end anchor change) read x0.52-0.65 against a15fb77b cross-machine** -- the box factor -- so only the cells well below x0.5 carry a pin effect, and they are exactly the rev-end-stamped tail/anchor cells.

### 3.4 The line per cell

Columns: basis = earliest SAME-MACHINE pin, `n subj` = common subjects / subjects of the new record, ratio = new/old median with the trial-sum interval, `strict` / `banded` as above, the stamp is `RX_DFA_SCAN` / `RX_DFA_START` (engine) of the NEW artifact (`rev-end` = the row fired), `program` = v3/v2 identity old vs new (`identical` = a null control), last column = the earliest pin anywhere and its cross-machine ratio. Sentinel `open` is `sentinel:open`; the `close` lines are in the TSV.

| set | pattern | regime | form | old pin (same machine) -> 6a59f8296 | n subj | ratio [interval] | strict | banded (>10%) | rev-end stamp at 6a59f8296 | program | cross-machine earliest pin: ratio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| capability | base10num-near-miss | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.015 [0.988, 1.048] | same | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.5169 |
| capability | base10num-near-miss | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.154 [1.082, 1.215] | worse | worse | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.6199 |
| capability | bracket-array-define | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.033 [0.997, 1.043] | same | same | None / None (vm) | changed | a770139e@0.1: x0.0000 |
| capability | bracket-array-define | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.048 [0.979, 1.062] | same | same | None / None (vm) | changed | a770139e@0.1: x0.1273 |
| capability | date-nested-plus | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x0.943 [0.913, 0.951] | better | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5198 |
| capability | date-nested-plus | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.867 [0.840, 0.887] | better | better | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4972 |
| capability | evil-alt-nested | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.002 [0.996, 1.359] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.0000 |
| capability | evil-alt-nested | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.988 [0.869, 1.187] | same | same | attempt / attempt-start (vm) | changed | n/a |
| capability | ipv4-near-miss | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.055 [1.036, 1.059] | worse | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.4235 |
| capability | ipv4-near-miss | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.055 [0.998, 1.127] | same | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.5346 |
| capability | letters-bounded-tail-z | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.017 [0.996, 1.041] | same | same | rev-end / reverse-pass (dfa) | identical | 255bcdd8@0.2: x0.0388 |
| capability | letters-bounded-tail-z | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.002 [0.989, 1.007] | same | same | rev-end / reverse-pass (dfa) | identical | 255bcdd8@0.2: x0.1937 |
| capability | logparse-atomic-removed | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.081 [1.000, 1.088] | worse | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.6380 |
| capability | logparse-atomic-removed | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.893 [0.873, 0.922] | better | better | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5413 |
| capability | logparse-atomic | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.036 [0.998, 1.101] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.6363 |
| capability | logparse-atomic | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.908 [0.885, 0.966] | better | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5222 |
| capability | numeric-id-nested-plus | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.040 [0.819, 1.044] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5860 |
| capability | numeric-id-nested-plus | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.111 [1.030, 1.193] | worse | worse | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.6263 |
| capability | phone-list-nested-plus | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.004 [0.987, 1.014] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5724 |
| capability | phone-list-nested-plus | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.073 [0.965, 1.129] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.6350 |
| capability | pwd-strength-chain | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.001 [0.994, 1.012] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4754 |
| capability | pwd-strength-chain | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.002 [0.984, 1.030] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4827 |
| capability | tail-digits-eol | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.018 [1.004, 1.031] | worse | same | rev-end / reverse-pass (dfa) | identical | 255bcdd8@0.2: x0.0000 |
| capability | tail-digits-eol | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.073 [1.047, 1.082] | worse | same | rev-end / reverse-pass (dfa) | identical | 255bcdd8@0.2: x0.1735 |
| capability | tail-dotstar-txt | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x0.910 [0.884, 0.950] | better | same | rev-end / reverse-pass (dfa) | changed | 255bcdd8@0.2: x0.0001 |
| capability | tail-dotstar-txt | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.904 [0.884, 0.914] | better | same | rev-end / reverse-pass (dfa) | changed | 255bcdd8@0.2: x0.3716 |
| capability | tail-ext-lower-txt | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.034 [1.026, 1.043] | worse | same | rev-end / reverse-pass (dfa) | changed | 255bcdd8@0.2: x0.0000 |
| capability | tail-ext-lower-txt | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.002 [0.981, 1.044] | same | same | rev-end / reverse-pass (dfa) | changed | 255bcdd8@0.2: x0.3500 |
| capability | tail-space-eol | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x0.165 [0.163, 0.167] | better | better | rev-end / reverse-pass (dfa) | changed | 255bcdd8@0.2: x0.0015 |
| capability | tail-space-eol | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.105 [1.073, 1.122] | worse | worse | rev-end / reverse-pass (dfa) | changed | 255bcdd8@0.2: x0.1682 |
| capability | tail-word-eoz | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.005 [0.991, 1.024] | same | same | rev-end / reverse-pass (dfa) | identical | 255bcdd8@0.2: x0.0012 |
| capability | tail-word-eoz | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.010 [0.994, 1.018] | same | same | rev-end / reverse-pass (dfa) | identical | 255bcdd8@0.2: x0.1670 |
| capability | trim-nested-star | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x2.309 [1.266, 2.314] | worse | worse | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.0000 |
| capability | trim-nested-star | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.952 [0.913, 0.965] | better | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.0000 |
| capability | uuid-near-miss | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.024 [1.001, 1.072] | worse | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.4038 |
| capability | uuid-near-miss | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.053 [0.987, 1.116] | same | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.5770 |
| capability | wild-datetime-moment-iso8601 | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x0.472 [0.470, 0.476] | better | better | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5193 |
| capability | wild-datetime-moment-iso8601 | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.906 [0.862, 0.921] | better | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4590 |
| capability | wild-semdiv-dollar-trailing-newline-pcre2 | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.001 [0.987, 1.011] | same | same | rev-end / reverse-pass (dfa) | identical | a770139e@0.1: x0.0001 |
| capability | wild-semdiv-dollar-trailing-newline-pcre2 | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.011 [1.001, 1.018] | worse | same | rev-end / reverse-pass (dfa) | identical | a770139e@0.1: x0.1966 |
| capability | wild-validator-email-owasp | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.006 [0.844, 1.013] | same | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.4819 |
| capability | wild-validator-email-owasp | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.084 [1.036, 1.113] | worse | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.5193 |
| capability | wild-validator-ipv4-owasp | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x0.890 [0.883, 0.898] | better | better | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4737 |
| capability | wild-validator-ipv4-owasp | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x0.971 [0.925, 0.996] | better | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4883 |
| capability | wild-validator-us-zip-owasp | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.035 [1.013, 1.075] | worse | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.4946 |
| capability | wild-validator-us-zip-owasp | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.002 [0.949, 1.026] | same | same | attempt / attempt-start (vm) | changed | a770139e@0.1: x0.5096 |
| capability | winpath-near-miss | large | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 11/19 | x1.003 [0.991, 1.038] | same | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.4915 |
| capability | winpath-near-miss | short | plain | 9ae59f5d4@0.2 -> 6a59f8296 | 75/75 | x1.057 [1.007, 1.064] | worse | same | attempt / attempt-start (dfa) | identical | a770139e@0.1: x0.5995 |
| litrun | ctrl-abc-dollar | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.768 [0.760, 0.780] | better | better | rev-end / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.2212 |
| litrun | ctrl-abc-dollar | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x1.013 [0.982, 1.059] | same | same | rev-end / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.4656 |
| litrun | ctrl-abc-dollar | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.780 [0.761, 0.785] | better | better | rev-end / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.2381 |
| litrun | alt-foo-tails | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x1.015 [1.005, 1.027] | worse | same | unanchored / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.6097 |
| litrun | alt-foo-tails | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x1.028 [1.018, 1.036] | worse | same | rev-end / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.4984 |
| litrun | alt-foo-tails | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x1.031 [1.025, 1.046] | worse | same | unanchored / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.4700 |
| litrun | lit-l2 | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.651 [0.643, 0.654] | better | better | cover / attempt-start (dfa) | changed | a32bc86e@0.1: x0.3341 |
| litrun | lit-l2 | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.994 [0.991, 1.013] | same | same | rev-end / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.4446 |
| litrun | lit-l2 | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.910 [0.906, 0.922] | better | same | cover / attempt-start (dfa) | changed | a32bc86e@0.1: x0.3353 |
| litrun | lit-l4 | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.661 [0.657, 0.668] | better | better | cover / attempt-start (dfa) | changed | a32bc86e@0.1: x0.3388 |
| litrun | lit-l4 | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x1.006 [0.991, 1.025] | same | same | rev-end / reverse-pass (dfa) | changed | a32bc86e@0.1: x0.4575 |
| litrun | lit-l4 | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.857 [0.853, 0.879] | better | better | cover / attempt-start (dfa) | changed | a32bc86e@0.1: x0.3197 |
| litrun | wild-secrets-aws-access-key-id | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.220 [0.217, 0.221] | better | better | unanchored / end-minus-width (vm) | changed | a32bc86e@0.1: x0.0649 |
| litrun | wild-secrets-aws-access-key-id | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.992 [0.945, 1.016] | same | same | rev-end / reverse-pass (vm) | changed | a32bc86e@0.1: x0.4913 |
| litrun | wild-secrets-aws-access-key-id | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 27/27 | x0.482 [0.472, 0.492] | better | better | unanchored / end-minus-width (vm) | changed | a32bc86e@0.1: x0.1701 |
| sentinel:open | base10num-near-miss | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x0.934 [0.850, 1.043] | same | same | attempt / attempt-start (dfa) | changed | a15fb77b@0.1: x0.6067 |
| sentinel:open | ipv4-near-miss | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x1.056 [1.043, 1.072] | worse | same | attempt / attempt-start (dfa) | changed | a15fb77b@0.1: x0.6160 |
| sentinel:open | numeric-id-nested-plus | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x1.038 [0.982, 1.080] | same | same | attempt / attempt-start (vm) | changed | a15fb77b@0.1: x0.6022 |
| sentinel:open | phone-list-nested-plus | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x1.056 [0.932, 1.203] | same | same | attempt / attempt-start (vm) | changed | a15fb77b@0.1: x0.6349 |
| sentinel:open | trim-nested-star | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x0.952 [0.904, 0.971] | better | same | attempt / attempt-start (vm) | changed | a15fb77b@0.1: x0.5236 |
| sentinel:open | uuid-near-miss | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x0.978 [0.927, 1.017] | same | same | attempt / attempt-start (dfa) | changed | a15fb77b@0.1: x0.6095 |
| sentinel:open | wild-semdiv-dollar-trailing-newline-pcre2 | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x0.758 [0.756, 0.770] | better | better | rev-end / reverse-pass (dfa) | changed | a15fb77b@0.1: x0.2393 |
| sentinel:open | wild-validator-email-owasp | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x0.974 [0.941, 1.069] | same | same | attempt / attempt-start (dfa) | changed | a15fb77b@0.1: x0.5052 |
| sentinel:open | wild-validator-us-zip-owasp | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x0.956 [0.911, 0.976] | better | same | attempt / attempt-start (vm) | changed | a15fb77b@0.1: x0.5549 |
| sentinel:open | winpath-near-miss | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 75/75 | x1.004 [1.001, 1.017] | worse | same | attempt / attempt-start (dfa) | changed | a15fb77b@0.1: x0.6511 |
| syntax | anc-dollar | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 3/5 | x0.750 [0.733, 0.770] | better | better | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.0000 |
| syntax | anc-dollar | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.978 [0.974, 0.984] | better | same | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.4451 |
| syntax | anc-dollar | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.789 [0.774, 0.800] | better | better | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.1915 |
| syntax | anc-m-dollar | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 3/5 | x1.106 [1.102, 1.144] | worse | worse | cover / attempt-start (dfa) | changed | d34c9131@0.1: x0.4947 |
| syntax | anc-m-dollar | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.978 [0.976, 0.981] | better | same | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.4483 |
| syntax | anc-m-dollar | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.771 [0.750, 0.783] | better | better | cover / attempt-start (dfa) | changed | d34c9131@0.1: x0.2553 |
| syntax | anc-z-lc | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 3/5 | x0.967 [0.948, 1.003] | same | same | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.0000 |
| syntax | anc-z-lc | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.967 [0.964, 0.973] | better | same | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.4486 |
| syntax | anc-z-lc | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x1.019 [1.002, 1.025] | worse | same | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.2110 |
| syntax | anc-z-uc | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 3/5 | x0.747 [0.729, 0.761] | better | better | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.0000 |
| syntax | anc-z-uc | match | whole | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.976 [0.975, 0.980] | better | same | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.4530 |
| syntax | anc-z-uc | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 42/42 | x0.776 [0.769, 0.797] | better | better | rev-end / reverse-pass (dfa) | changed | d34c9131@0.1: x0.1917 |
| unusual | va-route | calls | plain | cb32eda28@0.1 -> 6a59f8296 | 1/1 | x1.044 [1.028, 1.048] | worse | same | None / None (vm) | changed |  |
| unusual | wild-json-validate-onig | large | plain | (no comparable number: expectation-failing at both pins) | | | | | | | |
| unusual | wild-json-validate-onig | short | plain | (no comparable number: expectation-failing at both pins) | | | | | | | |
| unusual | wild-json-validate | large | plain | (no comparable number: expectation-failing at both pins) | | | | | | | |
| unusual | wild-json-validate | short | plain | (no comparable number: expectation-failing at both pins) | | | | | | | |
| utf8 | asr-a-z | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 7/7 | x0.909 [0.844, 0.986] | better | same | attempt / attempt-start (dfa) | changed | ce658cb7@0.1: x0.4655 |
| utf8 | asr-a-z | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 91/91 | x0.904 [0.873, 1.040] | same | same | attempt / attempt-start (dfa) | changed | ce658cb7@0.1: x0.5568 |
| utf8 | asr-dollar-ml | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 7/7 | x1.027 [0.996, 1.037] | same | same | cover / attempt-start (dfa) | changed | ce658cb7@0.1: x0.1054 |
| utf8 | asr-dollar-ml | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 91/91 | x0.951 [0.943, 0.960] | better | same | cover / attempt-start (dfa) | changed | ce658cb7@0.1: x0.3809 |
| utf8 | cls-dot-rep | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 7/7 | x0.946 [0.915, 1.007] | same | same | attempt / attempt-start (dfa) | changed | ce658cb7@0.1: x0.6262 |
| utf8 | cls-dot-rep | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 91/91 | x1.009 [0.961, 1.037] | same | same | attempt / attempt-start (dfa) | changed | ce658cb7@0.1: x0.6842 |
| utf8 | lit-anchored-run | large | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 7/7 | x1.296 [1.130, 1.301] | worse | worse | attempt / attempt-start (dfa) | changed | ce658cb7@0.1: x0.7063 |
| utf8 | lit-anchored-run | short | plain | 6b2dbd3e@0.1 -> 6a59f8296 | 91/91 | x1.300 [1.143, 1.367] | worse | worse | attempt / attempt-start (dfa) | changed | ce658cb7@0.1: x0.6990 |
