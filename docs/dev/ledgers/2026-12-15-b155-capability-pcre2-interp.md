# 2026-12-15 -- addendum: capability@0.4 x pcre2-interp vs pcrec-auto @8ebbb8813 (lane b155read, window b155int, inbox I-191)

Addendum to `2026-12-13-b156-8ebbb8813.md` section 4 (the competitor that window deadline-skipped). Nothing was timed by this lane; two records read, no store load. Script and output: `docs/dev/measurements/2026-12-15-b155read/` (`comp_interp.py`, `comp_interp_out.txt`, `comp_interp_cells.tsv`, 140 rows).

**THIS IS A CROSS-WINDOW COMPARISON, about 2.6 days apart.** pcrec-auto `...8ebbb8813...T102225Z` was taken 2026-12-13 05:22 EST (b156win-r3); pcre2-interp `...interp-caps-simdna__ryzen7700x__20261216T010322Z` 2026-12-15 20:03-21:35 EST (b155int), on a different night, with pcrec's own pin at 9d90cb691 in the intervening b159 window. The two arms never shared a load epoch; the b156 same-window method (sequential, not interleaved) is applied, but its "same window" premise does not hold here.

## Provenance

| record | status | trial agreement | load verdict | load1 before -> after | grain / captures |
|---|---|---|---|---|---|
| pcrec-auto 8ebbb8813 (12-13) | measured | agree | loaded | 1.31 -> 2.64 | full / on |
| pcre2-interp 10.46 (12-15) | measured | agree | loaded | 1.84 -> 2.66 (load15 3.44 -> 2.50; limit 2.0) | full / on |

Both are `loaded` (load1 above the 2.0 limit by the end), both `measured`/`agree`.

## Sentinel drift (no same-window sentinel exists for b155int)

The store holds no sentinel record from the b155int night, so drift across THIS pair cannot be measured directly; only the neighbouring windows bound it (short regime, 15 patterns, geomean of per-pattern medians):
- b156 window (12-13) close/open x0.9898 (-1.0 %), range x0.905..x1.041.
- b159 window (12-14/15) close/open x0.9841 (-1.6 %); b159 open / b156 open x1.0009, b159 close / b156 close x0.9952 (b159 ledger section 6).
So the box's short-regime speed was within about 1 % between the two nights at the sentinel's resolution, with single patterns up to 5-9 % off (`wild-validator-email-owasp`, the `numeric-id`/`ipv4` near-misses, `base10num-near-miss`). That bounds the box, not this cell pair's own load epoch, and the interp night itself was not sentinel-bracketed. Any cell within about 5 % of x1 below is not read as a verdict.

## Result (ratio = pcrec / pcre2-interp, > 1 pcrec slower; LOSS = whole trial interval > 1, win = < 1)

| regime | cells | pcrec wins | overlap | pcrec LOSES | geomean | interp no verified number | pcrec no number |
|---|---|---|---|---|---|---|---|
| short | 70 | 69 | 0 | 0 | x0.1156 | 1 | 0 |
| large | 70 | 53 | 5 | **7** | x0.0721 | 2 | 3 |
| all | 140 | 122 | 5 | **7** | x0.0919 (134 cells) | 3 | 3 |

(Same 140 cells, same subjects by id+sha256, as b156's section 4; no match-compliance regime in this set.)

Losses, largest first (all large regime, plain form, 19/19 subjects):

| pattern | ratio [interval] | pcrec vs interp (ns/set) | also loses to pcre2-jit in b156 |
|---|---|---|---|
| `phone-list-nested-plus` | x1.373 [1.104, 1.935] | 3,700.6 vs 2,694.5 | yes (x1.784) |
| `base10num-near-miss` | x1.370 [1.212, 1.698] | 2,700.5 vs 1,971.1 | yes (x1.361) |
| `wild-datetime-moment-iso8601` | x1.325 [1.310, 1.355] | 41,021.8 vs 30,957.7 | yes (x3.725) |
| `logparse-atomic` | x1.247 [1.221, 1.277] | 12,958.7 vs 10,392.4 | yes (x1.968) |
| `logparse-atomic-removed` | x1.233 [1.216, 1.254] | 12,918.7 vs 10,475.8 | yes (x1.937) |
| `numeric-id-nested-plus` | x1.045 [1.006, 1.067] | 2,447.9 vs 2,341.7 | yes (x1.196) |
| `mojibake-curly-quote` | x1.010 [1.001, 1.036] | 43,765.6 vs 43,317.5 | no |

The last two sit inside the cross-night uncertainty above (x1.045, x1.010) and should not be read as losses; the first five are 23-37 % and clear of it. All seven are a subset of, or adjacent to, b156's jit loss list: pcrec's large-regime cells that lose to the JIT also lose or tie to the interpreter on the five clearest, which is the expected shape (the interpreter is slower than the JIT on those, but not slower than pcrec).
Overlap (5, all large, all within x0.986-x1.012): `wild-codegrammar-json-stringcontent-escape`, `utf8-lead-no-cont`, `tag-depth3-bound`, `tag-pair-match`, `floor-byte`. The largest wins are the `tail-*`/`letters-bounded-tail-z`/`wild-semdiv-dollar-trailing-newline-pcre2` large cells (ratios below 0.0001, the rev-end family, same as against every engine in b156).

## Cells with no verified pcre2-interp number

- `evil-alt-nested` short and large, `trim-nested-star` large: pcre2-interp gave up (no verified number; `n_wrong` = 0, so not a wrong answer); the same three the b156 ledger lists for pcre2-jit.
- Not an interp matter: `date-nested-plus`, `email-nested-plus`, `dup-param-detect` large have no pcrec number (the known 8ebbb8813 give-ups); no ratio.
No cell was `absent` (interp compiles every pattern) and none was answered wrong.

## Not read / caveats
- Cross-window (above); no same-window sentinel for the interp cell, drift only bounded from neighbouring windows.
- Both arms `loaded` (not `quiet`); one record each, 5 trials, per-trial multimodality not examined.
- The interp record is a single sequential cell taken after a ~2 h window start; no interleaving.
- No store / reports / outbox write.

## DRAFT outbox entry O-130 (not sent)

O-130 (draft): capability@0.4 x pcre2-interp, competitor cell b156 skipped (lane b155read, ledger 2026-12-15-b155-capability-pcre2-interp.md).
- CROSS-WINDOW: pcrec-auto 8ebbb8813 (12-13) vs pcre2-interp 10.46 (12-15 night); both `measured`/`agree`/`loaded`; sentinel across neighbouring windows within ~1 % (x0.984-x0.990 close/open), none on the interp night itself.
- 140 cells: pcrec wins 122 (short 69/70, large 53/70), overlap 5, loses 7 (all large); geomean x0.092 over 134 cells.
- Clear losses (>20 %): `phone-list-nested-plus` x1.37, `base10num-near-miss` x1.37, `wild-datetime-moment-iso8601` x1.33, `logparse-atomic` x1.25, `logparse-atomic-removed` x1.23 -- the same family that loses to JIT, 2-4x smaller against the interpreter. Two more (x1.045, x1.010) are inside the cross-night band.
- pcre2-interp gave up on `evil-alt-nested` (both regimes) and `trim-nested-star` large; pcrec has no number on three known cells.
- Ask: none new; no same-window arm exists, so a verdict beyond "pcrec is not slower than the interpreter except on the five" needs an interleaved re-run.
