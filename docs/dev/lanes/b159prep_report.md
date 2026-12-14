# b159prep report (2026-12-14, inbox I-188)

[B159]: the next window carries every changed lookaround pattern. Compile-only analysis, no timing, nothing written to
store/ or reports/. The analysis lane was blocked on writing files; lane b159doc committed its outputs.

Committed artifacts:

- `docs/dev/measurements/probe_b159prep_bootharms.py` (0250b826): parameters `OUT [JOBS] [PIN] [MODE]`. `MODE=lever`
  runs the pins up to 8ebbb8813: twin = `pcrec`, moved = `pcrec-harness --harness=product`, plus a control arm of
  lever + `-fno-long-lookaround-dfa`. `MODE=flag` is for the post-flip pin: twin = `pcrec -fno-long-lookaround-dfa`,
  moved = plain `pcrec`. It compares v3 identity across every pattern of every bench set, in both forms, and covers
  `norevend` on lookflip and `-e utf8` on utf8.
- `docs/dev/measurements/2026-12-14-b159prep-bootharms.tsv`: the probe output (862 lines, md5
  687cb75d3a9e18805659f5fbcd0a6c10 of the un-headed body, verified), archived with a source header.
- `docs/dev/measurements/2026-12-14-b159prep-eaz.txt` and `probe_b159prep_eaz.py`: the end-alt-z-lb arm programs.
- `docs/dev/lanes/b159_chain.sh` and `b159win_wrap.sh`: the draft window chain and wrapper, NOT run.

## 1. Both-arms population at 8ebbb8813

**Results**

- Compiled 860 jobs under `nice -n 19`: 419 patterns, both forms, plus the lookflip `norevend` variant. I used all
  patterns, not just those with lookaround text, so the compare is the selection.
- 24 patterns differ between the lever and the twin, in both forms (and the `norevend` variant on lookflip). This is
  exactly pcrec's 24-row list, with no disagreement in either direction on the pattern list.
- The control arm (lever + `-fno-long-lookaround-dfa`) equals the twin on every differing row.
- No pattern in capability, altwide, bounded, email-specimen, litrun, loglines, sentinel, subst or unusual differs.

| set | differing patterns |
|---|---|
| lookflip (14) | end-ab-lb-dollar, end-ab-nlb-dollar, end-alt-z-lb, end-empty-alt-dash, end-empty-alt-w, end-lb-c-z, end-nlb-c-z, end-nlb-nl-c-dollar, grow-lb-a300, grow-lb-ab64, grow-lb-alnum36, grow-nlb-x300, layered-k4, reach-dense (all but `floor`) |
| syntax (6) | lka-neg, lka-nonatomic, lka-pos, lka-verb, lkb-neg, lkb-pos |
| utf8 (4) | asr-lb-class, asr-lb-fixed, asr-lb-neg, asr-lb-varwidth |

**Differences from pcrec's report**

- My lookaround-text detector missed `lka-nonatomic`, whose text is `(?*a)`. Program identity found it, which is why
  selecting by program compare is the right method.
- Refusals agree for syntax (23 compiled-refused-both rows, pcrec's 11 plain + 12 whole) and utf8 (7, pcrec's 1 + 6).
  For the other sets pcrec lists 3 plain + 4 whole compile failures; I get 4 total (altwide `s-4096` and `w-2048`
  plain, capability `mojibake-curly-quote` both forms). I did not resolve this.
- Capability `wild-logparse-syslogbase-expanded` under `pcrec-nocaps` moved at b154. I compiled only the caps config,
  so that row is not covered.

## 2. The end-alt-z-lb interleave

**Measured at 8ebbb8813 and 6a59f8296 on this pattern** (full table in
`docs/dev/measurements/2026-12-14-b159prep-eaz.txt`)

| arm | program |
|---|---|
| twin (default) | VM, rev-end, 5ce03895 |
| twin + deny flag | identical to the twin |
| moved (lever) | DFA, rev-end, 05dcf530 |
| moved + `-fno-rev-end` | DFA, a2bba0e2 (e094616b at 6a59f8296) |
| deny + `-fno-rev-end` | VM, fb1b7715, which is NOT the lever's norevend program |

The two flags are independent and compile together. At the new pin the moved-norevend arm is `pcrec-auto-norevend`
(an existing testee). The twin arm is `pcrec-auto-nolookdfa`, a testee to be created. Never use deny + `-fno-rev-end`
for arm B.

**Mechanism: no harness change.**

- The chain runs repeated single-arm whole-set lookflip cells in palindromic order (A B C C B A), for 2 rounds by
  default. Each cell is its own pinned record, and the palindrome cancels a linear drift.
- A = `pcrec-auto-nolookdfa`, B = `pcrec-auto-norevend`, C = `pcrec-auto-lookprod-norevend@6a59f8296`.
- The harness has no pattern subset, so each cell is the whole set.
- Arm C is the old pin's own lever, so it needs the compiler axis and `--harness=product` to stay in that testee's
  config until the window is done. It also needs `6a59f8296` to remain an `also_pins` entry at the new pin. If it
  does not, the chain logs `ARM_C_DROPPED` and runs A and B only.

## 3. Run list

Walls come from the b156 `chain.log`. I scaled lookflip cells by 1.3 for the proposed @0.2 set, and every competitor
wall is my estimate.

| cell | est (min) |
|---|---|
| opening sentinel | 7 |
| interleave lookflip@0.2, 2 rounds of A B C C B A (arm walls 20 / 13 / 13) | 2 x (2x46 + 12) = 208 |
| lookflip pcrec-auto (moved plain) | 10 |
| syntax x {nolookdfa, pcrec-auto} | 41 + 41 |
| utf8 x {pcrec-auto-utf8, nolookdfa-utf8} | 35 + 36 |
| closing sentinel | 7 |

- With 2 min of overhead per cell, the core is about 2x9 + 208 + 12 + 86 + 77 = 401 min, about 6.7 h.
- Optional same-window competitors: lookflip x pcre2-jit 10, pcre2-interp 15, re2-default 5, vectorscan-block-som 5,
  rust-default 5; syntax x pcre2-jit 30; utf8 x pcre2-utf-jit 20. That is 90 min plus overhead, about 104 min.
- Core plus optional is about 505 min against the 660 min window. Note that a 2-round interleave takes 208 min of the
  core on its own, so a third round does not fit alongside the optional competitors.
- The chain (`docs/dev/lanes/b159_chain.sh`) carries the cell-skip logic from `b156win_chain.sh`: the deadline skip
  rule, `CELL_CAP` per cell, the `quiet` pre-flight, a closing sentinel; the wrapper `b159win_wrap.sh` has the
  `boxq_window` launch shape.

## 4. New cells (r232's shapes)

- Already in the bench: only `(?<=a{300})c+`, as lookflip `grow-lb-a300`, with the `grow-a299/300/301-c` subjects and
  `tp-grow-256k`.
- Not in any set: `x(?=y{300})`, `(?<=foo)`, `(?=abc)`, `(?<=ab)c+`, `(?<!ab)c+\d{4}`.
- Smallest engine-neutral route: bump `lookflip` to `@0.2`, the way altwide went 0.1 to 0.2, with 0.1 byte-identical.
  - Add the five patterns.
  - Add a y-run subject (299/300/301) for `x(?=y{300})`.
  - Add dense throughput subjects: `foo` or `abc` + 3 random bytes, tiled, for `(?<=foo)` and `(?=abc)`.
  - Add a 1 MB a-z/digit/space prose subject for `(?<!ab)c+\d{4}`, plus an `ab`/`c` run for `(?<=ab)c+`.
  - Derive the oracle expectations and re-pin the manifests and sidecar.
- This is a separate set lane and is OWED before the window (owner: manager; trigger: before the window is queued).
  The chain draft assumes it.

## 5. Plan only, not edited: what changes at the flip pin

- **`testees/pcrec/configs.toml`**
  - Add `pcrec-auto-nolookdfa` and `pcrec-auto-nolookdfa-utf8` (flags + `-fno-long-lookaround-dfa`).
  - Retire the `compiler = "pcrec-harness"` and `--harness=product` spelling from the three `pcrec-auto-lookprod*`
    testees. Keep `-norevend` until arm C is measured, since the new pin does not know `--harness`.
- **`testees/pcrec/adapter.py`**
  - The `effective_compiler` / `COMPILER_BINARIES` / `compiler` axis (~lines 4146-4191, composed at ~4789).
  - The `DENY_FLAGS` comment at ~1160, which says the flag is inert under default pcrec.
  - The `declined-lookaround-dfa` comment ("reached only under the lever").
- **`tools/selfcheck.py` `check_b154_stamps`**
  - Clause 2: the lever moves vm to dfa. It inverts to: default `pcrec-auto` is dfa, nolookdfa is vm.
  - Clause 3: default == harness + deny. It becomes: default differs from `-fno-long-lookaround-dfa`, and nolookdfa
    equals the old default.
  - Clause 4 (the compiler-axis refusals) goes unless arm C keeps the axis.
  - The `compiler_extra` branch at ~10596 changes with it.
- **Capability and utf8 rosters:** `bench/capability/gen_patterns.py` (the three `EXCLUDED_TESTEES` lookprod rows, and
  roster rows or excludes for the new testees) and `bench/utf8/gen_patterns.py` (the `pcrec-auto-lookprod-utf8` row,
  to become nolookdfa-utf8). Regenerate both `patterns.rxt` files, then run the roster-coverage check.
- **Docs and registries:** `testees/pcrec/CLAUDE.md`, the `list_*.tsv` re-archive, and a new `[[pin_order]]` entry in
  `catalogue/rules.toml`.

## 6. Charter checklist

| promise | status |
|---|---|
| Probe script, parameterised by pin and mode | committed, `0250b826` |
| Archived verbatim probe output | committed, `docs/dev/measurements/2026-12-14-b159prep-bootharms.tsv` (+ eaz files) |
| Population table and cross-check | section 1 |
| Interleave design | section 2 |
| Run list and total | section 3; `docs/dev/lanes/b159_chain.sh` committed as a draft, NOT run |
| `docs/dev/lanes/b159prep_report.md` | this file |
| lookflip@0.2 set bump (section 4) | OWED: set lane, owner manager, trigger before the window is queued |
