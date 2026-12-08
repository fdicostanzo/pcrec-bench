# lane b154prep report: RE-PIN THE WHOLE ROSTER to 6a59f8296 (abi 114); also_pins d6c5e71a5 (abi 112)

Plan row [B154], inbox I-181 plus its addendum. Branch `lane/b154prep`, worktree `worktrees/b154prep`, scratch
`/var/tmp/pcrecbench/b154prep/`.
- Everything ran under `nice -n 19 taskset -c 0-5`, with at most two concurrent jobs and `gnutimeout` on each.
- **Nothing was timed.** Every record written is scratch tier, under the lane's scratch store.

## 0. Verdict

**WINDOW: GO at 6a59f8296**, with `@d6c5e71a5` as the cross-pin BEFORE. Grounds:
- Every new testee wrote a record that the validator accepts. Every non-good outcome in those records is pre-existing
  and named in section 3.
- The census attributes every changed row (0 unattributed).
- The lever's identity control holds on every lookaround row (96/96).
- No closed-set value the sets produce is undeclared. The sweep found two new values, `RX_DFA_SCAN "empty"` and
  `RX_DFA_MATCH "nomatch"`; both were already declared.
- The shim floor stays 16. No driver, shim or timed byte moved: `git diff b215ec56` over shim.c, driver.c, `timed*`
  and subst_shim.c is empty.

Window-plan notes for the manager:
- **bench/lookflip@0.1** merged to master after this branch's base. It is NOT in the compile census. I smoked it
  instead (section 3): all three arms read 855/855, and the lever moves all 14 members vm -> dfa.
- **Three K177/K179 movers change compile OUTCOMES, not speeds.** At the new pin, auto/nocaps compile what
  d6c5e71a5 refused: altwide w-1024 / clsa-1024 / clsd-1024 / wb-512 plain, bounded cls-upto-65535 (both forms),
  and utf8 prp-l-anchored. A cross-pin report on altwide/bounded/utf8 gets new rows, not deltas.

## 1. Re-pin (charter item 1)

**Configs.**
- `configs.toml`: `pin = "6a59f8296"`, `also_pins = ["d6c5e71a5"]`.
- cb32eda28 is retired and refused by name (`check_b135_two_pin_window`).
- `tools/check_calls.py`'s K134 arm is re-aimed.

**abi 112 -> 114.**
- 113 [K175] touches `.rxt` compiles only. No bench pattern compiles from a `.rxt`; 0 census rows.
- 114 K178: a never-match pattern ships `RX_DFA_SCAN "empty"` / `RX_DFA_MATCH "nomatch"` and moves vm -> dfa.
  40 rows: syntax `asr-nwb` whole, capability `email-local-nodup` whole, utf8 `asr-b-cyr` whole.
- `struct rx_info` is unchanged and the shim floor stays 16.

**Registries.**
- axes MAIN 181 -> 183 rows, 50 axes (no new axis):
  - `seed` gains `primed`;
  - `ctx-node` gains `product` (deny bit 58, `-fno-long-lookaround-dfa`);
  - `fallback` loses `forcing` and gains `decline-dfa-size` (K177), renumbered.
- limits, definitions and schema are BYTE-IDENTICAL; only their headers were re-chained.

**Adapter.** The size-cap-retry consistency rule (`_check_agreement`) gains the K177 arm, `vm_arm_k177`:
- `engine vm`, `RX_VM_PREFILTER "none"`, no language pair;
- NO `RX_VM_PREFILTER_WHY`;
- `RX_ENGINE_WHY` starting "dfa over the emitted-size cap".

  Without this arm, every K177 artifact raised an AdapterError. `RX_ENGINE_WHY` is read from the driver's `info`
  pairs, never from `engine_metadata`, because it is an unindexed diagnostic.

**Catalogue.** 3.24 (`[[pin_order]]` + `6a59f8296`). All 131 sidecars were regenerated; only the catalogue line
moved.

## 2. New testees and the compiler axis (charter item 2)

The U3 lever lives only in the pin build's test binary `pcrec-harness`, so the adapter gains a `compiler` key
(`effective_compiler`, `COMPILER_BINARIES`).
- **Absent** means `pcrec`, byte for byte. `check_encoding_axis` freezes every pre-existing id; PASS.
- **`compiler = "pcrec-harness"`** requires exactly one `--harness=WORD`. Its token `harness-<WORD>` composes LAST in
  `config_extra`.
- Four misuses are refused BY NAME, with the shipped shape as the control (`check_b154_stamps`):
  - unknown compiler;
  - bare `--harness`;
  - lever without the key;
  - key without a lever.

| config | derived testee_id |
|---|---|
| `pcrec-auto-lookprod` | `pcrec_6a59f8296_auto-caps-simdna_harness-product` |
| `pcrec-auto-lookprod-norevend` | `pcrec_6a59f8296_auto-caps-simdna_norevend-harness-product` |
| `pcrec-auto-lookprod-utf8` | `pcrec_6a59f8296_auto-caps-simdna_utf8-harness-product` |

All three are EXCLUDED from bench/capability's roster: they are a lever, not a product config
(`check_capability_roster_coverage` PASS).

**Finding, fixed here:** bench/utf8's roster is keyed by config name, so `-utf8` read 73 of 79 patterns
`unsupported-by-declaration`. Among them were the `asr-lb-*` members it exists for. I added an
`EXT_BENCH_ROSTER` row with `pcrec-auto-utf8`'s tokens verbatim (the lever changes routing, not accepted syntax) and
regenerated `patterns.rxt` (`--check` clean). This is the same gap class as [B120] and [B136]: bench/utf8 still has
no automated roster-coverage gate.

## 3. Scratch smoke (charter item 6)

`run --tier scratch --trials 1 --iters 1 --force-unquiet --machine-id ryzen7700x`, store
`/var/tmp/pcrecbench/b154prep/store`. Every run exited 0 and every record validates
(`schema/validate.py --check-filename`, 7/7). Status is `inconclusive-load`, which is honest on a busy box.

| cell | compile | match | non-good outcomes |
|---|---|---|---|
| syntax@0.2 x lookprod | 167 / 23 refused | 7,423 / 7,434 | 23 refusals, asr-k-uc f-kv wrong-span, rec-r-uc f-parens did-not-match, 9 FRAMES gave-up (rec-1 / rec-name / rec-r-uc x t-64k/256k/1m) |
| syntax@0.2 x lookprod-norevend | identical | identical | identical |
| utf8@0.1 x lookprod-utf8 | 140 / 5 unsupported / 2 refused | 6,860 / 6,860 | 5 `-ucp` declarations, prp-ingreek x2 (unimplemented property); asr-lb-fixed/-varwidth/-neg/-class read dfa / rev-end |
| lookflip@0.1 x pcrec-auto | 30 | 855 / 855 | none; every member vm |
| lookflip@0.1 x lookprod | 30 | 855 / 855 | none; all 14 members dfa (8 end-* rev-end, 6 unanchored) |
| lookflip@0.1 x lookprod-norevend | 30 | 855 / 855 | none; all 14 dfa / unanchored |

The syntax non-good outcomes are the same list b152prep recorded at d6c5e71a5 under pcrec-auto, so the lever
introduces no regression. utf8 prp-l-anchored now COMPILES; that is K177, not the lever.

## 4. The non-timed control (charter item 3)

Lever + `-fno-long-lookaround-dfa` against default `pcrec`, byte for byte, over the census population (auto and
nocaps signatures x 2 forms):
- **577/577 compiled rows identical; 53 refused-both.**
- **On the lookaround population: 96/96 identical.**
- The lever alone moves 34 rows, all of them lookaround. It moves 0 of 481 lookaround-free compiled rows.
- `check_b154_stamps` repeats the identity on a raw witness (57,118 B), with the lever arm as the control.

## 5. Mover table (charter item 4)

Source: `docs/dev/measurements/2026-12-08-b154prep-movers.txt` (plain form; bytes = emit:code, pcrec's own
`--warn-emit-bytes=1`). `deny == def` byte-identical on every row.

| pattern | default | lever | lever + norevend | bytes def -> lev |
|---|---|---|---|---|
| syntax lka-neg `item(?! done)` | vm | dfa / unanchored / end-minus-width | dfa / unanchored | 26,828 -> 23,398 |
| syntax lka-pos `item(?= done)` | vm | dfa / unanchored / end-minus-width | dfa / unanchored | 27,421 -> 23,201 |
| syntax lka-nonatomic | vm | dfa / cover / attempt-start | dfa / cover | 26,362 -> 16,751 |
| syntax lkb-neg | vm | dfa / unanchored / end-minus-width | dfa / unanchored | 28,226 -> 23,644 |
| utf8 asr-lb-varwidth | vm | dfa / unanchored / end-minus-width | dfa / unanchored | 29,585 -> 23,658 |
| utf8 asr-lb-neg | vm | dfa / unanchored / end-minus-width | dfa / unanchored | 30,821 -> 23,244 |
| the 8 rev-end movers (`(?<=ab)c*\z` ... `\w{1,2}(?:(?=)\|)$`) | vm | dfa / rev-end / reverse-pass | dfa / unanchored | 22.6-28.4 KB -> 18.9-28.0 KB |
| `(?<=(?s).{R})x`, R = 16/32/64 | vm | dfa / end-minus-width | dfa | 27,345 -> 22,949 / 23,561 / 24,853 |
| `(?<!x{300})c+` | vm | dfa / reverse-pass | dfa | 28,411 -> **129,947** |
| `(?<=a{300})c+` | vm | dfa / reverse-pass | dfa | 28,375 -> **74,634** |
| 36-char literal lookbehind | vm | dfa / end-minus-width | dfa | 26,447 -> **49,829** |
| `(?<=ab{64})b*` | vm | dfa / reverse-pass | dfa | 24,924 -> **144,100** |
| layered k=4 | vm | dfa / reverse-pass | dfa | 45,706 -> 74,833 |

- The largest R <= 64 the lever admits is 64.
- The growers grow in emit bytes, but their CODE bytes stay at 15-25 KB: the growth is tables.

**The census lever arm across the sets (34 MOVED rows):**
- syntax lka-pos / -neg / -nonatomic / -verb and lkb-pos / -neg, auto and nocaps x 2 forms;
- utf8 asr-lb-fixed / -varwidth / -neg / -class, auto-utf8 x 2 forms;
- capability wild-logparse-syslogbase-expanded, nocaps only:
  - plain moves to vm `size-cap-retry`: the lever's DFA is 1,077,807 B, over the cap, so K177 declines it;
  - whole moves to dfa rev-end.

**Declines: lookaround patterns that stay VM under the lever, with the lever's own `RX_ENGINE_WHY`.**

| pattern | auto | nocaps |
|---|---|---|
| capability email-local-nodup (plain) | `(?!...)` at offset 1 | same |
| capability negation-scope-lookbehind-var | `(?<!...)` at offset 0 | same (whole: offset 3) |
| capability pwd-strength-chain | `(?=...)` at offset 1 | same (whole: offset 4) |
| capability nested-comment-rec | capture group at 0 | `(?1)` at 29 / 32 |
| capability quoted-delim-match | capture group at 0 | `(?!...)` at 9 / 12 |
| capability wild-logparse-base10num-grok | `(?>...)` at 13 | same (whole: 16) |
| capability wild-logparse-quotedstring-grok | `(?>...)` at 0 | same (whole: 3) |
| capability wild-logparse-syslogbase-expanded | capture group at 0 | MOVES (above) |
| subst 7-url-tld-fix | capture group at 0 | `(?!...)` at 106 / 109 |
| unusual cscan, cscan-onig | capture group at 169 | `(?&name)` at 178 / 181 |

Every nocaps `(?!...)`, `(?=...)` or `(?<!...)` decline is a lookaround whose body the lever does not take. Those
bodies are not capture-free, assertion-free or cut-free per the `ctx-node` `product` row; the patterns are
email-local-nodup, negation-scope-lookbehind-var, pwd-strength-chain, quoted-delim-match and 7-url-tld-fix. Patterns
that were already DFA by default (currency-lookbehind-fixed, float-literal-bound, utf8-lead-no-cont, the
`*-noatomic` pair) are "same".

## 6. Census (charter item 5)

Source: `docs/dev/measurements/2026-12-08-b154prep-census.txt` (+ `.tsv`). It covers every bench pattern at its
branch-base set version (lookflip not included) x every pinned pcrec flag signature (the harness configs excluded) x
{plain, whole}, with `-fcomments`, old pin vs new.

**20,848 rows.** v2 and v3 agree on every row:

| class | rows |
|---|---|
| identical | 19,352 |
| changed | 114 |
| refused-both | 1,293 |
| refusal movers (all old-refused -> compiled) | 89 |

229 changed or moved rows, **0 unattributed**:

| cause | rows | sets (changed cells) |
|---|---|---|
| abi 114 K178 never-match | 40 | capability 28, syntax 30, utf8 6 |
| K177 DFA-size decline (NOT an abi step) | 55 | altwide 24, utf8 6 |
| K179 NFA-cap decline (NOT an abi step) | 34 | bounded 28 |
| [REQ-LOOKAROUND] L2 (NOT an abi step) | 74 + 26 stamp-only | syntax 44 + 24 |

**134 of 508 (set, testee) cells changed.** The full list is in the archive's CELLS block. Changes per set:
- altwide: K177 on every auto/nocaps signature except bigcap and the nolitrun pair;
- bounded: K179 on every auto/nocaps signature;
- capability, syntax and utf8: K178 / L2;
- email, loglines, litrun, sentinel, subst, unusual: **0 changed cells**.

The forced-VM and forced-DFA signatures move nowhere.

## 7. Findings for pcrec (for the outbox; none blocks the window)

1. **pcrec's abi_changelog says "every other default artifact moves only in the abi number". The census contradicts
   it.** Three non-abi merges move real programs:
   - K177 (37f47e4aa), 55 rows;
   - K179 (23b104038), 34 rows, which turn 89 refusals into compiles;
   - [REQ-LOOKAROUND] L2 (9bbe34428), 100 rows.
2. **K177's artifact does not fit match_api.md 6.3's size-cap-retry table as written.** It reads `vm` /
   prefilter `none` with NO `RX_VM_PREFILTER_WHY`, which neither the [LIM-1] rung nor the [PF-DROP] rung allows.
   The adapter now accepts it as a third arm, keyed on `RX_ENGINE_WHY`. Ask pcrec to state the arm in the table.
3. K179's whole-subject form and plain form share the `declined-nullable` route. The forced-DFA route still refuses
   with the old NFA-cap text, so a `pcrec-dfa` reader sees no change.
4. The lever's growers (sections 5 and 6) reach 74-144 KB emit with flat code bytes; this is the table cost. On
   nocaps the lever pushes wild-logparse-syslogbase-expanded's plain DFA over the 1 MB cap (K177 rescues it to the
   VM).

## 8. Checks run (the full `make check` was NOT run)

- **Targeted selfcheck slice** (`docs/dev/lanes/b154prep_checks.py`, 37 functions):
  - First pass: 499 PASS / 7 FAIL.
  - All 7 were fixed and the failing functions re-run: 188 + 12 + 22 PASS, 0 FAIL.
  - The failures, all fixed:
    - K177/K179 reads of `RX_ENGINE_WHY` from `engine_metadata` instead of the diagnostic (adapter + two checks);
    - a worktree-relative build path in `check_b154_stamps`;
    - four CLI arms that needed subject trees I had not generated.
- `make check-schema`: 12 accepted / 104 sabotages rejected for the right rule / 0 wrong.
- `make check-interpret`: 305 passed / 0 FAILED, after the sidecar regeneration.
- `bench/capability/gen_patterns.py --check` and `bench/utf8/gen_patterns.py --check`: clean.
- **[B133] isolation proof, object-level: NOT RUN TO COMPLETION.** The archived
  `2026-10-09-b133-isolation-proof.py` copies only `driver.c` + `timed.*` into its base tree. Since [B140] the pcrec
  driver includes `timed_subst.h`, so the base build fails. This is pre-existing bit-rot of the archived probe; I did
  not edit it. The claim it would prove holds by construction here: this lane changed no driver/shim/timed source
  (empty diff, section 0).

## 9. Charter vs committed

| charter item | committed |
|---|---|
| re-pin 6a59f8296, also_pins d6c5e71a5, cb32eda28 retired | yes (c792d1d9) |
| three lookprod testees, compiler key composes last, existing ids unchanged | yes; `check_encoding_axis` PASS |
| non-timed control, count reported | 96/96 lookaround, 577/577 overall |
| mover table: RX_ENGINE / _SEL / RX_DFA_SCAN / emit bytes, every decline named | yes (section 5, movers.txt) |
| census: compile-only, v3 + stamps, changed cells listed, attributed by step | yes; 0 unattributed; K177/K179/L2 named as non-abi |
| one scratch run per new testee | yes (+ lookflip x 3) |
| targeted selfcheck slice + `make check-schema` | yes (+ check-interpret) |
| catalogue `[[pin_order]]` | 3.24 |
| CLAUDE.md files | root, testees/pcrec ("Re-pin at 6a59f8296"), tools, docs/dev/lanes, docs/dev/measurements |
| this report | yes |

## 10. OWED

- [B133] timing step 2 (`scripts/instrument_ab.sh` against the previous re-pin's driver) on a quiet box: the
  manager's window. Also the repair of the archived object-level proof script (it predates `timed_subst.h`).
- A compile census of bench/lookflip@0.1 (merged after this branch's base). The smoke covers its answers and routes.
- A roster-coverage gate for bench/utf8, so the next new `-utf8` testee cannot ship without a row.
- The full `make check`.
