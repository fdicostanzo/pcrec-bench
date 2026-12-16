# b159viewer report (2026-12-15)

Lane b159viewer: results-viewer data refresh + README/front-page refresh. Branch lane/b159viewer.
Store at start: 748 index rows (master 98d87a23). All heavy steps ran detached under nice 19, finished before 12:00 EST.

## 1. Viewer

- `make viewer-data` had been last run 2026-10-09 for `budu-ryzen1600` and the Makefile default still said
  `VIEWER_MACHINE ?= budu-ryzen1600`. The store now holds two machines and the viewer is per host; every record
  of the 9ae59f5d4/8ebbb8813/9d90cb691 windows and lookflip is `ryzen7700x`. Changed the default to `ryzen7700x`
  (Makefile) and exported `--all-pins --machine ryzen7700x`: 16 sets, rc 0.
- New sets: capability@0.3, capability@0.4, lookflip@0.1, lookflip@0.2, sentinel@0.1, subst@0.1, syntax@0.2,
  unusual@0.1. pcrec pins present: 614d45eb3, 6a59f8296, 6b2dbd3e, 8ebbb8813, 9ae59f5d4, 9d90cb691, cb32eda28,
  d6c5e71a5. 9d90cb691 variants present: auto-caps-simdna, `_nolonglookarounddfa`, `_norevend`, `_utf8`,
  `_nolonglookarounddfa-utf8` (the testee is spelled `nolonglookarounddfa`, not `nolookdfa`).
- COST (a decision for Frank): six sets measured only on budu-ryzen1600 (altwide@0.1/0.2, bounded@0.1/0.2,
  capability@0.1, email-specimen@0.1) are no longer exported, and I `git rm`-ed their orphaned data files
  (recoverable from git history). Reverting is one `git checkout 98d87a23 -- viewer/data/<set>.js` each plus a
  manifest edit; the exporter cannot merge two hosts.
- Check (no node on the box, no viewer test target exists): a python parse of every `viewer/data/*.js` payload
  as JSON, manifest 16 sets == 16 loaded, each manifest `n_rows` equals the loaded row count; all pins/variants
  above read from the rows. `viewer.html` hard-codes no pin, set, testee or machine label (grep for hex pins,
  `lookflip`, `budu`, `ryzen`, `nolook`: no hits); nothing there was stale. Not exercised: a real browser render.
- viewer/CLAUDE.md: dated note appended.

## 2. Front page

Parameters moved in the Makefile (same reason, machine): `FRONT_MACHINE ryzen7700x`, `FRONT_PIN 9ae59f5d4`.
`FRONT_SET` stays capability@0.2, `FRONT_OTHER` unchanged. `make frontpage` rc 0; `make frontpage-check` rc 0;
`make check-frontpage` pass. DECISION FOR FRANK: the headline pin is 9ae59f5d4, not the roster pin 9d90cb691 or
8ebbb8813, because capability@0.2 on ryzen7700x has pcrec only at 6b2dbd3e and 9ae59f5d4 (9d90cb691/8ebbb8813
were measured on capability@0.4, lookflip, sentinel, syntax@0.2, utf8, with competitors only for part of the
roster). The alternative is `FRONT_SET=capability@0.4 FRONT_PIN=8ebbb8813`, which has four competitors, no
Oniguruma/TRE, so the prose "six engines" would need to change. Not done; not asked.

Also a consequence of the host switch: the ryzen7700x roster for capability@0.2 has 7 competitor configs, not 10
(no RE2 longest-match, Vectorscan SOM, PCRE2 DFA there).

### Before / after (README, generated regions unless noted)

| item | before | after |
|---|---|---|
| headline wins | 938 of 1,019 (9 of 10) | 661 of 737 (9 of 10) |
| median speedup (all pairs) | 5.0x (x5.01) | 4.5x (x4.49) |
| geo-mean (all pairs) | x8.52 | x8.21 |
| losses / ties / excluded pairs | 80 / 1 / 401 | 65 / 11 / 257 |
| win share | 92.1% | 89.7% |
| competitor configs | 10 of 6 engines | 7 of 6 engines |
| pcrec pin / measured | 6b2dbd3e / 2026-10-12 | 9ae59f5d4 / 2026-10-25 |
| competitor window | 2026-10-08 to 10-09 | 2026-10-19 to 10-20 |
| machine | budu-ryzen1600 | ryzen7700x |
| PCRE2 JIT row (wins/losses, median) | 118/16, x3.18 | 119/15, x3.38 |
| RE2 | 76/8, x9.84 | 74/7/3 ties, x8.00 |
| Rust regex | 76/13/1, x2.29 | 73/15/2, x2.18 |
| Vectorscan no-SOM | 68/23, x1.98 | 65/25/1, x1.81 |
| PCRE2 interpreter | 133/1, x5.14 | 128/3/3, x4.21 |
| Oniguruma | 131/0, x7.53 | 131/0, x7.16 |
| TRE | 73/0, x65.5 | 71/0/2, x54.3 |
| rows removed | RE2 longest, Vectorscan SOM, PCRE2 DFA | - |
| losing cases (loss section) | 80 | 65 |
| worst tail loss | tail-word-eoz x55.6 | tail-space-eol x184 |
| second-look rows | pcrec 6b2dbd3e dates 10-12/13 | latest per set, 6b2dbd3e (10-26) etc. (regenerated) |

methodology.md: machine/CPU/kernel/governor/pinning table (Ryzen 7 7700X, 16 threads, Linux 7.0.0-38,
performance, cpu 7), the engine table, compile-cost table (pcrec 224 ms -> 110 ms) and the excluded-by-reason
rows are regenerated. Hand-written README prose edited (three sentences in "Where pcrec loses", the paragraph
that said "the current pin (6b2dbd3e) ... page now reads 938 wins"): historical sentences kept, labelled as
the old machine; new sentence gives 661/65/11 and notes the smaller competitor roster; the SOM comparison is
marked as old-machine and not in the table; competitor/pcrec window dates updated. Not verifiable here and left
as is (ledger-quoted, budu era): the 21.8 us / 133 us / 6x tail figures and the "I-146" claims.
frontpage_why.tsv: untouched; its quote check passes (no row flagged stale).
README line "pcrec is at 0.2.0-beta" and the Status/Fairness prose: unchanged, still true.

### Charter vs committed

| charter item | committed source | status |
|---|---|---|
| pin 9d90cb691 | configs.toml `pin = "9d90cb691"` | viewer shows it; README headline uses 9ae59f5d4 (see decision) |
| testees nolookdfa[-utf8] | store: `nolonglookarounddfa[-utf8]` | present in viewer data, name differs from brief |
| lookflip@0.2 | store lookflip@0.2, 12 records | in viewer; not in README (no competitors) |
| record counts | index 748 rows | README states none by hand |
| machine | machines.tsv ryzen7700x | updated everywhere generated |
| sets/versions | store + FRONT_OTHER | generated; altwide@0.3, bounded@0.3, etc. as before |

Files touched: Makefile, viewer/data/* (16 sets + manifest; 6 removed), viewer/CLAUDE.md, README.md,
docs/methodology.md, docs/frontpage_provenance.tsv, docs/img/speedup_distribution.svg, docs/img/pattern_support.svg,
this report. reports/trend/ untouched.
