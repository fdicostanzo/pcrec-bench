# tools/ — repo tooling that is not the harness

| file | role |
|---|---|
| `selfcheck.py` | `make check-harness`: the [B3] half of the self-check suite (KB-12, [B36]: also the id-preflight gate, `check_id_preflight`; [B38]: `check_rxt_export`; [B77] U1: `check_utf8_find_all_advance`; [B129]: `check_prime_flag`; [B148] L1: `check_trial_agreement_stream_fixture`, `check_unusual_record_fit`, `check_unusual_vocab_and_twin_of`, `check_call_stream_readers` (since L4: the no-stream-subject refusal, the pending arm retired); [B148] L4: `check_calls.py` / `check_callouts.py` (since L8 run by `check_unusual.py`, not here); [B148] b148land: `UNUSUAL_GATE_SKIPS` + `check_unusual_gate_skips` -- bench/unusual skips `rxt-export`, `capability-policy-noop`, `vars-surface` by name) |
| `export_rxt.py` | [B38] THE .rxt SET EXPORTER (pcrec [DD-13b.W1.3]): `python3 tools/export_rxt.py <bench-dir> [-o out.rxt] [--verify [PCREC_BIN]]` writes a `.rxt` SOURCE file (no `m`/`n`/`ms`/`ns` cases — pure `target =` / `pattern` / `name` blocks) from one `bench/<name>/`'s sidecar, in sidecar order, so pcrec's own harnesses can pull our patterns in via `--source`. `--verify` round-trips the freshly-built export against `PCREC_BIN --list-source` (default: the pinned binary, never built if missing) — `decode_rxt_escape` undoes `--list-source`'s own TSV-safety escaping (`\t \n \r \\ \xNN`) before comparing against `Subbench.pattern_bytes()`. `selfcheck.py` adds `tools/` (its own directory) to `sys.path` and imports it directly as `export_rxt` -- no package `__init__.py` needed, same as this directory's other scripts. Its own module docstring is the authority on inbox I-43's rules and on WHY the exporter never escapes a pattern line itself (rule 6: `docs/spec/rxt_format.md` — a `pattern` line is rest-of-line VERBATIM with no escaping at all; escaping only the DUMP needs decoding). Engine-neutral (R-BENCH-4): the sidecar stays the source of truth, this is a derived, regeneratable view; the five committed `.rxt` files live under `bench/<name>/export/` (each bench's own CLAUDE.md documents its own). |
| (identity, [B145]) | program hashes are compared ONLY through `pcrecbench/identity.py` `same_program` (v3 when both rows carry `program_sha256_v3`, else v2); `trend.py` adds an `identity_crit` column to any table with a v3 comparison and its header/summary `identity_criterion` reads `program_sha256-v2` / `-v3` / `mixed`; `program_identity.py` gained `program_sha256_v3_of_files` (the adapter's v3 field). |
| `program_identity.py` | [B79] THE PROGRAM-IDENTITY CENSUS for a cross-pin pair (`docs/design/null_band_v1.md` §2): `python3 tools/program_identity.py --subbench capability --version 0.1 --old <pin> --new <pin> [--cross-check nullctl.json] [--check]` re-emits every pattern x form at BOTH pins with the pinned binaries (`pin.sh --path`, never builds) under each config's flags READ FROM THE RECORD (`testee.build_flags`, equal across the pin or refused), pattern bytes checked against the record's `canonical_sha256`, and compares `.c`+`.h` after dropping ONLY the generated-by line, the `.abi` integer and one-sided `#define` stamps. Writes `reports/identity/<sb@ver>/<engine>_<old>__<new>.tsv` (deterministic; `--check` re-derives and diffs) -- the file `pcrecbench report` reads to find the program-identical (null-control) population of a cross-pin report. Compile-only (~1,500 emits, a few minutes, one core): announce it on a shared box. Exists because the records carried NO program hash until [B88]. **[B88] (BD13, lane b90repin, 2026-09-25):** the module now owns TWO normalizations -- v1 (pair-relative, the three committed [B79] files, kept re-derivable: `--check` reads the version off the committed file's first line) and v2 (`normalize_one`: one artifact at a time -- comments stripped and blank runs collapsed, the pin-constant `PCREC_RX_ABI_H` block, the unread `rx_info` initializer and every unreferenced `#define` dropped), the DEFAULT for a new file (`--normalization v1|v2`) and the function `testees/pcrec/adapter.py` imports for every compile row's `engine_metadata.program_sha256`; a v2 file's sha columns ARE those values. v2 == v1 on 1,144/1,152 rows of the committed pairs (the 8 others one size-cap prose stamp echoing the pin's own stamp line); at 6ef76820 -> ce658cb7 v1 reads every artifact `changed` (abi 32's ABI block), v2 reads the program. **[B122] (pcrec c4c70f2c, abi 54's K80):** rule 2 also drops the three-line mixed-abi guard (`#if defined(PCREC_RX_ABI_H) && (PCREC_RX_ABI_H + 0) != <abi>` / `#error` / `#endif`) that now precedes the block -- it carries the abi as a literal, so without the drop every v2 hash would read `changed` across any abi step; artifacts from before abi 54 carry no guard, so their hashes are unchanged. ([B142]: `normalize_v3` / `program_sha256_v3_of_text`, the CENSUS-side normalization across pcrec abi 77-84 — v2 reads every artifact changed there because the find-all iterator scaffold is in all of them; strips the scaffold, folds the static twins back, sorts the top-level items; the record field `program_sha256` stays v2, the CLI's `--normalization` has no v3 choice yet — OWED) |
| `check_subst.py` | [B140] (section 12, lane b140pcrec: the pcrec library-tier driver - four arms x 8 cases by sha256 through the adapter, the size-first arm == the bound arm, case 6 without `subst-extended` a caught wrong answer, the private support unit, the driver's refusals and a NOSPACE `giveup:-11`, `run_cell` end to end, the wrong-template gate, every off-roster config refused by name) `make check-harness`'s slice for `bench/subst` (called from `selfcheck.py`'s `check_subst_set`): the IR parser's refusals, the HOSTILE-TEMPLATE test (one template full of `$ \\ & / @ : } {`, quotes, tab, newline, a high byte and the two characters `\\U`, rendered to libpcre2 / python re / GNU sed / perl and required to equal `subst_template.evaluate`, each with an escaper-off CONTROL that must fail), the conditional against libpcre2, the engine-less dialects as strings, the case files, the generator + calibration (skipped BY NAME without the reference), the expectations and the system tools' outcomes on acc-small vs `divergences.tsv`. Light: small subject only. Since [B140] step 3 (lane b140drv) also SECTION 9, `_driver_slice`: the pcre2 driver's `--mode subst` on acc-small for all 8 cases x {interp, jit, interp-sizefirst, jit-sizefirst} (driver called directly, sha256 + count + length == `expectations.tsv`), the driver's by-name refusals (`--find-all`/`--prime`/`--dfa`/`--utf8`, no `--template`, no `--bound`, a too-small bound = `giveup:-48`), `run_cell` end to end into a scratch store (schema 1.9 record, validator-accepted, every row `agrees`; an unsupported case as a compile row with no match rows), the gate's negative control (a deliberately WRONG template fails BY NAME, not timed, not re-run; a declared mismatch is `divergent-declared`), the determinism fault, and the harness refusals. Scratch under `build/check-subst/`, removed after. Section 10 ([B140] b140drv2): the RUST and RE2 drivers - `rust-default`/`re2-default` on acc-small, the 6 runnable cases' sha256 + count + length == `expectations.tsv` (driver called directly), cases 6/7 as `unsupported-by-declaration` compile rows through `run_cell` (schema-1.9 record, no match rows for them), the drivers' by-name refusals (`--find-all`/`--prime`/`--utf8`/`--iters 2`/no `--template`), `re2-longest` refused by name, the wrong-template gate through the rust driver, and the pattern-level `pattern-syntax` token accepted beside the renderer's own. |
| `check_subst.py` (section 11) | [B140] step 4 (lane b140tools): THE TOOLS TIER's slice - for each of `sed-ere`/`perl-p`/`python-resub`/`sd-stdin`/`rg-passthru` the UNTIMED pass on acc-small over every case `divergences.tsv` does not declare unsupported (32 (tool, case) pairs; output sha256 + length == `expectations.tsv`, judged by hashlib), one TIMED `tool \| wc -c` whose count == `out_bytes` (input 100 % resident, wc on another core), a SABOTAGED sink (prints 7) failing BY NAME with the two-trial unsabotaged call as control, the pins refusing by name (a wrong sd sha256, a changed sed version), and `run_cell` per tool writing a validator-accepted schema-1.9 `process` record (X38-X40) with no compile row for a compiled case and an `unsupported-by-declaration` row per declared case (X44/X45). |
| `check_unusual.py` | [B148] L8 THE ONE ENTRY POINT for bench/unusual (`make check-unusual`, in `make check`; `--only SECTION`, `--list`): sections `assist-tree` (NEW: the 43 non-native (member, engine) pairs of unusual_set_v1.md 3.0 each in `assists.tsv` exactly once, the `assists/<member>/<engine>/` file set == the ledger's pairs, author + reviewer lane named, no `pending` verdict, one author lane per (family, engine), verdict counts == the r10a/r10b `Counts` lines, with six sabotage controls), `set` (`bench/unusual/check_set.py`), then `calls` / `vars` / `callouts` / `assist` = the four modules below, MOVED here out of `selfcheck.py` main() (nothing runs twice; `check_unusual_gate_skips` stays in selfcheck). The counter-vs-ledger agreement stays `make check-tokcount`'s. Per-section runtime and summary line printed. The callout calibration (timing) is not in it. |
| `check_calls.py` | [B148] L4 `make check-harness`'s slice for the CALL-STREAM regime and the `deep` limits arms (called from `check_unusual.py`; was selfcheck's `check_calls_set` until L8, shaped after `check_subst.py`; ~70 s, 43 checks): (1) `--mode calls` through the real adapter path on a SYNTHETIC stream (`([a-z]+)=([0-9]+)`, offsets mid-word / between matches / past the last) on 13 calls-capable testees, the token sha256 == the libpcre2 oracle's (group 0 only for vectorscan), `--anchor-explicit` on four engines == the oracle under PCRE2_ANCHORED, and the wrong-hash CONTROL scored `wrong-span-or-captures`; (2) refusals BY NAME (vars binding rows, `--anchor-explicit` outside calls, vectorscan without `--som`, rust anchoring, a named call-stream regime on tre, an `unusual_only` testee on email; `CALL_STREAM_PENDING` False); (3) bench/unusual's real streams through `run_cell` (pcre2-jit x cscan, onig-default-deep / pcrec-vm-deep x cscan-onig matched-as-expected; pcrec-auto GIVES UP naming PCREC_ERR_FRAMES); (4) every engine's limits read back by value, both arms; (5) the 6.4 high-water: the known-depth control (nest-brace-512 vs -2k grows > 2x, the floor on literal-100k below) for pcrec `canary` and pcre2-interp `counting-alloc` -- which found the counting allocator missing the match data's frames -- and the method named on pcre2-jit / onig. `check_call_stream_readers`'s L1 pending arm is replaced by `harness.NO_STREAMS_REFUSAL` |
| `check_callouts.py` | [B148] L5 `make check-harness`'s slice for bench/unusual's CALLOUT ARMS (called from `check_unusual.py`; was selfcheck's `check_callouts_set` until L8, after `check_calls_set`; ~4 min, 31 checks): callees.o built once with the fixed flags and NO fire log in any timed object or binary (the counting ones carry it); THE RETURN-CODE MAPPING with the FIRST-CANDIDATE-FAILS control on pcre2-interp/-jit, pcrec-auto/-vm, onig-default (real -> the second card, stub -> the first) + the oracle's negative control (an unmapped -1 ABANDONS on libpcre2) + pcrec's consume callee (an overlong netstring length FAILs, the next matches); the `pass == twin` GATE (and `pass-nofn == twin` on libpcre2) over all 161 short subjects x 3 members with the real-differs control; the counting build answering as the timed one, fires > 0, cross-engine fire digests printed; the four Onig witnesses (`testees/onig/callout_witness.c`); pcrec's binding shape (an unbound site refused BY NAME; without the option [B147]'s `separate-tu-pass`); `run_cell` scratch cells on four configs, validator-accepted, `callout_fires` on the real arm |
| `check_assist.py` | [B148] b148aw `make check-harness`'s slice for the ASSIST pipeline (called from `check_unusual.py`; was selfcheck's `check_assist_set` until L8, after `check_callouts_set`; ~15 s warm, 17 checks): every template x family instantiates, fences valid, empty <= 10 tokens (worst 7), plus the smuggle and fence-drift controls; a fixture ledger (build/check-assist/fx, `$PCRECBENCH_ASSISTS_DIR`) of five dummy assists (C x3, C++, Rust) + one padded NOT-CAPABLE row passes `ledger_check`; each dummy builds and self-tests with EXACTLY its `n` cases passing; three ECHO assists (C++, Rust, C vars) get back exactly the token they answered (the answer path is live); the CLI exits 1 on a failing case; `run_cell` scratch on re2-default-assist-v01 (testee.assist, assist_tokens, the NOT-CAPABLE declared refusal parsed to (404, 300), call-stream rows) and the X50 control (testee.assist removed -> rejected by X50); the grant/subsume rule and the tier/grants of the real (empty) vs fixture ledger |
| `check_w1fix.py` | [B148] b148w1fix `check_unusual.py` section `w1fix` (~27 s, 20 checks): cscan/wild-json-validate use DEFINE and no other conditional (scan + control); they require `conditional-define`; the live admission matrix over all 500 (member, testee) cells == the committed AFTER file (`docs/dev/measurements/2026-10-29-b148w1fix-admission-after.tsv`), AFTER vs the frozen BEFORE = exactly 12 flips (both members x the six native pcrec configs) + 12 refusal-token renames, 476 cells byte-identical; pcrec still lacks general `conditionals` (control: a synthetic requirer is refused on pcrec, admitted on pcre2-jit); both verbatim members compile and answer the short subjects as the oracle says through `run_cell` on pcrec-auto-deep (all) and pcrec-vm (all but the two default-limit nest give-ups); `deep_prime_argv` on 7 handle/regime cases (6 controls) and the five deep adapters' real `measure` argv carry `--prime` at throughput only. |
| `check_inline.py` | [B148] lane b148inline `check-unusual`'s `inline` section (`check_inline.run(ok, bad)`, ~1 s, 24 checks, no pcrec build): `gen_inline.py --check`; byte identity of every inlined callee body against an INDEPENDENT brace-scanner extraction of `callees/callees.c` (controls: one flipped byte in the segment, one in callees.c); the non-shim prelude lines verbatim from callees.h/.c; every entry `include` carries `sha256` and the recomputed digest equals it (controls: stale pin, flipped hex digit, unpinned include, each refused BY NAME); each block == `patterns/<arm>.rx` (plain, and wrapped by `record.whole_subject_text`) with the segment folded back; no `#include`/`code-header`; then each segment wrapped as pcrec wraps it is compiled (gcc, clang) and run against the callees.c function on 300k random views (control: a flipped operator diverges). |
| `check_inline_pcrec.py` | [B148] lane b148inline2 `check-unusual`'s `inline-pcrec` section (`run(ok, bad)`; the build-dependent half of the inline arm, NOT light: runs the pinned pcrec, gcc, clang and the pcrec driver; SKIPPED BY NAME without `build/pcrec-<pin>`): ids of `pcrec-{auto,vm}-inline` (`config_extra` `inline`, `pcrec_<pin>_{auto,vm}-caps-simdna_inline`); the 14 blocks of `bench/unusual/inline/blocks.tsv` compiled as the adapter does (`--allow-code=c --include-block FRAG:LINE ENTRY`) with `RX_CODE_LANGS "c"` / `RX_CALLOUTS 1` / `RX_CALLOUT_BINDINGS ""` and no extern binding; three refusal controls through pcrec (stale pin, dropped `sha256`, no grant) with the unmutated copy as the positive control; every artifact under gcc and clang `-Wall -Wextra`, no diagnostic inside a fragment; inline answers == the separate-TU arm's on every short subject (real + pass arms, auto and vm) with the first-candidate-fails control; metadata (`callout_binding` `inline`, `code_langs`, the two inline sha256, no `callees_sha256`, no fire handle); the emit-size / program-v3 census printed, inline != separate-TU on every real arm. Written but NOT YET RUN (docs/dev/lanes/b148inline2_check.sh). |
| `callout_calib.py` | [B148] L5 THE CALLEE-SHARE CALIBRATION (unusual_set_v1.md 3.2 items 1-3; NOT part of `make check`, a measurement on a shared box -- run by hand, pinned `--cpu`, ~2 min): per native config x real member on its throughput subject, fires (the fire pass) x ns/fire (`bench/unusual/callees/replay.c` replaying the logged views through the timed `callees.o`) / row ns (median of 11 fresh pinned launches); R2's flags (pcre2-jit > 20 %, any > 40 %); a give-up row gets no share; box load printed. Archived: docs/dev/measurements/2026-10-28-b148l5-callout-calibration.txt |
| `archive_inbox.py` | `make archive-inbox` (BD11): relocates fully-acked, aged-out entries from `docs/dev/inbox_from_pcrec.md` to `docs/dev/inbox_from_pcrec_archive.md`, byte-for-byte, never touching an unacked item. Not part of `make check` — a manual maintenance step. |
| `upstream.py` | [B103] THE UPSTREAM-FINDINGS PIPELINE's helper CLI (`docs/design/upstream_pipeline_v1.md` §5): `check` (validates `docs/dev/upstream/findings.tsv` against its column/token vocabularies and against `docs/dev/upstream_findings.md`'s `## U<n>` sections, both directions, PLUS ([B106]) `docs/dev/upstream/threads.tsv`'s own shape and its two-way link with `findings.tsv`; `make check-upstream`; never runs an engine), `list [--engine E] [--status S]`, `repro U<n>\|--all [--engine-build PATH] [--record]` (runs `repro/U<n>/run.sh` under `$UPSTREAM_SCRATCH`), `new --engine E --kind K --summary "..."` (allocates the next id, stubs the registry row + narrative section + `repro/U<n>/README.md`), `status U<n> STATUS [--tracker URL] [--note PATH]` (moves a finding along the status ladder, refusing when a prerequisite -- a complete `repro/`, a tracker, a note -- is not yet on disk; `... REPORTED --tracker <GitHub issue URL>` also starts/grows that URL's `threads.tsv` row via `_ensure_thread_row`), and ([B106]) `threads [--thread OWNER/REPO#N] [--record] [--json]` -- the other subcommand that DOES run something: one `gh api` GET per filed thread (the issue, its paginated comments, its best-effort timeline), diffed against the row's own stored state (`_diff_thread`) and printed as what changed since the last `--record` (state, labels, cross-references, each new/edited comment flagged `[NEEDS-ANSWER]` on a `?` or an `@fdicostanzo` mention); exit 0/10/2 (nothing new / something new / a `gh`-or-network error, never a silent 0 on error); strictly read-only against GitHub (`gh api` GETs only, no `gh issue comment`, no POST/PATCH). `check_registry()`/`narrative_ids()` (findings.tsv), `check_threads_registry()` (threads.tsv's own shape) and `check_tracker_thread_linkage()` (the two-way link) are plain functions with no fixed paths, callable directly (as `tools/tests/test_upstream.py` does) with no CLI and no file I/O. |
| `tokcount.py` | [B148] L2 THE ASSIST TOKEN COUNTER (`make check-tokcount`; unit test `tools/tests/test_tokcount.py`; rules `bench/unusual/assists/RULES.md`): `count FILE`, `ledger-row`, `ledger-check`. One hand lexer per language (C, C++, Rust, Python), lexical tokens only, declared `/* BOILERPLATE <item> */` fences excluded, undeclared/malformed fences fail by name, shape-breaking fenced content counted and flagged as smuggling; budget 300; `COUNTER_VERSION` `tokcount-1`. Shared with [B141]. |
| `frontpage.py` | [B127] THE PUBLIC FRONT PAGE's generator (`make frontpage`, `make frontpage-check`; unit test `make check-frontpage` = `tools/tests/test_frontpage.py`): `python3 tools/frontpage.py --set capability@0.2 --pin <pcrec pin> [--other-sets a@v b@v ...] [--check]`. Rewrites ONLY the `<!-- frontpage:NAME:begin/end -->` regions of `README.md` and `docs/methodology.md` (prose outside is preserved), writes `docs/img/speedup_distribution.svg` (hand-rolled, opaque background, no dependency) and `docs/frontpage_provenance.tsv` (every record path used). Metric (manager's ruling): representative `pcrec-auto`; a case = a (pattern, regime) set cell on the plain form (the whole-subject form for the match regime) with a numeric median on both sides via `pcrecbench.reduce`; speedup = competitor / pcrec; tie = overlapping [min,max]; per-competitor cases/wins/losses/ties/median/geo-mean + an excluded breakdown (pcrec side first); half-even 3-significant-digit rounding in one function. Loads one record at a time per testee (~11 per set): never during a measurement window, not part of `make check`. `docs/frontpage_why.tsv` holds the loss list's causes, each a verbatim quote that must be found in its committed citation or the run fails. `--check` exits 1 on drift. [B134] adds: the `GROUPS` classification (like-for-like vs interpreters, fail-loud `group_of`), `simple_headline`, the generated `excluded` region in methodology.md, and `cause_groups` (2+ losses sharing a documented `frontpage_why.tsv` cause collapse into one summary line with its optional `item`/`item_url` work-item link). |
| `viewer_export.py` | [B66] THE RESULTS VIEWER's data exporter (`docs/design/results_viewer_v1.md`; [B148] L1: reads cells through `reduce.set_grain_rows`, so `call-stream` rows are skipped by name — trend.py and frontpage.py likewise): `make viewer-data` (or `python3 tools/viewer_export.py [--sets a,b] [--all-pins] [--out DIR]`) walks `store/index.tsv`, picks the newest record per (subbench@version, testee_id, machine_id) — the same R2/OD-S15 rule `report.py`'s `build_report` uses, computed here from `index.tsv` columns alone, no record opened — then, by default, collapses across PINS of one canonical `(engine_name, config_slug)` identity to the newest pin ([B61]'s convention, generalised past pcrec); `--all-pins` keeps every pin its own column. Each surviving record is loaded ONE AT A TIME via `pcrecbench.report.load_record` (the reporter's own loader: parse + schema-validate in one pass) and reduced via `pcrecbench.reduce.cells_from_record`/`reduce_set_cell` — the SAME functions `report.py` calls, so a viewer number equals the committed report's (number identity, never a re-implementation) — then its raw rows are dropped before the next file opens (the whole store held at once was 3.6 GB at 160 records once, KB-16; this tool never does that — `report.build_report` is deliberately NOT called here for exactly that reason, see the module's own docstring). Emits `viewer/data/manifest.js` + `viewer/data/<set>.js` as classic-JS `BENCH.load({...})`/`BENCH.manifest({...})` calls (atomic tmp+rename, deterministic row ordering) — the module docstring is the full design: the per-row status derivation (`measured`/`refused`/`unsup`/`wrong`/`gave-up`/`timed-out`/`crashed`/`inconclusive-*`, in priority order) and exactly which fields come from where. [B107] (v1.3 item 7, `docs/design/results_viewer_v1.md` 11): each set's `patterns` map entry also carries `captures` — `_pattern_capture_count()` reads `PCRE2_INFO_CAPTURECOUNT` (a new `pcrecbench/oracle_pcre2.py` constant + self-check) over the pattern's own FULL `canonical_text` (never the ~2 KB popover cut), re-encoded to UTF-8 bytes itself (bypassing `oracle_pcre2.compile`'s `str`→`latin-1` auto-encode, which would corrupt a non-Latin-1 UTF-8 pattern like `café`/`Москва`) — a purely syntactic count, `options=0` always, `None` when the text is omitted or does not compile stand-alone. Feeds the viewer's virtual "pcrec (auto)" column, which picks a caps vs. nocaps pcrec config by this count. |
| `trend.py` / `trend_snapshot.py` / `trend_html.py` / `trend_cite_check.py` | [B130] THE pcrec TREND REPORT (`make trend`, `trend-snapshot`, `trend-links`, `trend-check`, `check-trend`; design `docs/design/pcrec_trend_report_v0.md` §7-§8): [B130.2] `trend.py snapshot --pin P` reads `store/index.tsv` and the pin's records ONE AT A TIME (digest cache `build/trend-cache/`) and writes the IMMUTABLE `reports/trend/snapshots/P.tsv.gz` (`trend_snapshot.py` owns the format and the deterministic gzip; refuses overwrite without `--force`); the COMPARISON (`trend.py`, no subcommand) reads ONLY snapshots + `links.tsv` + `config.toml` -- never the store -- reduces cells through `pcrecbench.reduce` and writes `reports/trend/` (A-form TSVs + history, see its CLAUDE.md); `trend.py links` proposes `links.tsv` rows; `trend_html.py` renders the self-contained human form; `trend_cite_check.py` is the interpretation's independent citation check (imports nothing from the others). Self-tests: `tools/tests/test_trend.py` (synthetic store -> snapshots -> store DELETED -> compare; round trip, immutability, determinism, links-only, store-free open trace). Procedure: `/pcrec-bench-report-trend`. |

`tools/tests/` ([B103], 2026-09-27; grown [B106], 2026-09-27) holds
`test_upstream.py`, `upstream.py`'s own self-tests (`make
check-upstream`'s first half) -- small in-tempdir/in-memory fixtures (a
good `findings.tsv` registry with twelve one-field sabotages; a good
`threads.tsv` registry with five; a good findings<->threads linkage pair
with two) rather than a committed directory of near-duplicate TSV files,
since `schema/examples/bad/`'s own file-per-rule pattern would only
restate the same table in a heavier form for something this small; see
`docs/dev/upstream/CLAUDE.md` and the module's own docstring for the
reasoning. Not a package (`sys.path.insert`
+ `import upstream`, same convention as `export_rxt.py`'s import from
`selfcheck.py`).

[B42] L4 (lane b42load, 2026-09-16): `pcrecbench/rxt_source.py` is the new
`.rxt` PATTERN-SOURCE LOADER (see `pcrecbench/CLAUDE.md`). Two tools/
touchpoints: `export_rxt.py`'s `build_rxt()` now refuses OUTRIGHT, naming
the set, when `sb.rxt is not None` (a sidecar `rxt_source =` set) — its
pattern source is already an `.rxt` file, so exporting it back would be a
circular derivation; `check_rxt_export`'s per-set loop treats that refusal
as the PASS (`ok(...continue)`), not a failure, for exactly such a set.
`check_rxt_source_load` (new, `make check-harness`) is the loader's own
selfcheck: a full `Subbench()` load through the one-line `rxt_source =`
sidecar switch (pattern text incl. a raw-high-byte witness round-tripping
BYTE-EXACT — the `errors="surrogateescape"` fix's own regression test —
hazard_class, role-from-`family=floor`, tags, provenance), the no-build-
directive gate with its `ext`-block control, the block<->sidecar
agreement gate with its real-agreement control, a missing pcrec binary
refused by name, `Pattern`'s `file`-OR-`text` relaxation with its
neither-one control, and the export skip above. Every fixture is a small
string literal written to a fresh tempdir at check time (same posture as
`check_id_preflight`'s `_write_synthetic_subbench` / `check_rxt_export`'s
`_StubSubbench` above — nothing this small earns a standalone committed
fixture file).

THE GENERIC GATES ENUMERATE (`subbench_dirs()`, [B11.1]). Harness contract 6
says "bench/*/ each", and the checks that belong to the sub-bench CONTRACT --
the generators reproduce their committed manifests, any other `gen_*.py` in
the directory re-derives under `--check`, `expectations.tsv` re-derives, both
drivers answer the set's floor pattern exactly as the oracle says -- discover
every `bench/<name>/` with a `subbench.toml` instead of naming one. They named
`email`, and the count this suite prints would not have moved on the day a
second sub-bench landed: a check that silently covers half of what it claims
is the shape of failure this file's organising principle exists to prevent.
The email-SPECIFIC arms (the wrong-answer fixture, the two-patterns control,
the frame-buffer block, the `whole-subject` form control) stay named, because
they are about that set's own fixtures and not about the contract.

The per-sub-bench floor smoke is also the per-sub-bench DRIVER smoke: a real
adapter compiles a real pattern of the set and answers real subjects of it,
and it picks its two subjects BY THE EXPECTATION rather than by looking for a
byte -- a set whose floor matches every subject (bench/loglines' is `:`) has
no missing one, and the check says so rather than failing.

Since KB-12 (2026-09-06, [B36]'s incident) `check_floor_pattern`'s
scratch-tier `quick` cell -- the ONE-CELL VALIDATOR SMOKE that used to run
only on bench/email's own floor pattern -- also ENUMERATES `bench/*/`: one
`quick` cell per set, on that set's OWN floor pattern, into a fresh scratch
store. `store.write()`'s never-write-invalid rule (pcrecbench/CLAUDE.md's
own stated rule) is what makes this a real per-set schema-validator smoke
and not just a driver smoke -- a set whose sidecar or manifest the
validator would reject now fails here instead of on its own first
`pcrecbench run`.

The [B20] block (2026-08-30, schema v1.4 — the gate's shape) adds ten
checks, every one carrying the control gate_shape_v14.md §8 names and
none injecting a sleep into a production driver (ruling R-10):
`check_target_core_preflight` (three synthetic captures: a busy target,
an idle one, the target's ROW ABSENT — the tri-state field and `gate()`
refusing BY NAME; unpinned, the field is absent and the 60 % capture is
refused by the NON-target clause instead), `check_quiet_cli_agrees_with_gate`
(the CLI's printed reasons are `gate()`'s list verbatim, exit 3; a
passing sample exits 0), `check_after_sample_is_provenance` (a 40 %
after sample on an agreeing 5-trial record → `measured`, the provenance
sentence SECOND in `note`, X26 holding, validated through `store.write`;
the SAME record re-stamped 1.3 rejected by X13 AND X33 — one sabotage,
two versions, two verdicts), `check_trial_agreement_fixture` (the
hand-computed fixture: group A d=2 of n=4 disagrees under (2,3), a
tolerated single 3× trial, a fast row, unjudged rows under BOTH reason
tokens, the boundary rows at exactly k·m and m/k; `share_c=1` flips it;
3 trials → `n/a-trials`; `validate.py`'s OWN implementation — no shared
source — gives the same integers, directly and through `store.write`,
and a stamp of 3 beside rows that say 4 is rejected by X32),
`check_spread_status_stamped` (`derive_status` on every decision-table
row, then a disagreeing record stamped and written → `inconclusive-spread`
with the §3.4 line at offset 0 of `status_detail`; ONE slow trial per
row → `measured`, the rule tolerates one), `check_status_sentence_never_elided`
(72 real calibration sentences over the cap: the status sentence at
offset 0, the marker naming the dropped class; joined WITHOUT `first=`
it is elided), `check_smoke_block_na_trials` (the `--trials 1` smoke
record carries the block, `n/a-trials`, every key unjudged, scratch
status = the pre-flight's; re-tiered pinned through `derive_status` →
`inconclusive-spread`; the X33 missing-block control),
`check_scratch_carries_block` (`quick --trials 5` carries and prints the
block; the default 3 trials print `n/a (3 trials …)` — the verdict at 5
trials is reported, not asserted `agree`, because the box is not what
the check is about), `check_exit_code_4` (`cmd_run` in-process with the
pre-flight's SAMPLES simulated quiet: a pinned `--trials 1` run returns
4, written and indexed with the per-status line; the same at tier
scratch is `measured` and returns 0) and `check_timeline_provenance`
(a pinned calibrated run writes one `/proc/stat` timeline item per group
with the target reading our own driver; the module's path pointed at a
nonexistent file — in-process, no production hook — writes NO timeline,
and both validate).

`selfcheck.py`'s organising principle is pcrec's check-design lesson: every
gate is exercised against an input it must REJECT in the same run that
exercises it against one it must accept. A check with no failing case proves
nothing, and a control that passes because the judge dislikes everything
proves nothing either — which is why the wrong-answer control runs each
falsified expectation AND its committed counterpart.

Three of its controls have already failed a real implementation and changed
the code: the two-patterns control (both patterns shared one workdir), the
store race control (a shared staging directory lost 2 of 8 records), and the
per-subject timeout control (nothing in the corpus hangs, so the alarm path
had never run). A fourth, the v1.1-readiness control, exists to stop
`record.project()` becoming dead code before the schema version flips.

The frame-buffer block (`check_frame_buffer`, [B8]) follows the same rule:
its "buffer matters" arm was sabotaged once on purpose — the shim made to
pass a NULL descriptor — and the configured-capacities arm failed exactly as
it must (the deep subject gave up as under the default), so the control is
known to see a shim that ignores the buffer. Its other arms: the `_in`
entries agree with the plain ones on the smoke pattern; a tiny caller buffer
gives up `PCREC_ERR_FRAMES` BY NAME; every pcrec compile row at the pin reads
ONE abi with the four sizing pairs; a DFA artifact stamps a frame size of
0 and records no `buffer_*` pair; a VM artifact records the configured
capacities. Seven PASS lines, all needing the pin's `_in` surface (pcrec
17469b6 or later).

That abi arm used to read `abi == 3` as a literal, and was edited at every
re-pin ([B16] removed it): a check that has to be edited to keep passing is
a check of this file's edit history. It now READS the abi and holds what
actually matters — one abi across four artifacts of both engines (a mixed
set would mean two pcrecs got into one run), at or above the floor
IMPORTED from `shim.c`'s `PB_SHIM_MIN_ABI` rather than retyped here.

The [B10] blocks (schema v1.2, the tiers, `quick`, `pcrec-local`) add
sixteen PASS lines, every gate with its sabotage: the two tier controls
are rejected FOR X28 / X29 by name and the 1.1 examples with no `tier`
still validate; the canonical store refuses a scratch record on write
and refuses to INDEX one planted by hand (the control: a scratch store
takes the same record, validated); the shared reduction reproduces a
hand-computed median (3 trials × 2 subjects → 220) and EXCLUDES a set
with one give-up while naming its code; a `quick` cell completes under
`gnutimeout 300` and the median it printed is recomputed from the record
file with the same function; `pcrec-local` errors cleanly without
`$PCREC_BIN`, describes the pin's binary as `local:<sha12>` with no
`+describe`, describes a scratch-built repository as `+<sha>` with HEAD
when clean and `+…-dirty` with a null commit when dirty, runs a quick
cell, and is REFUSED into a canonical store (a temp one carrying the
marker, so a broken refusal cannot reach the real `store/`).

The [B16] blocks (2026-08-28, the abi-8 re-pin) add thirteen PASS lines
(75 in all after the merge with [B11.1]'s per-sub-bench enumeration)
across three checks, each built around the failure it would otherwise
miss:

- `check_mechanism_stamps` compiles a real artifact of each KIND at the
  pin — pure DFA, VM HYBRID, non-hybrid VM, provably-empty — and asserts
  each stamp's VALUE, not its presence. A presence-only check would pass
  a `dfa_prefilter` filled from the wrong macro (it would read `hybrid`,
  which is not in that pair's value set at all), and would pass an
  adapter that dropped a pair the driver prints — a real failure this
  bench shipped for five pins, since `engine_stamp` was printed from abi
  4 and never recorded. Both directions of match_api.md §6.3 (a)'s IFF
  are asserted (a hybrid carries all three `_DFA_*` pairs; a non-hybrid
  VM carries none), and so is the fast tier's own scope. Its witnesses
  are small hand-chosen patterns rather than `bench/email`'s, because a
  check whose witness is a corpus pattern stops being a check the day
  engine selection moves under it — which is exactly what happened to
  `factored` between 8da6120 and 692c2e8.
  [B18] extended it to the abi 9-11 pairs on every case, added the
  anchored `attempt` kind, the LEDGER rows (`LEDGER_STAMP_CASES`: the
  bench's own loglines/email patterns at the values pcrec's inbox
  I-15/I-16/I-17 predicted — `uuid` offsets `0,8*,13`, `iso-ts` `0,4*`,
  `stack-frame` `0,1*`, the declined rows `none`, every VM artifact
  `K=8`/`default`, and `level-context` under `auto` compiling as the
  [SEL-1] VM fallback with `RX_ENGINE_WHY: dfa overflowed` in its
  diagnostic — on those rows a corpus witness moving IS the finding), the
  scope rules for the new pairs in both directions, and one fact read
  off the DRIVER rather than the record: `rx_info.match_form`'s presence,
  so "NULL on a VM artifact" is a value the check saw.
- `check_deny_flag_controls` (`check_dfa_table_deny_flag` until [B18]) is
  the control that keeps a one-sided stamp from being indistinguishable
  from a constant. pcrec's own form census measured `indexed` and `mixed`
  at ZERO corpus population, so nothing this bench measures will ever
  move `dfa_table`; the same is true of `dfa_match` (every DFA artifact
  is `unwrapped`) and `unroll_k_why` (every VM artifact `default`).
  Table-driven (`DENY_CONTROLS`): `-fno-premul-table` → `indexed`,
  `-fno-offset-skip` → `byte-class-bounded` AND offsets `none` on `uuid`,
  `-fno-anchored-dfa` → `search-filter` on `floor`, `-fno-size-term` →
  `denied` on `orig`/vm — through `pcrec-local` at the pin's binary, the
  flag's SPELLING read from `testees/pcrec/list_axes.tsv` (the axis's
  order-1 row) and its `stamp_value` checked against the default arm
  where the registry carries one.
- `check_list_axes_registry` ([B18]): the committed `list_axes.tsv` is
  byte-identical below its source header to the pin's live
  `pcrec --list-axes`, and `adapter.registry_check()` finds every
  registry `stamp_value` for the five name-valued macros declared (and
  nothing declared that the registry's `list` axes lack, outcome values
  `dfa_table none`/`mixed` excepted).
- [B19] (2026-08-30, the abi-12 re-pin to 96e44c2) extended the three
  above and added two: `check_mechanism_stamps` asserts `engine_sel` on
  every case (the ledger's `level-context` row at I-18's PREDICTED values
  — `collapsed-prefilter` / `count-collapsed` / `dfa overflow retry, exact
  nfa 462` — all of which HELD), two new kinds (a hybrid with a counted
  repeat that stays `exact`; K41's witness 2, the SIZE-CAP rung's rescue,
  which stamps `sel=selected`), two bounded ledger rows (`cls-upto-32768`
  rescued as a collapsed-prefilter hybrid; `cls-upto-16384` the DFA that
  WARNS, `warned_emit_bytes 724699`, outcome `compiled`, the line in the
  diagnostic), the language pair's scope in both directions (5 hybrids
  with, 17 others without — the letter said "every VM artifact"; the spec
  and the artifacts say hybrids), Frank's ask (b) bucket DERIVED from the
  records and asserted to be exactly the two state-cap rescues (the
  size-cap one outside it), and `emit_bytes`/`emit_code_bytes` on every
  artifact. `check_deny_flag_controls` is table-driven with a sixth
  `deny`/`force` column (the `prefilter-lang` row's `cli_flag` carries
  both spellings): `-fno-prefilter-collapse` on `level-context` → the
  prefilter is DROPPED (`overflowed-dfa`, the language pair absent — three
  pairs move), on K41 witness 2 → REFUSED by name (`DID_NOT_COMPILE`);
  `-fprefilter-collapse` on `a(b|c){2,5}d` → `count-collapsed`/`forced`.
  `check_list_definitions_registry` diffs `testees/pcrec/list_definitions.tsv`
  (the fifth registry surface, [DD-11]) against the pin's live output.
  `check_emit_size_port` runs the pin at `--warn-emit-bytes=1` on four
  artifact kinds × two forms and compares the warning's two numbers with
  `adapter.emit_size()`'s over the same files (8/8 byte-exact) — the
  control that a PORT of someone else's size definition is that
  definition — plus a hand-classified probe with a hand-derived answer.
- [B22] (2026-08-31, the re-pin to 263b013 -- abi 12 unchanged; inbox
  I-21-correction/I-22/I-25) extended the same checks for a pin that adds
  VALUES, not stamps: `check_mechanism_stamps`' size-cap kind re-pointed
  at its OWN route token (`size-cap-retry`, [LIM-1] -- the `selected`
  mislabel closed), eleven ledger rows for the I-21-corrected
  DECLINE/KEEP sets with a sixth FORM element on the case tuples (the
  four nullable declines stamp `declined-nullable` with prefilter `none`
  and NO language pair -- cls-upto-32768 both forms with its emit bytes
  pinned 18,291/18,496 (= code: no tables at all), the two 16384 wholes;
  the six kept rescues stamp `collapsed-prefilter` with their exact-nfa
  whys -- ctx ×4, the nest wholes, nest3-16 still the one K mover), the
  plain-vs-`\z` overflow ROUTES asserted distinct in RX_ENGINE_WHY (the
  state cap vs the K7 subset-elements budget -- two list_limits.tsv rows
  by name), and the ask-(b) bucket re-asserted as the VALUE-only rule
  over all witnesses (the `_why`-prefix special case retired, the
  size-cap witness now INSIDE). `check_deny_flag_controls` finds the
  flag row by its `cli_flag` cell (the 263b013 registry moved
  `-fno-size-term` off order 1 onto the `denied` row) and takes an
  optional `reg_arm` column ("default"/"flagged"/"skip"); a new force
  row proves `-fprefilter-collapse` reaching the nullability POLICY on
  `(x){0,5}` (`_LANG "exact"` / `_LANG_WHY "nullable collapsed
  language"`, route `selected` both arms). `check_list_limits_registry`
  is the THIRD registry-archive diff (44 rows, pcrec D90/[LIM-1]).
  `check_emit_size_port` gains the fifth witness: the declined
  `{0,32768}` artifact, both forms -- I-22 (ii)'s same-pin re-comparison,
  the counting rule stated (comment-excluded, .c + .h summed).
- [B25] (2026-08-31, the re-pin to a7e0bdf — abi 12 → 13; inbox I-27,
  [OPT-5] STEP 1) extended the same checks for the pin that changed a
  MACHINE: `check_mechanism_stamps` asserts the new `dfa_scan_edge` pair
  BY VALUE on every case (`range` on contiguous-class runs down to the
  unbounded one-state `[0-9]+` form; `bitmap` on ipv6's non-contiguous
  hex class — the only bitmap witness in reach; `none` on
  `attempt`/`empty` scans and on runs the pass leaves alone; absent
  exactly where no DFA scan exists — the scope tuple grew to four
  `_DFA_*` pairs, both directions), re-derives the 16384 rung as the
  COLLAPSE I-27 (2) predicted (the DFA that warned: 724,699/11,589 with
  the advisory line → 16,352/13,012 silent; `warned_emit_bytes` asserted
  ABSENT — no bench artifact warns at the default any more), asserts the
  DECLINE/KEEP sets, the K7-vs-state-cap routes AND the 65535 NFA-cap
  refusal UNCHANGED by name (I-27 (3): the caps fire during
  construction, before the edge can act — the day the 65535 assertion
  fails with a compiled artifact is the day [OPT-5] STEP 3 lands).
  `check_deny_flag_controls` gains the `-fno-scan-edge` (bit 21) row on
  the same rung — `range` → `none`, 16,352 → 724,737 B, and the warning
  RETURNS (the warn-capture path's positive witness since the ledger row
  stopped warning); the flag's registry row carries no `stamp_value`
  (the stamp lives on the companion `scan-body` axis), the note path's
  first exercise. The three registry diffs re-point at the re-archived
  copies (axes 69 rows / 23 axes: + the `scan-edge`/`scan-body` pair;
  definitions byte-identical; limits 45: + `PCREC_MAX_SCAN_EDGES`), and
  `RX_DFA_SCAN_EDGE` joins `registry_check` both ways (the `scan-body`
  axis carries `stamp_value` on all four rows, `none`/`mixed` as
  `predicate` outcome rows).
- [B24] (2026-09-01, the COMPILEE TOOLCHAIN axis; pcrec [CC-CLANG])
  adds `check_cc_axis`, eighteen PASS lines in five arms. pcrec emits C
  and stops, so the compiler that builds the artifact is this bench's
  own phase 2 and the axis is a testee property (`cc` in
  `configs.toml`). The arms: (1) the six configs that predate the axis
  derive an UNCHANGED `testee_id` and `build_flags`, compared against a
  FROZEN copy of the pre-[B24] renderer kept in the check itself, so a
  later edit to `describe()` that re-words an existing testee's
  provenance is caught rather than shipped and the store's committed
  a7e0bdf records stay comparable; (2) all three precedence arms — `$CC`
  still decides for a config with no `cc`, an agreeing `$CC` is
  accepted, a CONTRADICTING one is refused BY NAME rather than silently
  winning, which is the only outcome that could put a compiler in a
  `testee_id` that never ran; (3) the token round-trips into
  `testee_id`, `config_extra` and `build_flags` (clang's `--version`
  first line included, beside the driver's own compiler); (4) each
  artifact KIND compiled by BOTH siblings and asked the same smoke
  subjects, agreeing on answer, span AND captures — captures included
  because a shim that dropped the vector would otherwise agree with one
  that did not — with a per-kind `min_matches` floor, since two `.so`
  that both answer "no" to everything agree perfectly and prove nothing
  (the provably-empty artifact carries 0 and is held to the opposite
  statement instead); (5) one whole cell per clang config into a scratch
  store, validated by the run, with the token read back off the WRITTEN
  record rather than off `describe()`.
  A clang REFUSAL is a first-class outcome here, never a skip. At pin
  a7e0bdf (abi 13) a VM artifact that never pushes a resume frame emits
  `goto *run->resume_stack[...].resume_label` into a function with no
  `&&label` expression, and clang refuses it — three of the eight kinds.
  Such a refusal passes ONLY when its diagnostic carries that cause
  verbatim; any OTHER refusal FAILS, as a finding nobody has read. The
  refusing set is PRINTED, never frozen, so the check is green both at
  this pin and after it crosses pcrec's abi 14, where [CC-CLANG] step 1
  makes the set empty and those rows become agreements. One case
  (`(a+)+b` under `--engine=vm`) exists solely so the agreement arm is
  not DFA-only at abi 13: it pushes a frame, so it carries `&&label`
  expressions and clang accepts it.
- `check_abi_floor_refusal` is the SABOTAGE, and the path is unreachable
  without one: the pin's abi is at or above the floor by construction
  (13 at a7e0bdf vs a floor of 10 since [B18]; neither abi 12, the [B22]
  values nor abi 13's macro added a field), so nothing in the corpus can
  be below it. A real artifact's `.abi = N` is edited to `5` in a copy,
  built with the ordinary shim and run by the ordinary driver, and must
  be refused BY NAME carrying both numbers (the floor read out of
  `shim.c`, never retyped) — with the unmodified artifact loading in the
  same run as the positive control (a refusal
  that fired on everything would pass a check written without it), and
  the token the adapter watches for checked against the diagnostic the
  driver actually produced, since that is two copies of one string in
  two languages with nothing else enforcing that they agree.
- [B37] (2026-09-05, pin 334fd10e, abi 22 -- SIX abi steps in one
  re-pin; pcrec inbox I-41/I-43/I-44) adds no check FUNCTION and grows
  three: `check_mechanism_stamps` asserts the four new pairs BY VALUE on
  every kind -- `dfa_uniform_folds` on the scan family's iff (0 on every
  reverse-pass corpus DFA and the no-table scans, 4 on a pinned
  `unwrapped` rung, 2 on the pinned `search-filter` 16384 rung, both
  values reached with a one-character control), `vm_alt_islands` on the
  VM scope with a witness at 0 / 1 / 2 (`foo|bar` islands, `fo|foo`
  declined by the registry's own prefix-bearing knee, level-context and
  ctx-greedy-256 islanding TWO alternations each on the [SEL-1] hybrid
  under `auto`), and the `vm_entry_shape` / `vm_program_bytes` PAIR with
  a witness at each of the four closed tokens (`forward` foo|bar,
  `inline` (abc)(def), `plain` (a+)+b, `shared` w-256 at 305,686 B) and
  the AUTO size rule asserted over every VM artifact against
  VM_INLINE_CHAIN_MAX_BYTES read from `list_limits.tsv`; six new
  STAMP_CASES kinds and eleven new ledger rows (the altwide ORDER PAIR on
  the VM route asserted IDENTICAL to each other -- 292,043 B, 305,686
  program bytes -- rather than each to a constant; I-43's island/chain
  code-byte ratios 0.856 / 0.812 / 0.764 re-derived to three decimals
  against the SAME pin's `-fno-alt-island` arm, pcrec-emitted and sized
  without gcc; the refusal boundary BY ROUTE -- the DFA wall at w-384
  UNMOVED at the total cap, the VM wall MOVED to 384<w<=512 with w-384
  compiled as an island, w-512 refused at the code cap and w-384 refused
  AGAIN under the denial; the [B33] (3) fold witnesses' `-O2` OBJECTS
  sized with `size -A`, a folds-4 artifact carrying NO `.rodata` section
  against the folds-0 control's; iso-ts 8/4 edges through the abi-19/21
  dispatch). `check_deny_flag_controls` gains the `-fno-alt-island` (bit
  23) row -- FOUR pairs move at once on `foo|bar` (islands 1->0, frameless
  1->0, shape forward->plain, program bytes 1,532->1,233) -- and its two
  DFA deny rows re-derived with the fold count riding along (the
  scan-edge row 2->1 and its denied arm 367,390 -> 252,587 B, STILL
  warning by 2,587 B; the start-pinned row 4->6, the count's ceiling,
  reached on a real artifact only by that flag). The three registry
  checks diff the re-archived copies (axes 74/25: + `alt-island`;
  definitions byte-identical; limits 55: + nine `VM_ISL_*` /
  `VM_INLINE_CHAIN_MAX_BYTES` rows + `PCREC_MIN_SCAN_CHAIN`, one desc
  reworded). `check_abi_floor_refusal` is UNCHANGED: no rx_info field
  across abi 17-22, the floor stays 16 and both sabotage arms stand.
- [B39] (2026-09-06, pin d34c9131, abi 23; pcrec inbox I-49/I-50) adds no
  check FUNCTION and grows two. The prep lane (b39prep, 2026-09-05)
  drafted both rows before any build existed using the DRAFT(v)/TBD
  placeholder protocol (`DRAFT(v)`, a predicted value asserted exactly so
  a wrong prediction fails by name; `TBD`, presence asserted and the
  value printed); the build (2026-09-06, inbox I-52) CONFIRMED every
  prediction and RETIRED both placeholders back to plain values:
  `check_mechanism_stamps` gains the `vm_cls_folds` pair by value -- 3 on
  `(?i)abc` forced-VM, 26 on altwide ci-256 forced-VM (26 distinct
  letters), 0 on five fold-free VM rows and on the two one-character
  DECLINE controls (`[ac]`, not a 0x20 pair; `` [@`] ``, a 0x20 pair of
  non-letters), ABSENT on ci-256 under auto (a DFA); the scope row (every
  VM artifact, no DFA one), not-a-constant, the STRUCTURAL row (as many
  distinct `(b | 0x20) == N` compare constants in the artifact's own text
  as the stamp says, every N a lowercase letter), and the deny row on
  pcrec's own emission (`-fno-cls-fold` moves the stamp to 0, restores a
  `class_bitmap[32]` table per folded class, puts the SIZE BACK UP on both
  witnesses, and leaves a fold-free artifact BYTE-IDENTICAL -- the
  strategy_denials mask). Every VM `emit_bytes` in the tables is adjusted
  by ONE constant, `B39_VM_STAMP_LINE` (26: the new stamp line), DFA
  sizes untouched. `check_deny_flag_controls` gains the `-fno-cls-fold`
  (bit 24) row on `(?i)abc` (folds 3->0; frameless and shape unmoved). The
  three registry checks diff the re-archived copies exactly as predicted:
  axes 74/25 -> 76/26 (`cls-fold`), definitions byte-identical, limits 55
  -> 56 (`PCREC_MAX_AUTO_DFA_ELEMS` + FOUR rows re-worded: three gain a
  raise-only flag, DFA_STATES_TABLE "NOT RAISABLE"). The floor stays 16 (no rx_info field at abi 23):
  `check_abi_floor_refusal` UNCHANGED. The DRAFT(v)/TBD placeholder
  machinery itself stays in selfcheck.py, unused until the next re-pin
  is prepared ahead of its build.

- KB-12 (2026-09-06, [B36]'s incident: bench/syntax@0.1's first-sample
  window ran six cells over 259 minutes and wrote ZERO records -- every
  one refused at `store.write()`'s validator, after every trial had
  already run, because ten uppercase pattern ids and two uppercase
  subject ids had never been checked against the record schema's id
  rule) adds ONE new check function, `check_id_preflight`, and grows
  `check_floor_pattern` (above). `check_id_preflight` has two parts: (a)
  a GENERIC per-set gate -- every `bench/*/` (by `subbench_dirs()`
  enumeration) loads through `Subbench()` clean, i.e. every one of its
  pattern and subject ids now passes `pcrecbench.subbench.check_id`
  before construction finishes; (b) the NEGATIVE CONTROL, both
  directions, for BOTH id kinds -- `_write_synthetic_subbench` builds a
  minimal, never-committed `bench/<name>/`-shaped directory (one
  pattern, one subject, nothing else) under `build/`, fresh on every
  run: an uppercase PATTERN id is refused BY NAME with the schema's rule
  quoted in the message, and the SAME sidecar with the id lowercased
  loads; then the same pair for a SUBJECT id (with the pattern id kept
  clean so construction reaches the subject loader). 9 PASS lines.

- [B38] (2026-09-07, THE .rxt SET EXPORTER, `tools/export_rxt.py`; pcrec
  [DD-13b.W1.3], inbox I-43's FINAL rules) adds ONE new check function,
  `check_rxt_export`, and re-verifies I-43's rules at the CURRENT
  185-pattern corpus (I-43 measured 90, across four sets; bench/syntax
  did not exist yet). It does NOT read the committed `bench/<name>/
  export/*.rxt` files at all -- it RE-DERIVES an export for every set
  under `bench/` into a fresh temp file (`export_rxt.build_rxt`, never
  the committed copy) and round-trips it against the PINNED binary's own
  `pcrec --list-source` (`export_rxt.verify_roundtrip`): for every
  pattern the sidecar declares, `--list-source`'s `name` + (decoded)
  `pattern` columns must equal `Pattern.name` + `Subbench.pattern_bytes()`
  exactly. `--list-source` is PARSE-ONLY (no compile): ~2 ms for the
  largest set (bench/syntax, 95 patterns) on this box, all five together
  under 0.2 s including python startup -- measured, which is why this
  lives INSIDE `check-harness` rather than as its own `make` target the
  way `cc-gate-census` (a multi-minute compile sweep) deliberately does
  not.

  THE COLLISION-REFUSAL CONTROL (inbox I-43 rule 3) cannot be exercised
  through any real `bench/<name>/` sidecar: every pattern id here is
  schema-slug-constrained (`pcrecbench.subbench.check_id`, KB-12) to
  `[a-z0-9-]`, an alphabet in which the target-prefix derivation (`-` ->
  `_`) is PROVABLY INJECTIVE -- `_` is not itself a legal slug byte, so
  no two distinct valid ids can ever collide on one derived prefix. A
  within-set collision is unreachable today, not merely unseen. The
  control therefore calls `export_rxt.build_rxt` directly on a hand-
  built, duck-typed stand-in for `Subbench` (`name`/`root`/`version`/
  `patterns`/`pattern_bytes()`, never a real `bench/` directory or
  `check_id`'s gate) carrying `a-b` and `a.b` -- the exact pair pcrec's
  own format spec names as the canonical collision ("`a-b` and `a.b`
  both give `a_b`") -- refused BY NAME naming both ids, plus a no-
  collision control on the same stub proving the refusal is not simply
  firing on everything. Same technique this file already uses for a rule
  untestable through a real fixture (`pcrecbench/CLAUDE.md`'s R3 tier
  note). Also re-verified at 185 ids and reported in
  `docs/dev/lanes/b38rxt_report.md`: rule 1 (grammar) holds for all 185;
  rule 6 (verbatim, no escaping needed) holds for all 185 -- none
  contains a tab, CR, newline or non-ASCII byte; `floor` is now a
  CROSS-SET collision across all FIVE sets (bench/syntax's own `floor`
  pattern makes it five, not four) -- still not a within-set one, so the
  per-set export still avoids it entirely. 7 PASS lines.

[B42] L5 (lane b42cap, 2026-09-16): two new `check-harness` arms.
`check_capability_policy` runs `pcrecbench.capability`'s pre-compile
policy end to end through the REAL `quick` CLI on the real
`bench/capability` set (via the sidecar/shim load path when it was
built; since the [B42] sidecar switch at the O-29 fix pin a770139e the
set loads whole-file through `rxt_source =` and the check exercises
that path): the blocked
witness pattern (`unsupported-by-declaration` + `declaration_ref`, no
match row, no engine diagnostic leaking through), two positive controls
that a satisfied token is not over-blocked (on the declaring config and
on another config), the closed-vocabulary rejection with its accepted-
token control, and the fail-closed rule on an undeclared testee id.
`check_convention_scoring` exercises `harness.outcome_for`'s new
`convention` parameter (R5 B1/CB1) against hand-built fixtures, since no
committed `expectations.tsv` row anywhere sets `.convention` yet: the
matching case, the mismatch case (with both conventions named in the
diagnostic), and two backward-compatibility controls (an unset
`expectation.convention` ignores the caller; an unset `convention`
argument ignores the expectation) proving the parameter is inert on
every call shape that predates this lane.
`check_capability_policy_noop_elsewhere` checks the flip side of
`pcrecbench.capability`'s own docstring claim: every OTHER `bench/*/`
set (discovered, never named) declares zero `requires-*` tags on any
pattern, so the policy can never fire there -- `check_capability_policy`
above is the control showing it DOES fire on `bench/capability`. 16
checks total across the three arms, every one with the negative
control the "no failing case proves nothing" rule asks for.

[B44] (2026-09-17, lane `b44boolgrain`, Frank's Q3 boolean-grain ruling,
`capability_set_v1.md` §5.6 option B, schema v1.6): `check_boolean_grain_
scoring`, in the SAME fixture-only posture `check_convention_scoring`
takes (when the lane wrote it no committed testee set
`testee.grain = "boolean"`; at the [B42] wave merge the manager wired
`vectorscan-block-nosom`'s `"grain": "boolean"` line, the first).
Reproduces l6bvs's own two findings against the REAL `outcome_for`,
fixed: a true match and a true nomatch at `grain="boolean"` both score
`matched-as-expected` with `observed` ABSENT entirely (Level 1: no more
`wrong-span-or-captures` on every genuine match); a false positive's
`observed.span` is the schema's null shape, never `[None, None]`
(Level 2: `_observed_span`'s null-safety); and two `grain="full"`
(the default) controls prove the relaxation is `grain`-gated -- a
spanless match still scores `wrong-span-or-captures` at full grain, and
an ordinary real-span match is unchanged. 5 checks.

[B43] (2026-09-17, lane `b43giveup`, KB-20 -- the F3 investigation's
bench-side fix): `check_giveup_not_batched`, a STUB-adapter check (never
a real pcrec compile, seconds): a subject whose first iters=1 call gives
up is NEVER asked for iters>1, reads `gave-up` BY NAME dense across all
trials (shown DISTINCT from the existing hanging-subject `timed-out`
control), a control subject's `n_iters` and answers are IDENTICAL
whether it shares the cell with a give-up sibling or not (the no-op
witness), an all-give-up cell leaves nothing to calibrate without
crashing, and the harness note names the held-back subject. 6 checks.

[B42] L6b wave (2026-09-17, the four engine-adapter lanes + the merge's
landing bar): `check_high_byte_pattern_argv` -- the I-72 guard -- grew
three CONFIRMING arms beside the original pcrec/pcre2 ones: 1b
`onig-default` (the shared `\x93`-class witness), 1c `tre-default` (a
LITERAL raw-bytes witness, because TRE has no `\xHH` escape at all and
the shared spelling would test that gap, not the transport property),
1d `vectorscan-block-nosom` (BOOLEAN GRAIN: asserts `matched=True`
with `start`/`end` None -- X34's own shape -- never a span). Each arm
is gated on its adapter discovering, so a box without that engine's dev
package skips it by name rather than failing.

[B7]/L6b, lane `l6brustfin` (2026-09-19): a FOURTH shape, 1e
`rust-default` -- neither "compiles and matches" nor "matches at
boolean grain": this adapter is I-72-immune by the same file-based
transport construction as every other driver here, but the SHARED
raw-`\x93`/`\x94` witness hits a genuine, DIFFERENT structural limit
(`regex::bytes::RegexBuilder::new` takes `&str` for the pattern source,
never `&[u8]`, so a lone raw byte is invalid UTF-8) -- the arm asserts a
clean `did-not-compile` naming byte offset 0 (proving the bytes arrived
UNCORRUPTED: a genuinely argv-mangled spelling would instead be valid
UTF-8 and compile), with the corrupted-spelling control compiling but
not matching, the same distinguishability check every other arm here
carries.

[B77] lane U1 (2026-09-25, `docs/design/utf8_set_v1.md` 8.4 / 13):
`check_utf8_find_all_advance` -- the oracle OPTION WORD and the
CHARACTER-BOUNDARY find-all advance, with the charter's NEGATIVE case
(a byte-stepping advance must FAIL), in five parts over one witness
(`x*` over `a`, U+00E9, U+65E5, U+1F600, `b`: 11 bytes, 5 characters --
12 positions by byte, 6 by character): (1) the word is 0 on every
pattern of every committed byte set, UTF from `encoding = "utf8"`,
UCP from `requires-unicode-class-scope`, an unknown `encoding` refused
by name; (2) the oracle gives 12/6, and the byte-stepping rule
reproduced INLINE under the UTF word raises PCRE2_ERROR_BADUTFOFFSET
(-36); (3) EVERY driver through its adapter's real `measure()`: with
the handle's `utf8_advance` (-> `--utf8`) 6, without it 12 on every
byte engine (rust-default's byte-stepping count is printed, not
asserted -- measured 12 too); vectorscan (boolean grain) accepts the
flag inertly on a non-empty witness; (4) the pcre2 driver in its OWN
UTF mode (`--utf`): 6 with `--utf8`, the loop cut short by -36
without; (5) THE HARNESS WIRING: a synthetic `encoding = "utf8"` set in
a temp dir, its expectation derived by the real `expectations.derive`
(6), run through the real `harness.run_cell` on pcre2-interp ->
`matched-as-expected`; with `expectations.utf8_advance` sabotaged to
False the same cell reads `wrong-span-or-captures` ("expected 6 ...
observed 12"). 24 checks, ~1-2 min (builds every driver). The
byte-identical re-derivation of every set (U1's acceptance) is the
archived probe `docs/dev/measurements/probe_b77u1_rederive.py`; the
generic `check_expectations` gate keeps re-proving it on every run.

[B98] lane `b98rider` (2026-09-26, `docs/dev/known_issues.md` KB-33):
`check_kb33_refusal_metadata_declared` -- the control the [B95] re2
incident owed. One pattern (`` (unclosed ``) refuses cleanly on EVERY
discovered adapter family (onig, pcre2, pcrec, re2, rust, tre,
vectorscan -- confirmed live, so one witness serves all seven with no
per-adapter table); through each adapter's FIRST testee, the
did-not-compile row's `engine_metadata` keys must be a subset of that
testee's `describe()['engine_metadata_declaration']` -- the X15 rule
(`schema/validate.py`), run at the adapter boundary rather than after a
whole cell's trials are sunk into finding out at `store.write()` months
later, the way KB-33 itself was found. Same technique
`check_describe_schema_shape`'s KB-21 negative already established (a
real block, one field reverted, never an invented fixture): the
negative reproduces KB-33's exact bug (re2's own real `describe()`
block with `refusal_class` stripped back out) and is refused BY NAME.
VERIFIED against the real incident, not just the synthetic negative:
`testees/re2/adapter.py`'s `[B95]` fix was reverted locally (the
`refusal_class` `METADATA_DECL` entry removed, syntax preserved) and
this check FAILED naming exactly the missing key; `git checkout`
restored the fix and both arms passed again. 2 PASS lines.

[B98] lane `b98rider` (2026-09-26, KB-29 -- the find-all mid-loop
give-up truncation bug): `check_kb29_find_all_giveup_propagation` --
`testees/{pcre2,onig,pcrec}/driver.c`'s find-all loops now ALWAYS track
the loop's own terminal code (not only when no match had been found
yet), so a genuine give-up AFTER a match already succeeded this call is
never silently reported as a truncated `match`. Three REAL witnesses
(never fabricated): pcre2's `x*` under `--utf --utf-always-check`
without `--utf8` over an early multi-byte character
(PCRE2_ERROR_BADUTFOFFSET, -36); onig's `b|(a+)+$` over `b`+35 `a`s+`X`
(Oniguruma's own DEFAULT match-retry budget, ONIGERR_RETRY_LIMIT_
IN_MATCH_OVER, ~0.2 s); the same pattern under `pcrec-vm`
(PCREC_ERR_STEPS). Each with a control subject too short to reach the
give-up, still answering an ordinary `match` with its real count. The
bug's own reproduction (git-stash each driver, rebuild, confirm the
SAME three witnesses truncate to `match`, restore) was verified by hand
during this lane, not re-run automatically every pass -- see
docs/dev/known_issues.md KB-29. `vectorscan` is
structurally exempt (`GAVE_UP_CODES = frozenset()`). 6 PASS lines.

[B98] lane `b98kb29` (2026-09-26, KB-29's tre/re2/rust rider): the SAME
check gained a SEVENTH arm and a documentary note, closing KB-29's
"OWED" line. `tre`: FIXED defensively (the same mirrored shape), but an
exhaustive fault-injection census
(docs/dev/measurements/2026-09-26-kb29-tre-giveup-reachability.txt, an
LD_PRELOAD malloc/calloc/realloc call counter around exactly this
driver's own find-all call shape) found ZERO allocations inside ANY
`tre_regnexecb()` exec call across 1-7 backreference groups and
subjects 10 B-1,000,000 B, so `REG_ESPACE` -- the only code besides
`REG_OK`/`REG_NOMATCH` an exec call can return (confirmed against
libtre's own source, `tre-mem.c`/`tre-stack.c`) -- is UNREACHABLE from a
find-all loop's second-or-later call here; the new arm is a REGRESSION
CONTROL only (a genuine backreference-stress subject with no answer
still resolves as an ordinary `nomatch`, never a spurious `giveup:`),
never a positive give-up witness. `re2`/`rust`: NO code change --
confirmed by direct inspection that neither find-all loop has an
error-code channel at all (`RE2::Match()` returns `bool`;
`regex::find_at()`/`find()` return `Option`), so the bug shape cannot
exist there structurally, the same disposition `vectorscan` already
carries for an unrelated reason. 7 PASS lines total.

[B98] lane `b98rider` (2026-09-26, KB-34 -- the whole-subject wrap's
leading-verb placement bug): `check_kb34_leading_verb_hoist` --
`testees/vectorscan/driver.c`'s whole-subject wrap (`^(?:` + pattern +
`)\z`) used to bury a leading PCRE setting verb like `(*UCP)` at index 4,
which Hyperscan refuses (it must be at index 0); `leading_verb_len()`
now hoists any leading `(*NAME)` run outside the `(?:...)` group. Four
arms: the real `bench/utf8` witness (`(*UCP)\w+`) compiles where it used
to refuse, byte-exact diagnostic quoted; SEMANTICS via the real
`vectorscan-block-nosom-utf8` testee (a Cyrillic word matches, the same
word plus punctuation does not); the plain form untouched; an
unterminated `(*` left alone and still refusing. Verified against the
real bug by hand (git-stash driver.c, rebuild, confirm the exact
refusal, restore) -- see docs/dev/known_issues.md KB-34. 4 PASS lines.

[B101] (2026-09-26, lane b101repin, the re-pin to 02902356, abi 37; inbox
I-111): `check_noreqbyte_testee` (new, 6 checks) -- the `-fno-req-byte`
twin `pcrec-auto-noreqbyte`: the flag and bit read off the registry, the
derived id = `pcrec-auto`'s + `_noreqbyte` with `pcrec-auto`'s own shape
still the frozen one, the three req stamps by value on both arms of
`foo[0-9]+bar` / capability github-pat / uuid-grok (github-pat's denied
arm ALSO drops S1's `run-pinned-bounded` prefilter), and the null arm
(uuid-grok program-identical across the twin) with its control
(github-pat not). `check_deny_flag_controls` now splits the registry's
`|`-joined deny cells (the run-pinned rows) and takes an optional eighth
element naming the spelling; two new rows on `abc` for bit 32 and bit 16.
`check_mechanism_stamps` gains six ledger rows (I-111's S1BUILD / K65 /
step-6 movers by value) and the `B101_*` size-book constants.

[B104] (2026-09-27, lane b104repin, the re-pin to 751b9c6d, abi 39;
inbox I-112): TWO new check functions, `check_b104_reqrunenc_rightmost`
(7 checks) and `check_b104_k68_flags_mask` (1 check). The first asserts
I-112's seven predicted `-e utf8` `pcrec-auto` stamps BY VALUE from the
ACTUAL `bench/utf8` lit-* pattern texts (never retyped hex): the
necessary run's scanned member moves from its LEFTMOST byte (a UTF-8
lead byte on all seven at 02902356) to its RIGHTMOST (`rb_pick`'s own
`!bytekey` fallback, [OPT-REQRUN-ENC] stage 2), and RECORDS
`dfa_prefilter` on each without asserting a fixed value ([OPT-LITSCAN]
F3, filed by pcrec 2026-09-27, not yet fixed: the DFA candidate-start
scan still `memchr`s the literal's UTF-8 lead byte on four of the
seven). The second reproduces the K68 fix's own repro
(`/user\|/users`) through `pcrec-local`, grepping the emitted `.c`'s
`.flags = <N>ULL` line directly (no `engine_metadata` pair carries this
value): `0ULL` on the default arm and all three denied arms
(`-fno-vm-anchor-bound`/`-fno-end-window`/`-fno-req-byte`), where at
02902356 they read `1073741824`/`536870914`/`268435458` in turn.

[B129] (2026-10-09, lane b129prime): `check_prime_flag` -- the `--prime`
driver flag (one UNTIMED execution of the timed loop's own operation per
subject, immediately before the first clock reading, answer discarded;
scratch tier only until the schema records it). For a witness (`b` over
`xxabxbx`) on EVERY discovered adapter's first testee, in `search_short` and
`throughput`, with vs without the handle's `prime`: identical answer, span
and find-all count; `--prime` in the driver argv (captured at
`driverrun._run_list_with_resume`) iff asked; `harness.run_cell(prime=True)`
at the pinned tier refused BY NAME ("--prime is scratch-tier only until the
schema records it", raised before the store rule); CONTROL: the same call
without `prime` is not refused by that rule. Needs the email subject trees
generated (`make check` does it).

[B156] (2026-12-12, lane b156prep, the re-pin to 8ebbb8813, abi 115; inbox I-185): `selfcheck.py` gains
`B156_RESID` (github-pat +71 B, the one ledger witness whose program moved -- applied inside `_b152_moved`) and
`check_b135_two_pin_window` is re-aimed (canonical 8ebbb8813, also_pin 6a59f8296, d6c5e71a5 retired);
`check_calls.py`'s K134 arm runs its old-pin child at 6a59f8296.

[B154] (2026-12-08, lane b154prep, the re-pin to 6a59f8296, abi 114; inbox I-181): `check_b154_stamps` --
K178's never-match DFA (`empty`/`nomatch`) by value, the [CHECKERS] U3 lever through the adapter's new
`compiler` axis (`pcrec-auto-lookprod` -> `pcrec-harness --harness=product`), the identity control (lever +
`-fno-long-lookaround-dfa` == default), the compiler-axis refusals BY NAME, and K177's decline on utf8
`^\p{L}{4}$` (auto-utf8 `size-cap-retry` with no `RX_VM_PREFILTER_WHY`; vm-utf8 `forced` as the control). Three
pre-existing checks re-aimed for the NON-abi K177/K179 movers: the 65535 NFA wall reads `pcrec-dfa` (auto now
declines to the VM, asserted by its own arm), the altwide DFA wall at w-1024 reads `pcrec-dfa` (auto's K177
stamps asserted on a raw emit), and `_CAP_PAIRS`' auto arm moved `w-1024` -> `w-2048`.
