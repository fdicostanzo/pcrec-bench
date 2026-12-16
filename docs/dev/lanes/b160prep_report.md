# b160prep report -- [B160] STEP 1 (inbox I-192, [UTF8-RATE]), 2026-12-16

Lane b160prep, branch `lane/b160prep` (base 1b312d7a). Compile-only, nice'd, nothing timed, nothing written to `store/` or
`reports/`, ~/pcrec read-only. All processes finished at ~00:45 EST (deadline 06:45). The full `make check` was NOT run
(brief); the targeted slices below were.

## 1. The pin question (answer: NO re-pin needed)

- The tables are DATA read by pcrec's existing `--analysis` / `-I` options. Those landed on pcrec main long before our pin:
  `e0ee60181` "findb2 c2: CLI --analysis (fill-only), the -I lift, --list-analyses/--list-analysis" (the
  `RX_FINDINGS` stamp since abi 40). Our pin 9d90cb691 (abi 116) is 147 commits behind main d3746e4c4 and none of them is needed.
- MEASURED at `build/pcrec-9d90cb691/build/pcrec -p rx --features all -e utf8 -I <dir> --analysis NAME`:
  all six compile and stamp exactly the digests of pcrec's u8bench report: `u8g2s2 62bb169deaed6018`,
  `u8g2s10 1fdf3ef72891dd4a`, `u8g2s30 dfd200e9f5675d8f`, `u8g2s50 53c889ee228247ae`, `u8t1s10 6cc8df924eb30b8c`,
  `u8t0 1822fb973b95a4da`. No analysis under `-e utf8` stamps `byte-rate=none`; a `-e byte` compile of `u8g2s30` stamps
  `byte-rate=default:1822fb973b95a4da` (the name is ignored). The six files are byte-identical to
  `git show d3746e4c4:docs/dev/lanes/u8bench_evidence/analyses/<name>.rxt` (checked by `tools/check_b160.py`).
- Nothing else moved: this is not a pin change, no registry re-archive, shim floor untouched.

## 2. The adapter axis (built)

`analysis = "<name>"` per config (utf8 only). Design as chartered:
- `testees/pcrec/analyses/` holds the six committed copies + `MANIFEST.tsv` (name, sha256, bytes, stamp digest, pcrec source
  path, source commit d3746e4c4) + CLAUDE.md. The .rxt files are NOT edited (so their sha256 equals pcrec's source); the
  provenance header lives in MANIFEST.tsv/CLAUDE.md. Nothing is read from ~/pcrec at run time.
- `adapter.py`: `analyses_manifest`, `verify_analysis` (sha256+size vs MANIFEST before every config resolution; a tampered copy
  is refused BY NAME), `config_analysis` (key -> `--analysis NAME` appended to the effective flags, so the existing [B115]
  `an-NAME` id token, `build_flags` and the `findings` engine_metadata stamp follow ONE path; REFUSED by name on a `-e byte`
  config, on a config that also spells `--analysis`/`-I`/`--lib-path`, on a name not in the manifest), `analysis_dir_args`
  (`-I <testees/pcrec/analyses>` as a FIXED PROTOCOL TOKEN on both phase-1 argv shapes: not in `cfg["flags"]`, absent from
  testee_id/build_flags, so a checkout path never enters a record).
- Testees (18, `configs.toml`, derived ids by the composition rule `..._utf8-an-<name>`): `pcrec-{auto,nocaps,vm}-utf8-<table>`
  for `<table>` in `u8g2s2 u8g2s10 u8g2s30 u8g2s50 u8t1s10 u8t0`. The utf8 pcrec configs that exist: `pcrec-{auto,nocaps,vm,vm-in}-utf8`,
  `pcrec-auto-{nohybreseed,clang,clang-nohybreseed,nolookdfa}-utf8`, `pcrec-auto-utf8-noreqhandoff`, `pcrec-auto-lookprod-utf8`
  (retired at this pin); I built table twins for the three distinct compiles only (`vm-in` is compile-identical to `vm`; the
  deny/clang siblings are other experiments). Roster rows: `bench/utf8/gen_patterns.py` (token set = `pcrec-auto-utf8`'s, patterns.rxt
  regenerated, `--check` green) and `bench/capability/gen_patterns.py` `EXCLUDED_TESTEES` (`check_capability_roster_coverage` PASS).
- `tools/check_b160.py` (wired into `selfcheck.py` main as `check_b160_analysis_tables`): 4 checks, run 4 ok / 0 bad:
  (1) 6 tables match MANIFEST, tamper control refused; (2) byte-identical to pcrec d3746e4c4 source; (3) identity: 18 configs carry `an-<name>`, no
  other config does, byte / double-spelled / unknown refused BY NAME; (4) the stamp BY VALUE through a real compile+load per table
  (`findings == byte-rate=<name>:<manifest digest>`), control `pcrec-auto-utf8` keeps `byte-rate=none`.
- Collateral edits: the [B115] "every pinned config's analysis_extra is None" arm exempts the 18; `check_encoding_axis`'s frozen
  composition arm gained the analysis branch (`utf8` then `an-<name>`): `check_encoding_axis` 0 FAIL, `check_capability_roster_coverage`
  PASS, `check_b115_tune_analysis_axis` PASS.

## 3. The compile-only census (docs/dev/measurements/2026-12-16-b160prep-census.{txt,tsv.gz})

Population: every pattern of all 12 bench sets (420) x {plain, whole} x {auto, nocaps, vm} = 2,520 cells, each compiled `-e utf8`
under 7 arms (none, u8t0, u8g2s2, u8g2s10, u8g2s30, u8g2s50, u8t1s10): 17,640 compiles. (pcrec's u8census used pcrec's corpus
+ pcrec-bench's patterns; "the bench's ASCII sets" here is all 12 sets. 840 plain/whole cells per config; 804 compile under auto/nocaps, 797 under vm.)
Per cell: outcome, pcrec's size pair, engine/sel, req_byte/req_run/req_why/req_handoff, dfa_prefilter(+offsets), vm_prefilter, vm_start_scan,
memchr literals, FINDINGS, program identity v3, a "resid" v3 (scan stamp lines removed, memchr literals masked) and a hash of every other stamp.

Mover = the cell differs from the NO-analysis arm in a scan choice, or beyond it. Auto config (nocaps within 1 cell everywhere):

| arm vs none | movers of 804 | byte/run/offset VALUE only | structural (a pre-check/prefilter/start kind moved) |
|---|---|---|---|
| u8t0   | 192 (23.9 %) | 151 | 37 |
| u8g2s2 | 208 | 169 | 36 |
| u8g2s10| 212 | 174 | 35 |
| u8g2s30| 216 (26.9 %) | 181 | 35 |
| u8g2s50| 216 | 179 | 37 |
| u8t1s10| 229 | 187 | 39 |

forced VM (797): 185 / 205 / 211 / 217 / 217 / 227 movers, all but 2 value-only. Compare with pcrec's "about 2,000 of 13,157 (15.5 %)":
that is their whole corpus; their own BENCH slice is 158 of 616 (25.6 %) under T0, and ours is 192 of 804 (23.9 %) for u8t0: same ballpark, the
share is high because the bench's patterns are literal/class-rich. Per set at s30 (auto): syntax 81/165, utf8 43/145, capability 31/140,
litrun 19/28, sentinel 8/30, unusual 9/50, loglines 6/22, subst 6/16, lookflip 5/40, altwide 4/76, email 4/6, **bounded 0/86**.

u8t0 against each share (the UTF-8 mass alone), auto: s2 30, s10 42, s30 56, s50 57, t1s10 51 movers (vm 28/36/42/42/48): "any rate" is the
~190, the UTF-8 mass adds ~30-57.

**Is each share's mover set s30's?** s50 == s30 EXACTLY (all three configs: 216/216/217, 0 only-in-either). The others are NOT: s10 has 4 cells s30 does not and
s30 has 8 s10 does not; s2: 6 / 14; u8t0: 10 / 34 (cells that move under "any rate" and move back under s30); t1s10: 15 / 2 (it also moves cells s30 leaves).
So the slow-set question is answerable per cell only by timing; the compile sets say s30 and s50 are one population and s2/s10 are partial.

**Anything beyond the scan-byte/prefilter choice** (the brief's question), s30 vs none:
- engine route (`RX_ENGINE`/`RX_ENGINE_SEL`): 0 movers in any arm. Refusals: 0 outcome movers (the only text diff is a byte count in the
  refusal message that grows by the FINDINGS stamp text length, e.g. 1420068 -> 1420108; masked). Answers: not exercised (compile-only).
- UNEXPLAINED (resid/other moved with no scan stamp moving): 0 at s30 and s50; 3-4 cells at u8t0/s2/s10/t1s10, all NAMED:
  1. **bounded `hex32`, capability `hex8-bounded`, loglines `hex32-id` (`[0-9a-f]{N}`), plain form, auto/nocaps**: under u8t0/s2/s10/t1s10 the memfn kit emits a
     DIFFERENT window search (a `rx_mf1_sh` skip table; the class test moves from `s[c+1]` to `s[c]`) with NO stamp moving. At s30/s50 the program is byte-identical to no
     analysis. A mechanism change a stamp does not carry (ask for pcrec).
  2. altwide `clsd-64` plain auto/nocaps under u8t0 only: `RX_DFA_SCAN` `landmark-walk` -> `unanchored` (a `locate` stamp my scan-set list omitted).
- The 40-byte size effect: every artifact carries the FINDINGS stamp (`byte-rate=u8g2s30:dfd200e9f5675d8f` vs `none`), so `emit_bytes`/`emit_code_bytes` move
  by the stamp length (+40 at s30) on every cell; a size-cap WHY text quoting the bytes moves with it. No cap outcome flipped in 840 x 3 cells, but a cell within ~40 B of a
  cap could (none found).
- structural examples at s30 (auto): altwide `pfx3-256` prefilter `offset-set` -> `run-pinned`, req_byte 120 -> 113; capability `codegrammar-flat` req_why `emitted` ->
  `dominated`, byte 58 -> 34; lookflip `grow-lb-a300`/`run-lb-ab-c` `memchr` -> `handoff`; syntax `cls-h` prefilter `offset-set` -> `memchr`, byte 101 -> 118; litrun
  `alt-foo-tails` `offset-set` -> `run-pinned`, 111 -> 102.

## 4. Subject pool (c): emoji and per-script synthetic subjects (DESIGN, not implemented)

State: `bench/utf8` already carries per-script 64 KB subjects `t-64k-lat/cyr/cjk/asc` plus the `mix` corpus (lat+cyr+cjk+asc with emoji appended to 1 sentence in 6;
`pool_mix.tsv` = 99 emoji/symbol tokens, the first ~64 are U+1F600-1F63F faces). What is missing is a PURE emoji subject (4-byte, lead 0xF0, ~one lead byte) -- the script a
UTF-8 prior most distorts. Cheapest engine-neutral way (utf8@0.2, 0.1 byte-identical):
1. `utf8text.py`: add `emo` to SCRIPTS; `sentence(rng, "emo")` = 6-14 tokens drawn from `pool_mix.tsv`'s emoji rows only (the first 64, or a new `pool_emo.tsv` = those rows, so the
   pool is its own committed fact), joined by single ASCII spaces, `Rng` seeded per subject as today.
2. `gen_throughput_subjects.py`: one SIZES row `("t-64k-emo", 64*1024, 0x7f8a012, "emo", "throughput/emoji-only (U+1F600-1F63F) prose, the per-script arm -- lead byte 0xF0 near-universal")`.
   Optionally `search_short` siblings (`s-emo-*`) are NOT needed for the table question (throughput carries it).
3. `gen_expectations.py` re-derives with the libpcre2 oracle under PCRE2_UTF (validate-once, ~34 s): +76 rows (76 patterns x 1 subject). Existing 7,350 rows must be byte-identical
   (`--check` against 0.1's file), and manifest_throughput.tsv gains ONE appended row; existing rows untouched (generators for lat/cyr/cjk/asc/mix unchanged, `Rng` streams
   per seed independent).
4. Bump `subbench.toml` version 0.1 -> 0.2 (store/report keys follow `utf8@0.2`); `gen --check` must prove the 98 old subjects' sha256 unchanged. Cost: ~1-1.5 h lane, no box time.
Because the cell timed is the whole set, a 0.2 bump means a fresh `utf8@0.2` x {none, s30} pair instead of reusing b159win's utf8@0.1 records; I therefore did NOT build it -- decide
before the window whether the 0.1 cells (no emoji-only subject; the `mix` and `t-64k-lat/cyr/cjk` subjects cover three scripts) are enough.

## 5. Timing-run sizing and the draft chain (docs/dev/lanes/b160_chain.sh, NOT RUN)

Cell lengths (pcrec-auto, measured windows): utf8 36 min, litrun 9-14, loglines 8-9, altwide 21-23, bounded 48-50, syntax 43, capability 63-66, email 7-8, sentinel 7-8. Harness has no pattern subset: a
cell is a whole set. Sets chosen for TIMING: utf8, loglines, litrun, altwide (all ASCII subjects: 0 files with bytes >= 0x80 in their subject trees, so the byte oracle's answers
hold under `-e utf8`; email/lookflip/syntax/capability each have 1-5 subjects with high bytes, which would be ill-formed or differently answered under `-e utf8`, a wrong-answer cell by
construction, so excluded; syntax (81 s30 movers of 165) is the biggest mover set and is the first thing to add if Frank accepts those excluded rows). **bounded is dropped: 0 of 86 cells move under any table.**
Run list (minutes incl. 2 overhead/cell): P0 sentinel 7; P1 {utf8, loglines, litrun, altwide} x {auto-utf8 (no analysis), auto-utf8-u8g2s30} = 158+16; P2 utf8 x u8t0, s50, s10 = 114; P3 utf8 x s2, t1s10 (deadline-skipped) + closing sentinel 7.
P0+P1+P2+close = ~302 of ~345 usable min in 01:00-07:00; the skip rule drops P3 first. s50 is in P2 although s50 == s30 as a compile set: it is a cheap timing replication of the s30 population, and s2/s10/t0/t1s10 are the ones whose sets differ.
Untouched in this chain: nocaps/vm table testees exist (18 ids) for a second wave once the s30 reading says where to look (auto movers == nocaps movers within a cell).
The chain refuses without PIN, MACHINE_ID, HARD_END; runs `tools/check_b160.py` first; `DRYRUN=1` is the rehearsal (NOT done here: no run permitted).

## 6. Charter vs committed checklist

| brief item | state | artifact |
|---|---|---|
| 1 pin question | DONE: 9d90cb691 accepts and stamps all six digests; no re-pin; earliest commit with the CLI is e0ee60181 | section 1 |
| 2 axis + copies + provenance + sha256 | DONE | testees/pcrec/analyses/, adapter.py, configs.toml |
| 2 selfcheck: stamp by value per table + no-analysis control | DONE (4/4) | tools/check_b160.py |
| 2 testees for each utf8 config in the run | auto/nocaps/vm x 6 = 18; other utf8 configs listed; `-in`/deny/clang siblings have no twin (stated) | configs.toml |
| 3 census, both forms, 7 arms, v3 identity, scan bytes | DONE for 12 sets x 3 configs | measurements/2026-12-16-b160prep-census.* |
| 3 movers per table, u8t0 vs u8g*, same set as s30? | DONE | section 3 |
| 3 differences beyond scan byte named | DONE (hex window-search, clsd-64 landmark-walk, +40 B stamp size) | section 3 |
| 3 compare with "about 2,000 of 13,157" | DONE (bench slice 25.6 % vs 23.9 %) | section 3 |
| 4 emoji pool | DESIGN only | section 4 |
| 5 sizing + draft chain | DONE, chain not run (`bash -n` ok) | b160_chain.sh |
| full `make check` | NOT RUN (brief); targeted: check_b160, check_encoding_axis, check_capability_roster_coverage, check_b115 axis, utf8 gen_patterns --check, capability gen_patterns --check | |

OWED to the manager: the full `make -k check`/`check-harness` (the roster rows and 18 configs touch the capability/utf8 generators and several by-enumeration gates); the decision on
utf8@0.2 (section 4) and on timing the syntax set; the window clearance via pcrec-main; an ask to pcrec for the stamp-invisible hex window-search variant (section 3, item 1);
a bench NOTE that each table moves emit_bytes by its name length (+40 at s30 over `none`).

## Files
docs/dev/lanes/b160prep_report.md, b160_chain.sh; testees/pcrec/{adapter.py,configs.toml,CLAUDE.md,analyses/}; tools/{check_b160.py,selfcheck.py};
bench/{utf8,capability}/gen_patterns.py, bench/utf8/patterns.rxt; docs/dev/measurements/{probe_b160prep_census.py,probe_b160prep_analyze.py,2026-12-16-b160prep-census.txt,.tsv.gz,CLAUDE.md}.
