
## 4. PART C -- the re-baseline against the last window (d6c5e71a5, abi 112)

### 4.1 Which of the two options fit

Part C ran as the SECOND of I-181's two options: not the whole roster at the pin (the chain's PLAN_TOTAL was 418 min core / 601 min all in a 419-min window; one arm per set), but **every set the census touches, on the default arm** (pcrec-auto caps: capability, syntax, bounded, altwide, litrun, email, loglines, unusual, utf8; capability also nocaps),
which covers every cell the b154prep census marks changed on those signatures (census d6c5e71a5 -> 6a59f8296 totals: 20,848 rows, 19,352 identical, 114 changed, 89 refusal movers, 0 unattributed; the cells measured here are listed in 4.3).
Baselines (same machine, ryzen7700x; common subjects only; identity = `pcrecbench.identity.same_program`, v3 where both rows carry it): d6c5e71a5 `pcrec-auto` records of 2026-11-24 for capability / syntax / bounded / altwide / litrun / email / loglines; **no d6c5e71a5 record exists** for capability-nocaps (baseline cb32eda28, 2026-11-01), utf8 (9ae59f5d4, 2026-10-26; utf8 was deadline-skipped in b152win) and unusual (cb32eda28, 2026-11-02).
Those three groups therefore span several abi steps; their movers are attributed through the chained censuses (b147/b149/b152 prep) and are NOT d6c5e71a5 -> 6a59f8296 effects (the b154prep census marks none of their timed cells changed).
Mover rule: trial-sum intervals disjoint AND |ratio-1| > 5 % (the per-set null below is 1-4 % at p95 for the d6c5e71a5 groups; for the multi-pin groups the null is wider, so a 15 % column is added). Full per-cell table (992 cells with ids, intervals, census join, chain attribution): `partC_cells.tsv`.

### 4.2 The null, and the shape of the whole re-baseline

| group (new = 6a59f8296 record) | baseline record | cells compared | program-identical | per regime: identical n, median ratio, p95 \|d\|, max \|d\| | program-changed | beyond (disjoint and >5 %): faster / slower |
|---|---|---|---|---|---|---|
| capability x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T090806Z | 137 | 137 | short n=70 x0.9997 p95 3.3% max 4.7%; large n=67 x0.9986 p95 3.9% max 60.1% | 0 | 0 / 1 |
| syntax x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T102009Z | 246 | 241 | short n=82 x1.0035 p95 2.4% max 5.5%; large n=79 x1.0028 p95 2.1% max 4.6%; match n=80 x1.0020 p95 2.2% max 4.6% | 5 | 5 / 1 |
| bounded x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T110249Z | 126 | 126 | short n=42 x0.9991 p95 1.7% max 4.6%; large n=42 x1.0002 p95 2.1% max 2.2%; match n=42 x1.0006 p95 2.3% max 3.9% | 0 | 0 / 0 |
| altwide x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T073114Z | 107 | 107 | short n=34 x1.0004 p95 1.5% max 1.9%; large n=34 x1.0004 p95 3.9% max 5.3%; match n=39 x1.0027 p95 3.4% max 4.3% | 0 | 0 / 0 |
| litrun x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T121203Z | 42 | 42 | short n=14 x1.0012 p95 4.4% max 6.2%; large n=14 x1.0008 p95 1.4% max 1.4%; match n=14 x1.0031 p95 2.6% max 4.5% | 0 | 0 / 0 |
| email-specimen x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T115939Z | 9 | 9 | short n=3 x1.0039 p95 1.1% max 1.1%; large n=3 x1.0008 p95 1.3% max 1.3%; match n=3 x0.9994 p95 1.3% max 1.3% | 0 | 0 / 0 |
| loglines x pcrec-auto | `pcrec_d6c5e71a5_auto-caps-simdna` 20261124T115116Z | 22 | 22 | short n=11 x0.9970 p95 2.3% max 2.3%; large n=11 x1.0032 p95 1.6% max 1.6% | 0 | 0 / 0 |
| capability x pcrec-nocaps | `pcrec_cb32eda28_auto-nocaps-simdna` 20261101T144104Z | 138 | 77 | short n=39 x1.0051 p95 3.1% max 15.5%; large n=38 x1.0012 p95 3.8% max 11.5% | 61 | 18 / 1 |
| utf8 x pcrec-auto-utf8 | `pcrec_9ae59f5d4_auto-caps-simdna_utf8` 20261026T042845Z | 138 | 30 | short n=15 x1.0455 p95 11.3% max 15.1%; large n=15 x1.0208 p95 9.2% max 18.7% | 108 | 22 / 31 |
| unusual x pcrec-auto | `pcrec_cb32eda28_auto-caps-simdna` 20261102T091040Z | 27 | 2 | short n=1 x1.0581 p95 5.8% max 5.8%; large n=1 x1.0040 p95 0.4% max 0.4% | 25 | 5 / 10 |

Read: at the d6c5e71a5 pin pair, 689 pcrec-auto cells compare; **684 are program-identical and read x0.997-x1.004 per set and regime, p95 |d| 1.1-4.4 %**. The capability large max |d| of 60.1 % is the multimodal `trim-nested-star` cell (section 3.3), whose interval overlaps (`within`). The two identical-program cells beyond 5 % and disjoint: capability `ipv4-near-miss` large x1.053 [1.036, 1.057] and syntax `mod-unset` short x1.055 [1.040, 1.063] (ids in `partC_cells.tsv`): null-sized, not census-changed.
This pair's null (1-4 %) is tighter than Part B's (8-15 %, 6-7 weeks apart) and tighter than b152's cross-window offset (+2..+7 %).

### 4.3 The census-changed cells, measured (d6c5e71a5 -> 6a59f8296, pcrec-auto, plain/whole as stated)

| cell | regime / form | ratio [interval], n subjects | old -> new median (ns/set) | census class (b154prep) | stamp move |
|---|---|---|---|---|---|
| syntax `lka-verb` (`item(*pla: done)`) | short plain | **x0.667** [0.663, 0.677], 42 | 297.1 -> 198.1 | reqla-l2 ([REQ-LOOKAROUND] L2, NOT an abi step) | `RX_REQ_RUN` `6974656d@3` -> `6974656d20646f6e65@3`, `RX_REQ_HANDOFF` none -> 0, emit 26,707 -> 27,430 |
| syntax `lka-pos` (`item(?= done)`) | short plain | **x0.669** [0.612, 0.686], 42 | 299.9 -> 200.7 | reqla-l2 | same pair, emit 26,705 -> 27,428 |
| syntax `lka-verb` | large plain | x0.916 [0.880, 0.924], 5 | 417,381.9 -> 382,336.7 | reqla-l2 | as above |
| syntax `lka-pos` | large plain | x0.901 [0.885, 0.910], 5 | 421,972.9 -> 380,359.2 | reqla-l2 | as above |
| syntax `asr-nwb` (`\Bcat\B`) | match whole | **x0.873** [0.845, 0.906], 42 | 202.1 -> 176.4 | abi114-nevermatch (K178) | `RX_DFA_SCAN` rev-end -> `empty`, `RX_DFA_START` reverse-pass -> attempt-start, `RX_DFA_MATCH` unwrapped -> `nomatch`, emit 21,576 -> 12,234 |
| syntax `lka-pos` / `lka-verb` | match whole | x0.984 [0.950, 1.064] / x0.985 [0.938, 1.082], 42 | 132.3 -> 130.2 / 137.2 -> 135.2 | stamp-only + reqla-l2 (program v3 identical) | `RX_REQ_RUN` only: a stamp, no timing move |
| bounded `cls-upto-65535` | short / large / match whole | **new cells, no d6c5e71a5 number**: 588.3 ns / 109,816.4 ns / 1,136.7 ns | -- | K179 (23b104038, NOT abi), refusal -> compiled | `declined-nullable`, VM, emit 21,084 / 21,084 / 21,323 |
| altwide `w-1024` | short / large | new: 12,491.7 ns / 10,318,793.4 ns | -- | K177 (37f47e4aa, NOT abi), refusal -> compiled | `size-cap-retry`, VM, emit 490,499 |
| altwide `clsa-1024` | short / large | new: 13,997.5 / 9,978,833.4 | -- | K177 | `size-cap-retry`, VM, emit 495,802 |
| altwide `clsd-1024` | short / large | new: 15,063.8 / 10,033,530.1 | -- | K177 | `size-cap-retry`, VM, emit 495,801 |
| utf8 `prp-l-anchored` | short / large | new: 517.3 ns / 51.2 ns (the 51 ns large reading is a 1.6 MB set answered without a scan; not investigated) | -- | K177 | `size-cap-retry`, VM, emit 36,529 |

**Every program-changed cell of the pcrec-auto d6c5e71a5 groups is faster (5 of 5); none is slower.** Classes: [REQ-LOOKAROUND] L2 x4 timed cells (+2 stamp-only whole), K178 x1, K177 x8 new cells (3 altwide patterns x 2 regimes + 1 utf8 pattern x 2 regimes; counted as 8), K179 x3 new cells. Census-changed rows the measured set cannot time: utf8 `asr-b-cyr` whole (K178), capability `email-local-nodup` whole (K178; capability has no match regime).
The census's "refusal movers" in the measured sets are all compiled and ANSWERED correctly (0 failing subjects) with the engine `vm` and the route stamp the adapter reads: `declined-nullable` for K179, `size-cap-retry` for K177 (finding (b) in section 5).

### 4.4 Ranked movers, pcrec-auto d6c5e71a5 groups (beyond 5 %, disjoint)

Faster (best first): `lka-verb` short x0.667; `lka-pos` short x0.669; `asr-nwb` match x0.873; `lka-pos` large x0.901; `lka-verb` large x0.916 -- all census-attributed (L2 x4, K178 x1).
Slower (worst first): `mod-unset` short x1.055 (program-identical, null); `ipv4-near-miss` large x1.053 (program-identical, null) -- **no attributed mover is slower**.
The other 679 cells are within 5 % or overlap: bounded 126/126, altwide 107/107, litrun 42/42, email 9/9, loglines 22/22, capability 136/137, syntax 240/246 inside the null.

### 4.5 The three multi-pin groups (not d6c5e71a5 -> 6a59f8296 effects)

**capability x nocaps (baseline cb32eda28, 138 cells, 77 identical / 61 changed; null p95 3.1 % / 3.8 %, max 15.5 % / 11.5 %).** 19 beyond 5 %: 18 faster, 1 slower; at a 15 % bar 9 faster, 0 slower. Every changed mover is attributed to the b152 census (cb32eda28 -> d6c5e71a5: `abi103-minw`, `abi104-112-reqrun`, `abi95-landmark`, `abi97-altnf`).
Best: `wild-logparse-syslogbase-expanded` large x0.068, `float-literal-bound` large x0.143, `wild-secrets-github-pat` short x0.778, `wild-secrets-aws-access-key-id` short x0.803 / large x0.841; the one slower: `wild-secrets-username-password-pair` large x1.102 (b152: abi95-landmark + reqrun; the nocaps landmark witness b152 listed as unmeasured is now measured: x1.102 slower, +10 %, the only nocaps slower cell).
**utf8 x auto (baseline 9ae59f5d4, 138 cells, 30 identical / 108 changed; null for the 15 identical cells: short median x1.0455 p95 11.3 % max 15.1 %, large x1.0208 p95 9.2 % max 18.7 %).** 53 beyond 5 %: 22 faster, 31 slower; at 15 %: 8 faster, 11 slower, 0 on a program-identical cell.
Slower beyond 15 %: `lit-cyr-run` large x2.004 (b149 `abi92-cover`), `asr-b-cyr` large x1.906 (abi92-cover), `ci-turkish-i` short x1.580 (abi92-cover), `alt-cyr-64` short x1.476 / large x1.231 (b152 `abi103-minw`+`abi104-112-reqrun`+`abi97-altnf`), `ci-strasse` large x1.323 (abi92-pair-lookahead + b152), `ci-moskva` large x1.173, `ci-sigma` short x1.195, `lit-offset-at-head` x1.195, `lit-offset-at-tail` x1.215, `ci-ascii-control` short x1.157 (abi92-cover + pair-lookahead).
Faster: `ci-e-acute` large x0.592, `ci-turkish-i` large x0.594, `lit-1ch-3b` x0.653, `qnt-counted-3b` short x0.655, `qnt-lazy-2b` x0.666, `lit-1ch-2b` x0.677. **This is the first utf8 timing after abi 92; the census does not predict direction, and the d6c5e71a5 -> 6a59f8296 census marks none of these cells.** An open question for pcrec, not a verdict (O-123 item).
**unusual x auto (baseline cb32eda28 2026-11-02, 27 cells, 2 identical / 25 changed).** 15 beyond 5 %: 5 faster, 10 slower; at 15 %: 2 faster, 3 slower (`co-luhn-pass` large x1.466, `co-luhn` large x1.337, `co-member-twin` short x0.683 faster); all b152-attributed (`abi103-minw`, `abi104-112-reqrun`). The 5 timed unusual cells with n = 1 common subject (the large regime) are single-subject reductions.

### 4.6 The sentinel drift (the window's own control, 15 short patterns, pcrec-auto caps)

| comparison | geomean ratio | range | patterns beyond 5 % |
|---|---|---|---|
| tonight close / tonight open (12:31Z / 06:03Z) | x0.9984 | x0.952-x1.027 | none |
| d6c5e71a5 close / open (11-24 12:32Z / 07:04Z) | x1.0064 | x0.989-x1.050 | `phone-list-nested-plus` x1.050 |
| 6a59f8296 open / d6c5e71a5 open | x0.9992 | x0.971-x1.067 | `phone-list-nested-plus` x1.067 |
| 6a59f8296 close / d6c5e71a5 close | x0.9912 | x0.960-x1.019 | none |

Records: tonight open `sentinel@0.1__pcrec_6a59f8296_auto-caps-simdna__ryzen7700x__20261209T060337Z` (load `loaded`, 1.24 -> 2.18, measured), close `..._20261209T123104Z` (1.66 -> 2.42); d6c5e71a5 open `..._d6c5e71a5_...__20261124T070459Z`, close `..._20261124T123242Z`. The drift over the window is under 1 % on the geomean (range inside +-5 %); the d6c5e71a5 pair (11-24) is the same size. The sentinel reads only the short regime, so the large-regime cross-window null is the program-identical population of section 4.2.

### 4.7 The sets that ran but carry no mover

email x pcrec-auto: 9 of 9 cells program-identical, x0.9994-x1.0039 median per regime, none beyond 5 %. loglines: 22 of 22 identical, x0.9970 / x1.0032, none. bounded, altwide, litrun: none (table 4.2). capability x pcrec-nocaps: 4.5.
**Skipped by the deadline (named): syntax x pcrec-nocaps and bounded x pcrec-nocaps** (07:12:40; 2840 s left against 3276 s / 3900 s needed plus the 900 s close reserve): the census marks changed cells on both (syntax `lka-pos`/`lka-verb`/`asr-nwb` nocaps signatures, bounded `cls-upto-65535` nocaps), so their nocaps arms of the changed cells are unmeasured.
