# lane b156prep report: RE-PIN THE WHOLE ROSTER to 8ebbb8813 (abi 115); also_pins 6a59f8296 (abi 114)

Plan row [B155]/[B156], inbox I-185. Branch `lane/b156prep`, worktree `worktrees/b156prep`, scratch
`/var/tmp/pcrecbench/b156prep/`.
- Everything ran under `nice -n 19 taskset -c 0-5` with `gnutimeout`, never more than two jobs at once.
- **Nothing was timed.** Every record is scratch tier and `synthetic`, in `/var/tmp/pcrecbench/b156prep/store`.
- Nothing of mine was left running on the box when the lane ended, well before 00:45.

## 0. Verdict

**WINDOW: GO at 8ebbb8813**, with `@6a59f8296` as the cross-pin BEFORE. Grounds:
- **Every run-list cell ran to the end.** I smoked 9 cells. All 9 records validate (`schema/validate.py
  --check-filename`, 9/9).
- **No new wrong answer.** Every non-good outcome is pre-existing (section 3):
  - syntax: the same 11 rows b154prep recorded;
  - capability: the same 5 rows as the pinned 6a59f8296 record (2026-12-09), row for row.
- **One adapter bug was found and fixed.** The scan-edge counter refused abi 115's twin bodies (section 1). Without
  the fix, 5 of the 9 run-list cells could not compile at all.
- **The default arms are a near-null pin.** In the run-list census, 507 of 512 compiled default rows are
  program-identical once the twin split is undone. The 5 that move are on capability: K182 and K185 (section 4).
- **The lever arms move as I-185 intends.** U3 3d-A, 3d-B and K185 change 58 of 372 compiled lever rows. All 46
  changed lookflip lever rows are window cells.
- Shim floor STAYS 16. `struct rx_info` is unchanged. No driver, shim or timed source changed.
- Targeted checks: 515 PASS / 1 FAIL on the first pass; the one FAIL (K182's +71 B) fixed and re-run 144/144 (section 5).

Notes for the window plan:
- **Use `pcrec-auto-lookprod` against `pcrec-auto` at the SAME pin, as I-185 says.** The lever arm's PROGRAM differs
  from its 6a59f8296 self on every lookflip end-* / grow-* / reach / layered row. A cross-pin read of a lever cell
  is therefore a program change, not noise.
- **The default `pcrec-auto` cells are cross-pin-null** on lookflip (30/30), sentinel (30/30), syntax (167/167
  compiled) and utf8 (145/145). On capability, the 5 rows in section 4 are not null.

## 1. Re-pin and the adapter change

**Configs.**
- `testees/pcrec/configs.toml`: `pin = "8ebbb8813"`, `also_pins = ["6a59f8296"]`.
- d6c5e71a5 is retired and refused by name. `check_b135_two_pin_window` now lists it among the retired pins.
- `tools/check_calls.py`'s K134 arm runs its old-pin child at 6a59f8296.
- Build: `testees/pcrec/pin.sh 8ebbb8813` produced `build/pcrec-8ebbb8813/build/{pcrec,pcrec-harness}`. That
  includes `pcrec-harness`, which the `compiler` axis needs.

**abi 114 -> 115: ONE step**, from pcrec's abi_changelog. This is [CHECKERS] U3 3d-C, the "one twin rule":
- An entry that another emitted entry calls is now written once, as `static <p>__<entry>`. These are `_search`,
  `_match`, `_match_caps`, `_next`, and the VM's `_in` entries.
- The exported entry becomes a one-line forwarder, and every internal call names the twin.
- No other abi step is in the span. pcrec's match_api.md §6¶18-19 (D207) now says abi marks the INTERFACE only; a
  program change is keyed on the build.

**Adapter fix 1 (required): `scan_edge_counts` (testees/pcrec/adapter.py, `SCAN_EDGE_TWIN_ENTRIES`).**
- The covariate attributes each `// [OPT-5] SCAN EDGE:` marker to the function it sits in. Anything unknown is
  refused rather than mis-attributed.
- At abi 115 the markers sit in `rx__match` / `rx__search`, the twin bodies.
- So the first smoke REFUSED these five cells on their first scan-edge artifact:
  - lookflip x lookprod and lookflip x lookprod-norevend;
  - syntax x auto and syntax x lookprod;
  - capability x auto.
- The fix reads `<p>__<entry>` as the entry it is the body of. A forwarder carries no marker, so the counts are
  unchanged. `__find` and `__retry` keep their [B142] rows, because they are not twins of an exported entry.
- After the fix all five cells ran.

**Adapter change 2: `RX_ENGINE_SEL` gains `declined-lookaround-dfa`** (match_api.md 6.3; D206; `--list-axes`
engine-route order 2).
- It means the lookaround DFA crossed its cells budget, or a DFA/size limit, and was DECLINED. The artifact is then
  the `-fno-long-lookaround-dfa` one, and this value OUTRANKS any fallback value that artifact would carry.
- It is declared in the closed set and added to `ENGINE_SEL_FALLBACK` (the bench's `not in (selected, forced)`
  bucket). It is NOT added to pcrec's own five (`ENGINE_SEL_OVERFLOW_FALLBACK`).
- No route implication is asserted, because the artifact's other stamps say what it is.
- No run-list artifact stamps it.
- The reporter renders it through the default suffix, "DFA fallback tripped". That is true here: a budget was
  crossed. The reporter is NOT bumped.

**Checked and unaffected by abi 115:**
- the shim: it dlsyms the exported entries, which are now forwarders. Every smoke answer matches.
- the emit-size port: pcrec's `--warn-emit-bytes=1` definition excludes the forwarder scaffold. All `emit-size`
  checks PASS at abi 115.
- the callout separate-TU binding: syntax `grp-callout` compiles and answers in both syntax cells.
- the abi-floor sabotage arms: PASS.
- program identity v2/v3: read EVERY abi-115 artifact as changed, as expected. That is scaffold; see the census
  fold in section 4.
- the RECORD fields `program_sha256` / `_v3` are untouched.

**Registries** (headers chained, bodies verbatim; `check_list_*_registry` PASS):

| registry | old -> new | what moved |
|---|---|---|
| axes MAIN | 183 -> **185** rows, 50 axes | `engine-route` +`declined-lookaround-dfa`; `fallback` +order 3 `decline-product`; both renumbered |
| limits | 82 -> **83** | `PCREC_MAX_LOOKAROUND_DFA_CELLS` 16384, a selection knee, raise-only flag `--max-lookaround-dfa-cells` |
| definitions | 75 | BYTE-IDENTICAL |
| schema | unchanged | BYTE-IDENTICAL |

**Catalogue** 3.24 -> **3.25** (the `[[pin_order]]` append). The 131 sidecars this bump stales are NOT regenerated:
they live in reports/, which the brief put off-limits. They are OWED (section 7). `make check-interpret` reads
174 passed / 131 failed, and every failure is that section-3 sidecar re-render.

## 2. Smoke scope

The cells were run by `docs/dev/lanes/b156prep_smoke.sh` and `b156prep_cells.sh`. Every cell ran
`python3 -m pcrecbench run --tier scratch --trials 1 --iters 1 --force-unquiet --synthetic --machine-id
ryzen7700x`. Each cell is a WHOLE set; the patterns the brief named are inside these cells.

## 3. Smoke results

Status is `inconclusive-load` on every record, which is honest on an unquiet box.

| cell | compile rows | match rows | non-good outcomes |
|---|---|---|---|
| lookflip@0.1 x pcrec-auto | 30 | 855 / 855 good | none |
| lookflip@0.1 x pcrec-auto-lookprod | 30 | 855 / 855 | none |
| lookflip@0.1 x pcrec-auto-lookprod-norevend | 30 | 855 / 855 | none |
| syntax@0.2 x pcrec-auto | 190 | 7,423 / 7,434 | the 11 pre-existing (below) |
| syntax@0.2 x pcrec-auto-lookprod | 190 | 7,423 / 7,434 | the same 11 |
| utf8@0.1 x pcrec-auto-utf8 | 147 | 6,860 / 6,860 | none |
| utf8@0.1 x pcrec-auto-lookprod-utf8 | 147 | 6,860 / 6,860 | none |
| sentinel@0.1 x pcrec-auto | 30 | 1,125 / 1,125 | none |
| capability@0.4 x pcrec-auto | 141 | 6,575 / 6,580 | 5 pre-existing (below) |

**The syntax 11** are exactly b154prep's list at 6a59f8296:
- `asr-k-uc` f-kv: wrong-span;
- `rec-r-uc` f-parens: did-not-match;
- 9 FRAMES give-ups: rec-1 / rec-name / rec-r-uc x t-64k / t-256k / t-1m.

**The capability 5** match the pinned record
`capability@0.4__pcrec_6a59f8296_auto-caps-simdna__ryzen7700x__20261209T070737Z` row for row:
- `date-nested-plus` t-hyb-datepath-16k: gave-up;
- `dup-param-detect` t-qs-1m and t-qs-nearmiss-256k: gave-up;
- `email-nested-plus` t-evil-match-60k and t-evil-nearmiss-16k: did-not-match.

**Routes for the named run-list patterns.**

| pattern | default `pcrec-auto` / `-utf8` | lever (`lookprod` / `lookprod-utf8`) |
|---|---|---|
| syntax lka-neg | vm / unanchored (plain); vm / rev-end (whole) | dfa / unanchored (plain); dfa / cover (whole) |
| syntax lka-pos | vm / unanchored; vm / rev-end | dfa / unanchored; dfa / empty (whole; never-match) |
| syntax lka-nonatomic | vm / unanchored; vm / rev-end | dfa / cover; dfa / rev-end |
| syntax lkb-neg | vm / unanchored; vm / rev-end | dfa / unanchored; dfa / rev-end |
| utf8 asr-lb-varwidth | vm | dfa / unanchored; dfa / rev-end |
| utf8 asr-lb-neg | vm | dfa / unanchored; dfa / rev-end |

`engine_sel` is `selected` on all of them. On lookflip:
- the lever moves all 14 members to the DFA: 8 rev-end and 6 unanchored on the plain form;
- `-norevend` reads all 14 as unanchored;
- default `pcrec-auto` reads all 14 as VM, 10 of them `declined-nullable-default`.

These are the same routes as b154prep.

## 4. Census for the run-list cells

Source: `docs/dev/measurements/probe_b156prep_census.py` and its archive `2026-12-12-b156prep-census.tsv`.
- **Scope:** every pattern of the five run-list sets x {plain, whole} x the run-list testees, emitted at both pins
  with the adapter's argv. A lever testee's old side is 6a59f8296's own `pcrec-harness`.
- **Identity:** v3 after a census-side **t115 fold**, which undoes abi 115's twin split on the new text. The fold:
  - drops the twins' one-line forward declarations;
  - drops each exported forwarder whose body is exactly `return <p>__X(...);`;
  - drops the `static` line heading a twin definition or a two-line twin declaration;
  - renames `<p>__X(` back to `<p>_X(`.

  Without the fold, every row reads changed.

**946 rows: 821 identical / 63 changed / 62 refused-both / 0 refusal movers.**

| cell | identical | changed | refused-both |
|---|---|---|---|
| lookflip x pcrec-auto | 30 | 0 | 0 |
| lookflip x pcrec-auto-lookprod | 7 | **23** | 0 |
| lookflip x pcrec-auto-lookprod-norevend | 7 | **23** | 0 |
| syntax x pcrec-auto | 167 | 0 | 23 |
| syntax x pcrec-auto-lookprod | 163 | **4** (lkb-pos, lkb-neg x 2 forms) | 23 |
| utf8 x pcrec-auto-utf8 | 145 | 0 | 7 |
| utf8 x pcrec-auto-lookprod-utf8 | 137 | **8** (asr-lb-fixed / -varwidth / -neg / -class x 2 forms) | 7 |
| sentinel x pcrec-auto | 30 | 0 | 0 |
| capability x pcrec-auto | 135 | **5** | 2 |

The syntax lever patterns the brief named, lka-neg / lka-pos / lka-nonatomic, are IDENTICAL across pins. lkb-neg is
changed.

**Attribution** (each row diffed after the fold; pcrec commits found by `git log -S` / `--grep`, read-only):

| changed rows | cause | witness of the text change |
|---|---|---|
| capability hex8-bounded (whole), wild-logparse-base10num-grok, -noatomic (plain) | **K185** (a2b7160e1, the seeded scan-edge entry) | `if (rx_*_is_stop(s) && !rx_*_is_dead(s)) goto ..._scan_edge` loses the `!is_dead` clause; -40 B emit |
| capability wild-secrets-github-pat, negation-scope-lookbehind-var (plain) | **K182** (b6f5bf43c, a WRONG-ANSWER fix: offset-set/run-pinned rows reseed only where the skip moved) | `if (cand != scan_position) { ... }` around the re-seed; +71 B |
| 58 lever rows (lookflip 46, syntax 4, utf8 8) | U3 3d-A one priming walk, 3d-B primed reseed / restart machinery, K185 | 21 rows move `RX_DFA_PREFILTER` -> `handoff` (memchr / byte-class / none / *-bounded before). This is match_api.md's new "except on a primed machine" clause: the handoff at K < 0 under the lever only |

- No other RX_* stamp moved on any row, and no macro appeared or vanished.
- Every changed row is attributed. None of the step attributions is an abi event, which is consistent with D207.

## 5. Checks run (the full `make check` was NOT run)

- **Targeted selfcheck slice** (`docs/dev/lanes/b156prep_checks.py`, the same 37 functions as b154prep):
  - First pass: **515 PASS / 1 FAIL**.
  - The failure was the ledger row `capability wild-secrets-github-pat under auto`: emit_bytes 42,399 against a
    want of 42,328. That is K182's +71 B.
  - Fixed with `B156_RESID` (tools/selfcheck.py, applied in `_b152_moved`). `check_mechanism_stamps` was then
    re-run: **144/144 PASS**.
  - The slice includes the registries (3/3 archived copy == pin), the emit-size port at abi 115, the abi floor,
    deny-flag controls, the encoding/compiler axis id freeze (`check_encoding_axis`), `check_b154_stamps` (the
    lever identity control at the new pin) and `check_b135_two_pin_window` (re-aimed).
- `make check-schema`: 12 accepted / 104 sabotages rejected / 0 wrong.
- `make check-interpret`: 174 passed / **131 FAILED**. All 131 are the stale sidecars from the catalogue bump; they
  are OWED.
- `tools/check_calls.py` (K134 arm re-aimed): NOT run. It belongs to `make check-unusual`.

## 6. Findings for pcrec (for the outbox; none blocks the window)

1. **abi 115 broke a consumer that reads function NAMES in the emitted text.** This is the bench's scan-edge
   attribution. D207 says abi marks the interface, and the twin rule did bump it, so this is not a pcrec defect.
   pcrec may still want to know that a `<p>__<entry>` body name is now read by a consumer.
2. **K182 is a wrong-answer fix that reached two bench patterns** (github-pat, negation-scope-lookbehind-var on
   capability). Their smoke answers match the oracle at both pins on this set's subjects. The bench has no witness of
   the wrong answer K182 fixed.

## 7. Charter vs committed

| brief item | status |
|---|---|
| 1. pin.sh 8ebbb8813, build incl. pcrec-harness | DONE (`build/pcrec-8ebbb8813`) |
| 2. configs/adapter so every testee describes; smoke the 9 run-list cells, answers == oracle | DONE (section 3; adapter: scan-edge twin fix + `declined-lookaround-dfa`) |
| 3. registries re-archived; catalogue `[[pin_order]]`; targeted stamp/deny checks | DONE (185/50 · 83 · 75 · schema; 3.25; 515/1 then 144/144 after the fix) |
| 4. program census vs 6a59f8296 on the run-list sets | DONE (section 4; 946 rows, 0 unattributed) |
| testees/pcrec "Re-pin at 8ebbb8813", root/tools/lanes/measurements CLAUDE.md | DONE |
| this report | DONE |

**OWED** (owner: the manager, unless noted):
- **The 131 interpretation sidecars, regenerated for catalogue 3.25.** They live in reports/, which was outside the
  lane's brief. Trigger: before the next `make check`, or at the window close (the [B41] regen).
- **The full-roster compile census at 8ebbb8813** (every set x every pinned flag signature, as b154prep's). Trigger:
  after the window.
  - The t115 fold in `probe_b156prep_census.py` is census-side only.
  - If the fold should live in `tools/program_identity.py` as a v4 normalization, that is a design decision for the
    manager.
- **The full `make check`**, including `make check-unusual` (`tools/check_calls.py`'s re-aimed K134 arm) and the
  ~20-minute check-harness. Trigger: after the window, on the box queue.
- **The window itself** (I-185 items 1-3): not this lane's.
- Not done: no plan.md / dev_journal.md edit (the manager's), no outbox item (findings in section 6).
