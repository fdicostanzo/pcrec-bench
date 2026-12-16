# testees/pcrec/ — the pcrec adapter

Provides fifty-two testees (+2 at [B140]: `pcrec-auto-sizefirst`, `pcrec-vm-sizefirst`, substitution-only; +3 at [B154]: the `pcrec-auto-lookprod` trio; `adapter.testees()` counts 62 incl. `pcrec-local` at 6a59f8296) at the commit pinned in `configs.toml` (counted
by `adapter.testees()` at the [B136] re-pin to 6b2dbd3e (adds FOUR deny arms:
`pcrec-auto-noreqhandoff`, `pcrec-auto-utf8-noreqhandoff`,
`pcrec-auto-norevend`, `pcrec-nocaps-norevend`); the [B135] (d) re-pin to
b8337c33 (adds none; the
[B135] re-pin to 7388f1c0 added none; the
[B126] re-pin to 255bcdd8 added none; [B124]'s 60366d747 added
two -- `pcrec-auto-nostartset` / `pcrec-vm-nostartset`); [B122]'s c4c70f2c
added none), and
one — `pcrec-local` — at no pin at all ([B39], 2026-09-06: two more,
`pcrec-auto-noclsfold` / `pcrec-vm-noclsfold`, joined at the d34c9131
re-pin, up from fourteen; [B77] U2, 2026-09-25: four more, the `-utf8`
siblings of the usual four, up from sixteen; [B101], 2026-09-26: one more,
`pcrec-auto-noreqbyte`, at the 02902356 re-pin; [B108], 2026-09-27: eight
more at the a32bc86e re-pin — `pcrec-{auto,vm}-nolitrun`,
`pcrec-{auto,vm}-noaltclsfactor`, `pcrec-{auto,vm}-noaltclsfactor-
nolitrun`, `pcrec-vm-noreqbyte-noreqrun[-nolitrun]` — up from twenty-one;
[B110], 2026-09-28: two more, `pcrec-auto-align64loops` /
`pcrec-auto-nolitrun-align64loops`, at the same pin — up from twenty-nine;
[B117], 2026-09-29: eight more, `pcrec-{auto,vm}-o{0,1,3,s}` (the
COMPILEE OPTIMIZATION-LEVEL axis, prep only — not yet measured), at the
same pin — up from thirty-one; [B121], 2026-10-01: four more,
`pcrec-vm-nocaps`/`-in` (inbox I-125 Q2: a like-for-like nocaps census
against the existing `pcrec-vm`/`pcrec-vm-in` caps pair) and
`pcrec-dfa`/`pcrec-dfa-nocaps` (I-125 Q3: the forced-DFA route, a
diagnostic request refused rather than downgraded — MEASURED: the
"reverse population" Q3 asks about, auto picking VM where a forced DFA
would have won, is EMPTY on bench/capability@0.1 and bench/syntax@0.1 as
of this pin, docs/dev/measurements/2026-10-01-b121-dfa-nocaps-census.txt),
at the same pin — up from thirty-nine):

| config id | pcrec flags | what it is for |
|---|---|---|
| `pcrec-auto` | `--features all` | the defaults: engine chosen automatically, captures on |
| `pcrec-nocaps` | `+ --no-captures` | the axis that recovers a pure-DFA artifact for a group-bearing pattern |
| `pcrec-vm` | `+ --engine=vm` | the VM forced, prefilter off, so the VM derives the whole span independently |
| `pcrec-auto-in` | `--features all` + `buffer_frames = 32768`, `buffer_trail = 131072` | the defaults, matched through the `_in` entries with a caller-provided frame buffer. INERT wherever `auto` picks the DFA — which is still every artifact of `bench/email` (RE-VERIFIED at pin 36d5963, 2026-08-29: all six `auto`/`nocaps` artifacts stamp `RX_ENGINE "dfa"`, both forms), so it is DEFINED but NOT MEASURED there (the checks use it; it goes live on a sub-bench with VM-selected patterns under `auto` — and since 36d5963 `bench/loglines` HAS one: `level-context` is a VM artifact under `auto`, the [SEL-1] fallback) |
| `pcrec-vm-in` | `+ --engine=vm` + the same two capacities | RULED 2026-08-25 (manager + pcrec manager; Frank's word pending via the inbox): the VM forced with the buffer, the one entry on `bench/email` where the depth path is reachable and the capacities were measured — the sixth cell of the [B8] window |
| `pcrec-auto-clang`, `pcrec-nocaps-clang`, `pcrec-vm-clang` | the same flags as their gcc siblings, plus `cc = "clang"` | ([B24]) THE COMPILEE TOOLCHAIN AXIS: the same pcrec artifact, compiled by clang instead of gcc. See below |
| `pcrec-auto-bigcap`, `pcrec-vm-bigcap` | the same flags as `pcrec-auto` / `pcrec-vm`, plus `max_emit_bytes = 8388608` and `max_emit_code_bytes = 8388608` | ([B31]) THE EMITTED-SIZE CAP AXIS: pcrec's two raise-only per-compile overrides, at 8 MiB, so `bench/altwide`'s wide rungs emit an artifact instead of a refusal. See below |
| `pcrec-auto-noedge` | the same flags as `pcrec-auto`, plus `-fno-scan-edge` | ([B32]) THE SCAN-EDGE DENY AXIS: the [OPT-5] scan edge denied, so the artifact is the pre-[OPT-5] machine built at the SAME pin — [OPT-EDGE]'s BEFORE. See below |
| `pcrec-auto-noisland` | the same flags as `pcrec-auto`, plus `-fno-alt-island` | ([B37]) THE ALTERNATION-ISLAND DENY AXIS: pcrec [ENG-ISL] STEP 1's VM alternation island (abi 18, a trie over a flat literal alternation's bytes instead of vm_alt's resume chain) DENIED, so the artifact is the pre-[ENG-ISL] VM program built at the SAME pin — the island's BEFORE on bench/altwide (the ORDER pair w-256/srt-256, the VM refusal wall, the island/chain code-byte ratios), with the lowering as the one variable. Derives `pcrec_334fd10e_auto-caps-simdna_noisland`. At this pin the denial also moves `vm_frameless` (a prefix-free island pushes nothing; the chain does) and `vm_entry_shape` (a framed artifact is `plain`) — the frame discipline and the entry chain travel with the lowering |
| `pcrec-auto-noclsfold`, `pcrec-vm-noclsfold` | the same flags as `pcrec-auto` / `pcrec-vm`, plus `-fno-cls-fold` | ([B39], pin d34c9131 / abi 23) THE ASCII-FOLD CLASS-TEST DENY AXIS: pcrec [FORM-CHAR] STEP 1's fold shape denied — every two-member fold-pair class (what `(?i)` makes of a letter, D23) reads its 32-byte bitmap again instead of `(byte | 0x20) == lower`, and the tables are emitted again — at the SAME pin, so the pair is the fold's BEFORE/AFTER with the class-test shape as the one variable. TWO siblings because the fold is VM ROUTE ONLY (tuning.md §2.22): `auto` took the DFA on the bench's only `(?i)` patterns (altwide ci-256/ci-512) at 334fd10e, so the `auto` pair is byte-identical (MEASURED — the same-pin noise-floor control) and the `vm` pair is the one the AFTER is read on. `config_extra` word `noclsfold`, after `noisland`. |
| `pcrec-auto-inline`, `pcrec-vm-inline` | `--features all --allow-code=c` (+ `--engine=vm`), `callout_spelling = "inline"`, `unusual_only` | ([B148] inline arm part 2, pin cb32eda28 / abi 93; docs/dev/lanes/b148inline_report.md 3-4, b148inline2_report.md) THE INLINE CALLOUT ARM: the unusual set's callout members compiled with the callee C bodies INSIDE the pattern. For a member with a row in `bench/unusual/inline/blocks.tsv` the adapter compiles `pcrec -p rx ... --allow-code=c --include-block <abs fragment>:<line> <abs entry>` (the fragment digest recomputed and checked against blocks.tsv; the entry's one `include ... sha256` line is pcrec's own pin check) INSTEAD of `--pattern`; twin arms, `-nofn`/assisted arms and non-callout patterns keep `--pattern` (an assisted pattern on an inline testee is still the separate-TU shape). The grant `--allow-code=c` lives in the config's `flags` (visible in `build_flags`/`runtime_options`), never in the adapter (the b149 "never passed by the adapter" check exempts one marked line and gains a config-level iff: grant <=> `callout_spelling = inline`). No binding unit is linked; only the member arm links one TU, `inline_user.c` (`void *ub_inline_user` set by a constructor from `values/users.tsv`) beside `callees.o` (for `ub_member_new`). Metadata: `callout_binding` `inline` (the enum's third value) set from `RX_CODE_LANGS "c"` (new text-read stamp, declared `code_langs`) with an empty `callout_bindings`; `inline_entry_sha256` / `inline_fragment_sha256` declared (sha256, pattern scope); NO `callees_sha256` and NO `callout_fires` on an inline row (no counting analogue: a counting segment would need a header; the callees are pure and segment == callee on 300k views, check_inline). `config_extra` token `inline`, the new LAST `compose_config_extra` part: `pcrec_<pin>_{auto,vm}-caps-simdna_inline` (the frozen-renderer arm in selfcheck `check_encoding_axis` gains the `inline` branch; every config without the key stays held to the frozen four-part renderer). Capability: both are `unusual_only`, so excluded from bench/capability's roster and copied from their sibling by bench/unusual's `INLINE_ARMS`. Build-dependent checks: `tools/check_inline_pcrec.py` (written, NOT YET RUN). |
| `pcrec-auto-noreqbyte` | the same flags as `pcrec-auto`, plus `-fno-req-byte` | ([B101], pin 02902356 / abi 37) THE NECESSARY-BYTE PRE-CHECK DENY AXIS: pcrec [OPT-REQBYTE] (bit 30) denied, so no necessary byte or run is analysed or checked — `req_byte`/`req_run`/`req_why` all `none` — at the SAME pin. [OPT-REQBYTE] landed in pcrec's batch 1 (every pin held since 8d716693 carries it), so this TWIN is the only instrument that isolates it (inbox I-111's owed timing, capability@0.1's twelve landing-bar cells). NOT a pure pre-check twin where S1's `run-pinned` prefilter is built on the run (github-pat, router-prefix-order: the prefilter falls back too); program-IDENTICAL where the byte is `dominated` with no run (floor-byte, uuid-grok); `rx_info.flags` = 1073741824 on every denied artifact (not in pcrec's strategy_denials mask). `config_extra` word `noreqbyte`, after `noclsfold`. See "Re-pin at 02902356" |
| `pcrec-auto-nolitrun`, `pcrec-vm-nolitrun` | the same flags as `pcrec-auto` / `pcrec-vm`, plus `-fno-lit-run` | ([B108], pin a32bc86e / abi 41) THE [OPT-LITSCAN] S2a VM LITERAL-RUN DENY AXIS: every VM literal run of two-plus bytes (and an island's single-child trie chain) goes back to the pre-abi-41 per-byte compare chain — S2a's BEFORE at the SAME pin. `RX_VM_LIT_RUNS` 1 → 0 on a plain 3-byte literal forced VM (`vm_program_bytes` 256 → 550); `-fno-lit-run` is in pcrec's strategy_denials mask, so a run-free artifact is `.flags`-identical. `config_extra` word `nolitrun`, after `noreqbyte`. See "Re-pin at a32bc86e" |
| `pcrec-auto-noaltclsfactor`, `pcrec-vm-noaltclsfactor` | the same flags as `pcrec-auto` / `pcrec-vm`, plus `-fno-altcls-factor` | ([B108], pin a32bc86e) THE [OPT-ALTCLS] STAGE-2 PREFIX-FACTORING DENY AXIS: an axis that predates this bench (shim.c's own ALTCLS paragraph) but never had a pinned testee until I-113 §7.1's 2x2 asked whether factoring changes what S2a's runs ARE. `config_extra` word `noaltclsfactor`, after `nolitrun` |
| `pcrec-auto-noaltclsfactor-nolitrun`, `pcrec-vm-noaltclsfactor-nolitrun` | `-fno-altcls-factor -fno-lit-run` together | ([B108]) the 2x2's fourth corner, both mechanisms denied at once |
| `pcrec-vm-noreqbyte-noreqrun`, `pcrec-vm-noreqbyte-noreqrun-nolitrun` | `--engine=vm -fno-req-byte -fno-req-run[ -fno-lit-run]` | ([B108], I-113 §7.2's L-SWEEP) both whole-window pre-checks denied so a failing subject reaches the VM's own P4 compare (or, on the second config, the pre-abi-41 chain) rather than being answered by a memchr/memcmp pair first |
| `pcrec-auto-align64` | the same flags as `pcrec-auto`, plus `cflags = ["-falign-functions=64"]` | ([B35]) THE COMPILEE-FLAGS AXIS: OUR OWN phase-2 `$CC` compile of the artifact+shim gains one extra flag, never passed to pcrec — pcrec I-39 (v)'s layout probe for the disputed `floor` / match / `auto` cell. See below |
| `pcrec-auto-align64loops`, `pcrec-auto-nolitrun-align64loops` | the same flags as `pcrec-auto` / `pcrec-auto-nolitrun`, plus `cflags = ["-falign-functions=64", "-falign-loops=64"]` | ([B110], pin a32bc86e, inbox I-115 Q2) THE PLACEMENT-TWIN PAIR: pcrec's own follow-up on O-64/O-65's [OPT-LITSCAN] S2a reading, separating CODE from PLACEMENT for the aws-access-key-id ×1.037 and logparse-atomic-removed +0.7-1.4 ns findings. Both function AND loop-head landing pinned (against `pcrec-auto-align64`'s function-only pin) — b110probe's own objdump probe (I-115 Q6) found the lit-run "attempt" loop's head lands at three different `mod 16` offsets across L=2..40 with NO `.p2align` directive of its own, purely from how much code happens to precede it. `effective_cflags` joins both flags into ONE `cf-align-functions-64-align-loops-64` token; the nolitrun sibling composes it AFTER the `nolitrun` deny word (chartering order: cc, caps, denies, cflags, encoding), deriving `pcrec-auto-nolitrun`'s own id plus the token, never colliding with either single-variable sibling. `check_cflags_axis`'s new arm (2b) proves the composition and the CLI listing; docs/dev/lanes/b110probe_report.md hands back the exact `run_suite.sh` invocation for the manager's window — this lane measures nothing pinned itself |
| `pcrec-auto-utf8`, `pcrec-nocaps-utf8`, `pcrec-vm-utf8`, `pcrec-vm-in-utf8` | the same flags as `pcrec-auto` / `-nocaps` / `-vm` / `-vm-in` (and the `-in` capacities), plus `-e utf8` | ([B77] U2, 2026-09-25) THE ENGINE-ENCODING AXIS: the usual four compiled `-e utf8` (UD §9.2 stage 2) for `bench/utf8` — same pin, the encoding the one variable moved. `effective_encoding` puts `utf8` in `config_extra` (the FIFTH `compose_config_extra` part), so each derives its sibling's id plus `_utf8`. See below |
| `pcrec-{auto,vm}-o0`, `-o1`, `-o3`, `-os` | the same flags as `pcrec-auto` / `pcrec-vm`, plus `cflags = ["-O<n>"]` | ([B117], Frank 2026-09-29, LOW PRIORITY) THE COMPILEE OPTIMIZATION-LEVEL AXIS: OUR OWN phase-2 `$CC` compile of the artifact+shim at `-O0`/`-O1`/`-O3`/`-Os` instead of the fixed `-O2` — gcc/clang take the LAST `-O` flag, so `build_flags` NAMES the effective level explicitly (`effective_olevel()`). `pcrec-auto`/`pcrec-vm` ARE this axis's `-O2` arm; no `-o2` testee exists. PREP ONLY — `check_olevel_axis` (`make check-harness`) proves the override reaches real codegen (a hand-chosen forced-VM witness's `.text` bytes differ between `-O0` and `-O3`) and that neither level breaks the libpcre2 oracle agreement; the census over `bench/capability` is OWED to a measurement window (docs/dev/measurements/probe_b117_olevel_census.py). See docs/dev/plan.md [B117] and docs/dev/lanes/b117prep_report.md |
| `pcrec-vm-nocaps`, `pcrec-vm-nocaps-in` | the same flags as `pcrec-vm` / `pcrec-vm-in`, plus `--no-captures` | ([B121], inbox I-125 Q2) THE FORCED-VM NOCAPS PAIR: mirrors `pcrec-nocaps`'s relationship to `pcrec-auto`, on the forced VM route — a like-for-like nocaps census against the existing caps pair. MEASURED: the compiling population is cell-for-cell IDENTICAL to `pcrec-vm`/`pcrec-auto`'s own on bench/capability@0.1 and bench/syntax@0.1 (124/128, 83/83) — `--no-captures` never refuses anything the forced VM route alone accepts |
| `pcrec-dfa`, `pcrec-dfa-nocaps` | `--engine=dfa`[`, --no-captures`] | ([B121], inbox I-125 Q3) THE FORCED-DFA PAIR: the DFA route forced — a DIAGNOSTIC REQUEST, REFUSED rather than downgraded (unlike `auto`'s silent VM fallback). `pcrec-dfa` (captures on, the default) refuses every capturing-group pattern outright ("this pattern requires captures ... pass --no-captures for a DFA-only artifact, or omit --engine=dfa"), plus every backrefs/lookaround/k-reset/true-recursion pattern (VM-only regardless of captures). `pcrec-dfa-nocaps` additionally compiles every capturing-group pattern that carries none of those VM-only constructs (93/128 capability, 64/95 syntax vs 58/128, 57/95 for `pcrec-dfa`). THE REVERSE-POPULATION FINDING (Q3's own framing: "auto picks VM, a forced DFA would have won"): MEASURED EMPTY on bench/capability@0.1 and bench/syntax@0.1 at this pin, both forms — `auto` already prefers the DFA whenever it can represent the pattern under `--no-captures`, confirmed structurally too (`pcrec-nocaps` and forced `pcrec-dfa-nocaps` are PROGRAM-IDENTICAL, `tools/program_identity.py` v2, wherever both compile: 93/93 + 64/64, 0 changed). docs/dev/measurements/2026-10-01-b121-dfa-nocaps-census.txt |
| `pcrec-auto-nostartset`, `pcrec-vm-nostartset` | the same flags as `pcrec-auto` / `pcrec-vm`, plus `-fno-start-set` | ([B124], pin 60366d747 / abi 65) THE [START-SET] DENY AXIS: both hats denied at the SAME pin (`--list-axes` `prefilter` rows `first-class` / `first-memchr-bounded` / `first-class-bounded`, bit 47) -- a VM attempt loop attempts at every position again (`vm_start_scan` `first-class` -> `none`, the 256-entry seek table gone) and a seeded DFA's bounded skip tests the escape set again (`first-*-bounded` -> the pre-abi-64 value). TWO siblings because the hats split by route: the VM hat fires on forced-VM unanchored artifacts with a non-nullable start set (`pcrec-vm-nostartset` vs `pcrec-vm` = stage 2's BEFORE/AFTER), the DFA hat on seeded DFA scans and hybrid prefilters `auto` reaches (`pcrec-auto-nostartset` vs `pcrec-auto` = stage 3's). The deny arm of the [B124] AFTER window. `config_extra` word `nostartset`, LAST in `DENY_FLAGS` order. See "Re-pin at 60366d747" |
| `pcrec-auto-noreqhandoff`, `pcrec-auto-utf8-noreqhandoff` | the same flags as `pcrec-auto` / `pcrec-auto-utf8`, plus `-fno-req-handoff` | ([B136], pin 00c97769 / abi 75, inbox I-147 ask 1) THE [REQ-HANDOFF-L1] DENY ARM: BOTH the entry handoff and abi 75's re-entry removed (bit 46, listed on the `prefilter` AND `req-use` axes) -- the NO-handoff artifact, NOT main-before-L1 (it also removes K82's entry handoff, so it reproduces b8337c33's program only on the six patterns that gained their K at abi 75: census `to-B` on 12 of 12 rows). Measured at a NAMED pin: `pcrec-auto-noreqhandoff@00c97769` (the `@pin` mechanism, never bare). `config_extra` word `noreqhandoff` (ids `pcrec_00c97769_auto-caps-simdna_noreqhandoff`, `..._noreqhandoff-utf8`). See "Re-pin at 6b2dbd3e" |
| `pcrec-auto-norevend`, `pcrec-nocaps-norevend` | `pcrec-auto` / `pcrec-nocaps` flags plus `-fno-rev-end` | ([B136], inbox I-147 ask 4 / rewtwin) [OPT-REVEND]'s reverse-from-end locate denied (`locate` axis, bit 52) at the SAME pin: the same-pin arm that settles whether O-96's +2..8% on litrun's whole forms is the Zen 1 box or the a15fb77b pin. `config_extra` word `norevend`. See "Re-pin at 6b2dbd3e" |
| `pcrec-auto-lookprod`, `pcrec-auto-lookprod-norevend`, `pcrec-auto-lookprod-utf8` | `pcrec-auto`'s flags (+ `-fno-rev-end` / + `-e utf8`) plus `--harness=product`, with `compiler = "pcrec-harness"` | ([B154], pin 6a59f8296, inbox I-181) U3's MOVED ARM: the pin build's TEST binary `pcrec-harness` with the lever `--harness=product` (a lookaround the one-character context node does not take becomes a checker product in the DFA; pcrec docs/design/checkers.md "The bench"). The VM twin is plain `pcrec-auto` at the same pin. `-norevend` is the rev-end movers' second lever arm; `-utf8` serves bench/utf8 `asr-lb-varwidth`/`asr-lb-neg`. `config_extra` token `harness-product`, composed LAST (after `utf8`), so every pre-existing id is unchanged. EXCLUDED from bench/capability's roster (a lever, not a product config). See "Re-pin at 6a59f8296" |
| `pcrec-local` | `--features all` + `$PCREC_LOCAL_FLAGS` | **a PROVIDED binary, `$PCREC_BIN`** ([B10], Frank's I-4 (c)): the edit-test loop's testee. No pin, SCRATCH TIER BY CONSTRUCTION, never in `store/`, never ranked. See below |

| file | role |
|---|---|
| `adapter.py` | the configs; the pin; `effective_cc()` (the compilee-toolchain rule); `effective_caps()` + `effective_denies()` + `effective_cflags()` + `effective_encoding()` + `compose_config_extra()` (the emitted-size cap rule, the deny-axis rule, the compilee-flags rule, the engine-encoding rule, and the ONE place `config_extra`'s parts are ordered); `effective_olevel()` ([B117]: which of a `cflags` list is the LAST `-O` flag, so `build_flags` names the EFFECTIVE optimization level rather than leaving gcc/clang's last-flag-wins precedence to a reader's memory); `scan_edge_counts()` (the [B32] covariate: pcrec's own `[OPT-5] SCAN EDGE:` marker counted in the emitted C and attributed to the machine it lands in); `binary_for()` (the ONE place the binary is chosen: the pin's, or `$PCREC_BIN`); `local_provenance()` (the `local:` version); the engine-metadata DECLARATION; the `buffer_*` config → driver argv plumbing |
| `pin.sh` | `git archive <commit>` from pcrec into the build root, and `make` THERE |
| `shim.c` | **the one file in this project that knows pcrec's ABI** |
| `driver.c` | the timing driver; its `dlopen` is the third AOT compile phase; `--buffer-frames N --buffer-trail M` allocate the caller-provided regions once per run; `--mode subst` ([B140]: `--sizing bound|first`, `--bound ID=BYTES`, `--out-dir`, `--template`/`--subst-flags` accepted and unread because the template is baked in at compile; the `out` line; `--find-all`/`--prime`/`--utf8`/the buffers refused by name) |
| `timed_subst.c` + `timed_subst.h` | ([B140] b140pcrec, BD16) THE SUBSTITUTION TIMED CALL, ISOLATED: `timed_subst()` holds everything between a `--mode subst` subject's two clock reads (one `pb_subst_all` call into the pre-faulted buffer on the bound arm; the sizing call `out == NULL, cap == 0` then the real call on the size-first arm) in a translation unit of its own, `noinline` + `aligned(64)`. A NEW unit, not a new function in `timed.c`: `timed.c`/`timed.h` stay byte-identical (diff-empty; `timed_run`'s disassembly and alignment identical, docs/dev/measurements/2026-10-25-b140pcrec-instrument-additivity.txt). `adapter.py` passes `extra_sources=["timed_subst.c"]` to `build_driver` |
| `subst_shim.c` | ([B140] b140pcrec) a SECOND translation unit of the same `.so` as `shim.c`, built only for a substitution cell: includes the subst artifact (`pcrec -p sub --subst-file`), the rx header (`extern rx_info`) and the support unit PRIVATE to it (`PCREC_SUPPORT_STATIC`, no `pcrec_subst_*` dynamic symbol), and exports ONE function, `pb_subst_all` - the contract's own `sub_all()` (subst_api.md 6.9): iterator init, context setup + check, `pcrec_subst_replace_all` - plus `pb_subst_modules`/`pb_subst_uses_scratch`. The case-region scratch is a static 64 KiB (a batch of 64 x one group; a scratch NOSPACE would be a named failure) |
| `timed.c` + `timed.h` | ([B133], BD16) THE TIMED LOOP, ISOLATED: `timed_run()` holds everything between a subject's two clock reads (search / find-all / whole-subject, the [B129] `--prime` pass, the `_in` buffer variants) in a translation unit of its own, `noinline` + `aligned(64)`; `driver.c` keeps only argv, loading, the stamp getters and output, and hands `timed_run()` the resolved entry points. The four shim wrappers the loop calls (`pb_search`, `pb_match_caps`, `pb_search_in`, `pb_match_caps_in`) are `aligned(64)` in `shim.c` (`PB_TIMED`) — [B132] found a getter above them shifting them mod 64. Adding stamps/getters to `driver.c` or `shim.c` is therefore NOT an instrument change any more; editing `timed.*` or `PB_TIMED` is. See "Re-pin control" below |
| `configs.toml` | the config ids, `pin = "<commit>"` (+ `also_pins = [...]`, [B135]: pins a process may select with `$PCRECBENCH_PCREC_PIN`; `scripts/run_window.sh` spells it `testee@pin`), the optional per-config `cc` and its precedence ruling ([B24]), the optional per-config `max_emit_bytes` / `max_emit_code_bytes` with the measured derivation of the 8 MiB bound ([B31]), the `_in` testees' capacities with the measurement that chose them, and `[testees.pcrec-local]` (`local = true`, `binary = "PCREC_BIN"`, `extra_flags = "PCREC_LOCAL_FLAGS"`) |
| `analyses/` | ([B160]) the six committed fixed UTF-8 byte-rate tables + `MANIFEST.tsv` (sha256, stamp digest, pcrec source/commit); see its CLAUDE.md |
| `list_axes.tsv` | ([B18]) pcrec's `--list-axes` output at the pin, VERBATIM under a source header — the FOURTH registry surface (pcrec registry.md §6). `adapter.registry_check()` checks the declared stamp value sets against it; `make check-harness` diffs it against the pin's live output and reads the deny flags' spellings from it. Re-archive at every re-pin: the diff is the list of what moved. **Since the [B124] pin ([B124], pcrec I-128/I-129; first carrier 5328a87d) the dump carries a `#section memfn` block AFTER pcrec's own table** (pcrec-memory-functions' option rows, another column set; 0 rows at this pin): every reader selects the MAIN table, the rows before the first `#section` line (`adapter.registry_main_lines` / `registry_sections`), and every row/axis count quoted in this repo is the main table's |
| `list_definitions.tsv` | ([B19]) pcrec's `--list-definitions \| grep -v '^#'` output at the pin, VERBATIM under a source header — the FIFTH registry surface ([DD-11], pcrec registry.md §9): one row per construct DEFINED in terms of another. Nothing the adapter reads depends on it; `make check-harness` diffs it against the pin's live output (`check_list_definitions_registry`). Re-archive at every re-pin |
| `list_limits.tsv` | ([B22]) pcrec's `--list-limits` output at the pin, VERBATIM under a source header — the SIXTH registry surface (pcrec D90 / [LIM-1], table_contract.md) and the THIRD archive target (inbox I-25): one row per numeric limit in pcrec's `src/core/limits.def` (44 at 263b013, 45 at a7e0bdf, 57 at cd371441 — [OPT-5]'s `PCREC_MAX_SCAN_EDGES` and [K50]'s `PCREC_STARTPOS_GUARD_TEXT_MAX` joined in turn), the table this bench's overflow readings (`>32000 states` = `PCREC_MAX_DFA_STATES_TABLE`, the K7 budget = `PCREC_MAX_SUBSET_ELEMS`, the [ENG-ABS] 4096 = `PCREC_ANCHORED_MAX_STATES`, the [ART-SIZE] caps) now resolve against by name. Nothing a RECORD carries is read from it (every cap/capacity a record needs is stamped per artifact); the ONE thing that reads it is the [B31] cap axis' raise-only FLOOR check, which refuses a below-default config value in the bench's own words and takes pcrec's two defaults from here rather than keeping a second copy of them. `make check-harness` diffs it against the pin's live output (`check_list_limits_registry`). Re-archive at every re-pin |
| `list_schema.tsv` | ([B42] restart step (4)/b42repin, 2026-09-16) pcrec's `--list-schema` output at the pin, VERBATIM under a source header — the SEVENTH registry surface ([DD-13b.W23.1], docs/spec/rxt_format.md / table_contract.md), archived for the FIRST TIME at cd371441 (the pin that shipped the query itself): one row per (scope, line-kind) the `.rxt` parser enforces, plus a `surface` section naming what it deliberately does NOT validate. Nothing in this project's adapters or checks reads it yet — archived now so the registry-surface census stays complete at this pin, and against the day `docs/design/rxt_needs_v1.md` needs it. NOT diffed by `make check-harness` (no `check_list_schema_registry` exists) |

**The RE-PIN CHECKLIST, in full** ([B41] (b), 2026-09-11; extended
2026-09-16 for `list_schema.tsv`): re-archive `list_axes.tsv`,
`list_definitions.tsv`, `list_limits.tsv` and, since cd371441,
`list_schema.tsv` against the new pin's live output (the four rows
above), THEN append the new pin to `catalogue/rules.toml`'s
`[[pin_order]]` table — a MINOR catalogue-version bump,
interpreter_v1.md §11 Q10's ruling ("both": the checklist prevents the
omission, and R-BUCKET-SPAN's exit-2 message naming the missing slug is
the fallback if it happens anyway). See `catalogue/CLAUDE.md`'s own "At
a RE-PIN" paragraph for the exact step and its version-bump rule; do it
in the SAME commit as the re-pin, not a follow-up — a pin absent from
`[[pin_order]]` is silent until `make check-interpret` (or a report
spanning it) actually needs it. Also check `--list-syntax` against
`bench/syntax`'s seed file (`bench/syntax/list_syntax_<sha>.tsv`): if it
moved, DO NOT re-seed on your own initiative unless only non-machine-read
columns changed — report the delta for a ruling (cd371441 moved two
rows' `built` column only, `\p{L}`/`\P{L}`, left un-re-seeded).

**A NEW `configs.toml` ROW needs a `bench/capability` roster row too**
([B111], 2026-09-28): every entry in the table at the top of this file
must also appear in `bench/capability/gen_patterns.py`'s
`EXT_BENCH_ROSTER` (its declared REQUIRES tokens) or its
`EXCLUDED_TESTEES` (a one-line reason it is deliberately absent) — `make
check-harness`'s `check_capability_roster_coverage` fails BY NAME on a
config in neither, in the SAME commit that adds it. This bit the two
[B110] `align64loops` testees the day after `pcrec-auto-nolitrun`'s own
identical incident (outbox O-64/O-65 -> O-67 item 4); see
`bench/capability/CLAUDE.md`'s own `[B111]` section for the exact
procedure and every existing pcrec row's reasoning.

## [B160] The committed analysis-table axis: `analysis = "<name>"` (inbox I-192, [UTF8-RATE])

A per-config key, `-e utf8` configs ONLY (refused BY NAME on a byte config, on a config that also spells `--analysis`/`-I`, on a
name outside `analyses/MANIFEST.tsv`). It appends `--analysis NAME` to the effective flags (so the existing [B115] `an-NAME` id
token, `build_flags` and the `findings` stamp follow ONE path) and passes `-I testees/pcrec/analyses` as a FIXED PROTOCOL TOKEN
(the `-fcomments` shape: not in `cfg["flags"]`, invisible in the id). 18 testees: `pcrec-{auto,nocaps,vm}-utf8-<table>` for the six
tables (`u8g2s2 u8g2s10 u8g2s30 u8g2s50 u8t1s10 u8t0`); `pcrec-vm-in-utf8` has none (compile-identical to `-vm-`). Verified at 9d90cb691:
the pin accepts `-I DIR --analysis NAME` and stamps `byte-rate=<name>:<digest>` with pcrec's own six digests; no analysis stamps
`byte-rate=none`; a byte compile reads `default`. Check: `tools/check_b160.py` (in `check-harness`).

## [B115] FINDINGS-BENCH-TIERS: a scratch-tier pcrec build, NEVER a re-pin

Inbox I-118 / outbox O-72 (2026-09-28): pcrec's [FINDINGS] set (B0-B6,
`docs/spec/findings.md`) gives four scratch-tier columns — DEFAULT /
DECLARED / PROFILED / ORACLE-BEST — read by Frank before any ruling on
whether findings ever touches a published config. **`configs.toml`'s pin
stays `a32bc86e` (abi 41)** — this commit predates `--analysis`, `-I` and
`pcrec-analyze` entirely (abi 40/[FINDINGS] B1 only). The named post-B6
commit, **f7f5a143** (abi 44), is built the way `pin.sh` builds any
commit (`testees/pcrec/pin.sh f7f5a143`, a `git archive` into
`build/pcrec-f7f5a143/`, never touching `~/pcrec`) and `pcrec-local` is
pointed at it via `$PCREC_BIN` — SCRATCH TIER BY CONSTRUCTION ([B10]),
exactly like any other `pcrec-local` sweep. Nothing here moves
`configs.toml`, the pinned registries, or any pinned testee's derived id.

**`pcrec-local`'s derived id gained two more tokens** (`effective_tune` /
`effective_analysis`, `adapter.py`), the SAME shape as `effective_
encoding`'s: read off the EFFECTIVE flags (so
`$PCREC_LOCAL_FLAGS="--tune=1 --analysis weblog"` reaches the id),
refused BY NAME on an unrecognised value or a disagreement, `None` (no
token) when absent. `--tune=N` (aliases `min-size`/`size`/`balanced`/
`speed`/`max-speed` all normalise to the SAME slug: `tune-m2`/`tune-m1`/
`tune-0`/`tune-1`/`tune-2`) and `--analysis NAME` (`an-<name>`, checked
against pcrec's own `[a-z][a-z0-9_-]*` grammar, never a closed list — a
caller-authored bundle via `-I` can name anything legal). Both join
`compose_config_extra`'s parts LAST (after `utf8`, [B77] U2's own last
part), so the slug stays append-only. `-I DIR` itself needs no
recognition at all: it is a directory, not an identity, and rides in
`flags` like any other pcrec argv token, reaching pcrec's argv but never
`config_extra`. No `configs.toml` row declares either axis, so every
PRE-EXISTING testee_id is unchanged (`tools/selfcheck.py:
check_b115_tune_analysis_axis` arm 2 proves it directly: every pinned
config's `tune_extra`/`analysis_extra` reads `None`).

**Every compile row now carries `findings`** (`engine_metadata`, type
`string`): the `<PREFIX>_FINDINGS` macro's value (`byte-rate=<bundle>:
<16-hex digest>`), read from the emitted `.c`/`.h` TEXT
(`adapter.findings_stamp()`) rather than through `shim.c` — the value is
a static string fixed at emit time, and [B108]'s own note already found
no shim getter reads `rx_info.findings` (D77's "no run-time consumer"
precedent); [B115] needed a consumer at the ADAPTER level, not the shim
level, so the text this file already opens for `emit_bytes` carries it.
Present on every artifact this pin emits (abi >= 40); `default` when no
`--analysis`/`-I` is named. This is the cross-check inbox I-118 §2 asks
for: a DECLARED/PROFILED cell's `findings` value must be checked against
`pcrec --list-analysis NAME`'s own printed digest for the same (query,
encoding) before the cell's number is trusted — done live, on a real
compile, by `check_b115_tune_analysis_axis` arm 3.

**`testees/pcrec/findings/{loglines,email}/`** holds the DECLARED/
PROFILED bundles and their provenance (R-BENCH-4: nothing pcrec-shaped
lives under `bench/`) — see their own CLAUDE.mds and README.mds for the
exact build recipe, the sha256-level disjointness proof against the
committed manifests, and the archived `--list-analysis` output for
`weblog`/`log`/each PROFILED bundle. `bench/{loglines,email}/gen_
subjects.py` / `gen_throughput_subjects.py` gained `--seed S --out DIR`
(defaults byte-identical to before, proven by `make check-harness`'s
manifest gate) — the TRAIN generation a PROFILED bundle is built from,
written under `/var/tmp/b115/`, never committed.

**`scripts/findings_tiers.sh`** sweeps the four-column product into a
scratch store under `/var/tmp/b115/store`; **`scripts/
findings_tiers_matrix.py`** reduces it into one TSV per set (DEFAULT /
DECLARED-* / PROFILED / ORACLE-BEST + the three deltas, ORACLE-BEST's
argmin arm named). See `scripts/CLAUDE.md`. Whether any of this earns a
published config, an ORACLE-BEST-shaped pinned testee, or a re-pin at
all is Frank's call after reading the numbers (outbox O-72's own
closing line) — nothing here anticipates that ruling.

## `pin.sh` never writes inside pcrec

`/home/duxevents/pcrec` is read-only to this project. `pin.sh` extracts a
detached snapshot with `git archive` into
`$PCRECBENCH_BUILD_ROOT/pcrec-<commit>/` (default: the repo's MAIN tree's
`build/`, resolved via `git rev-parse --git-common-dir` so a worktree lands
in the same place its main tree does) and builds it there under
`gnutimeout 900`. Two consequences, both deliberate: a pcrec session running
its test batteries in that tree cannot be disturbed by a bench run, and a
bench number can never come from a dirty working tree. An existing build is
REUSED — the test is "the binary exists", which a half-finished extraction
cannot satisfy. `PIN.tsv` beside the tree carries the full commit, because a
`git archive` snapshot has no `.git` to ask.

## `pcrec-local`: a provided binary, scratch by construction ([B10])

    PCREC_BIN=~/pcrec/worktrees/mylane/build/pcrec \
    PCREC_LOCAL_FLAGS="--engine=vm" \
    python3 -m pcrecbench quick --subbench email --pattern orig \
        --regime search --testee pcrec-local --vs pcre2-jit

`$PCREC_BIN` is REQUIRED at run time (a missing or non-executable path
is a clean `AdapterError` naming the variable); `pin.sh` is never
called. The effective flags are `--features all` plus whatever
`$PCREC_LOCAL_FLAGS` adds (split on whitespace), recorded in
`build_flags` and `runtime_options`; `engine_mode` is DERIVED from them
(`--engine=vm` → `vm`, else `auto`) and `captures` from `--no-captures`,
so the derived `testee_id` says what ran. `describe()` reports:

- `engine_version` = `local:<first 12 hex of the binary's sha256>`, and
  when a git repository sits beside the binary — walking up from its
  directory to a `.git` FILE (a worktree) or directory — `+<git describe
  --always --dirty --tags>`, lowercased and sanitised. A `git archive`
  pin has a `PIN.tsv` and no repository, and the walk STOPS there (it
  must not climb into the tree that holds `build/`); this bench's own
  checkout is never taken as "the repository beside a pcrec binary". The
  queries are READ-ONLY (BD2): `describe` and `rev-parse`, nothing else.
- `engine_commit` = `git rev-parse HEAD` when the tree is clean, `null`
  when `describe` said `-dirty` — a dirty tree has no single commit.
- `tier: scratch` and `testee.binary = {path, sha256}` (schema v1.2,
  X28/X29). The harness reads `tier()` BEFORE it gates or measures, so
  `run --testee pcrec-local --store store` is refused with nothing
  touched; with no `--store` the record goes to the scratch store.

Everything after `describe()` — emit-c / gcc / load, `shim.c`,
`driver.c`, the metadata, the `_in` buffers — is the SAME code path as
the pinned testees: `binary_for()` is the only branch. `make
check-harness`'s `pcrec-local` block proves the five claims above
(missing variable; the pin's binary with no `+`; a scratch-built
repository clean then dirty; a quick cell; the canonical refusal).

## The compilee toolchain axis: `cc` ([B24]; pcrec [CC-CLANG])

pcrec is an ahead-of-time compiler. It emits C and stops — it has no
`--cc` flag and never invokes a compiler itself. Whoever runs a C
compiler on that emitted C is the **compilee toolchain**, and on this
bench that is us: `adapter.py`'s phase 2, the one command line that
builds `shim.c` (which `#include`s the artifact's `.c`) into the `.so`
we then `dlopen` and time. So the compiler is a property of the
**testee**, exactly like `--engine=vm` or `--no-captures`, and it is
spelled in `configs.toml`:

    cc = "gcc" | "clang"        # optional, per config

**Absent** it is today's behaviour, byte for byte: `$CC` if set, else
`gcc`; no `config_extra`; the same derived `testee_id`; the same
`build_flags` string (checked against a frozen copy of the pre-[B24]
renderer, so the store's committed `a7e0bdf` records stay comparable
with everything measured after).

**Present** it is an IDENTITY claim, and three things follow:

- `config_extra = "cc-<name>"` joins the derived `testee_id`
  (`record_schema.md` §6.4's escape hatch for two testees differing only
  in build flags). `pcrec-vm-clang` derives
  `pcrec_a7e0bdf_vm-caps-simdna_cc-clang` — its gcc sibling's id plus the
  token. Without it the pair would collide in the store.
- `build_flags` names the compiler and its `--version` first line
  (`env.compiler_raw()`, the same function `environment.compiler_raw`
  uses).
- the artifact and the shim are compiled by the SAME command, because
  they are one translation unit; they can never drift apart.

**Precedence, and why it is not pcrec's.** Under pcrec's `CLANGGEN=1`
(their `docs/testing.md`) an explicit `CC=` on the command line always
wins, because there `CLANGGEN` is a default. Here `cc` is part of the
testee's identity, and a `pcrec-vm-clang` record built by gcc would
carry a `testee_id` that lies. So a config with no `cc` still takes
`$CC` (unchanged), a config with `cc` takes that compiler, and a `$CC`
that CONTRADICTS a declared one is a clean `AdapterError` naming both,
raised before anything is measured.

**Exactly one variable moves.** `driver.c` is built by
`build_driver()` from `$CC` on every config, so a clang testee's timing
instrument is the same gcc-built driver as its sibling's. The record
says both: `run.driver_compiler` (the driver's) beside
`testee.build_flags` (the artifact's). The `gcc` compile PHASE keeps its
name on a clang testee too — it names the phase, not the compiler, so
the two siblings' phase times compare.

`environment.compiler` stays the BOX's toolchain dimension (§6.7): on a
clang testee it still reads gcc. That is the schema's own §11.4 open
question ("is the box's C compiler still an environment dimension") now
made concrete; it is FLAGGED for the panel, not worked around here.

**The `-in` variants stay gcc-only** on purpose: the frame-buffer axis
crossed with the compiler axis gives four cells whose differences no
single comparison can attribute.

### A clang refusal is a first-class outcome

MEASURED at pin `a7e0bdf` (abi 13) with clang 21.1.8, 2026-09-01: a VM
artifact that never pushes a resume frame emits

    goto *run->resume_stack[frame_index].resume_label;

into a function containing no `&&label` expression, and clang refuses:

    error: indirect goto in function with no address-of-label expressions

That is a `did-not-compile` compile row carrying clang's own diagnostic,
which is exactly what the bench is for. The same artifacts also draw a
cosmetic `unknown attribute 'noclone' ignored [-Wunknown-attributes]`
(no `-Werror` on this path, so it is not a failure). pcrec's [CC-CLANG]
step 1 fixed the `has_push` derivation at abi 14, so once this bench's
pin crosses that, the refusals stop and the rows become numbers.

`make check-harness`'s `check_cc_axis` holds this to a NAMED expected
refusal: a clang refusal passes only when its diagnostic carries that
cause verbatim, and any other refusal FAILS as a finding nobody has
read. The set of refusing kinds is PRINTED, never frozen, so the check
is green both before and after the pin crosses abi 14.

## The emitted-size cap axis: `max_emit_bytes` / `max_emit_code_bytes` ([B31]; pcrec [ART-SIZE])

pcrec REFUSES rather than emit past either of two caps — 1,000,000
comment-excluded bytes TOTAL and 500,000 of them OUTSIDE table
initializers (CODE) — and both are RAISE-ONLY per compile
(`docs/spec/limits.md` §8: "no caller can manufacture someone else's
refusal"). Two optional keys per config carry the raise:

    max_emit_bytes = N          # optional, per config, BYTES
    max_emit_code_bytes = N     # optional, per config, BYTES

**Why the bench needs them.** MEASURED 2026-09-02 at pin `1989c62` over
all of `bench/altwide@0.1` — 20 patterns × both forms × both engine modes
— **50 of 80 compiles REFUSE at the default caps** (26 auto rows at the
total cap, 24 forced-VM rows at the code cap). Without the raise the
set's whole point, the wide end of the branch-count ladder, has no
numbers at all. The census is
`docs/dev/measurements/2026-09-02-altwide-raised-cap-sizes.txt`.

**Absent** the keys, it is today's behaviour byte for byte: no flag on
pcrec's argv, no clause in `build_flags`, no `config_extra`, the same
derived `testee_id`. That is checked two ways — the pre-[B31] configs
directly, and every pcrec `testee_id` with a COMMITTED RECORD at this
pin re-derived byte-identically, `build_flags` included, because a
silent rename is the one damage this axis could do that no later reader
could detect.

**Present** they are an IDENTITY claim, and four things follow:

- the flags ride in the config's `flags` list, so ONE list feeds pcrec's
  argv, `build_flags` and `runtime_options` alike;
- `config_extra` carries both VALUES —
  `emitcap-8388608-codecap-8388608` — so two raises that differ cannot
  collide in the store;
- `build_flags` states what the raise MEANS, naming pcrec's default
  beside each raised value;
- and the ARTIFACT itself stamps the effective cap
  (`RX_MAX_EMIT_BYTES` on every artifact, `RX_MAX_EMIT_CODE_BYTES` on VM
  artifacts only), which is the witness nothing on this side can fake.

**A value BELOW pcrec's default is refused BY NAME, before anything is
measured** — an `AdapterError` naming the config, the key, both numbers
and the limit's own registry name. pcrec would refuse it too; the point
is that the bench refuses it first, at config-read time. The defaults
come from `list_limits.tsv`, the pin's own `--list-limits` printout,
rather than from a second copy of a pcrec constant in this repo.

**It is an AXIS, not a gate removed.** Raising `--max-emit-bytes` also
raises the [ART-SIZE] size-term ladder's own scratch abort bound (pcrec
`src/core/compile.c`: `3 × cap`, saturating), so a raised-cap compile
may explore — and select — an unroll K the default-cap compile aborted
out of. Two artifacts built under different caps are TWO ARTIFACTS. The
plain configs therefore stay, and their default-cap refusals stay
first-class `did-not-compile` rows.

**Why 8,388,608 for both.** The largest artifact in the whole census is
`s-4096`'s whole-subject forced-VM form at 3,741,164 bytes; a forced-VM
artifact has no table initializers, so its total and its code bytes are
one number and one maximum settles both caps. The bound is the smallest
power of two at or above twice that. The auto route's own code maximum
(37,621 B) is *below* pcrec's 500,000 default, so a per-mode code bound
would have been an illegal lowering — which is why both configs carry
the same pair, and why `pcrec-auto-bigcap` and `pcrec-vm-bigcap` are one
variable apart from each other exactly as their plain siblings are.

**Composition with `cc`.** `compose_config_extra()` is the one place
`config_extra`'s parts are ordered: the axes in the order they were
chartered (`cc` first, then the caps), joined by `-`. Chartering order
makes the slug APPEND-ONLY, so a testee that already had a token keeps
it where a reader knows it. The schema never learns the parts — X5
derives the id from `config_extra` whole. There is no `-bigcap-clang`
config (BD3's one-variable rule), but the composition is exercised on a
synthesised config and written through `store.write` in
`check_cap_axis`, because a composition nobody has run is a composition
that is wrong.

**`pcrec-local` derives its caps from the EFFECTIVE flags**, the way
`engine_mode` and `captures` already do, so a `$PCREC_LOCAL_FLAGS`
carrying `--max-emit-bytes=` lands in the derived id down the same code
path (`pcrec_local-<digest>_vm-caps-simdna_emitcap-8388608`). A declared
key and a flag may AGREE but never DISAGREE: the value is part of the
id, and an id naming a cap the compile did not run under is worse than
no record.

**What a window will pay for them (MEASURED 2026-09-02; section 2 of the
same measurements file).** The two routes have OPPOSITE cost structures
under the raise, so they need separate budgets: a forced-VM artifact is
straight-line code, emitted in 0.01-0.06 s and costing gcc 5.1-333.8 s;
an auto-route artifact of the same pattern is a table, emitted in
11.0-36.6 s and costing gcc 0.6-1.0 s. gcc is SUPERLINEAR in emitted code
bytes and accelerates, so a rate times a total under-projects badly — a
per-rung sum over altwide@0.2's thirteen wide rungs at five trials is
4,499 s for `pcrec-vm-bigcap` (over the 5,400 s per-cell cap before match
and throughput) and 705 s for `pcrec-auto-bigcap`. The lever that keeps
the trial count is splitting `w-2048` and `s-4096` — 75 % of the VM bill —
into a cell of their own, which leaves the other eleven at 1,143 s.

**Running them.** The bigcap cells belong to `bench/altwide`'s window and
nowhere else — every other set compiles inside the default caps, where a
bigcap testee would measure the same artifact as its plain sibling and be
a trap for a reader. `scripts/run_window.sh` already takes the roster as
`$TESTEES`, and `scripts/run_suite.sh` already takes a per-set
`$TESTEES_altwide` (or a labelled second pass, `altwide:bigcap` with
`$TESTEES_altwide_bigcap`), so no script change is needed.

## The scan-edge deny axis: `-fno-scan-edge` ([B32]; pcrec [OPT-5] / [OPT-EDGE], I-33)

**What the full suite found.** At pin `1989c62` the 29-cell suite turned up
ONE regression family, and it has an exact stamp: every `bench/loglines`
pattern whose artifact stamps a non-`none` `RX_DFA_SCAN_EDGE` is SLOWER
than its pre-[OPT-5] self — `iso-ts` ×1.06 search / ×1.09 throughput,
`http-5xx` and `ipv6` ×1.03-1.09 — and every pattern that stamps `none` is
flat. pcrec's I-33 gives the mechanism: the emitted scan edge costs **one
compare per edge per scan-loop iteration**, so it is the edge COUNT, not
the edge's presence, that predicts the cost.

**Why a testee and not a re-pin.** [OPT-EDGE] needs a BEFORE. Denying the
axis at the SAME COMMIT is the honest one: `-fno-scan-edge` (bit 21)
restores the pre-[OPT-5] machine — the counted run's interior states go
back into the transition table — with the same abi, the same shim, the same
emitted-text fixes, where re-pinning to a7e0bdf's predecessor would move a
dozen things at once. It is the one deny flag on any DFA axis whose denial
changes the MACHINE rather than only emitted text, which is exactly what
lets it stand in for a pin.

**One variable (BD3).** `pcrec-auto-noedge` is `pcrec-auto` plus the flag:
same pin, same `--features all`, same engine mode, same captures, gcc like
its sibling. It derives `pcrec_1989c62_auto-caps-simdna_noedge` — its
sibling's id plus the token.

**No config key of its own.** The flag is spelled in the config's `flags`
list, which is already the ONE list feeding pcrec's argv, `build_flags` and
`runtime_options`; the adapter DERIVES the axis from the effective flags
(`effective_denies`), so a `$PCREC_LOCAL_FLAGS="-fno-scan-edge"` reaches
the derived testee_id down the same code path. Absent, nothing moves: no
flag on the argv, no deny clause in `build_flags`, no `config_extra`, the
same derived id — checked against a FROZEN pre-[B32] renderer and against
every committed record at this pin.

`runtime_options` now treats a **single-dash** token as a flag. pcrec's
generation-axis denials are spelled `-f...`, and under the old `--` test
they were skipped as if they were somebody else's VALUE, so a denied
testee's `runtime_options` would not have said what it denied. No config
that predates [B32] carries a single-dash flag, which `check_noedge_axis`
arm 1(c) proves against a frozen copy of the old renderer.

**Composition.** `noedge` joins `config_extra` LAST, after `cc` and after
the caps: `compose_config_extra` orders the parts by the order the axes
were chartered, so a slug only ever grows by appending.

**The control that matters.** The scan edge DELETES states from the
transition table, so a denial that restored them wrong is the one damage
this testee could do that a timing comparison would happily report as a
speed-up. `check_noedge_axis` therefore runs the denied artifact against
the libpcre2 oracle on both forms of `iso-ts` before it believes any
number from it.

## The scan-edge COUNT: `scan_edges` / `scan_edges_match` ([B32])

Every pcrec compile row that reached emission carries two integer metadata
pairs: how many [OPT-5] SCAN EDGES the artifact's **search-side** machines
carry, and how many its **anchored** one does.

`RX_DFA_SCAN_EDGE` is one token per artifact — it says what SHAPE the edges
took and whether there are any — so it cannot separate `iso-ts` from
`ipv6`, and I-33's mechanism says the difference between them is the whole
effect. These pairs are the regressor.

**How they are counted.** By pcrec's OWN marker: `emit_scan_edge`
(`src/gen/emit_dfa.c`) writes a comment block beside every edge it emits,
once per edge per machine, and both spellings of that block open with
`[OPT-5] SCAN EDGE:`. `scan_edge_counts()` counts those lines in the
emitted C and attributes each to the top-level function it lands in:

| function | bucket | why |
|---|---|---|
| `rx_search` | `scan_edges` | a DFA artifact's own search loop — BOTH scan directions are emitted into it (`iso-ts` puts 4 forward and 4 reverse edges there) |
| `rx_prefilter` | `scan_edges` | a VM HYBRID's inlined candidate-start scan. MEASURED: it is called from `rx_search_run` and from nowhere else, so a hybrid's edges are a cost of the SEARCH band and its `_match` entry (the VM's own body) has none |
| `rx_match` | `scan_edges_match` | the anchored machine |

A marker anywhere else is an `AdapterError`, never a dropped edge: pcrec
moving the loop into a fourth function is precisely the event this
covariate would otherwise mis-attribute, and a mis-attributed covariate is
worse than none.

**0 is a value, and is recorded as one** on every artifact that emitted — a
forced-VM artifact (no DFA scan at all), a `-fno-scan-edge` build, and a
scan with no collapsible run all read 0. A pair that were silently ABSENT
where it reads 0 would turn every regression on it into a comparison of
populations.

**MEASURED at pin 1989c62, 2026-09-02**, and cross-checked against an
independent census over 338 compiles (loglines, email and bounded × both
forms × auto / forced-VM / denied) with zero mismatches — no marker in that
corpus ever landed outside the three functions above. The census is
archived row by row at
`docs/dev/measurements/2026-09-02-scan-edge-attribution-census.txt`:

| artifact | `dfa_scan_edge` | `scan_edges` | `scan_edges_match` |
|---|---|---|---|
| loglines `iso-ts`, `pcrec-auto` | `range` | **8** | **4** |
| loglines `http-5xx`, `pcrec-auto` | `range` | 1 | 1 |
| loglines `ipv6`, `pcrec-auto` | `bitmap` | 1 | 0 |
| loglines `floor`, `pcrec-auto` | `none` | 0 | 0 |
| loglines `iso-ts`, `pcrec-vm` | (absent) | 0 | 0 |
| loglines `iso-ts`, `pcrec-auto-noedge` | `none` | 0 | 0 |
| bounded `cls-upto-16384`, `pcrec-auto` | `range` | 2 | 0 |

The 8 / 4 on `iso-ts` are I-33's own numbers to the letter, which is why it
is the family's worst row.

The REPORTER's column is lane b32rep's; the CONTRACT here is the two pair
NAMES.

## The alternation-island deny axis: `-fno-alt-island` ([B37]; pcrec [ENG-ISL] STEP 1, I-43)

**What the island is.** A flat alternation whose whole subtree matches a
FINITE set of literal byte strings is lowered by the VM as a TRIE over those
strings' bytes — a byte compare at a one-child node, a `switch` at a
many-child node, one try site per node where an alternative ends — instead
of `vm_alt`'s CHAIN of one resume frame per untried branch, where matching
the last of 512 branches cost 511 push/fail/pop round trips on ONE subject
byte (tuning.md §2.20). `RX_VM_ALT_ISLANDS` counts the islands an artifact
took. The island DECLINES, as selection outcomes and never refusals: a
class-leading alternation (a caseless one is class-leading by D23 — `ci-*`
stays [FORM-CHAR]'s), a prefix-bearing one under `VM_ISL_MIN_BRANCHES_PREFIXED`
(4) words, and any island over `VM_ISL_SIZE_FACTOR` (2×) the chain's
estimated size or over the cap.

**Why a testee.** [B37] absorbs SIX abi steps in ONE pin, so "one change
per pin per night" cannot hold for the pin itself; Frank ruled (I-47) the
AFTER is split by DENY FLAG within it. `pcrec-auto-noisland` is
`pcrec-auto` plus `-fno-alt-island` — same pin, same `--features all`,
same engine mode, same captures, gcc like its sibling — so the pair
ISOLATES the island's share on bench/altwide. MEASURED at the re-pin
(2026-09-05, `check_mechanism_stamps` / `check_deny_flag_controls`):

| fact | at 288d505 (chain) | at 334fd10e (island) |
|---|---|---|
| `w-256` vs `srt-256`, forced VM, emit_bytes | 341,201 vs 302,047 | **292,043 vs 292,043** — IDENTICAL (I-43 predicted "within 2 B"); program bytes 305,686 both; only `RX_ALTCLS_FACTORED` (11 vs 57) differs, which the island consumes |
| island / chain code bytes at the SAME pin (`-fno-alt-island` arm) | — | w-256 0.8557, pfx3-256 0.8114, s-256 0.7631 — I-43's 0.856 / 0.812 / 0.764 to three decimals |
| the VM refusal wall | `w-384` REFUSED (508,607 B of code > 500,000) | `w-384` COMPILES at 427,824 B (`shared`, 456,975 program bytes); `w-512` still refused (563,823); `w-384` under `-fno-alt-island` refused again (508,715) — the wall moved 256<w≤384 → **384<w≤512** BECAUSE of the island |
| the DFA route's wall | `w-384` refused at the TOTAL cap (1,431,646) | unmoved: refused at 1,432,392 — the island is a VM lowering the DFA never sees |
| `foo\|bar` forced VM (the deny control) | framed, 18,783 B | islands 1, `vm_frameless` 1, `forward`, 1,532 program bytes, 18,611 B → denied: islands 0, frameless 0, `plain`, 1,233 / 18,881 B — FOUR pairs move with the lowering |
| level-context under `auto` (the [SEL-1] hybrid) | — | islands **2** (a count, not a boolean); denied: 0 |

**What the denial changes besides the dispatch.** A PREFIX-FREE island's
candidate chain has one entry and pushes nothing, so an artifact that
takes it comes out `vm_frameless 1` where the chain's was 0 — and a framed
artifact is `vm_entry_shape plain` by construction (abi 22). A `noisland`
row therefore differs from its sibling in the program, the frame discipline
AND the entry chain together, which is exactly what the pre-[ENG-ISL]
machine was; the pair is answer-identical "modulo which budget binds" (I-43:
a budget-bound cell may differ in the island's favour only, since the
island does strictly less stepping).

**One variable (BD3), no config key of its own, composition.** The same
shape as `pcrec-auto-noedge`: the flag rides in `flags`, the adapter
derives the axis (`effective_denies`, the `DENY_FLAGS` row), and `noisland`
joins `config_extra` in chartering order — after `cc`, the caps, `noedge`
and `nopin` — so a slug only ever grows by appending.
`$PCREC_LOCAL_FLAGS="-fno-alt-island"` reaches the derived testee_id down
the same code path.

## The compilee-flags axis: `cflags` ([B35]; pcrec inbox I-39 (v))

pcrec is an ahead-of-time compiler: it emits C and stops. Whoever runs a C
compiler on that emitted C decides how the compiled FUNCTION lands in
memory — alignment, layout — and that is US, the adapter's phase 2, exactly
as `cc` ([B24]) already says WHICH compiler runs. `cflags` says what EXTRA
flags that compiler gets, for our own phase-2 compile only:

    cflags = ["-falign-functions=64", ...]      # optional, per config, a LIST

**Why.** pcrec's inbox I-39 (v) is a layout probe for a disputed cell —
`floor` / match / `auto` — where gcc read 503.3 ns on this bench and
307 ns in pcrec's own hand harness, on BYTE-IDENTICAL artifacts (clang
matched to within 1.4 %). A 48-instruction loop straddling a 64-byte cache
line can cost exactly that ratio depending on where the compiler happens
to land it, and `-falign-functions=64` pins the landing so the before/
after can be read without re-pinning pcrec or changing one byte of what
it emits. `pcrec-auto-align64` is `pcrec-auto` plus the flag: same pin,
same `--features all`, same engine mode, same captures, gcc like its
sibling — one variable moved, and it is the COMPILER's, not pcrec's.

**These flags are NEVER passed to pcrec.** pcrec's own `flags` (its argv —
`--features all`, `--engine=`, the [B31] cap raises, the [B32] denials) is
a wholly different list; `cflags` rides on `_compile_one`'s phase-2 argv
only (`$CC -O2 -fPIC -shared <cflags> shim.c`, which `#include`s the
artifact, so the artifact and the shim always get the same extra flags and
can never drift apart). A config may carry `cflags` and any of the other
axes independently.

**The driver does not move.** `build_driver()` still builds `driver.c`
from `$CC` with no extra flags on every config, so an aligned testee
differs from its plain sibling in exactly ONE variable — the artifact+shim
compile — the same one-variable shape `cc` already has for the compiler
choice itself.

**Absent** means today's behaviour byte for byte: no extra token on the
REAL argv, no clause in `build_flags`, no `config_extra`, the same derived
`testee_id` — checked against a FROZEN pre-[B35] shape and against every
committed record at this pin (`check_cflags_axis` arm 1).

**Present** is an identity claim, and three things follow:

- the flags join `build_flags` NAMED (`adapter.py`'s `cflags_note`) rather
  than silently folded into the fixed `-O2 -fPIC -shared` text, so a
  reader does not have to diff two `build_flags` strings to see WHAT moved;
- a deterministic slug token joins `config_extra` LAST — after `cc`, the
  [B31] caps and the [B32] denials, `compose_config_extra`'s own
  chartering-order rule — computed by `cflags_token`: strip leading
  dashes, then a leading bare `f` immediately followed by a letter (GCC/
  clang's `-f<name>` family — the same one the [B32] deny words already
  strip: `-fno-scan-edge` → `noedge`), replace every run of characters
  outside `[a-z0-9]` with `-`, trim, and prefix `cf-`.
  `-falign-functions=64` → `cf-align-functions-64`;
- and `runtime_options` is UNCHANGED — these are our own compile flags,
  never one of pcrec's own option names, so they never appear there
  (unlike the [B32] deny flags, which are pcrec's own argv and do).

**`pcrec-local` derives this axis from a CONFIG KEY only, never from an
environment variable.** `$PCREC_LOCAL_FLAGS` is pcrec's own argv (what
`engine_mode` / `captures` / the caps / the denials all read from), not
the compilee toolchain's, so there is no local equivalent to widen — a
provided binary compiles under whatever `cflags` its OWN `configs.toml`
entry (if any) declares, exactly like every other testee. `pcrec-local`'s
entry declares none, so it is unaffected by this axis by construction,
the same way it is unaffected by `cc`.

`make check-harness`'s `check_cflags_axis` proves: the twelve pre-[B35]
configs untouched (argv, `build_flags`, id, and every committed record's
`build_flags` re-deriving byte-identically); `pcrec-auto-align64` carrying
the token, the clause and the flag, one variable apart from `pcrec-auto`,
with NO clause in `runtime_options`; a REAL compile watched at the
`subprocess` boundary — the flag present in the actual `gcc`/`clang` argv,
positioned between `-shared` and `-o`, and ABSENT from pcrec's own argv on
the same compile; the aligned artifact answering a hand-built smoke set
exactly as the libpcre2 oracle does (the control — an alignment flag that
broke codegen would otherwise pass as a speed change); one whole cell into
a scratch store with the token reaching the written record; and
`python3 -m pcrecbench testees` listing the new config.

## Re-pin control: the instrument must not move between pins ([B133], BD16)

The driver's timed loop is an isolated unit (`timed.c`; the shim's four timed
wrappers are `aligned(64)`), so a re-pin that only adds stamps changes no
timed code. That is a claim; at EVERY re-pin the lane proves it once, in two
steps, and records both in its report:

1. **Object-level**: `python3 docs/dev/measurements/2026-10-09-b133-isolation-proof.py WORKDIR`
   (needs the pin built): the timed function's normalised instruction stream
   is identical with ~40 dummy getters added, its address is 0 mod 64, the
   shim's four wrappers likewise on a winpath-near-miss and a
   keyword-prefix-order artifact. Seconds, no timing; any `*** DIFFERS ***` is
   a regression of the isolation itself.
2. **Timing**: `scripts/instrument_ab.sh PREV_REV OUTDIR CELLS` with
   `PREV_REV` = the commit the PREVIOUS re-pin landed at (its driver/shim),
   at the NEW pin, on a quiet box, with a winpath-style cell list
   (`scripts/instrument_cells.txt` carries one: pcrec-auto + pcrec-nocaps
   `winpath-near-miss` and the other short movers, pcre2-jit as the control;
   the minimum is `pcrec-auto:winpath-near-miss pcrec-nocaps:winpath-near-miss
   pcre2-jit:winpath-near-miss`). Read it with
   `docs/dev/measurements/2026-10-09-b133-instrument-ab-analysis.py OUTDIR`:
   AFTER/BEFORE on the pcrec cells inside the cells' own BEFORE2/BEFORE1
   repeat band and the pcre2-jit control flat = the instrument did not move
   across this re-pin. A shift that survives A/B/A/B is an instrument change
   to be named in the re-pin's report and the next window's ledger (the
   sentinel set, `bench/sentinel`, then reads it in the window itself).


## Re-pin at 9d90cb691 (abi 115 -> 116) — 2026-12-14, lane b159repin, inbox I-189

The WHOLE ROSTER re-pins. Canonical pin **9d90cb691** (abi 116, pcrec main, [CHECKERS] U3 STEP 4: the lookaround
checker-product DEFAULT flip); `configs.toml` `also_pins = ["8ebbb8813", "6a59f8296"]`: 8ebbb8813 is the flip's BEFORE
and the last window's pin, 6a59f8296 stays ONLY for the end-alt-z-lb interleave's arm C
(`pcrec-auto-lookprod-norevend@6a59f8296`, the old pin's own lever); the earlier allowlist retirements stand. Report
docs/dev/lanes/b159repin_report.md; census docs/dev/measurements/2026-12-14-b159repin-census.tsv
(`probe_b159repin_census.py`, MODE=flag) and `-denyid.tsv` (`probe_b159repin_denyid.py`).

1. **abi stays 116 as a stamp set; no new macro, no `rx_info` field; shim floor STAYS 16.** D207: the flip changes
   PROGRAMS, not the interface. Default `pcrec` hosts a lookaround on the DFA (`RX_ENGINE "dfa"`,
   `RX_DFA_PREFILTER "handoff"` on `(?<=ab)c+`); `-fno-long-lookaround-dfa` (`ctx-node` `product`, bit 58, now the
   PUBLIC DENY) restores the VM sub-match (`RX_ENGINE_WHY "(\?<=...) at pattern offset 0"`). `declined-lookaround-dfa`
   (declared at 8ebbb8813) is now reachable under plain `pcrec`.
2. **`--harness=product` is RETIRED**: BOTH `pcrec` and `pcrec-harness` refuse it as an unknown option at the pin
   (check_b154_stamps asserts both). The compiler axis (`compiler = "pcrec-harness"`, `effective_compiler`) STAYS in
   the adapter because arm C needs it at 6a59f8296; `HARNESS_LEVER_PINS` / a config's `lever_pins` say where the lever
   exists, and `binary_for` refuses a lever testee BY NAME at any other pin (`pcrec-auto-lookprod`,
   `-lookprod-norevend`, `-lookprod-utf8` are therefore RETIRED AT THE MAIN PIN but kept in configs.toml: committed
   records at 6a59f8296/8ebbb8813 derive their ids from them).
3. **New testees**: `pcrec-auto-nolookdfa` (`-fno-long-lookaround-dfa`) and `pcrec-auto-nolookdfa-utf8`: the TWIN of
   the post-flip default, the 8ebbb8813 default's program. `pcrec-auto-norevend` (arm B) already existed. capability
   roster row (the norevend token set) + utf8 roster row added; both `patterns.rxt` regenerated.
4. **THE DENY ARM == THE 8ebbb8813 DEFAULT**: `pcrec -fno-long-lookaround-dfa` at 9d90cb691 against `pcrec` at
   8ebbb8813, all 880 rows (every pattern, plain + whole, per-set variants): **846 identical (v3 AND v2), 34
   refused-both, 0 differ** (no t115 fold needed: both builds are past the twin split). The first run of the probe
   raced on a shared PIN global (10 spurious rows) and was discarded; the committed rerun passes the pin as an argument.
5. **Both-arms census at 9d90cb691** (MODE=flag, twin = deny, moved = default): 880 rows, 750 same / 96 DIFFER / 34
   refused-both / 0 refusal movers; the 96 rows are **29 patterns** (lookflip 19, syntax 6, utf8 4) = the 24 at
   8ebbb8813 (lookflip 14, syntax 6, utf8 4) + the FIVE lookflip@0.2 patterns (`zw-lb-foo`, `zw-la-abc`,
   `run-lb-ab-c`, `run-nlb-ab-cd4`, `grow-la-y300`: 20 rows); every other class identical; no disagreement with
   the prep census on the 860 shared rows. `syntax lka-nonatomic` differs with no lookaround TEXT (la_text `-`).
6. **Selfcheck re-aims**: `check_b154_stamps` clause 2 inverted (default `(?<!ab)c` dfa, nolookdfa vm), clause 3 =
   `pcrec-harness` == `pcrec` byte for byte + the deny differs + both binaries refuse the lever, clause 4 + the three
   lookprod testees refused by name at the pin; the three lookahead-forced-VM STAMP_CASES (`(?=abc)x*`,
   `(?=abc)x+`, `(?=foo)(?:foo|bar|baz)`) ride `pcrec-auto-nolookdfa` (their expectations unchanged); the b118
   ctx-node flip check gained the `-fno-long-lookaround-dfa` arms (`-fno-ctx-node` ALONE no longer reaches the VM);
   `check_b135_two_pin_window` re-aimed (canonical 9d90cb691, before 8ebbb8813).
7. **Registries**: axes MAIN +1 row (`span-vector-q16`, arm64, a [MEMFN] axis row; `span-vector`/`seed primed`/
   `ctx-node product` descriptions reworded, bit 58's lever clause gone); limits 83 (one description reworded);
   definitions 75 / schema 83 BYTE-IDENTICAL. Catalogue **3.26** (`[[pin_order]]` append; sidecar regeneration OWED,
   reports/ off-limits to the lane).

## Re-pin at 8ebbb8813 (abi 114 -> 115) — 2026-12-12, lane b156prep, inbox I-185

The WHOLE ROSTER re-pins. Canonical pin **8ebbb8813** (abi 115, pcrec main, the U3 pinned re-run's pin);
`configs.toml` `also_pins = ["6a59f8296"]` (the BEFORE); **d6c5e71a5 LEAVES the allowlist** (refused by name;
`check_b135_two_pin_window` and `tools/check_calls.py`'s K134 arm re-aimed). Report docs/dev/lanes/b156prep_report.md;
run-list census docs/dev/measurements/2026-12-12-b156prep-census.tsv (`probe_b156prep_census.py`).

1. **ONE abi step, 115 = [CHECKERS] U3 3d-C "one twin rule"**: an entry another emitted entry calls (`_search`,
   `_match`, `_match_caps`, `_next`, the VM's `_in` entries) is written once as `static <p>__<entry>`, the exported
   entry a one-line forwarder, every internal call naming the twin. `struct rx_info` unchanged, shim floor STAYS 16;
   the shim's dlsym'd exported entries are the forwarders (smoke: every answer matches). pcrec's emit-size
   definition excludes the forwarder scaffold: no ledger size moved for abi 115 (check_mechanism_stamps 144/144 with
   ONE per-witness program delta, `B156_RESID`).
2. **The ADAPTER FIX abi 115 needed**: `scan_edge_counts` read `rx__match`/`rx__search` (the twin bodies) as an
   unknown function and REFUSED every artifact with a scan edge (syntax, capability, lookflip lever cells failed
   to compile on the first smoke). `SCAN_EDGE_TWIN_ENTRIES` classifies `<p>__<entry>` as the entry it is the body
   of; `__find`/`__retry` keep their [B142] rows.
3. **`RX_ENGINE_SEL` gains `declined-lookaround-dfa`** (D206: the lookaround DFA crossed its cells budget or a
   DFA/size limit and was declined; it OUTRANKS any fallback value; `--list-axes` engine-route order 2). Declared;
   in `ENGINE_SEL_FALLBACK` (the bench bucket), NOT in `ENGINE_SEL_OVERFLOW_FALLBACK`; no route implication
   asserted. Reached only under the `--harness=product` lever; NO bench artifact in the run-list sets stamps it.
4. **Programs (D207: abi marks the interface only)**: 3d-A/3d-B/K182/K185 move programs with no abi step. Run-list census
   (t115 fold = undo the twin split, then v3): DEFAULT arms 507/512 compiled rows identical (5 capability changed:
   K185's scan-edge entry test (a2b7160e1: the `!is_dead` clause dropped) on hex8-bounded whole / base10num-grok / -noatomic, K182's reseed `cand !=
   scan_position` guard (b6f5bf43c, a wrong-answer fix: reseed only where the skip moved) on github-pat /
   negation-scope-lookbehind-var); LEVER arms (pcrec-harness) 58 changed of 372 compiled: 46 of 60 lookflip
   rows changed (+ syntax lkb-pos/-neg, utf8 asr-lb-fixed/-varwidth/-neg/-class): the primed-machine handoff
   (`RX_DFA_PREFILTER` -> `handoff` at K < 0) on 21 rows.
5. **Registries**: axes MAIN 183 -> **185** rows / 50 axes (`engine-route` +`declined-lookaround-dfa`, `fallback`
   +`decline-product`); limits 82 -> **83** (`PCREC_MAX_LOOKAROUND_DFA_CELLS` 16384, raise-only flag);
   definitions/schema BYTE-IDENTICAL. Catalogue **3.25** (sidecar regeneration OWED, reports/ was off-limits to the lane).

## Re-pin at 6a59f8296 (abi 112 -> 114) — 2026-12-08, lane b154prep, inbox I-181

The WHOLE ROSTER re-pins. Canonical pin **6a59f8296** (abi 114, pcrec main); `configs.toml`
`also_pins = ["d6c5e71a5"]` (the BEFORE); **cb32eda28 LEAVES the allowlist** (refused by name; the two-pin
check and `tools/check_calls.py`'s K134 arm re-aimed). Report docs/dev/lanes/b154prep_report.md; census
docs/dev/measurements/2026-12-08-b154prep-census.txt (+ `.tsv`, 20,848 rows); mover table
docs/dev/measurements/2026-12-08-b154prep-movers.txt.

1. **Shim floor STAYS 16; `struct rx_info` unchanged.** Two abi steps: 113 [K175] (`.rxt` compiles only: no
   bench pattern is compiled from a `.rxt` here, census 0 rows) and 114 K178 (a NEVER-MATCH pattern ships
   `RX_DFA_SCAN "empty"` / `RX_DFA_MATCH "nomatch"` and moves VM -> DFA; both values already declared). Bench
   witnesses: syntax `asr-nwb` whole, capability `email-local-nodup` whole (`(?:^(?!.*\.\.)[A-Za-z0-9.]+(?=@))\z`
   can never match), utf8 `asr-b-cyr` whole: 40 rows.
2. **Three NON-abi events in the range, each a real mover** (pcrec's abi_changelog says "every other default
   artifact moves only in the abi number"; the census says otherwise -- a finding for pcrec):
   - **K177** (37f47e4aa): under auto a DFA over the emitted-size cap DECLINES to the VM: `RX_ENGINE "vm"`,
     `RX_ENGINE_SEL "size-cap-retry"`, `RX_ENGINE_WHY "dfa over the emitted-size cap: N bytes (limit 1000000) at
     pattern offset 0"`, `RX_VM_PREFILTER "none"` and NO `RX_VM_PREFILTER_WHY`. The adapter's size-cap-retry
     consistency rule gains that arm (`vm_arm_k177`). Witnesses: utf8 `prp-l-anchored` (`^\p{L}{4}$`) on every
     auto/nocaps utf8 config (refused 1,491,869 B -> 36,522 B), altwide w-1024 / clsa-1024 / clsd-1024 / wb-512.
     55 rows, all refused -> compiled. `fallback` registry row 12 `decline-dfa-size`.
   - **K179** (23b104038): the auto NFA state cap declines to the VM: bounded `cls-upto-65535` compiles under every
     auto/nocaps config (`declined-nullable`, why "dfa overflowed: >131072 NFA states"), 34 rows. `pcrec-dfa` /
     `pcrec-dfa-nocaps` still refuse it with the old NFA-cap text (the 65535-wall check now reads `pcrec-dfa`).
   - **[REQ-LOOKAROUND] L2** (9bbe34428): the required run extends into a positive lookahead: syntax `lka-pos` /
     `lka-verb`, 74 program rows + 26 stamp-only rows.
   Census: 19,352 identical / 114 changed / 1,293 refused-both / 89 refusal movers (all old-refused), **0
   unattributed**; v2 and v3 agree on every row.
3. **THE COMPILER AXIS (`compiler` key, `effective_compiler`)**: [CHECKERS] U3's lever lives only in the pin
   build's TEST binary `pcrec-harness` (`--harness=product`). A config naming `compiler = "pcrec-harness"` must
   carry exactly ONE `--harness=WORD` flag (and a `--harness=` flag needs the key): refused BY NAME otherwise.
   `config_extra` token `harness-<WORD>`, composed LAST. Absent = `pcrec`, byte for byte: every pre-existing id
   unchanged. Three new testees: `pcrec-auto-lookprod` (`pcrec_6a59f8296_auto-caps-simdna_harness-product`),
   `-norevend` (`..._norevend-harness-product`), `-utf8` (`..._utf8-harness-product`); EXCLUDED from
   bench/capability's roster (a lever, not a product config).
4. **THE NON-TIMED CONTROL**: lever + `-fno-long-lookaround-dfa` (bit 58) == default `pcrec` byte for byte on
   577/577 compiled census rows (53 refused-both), **96/96 on the lookaround population**. The lever moves 34
   rows, all lookaround (syntax lka-pos/-neg/-nonatomic/-verb, lkb-pos/-neg x auto/nocaps x 2 forms; utf8
   asr-lb-fixed/-varwidth/-neg/-class x auto-utf8 x 2 forms; capability wild-logparse-syslogbase-expanded
   nocaps); 0 lookaround-free rows move.
5. **Registries**: axes MAIN 181 -> **183** rows / 50 axes (no new axis: `seed` +`primed`, `ctx-node` +`product`
   with the new deny bit 58, `fallback` -`forcing` +`decline-dfa-size`, renumbered); limits, definitions and
   schema BYTE-IDENTICAL. Catalogue **3.24**.
6. **Selfcheck re-aims** (all for K177/K179, none for an abi step): the 65535 NFA wall under `pcrec-dfa` + a new
   auto arm asserting the decline; the altwide DFA wall at w-1024 under `pcrec-dfa` + a raw-emit arm asserting the
   auto K177 stamps; `_CAP_PAIRS`' auto arm `w-1024` -> `w-2048` (auto w-1024 compiles now); `check_b154_stamps`
   (K178, the lever, the identity control, the compiler-axis refusals, the K177 prp-l-anchored arm).

## Re-pin at d6c5e71a5 (abi 93 -> 112) — 2026-11-23, lane b152prep, inbox I-179

The WHOLE ROSTER re-pins. Canonical pin **d6c5e71a5** (abi 112, pcrec main); `configs.toml`
`also_pins = ["cb32eda28"]` (the BEFORE of abi steps 94-112); **614d45eb3 LEAVES the allowlist** (refused by name;
`check_b135_two_pin_window`, `check_b149_stamps` and `tools/check_calls.py`'s K134 arm re-aimed). Report
docs/dev/lanes/b152prep_report.md; census docs/dev/measurements/2026-11-23-b152prep-census.txt (+ `.tsv`, 1,600 rows).

1. **Shim floor STAYS 16; `struct rx_info` unchanged** across abi 94-112 (`check_abi_floor_refusal`).
2. **The adapter changes** (all closed-set reads; no new shim getter):
   - `dfa_scan` gains `landmark-walk` (abi 95 [LANDWALK], the `locate` axis's order-3 row, deny
     `-fno-landmark-walk` bit 57: a DENY_FLAGS + DENY_CONTROLS row, no pinned testee) and `char-step`
     (pcrec's character-stepped DFA for a UCP `\b`/`\B` under `-e utf8`, cli.md 1.9p7, match_api.md 6.3.2; NOT
     an axis row, so it is a `REGISTRY_OUTCOME_VALUES` entry). Witness: bench/utf8 `asr-b-cyr-ucp` under
     `pcrec-auto-utf8` reads char-step / reverse-pass / search-filter / prefilter none. That pattern is
     unsupported-by-declaration on the roster today; the value is admitted so a later declaration cannot reject it.
   - `req_why` gains `untestable` (abi 106, [RUN-POS-SET] stage 3; altwide `w-8` is the witness, 36 census rows).
   - NEW text-read stamp `targets` (`RX_TARGETS`, abi 98 [XARCH]): `none:generic` on every artifact, since no config
     passes `--target`.
   - `RX_REQ_RUN` respelled (abi 104 K38-2: no `@`, bracketed hex classes) and `RX_REQ_HANDOFF` gaining `unbounded`
     (abi 105) and negative K (abi 112) are free-text stamps. They are recorded verbatim and no closed set moves.
3. **The census** (cb32eda28 -> d6c5e71a5, 11 sets x {plain, whole} x {caps, nocaps}) has 1,600 rows: 936 identical,
   575 changed (0 UNATTRIBUTED), 78 refused-both and 11 refusal movers. All 11 movers were refused at cb32eda28 and
   compile now: capability `wild-datetime-datefinder-alternation` x3, `negation-scope-lookbehind-var` x4 (abi 96, the
   variable lookbehind), utf8 `cls-w-ucp` x2 and `asr-b-cyr-ucp` x2. v2 and v3 identity agree on every row. The changes
   by step:
   - abi 103 [FIND-MINW], the min-width early-out: 483 rows.
   - abi 104-112, the req-run respelling and the handoff K: 258 rows.
   - abi 97 [RUN-POS-SET] stage 1: 105 altnf rows, plus 88 bench/utf8 table rows from the sibling merge (smaller DFA
     tables, utf8 `prp-l` -77,030 B).
   - abi 95, the landmark walk: 11 rows. `-fno-landmark-walk` restores the cb32eda28-sized program on exactly these 11
     rows. The walk costs +6.6..+8.9 KB of emit, and +44.3 KB on `wild-secrets-username-password-pair` nocaps.
   - abi 108 cover: 8 rows; abi 110 span-vector: 6 of those 8.
4. **Registries re-archived**: axes MAIN 176 -> 181 rows / 50 axes, with no new axis. The new rows are `locate`
   landmark-walk, `req-admit` untestable, `req-use` handoff-attempts-unbounded, and `fallback` drop-landmark-walk and
   drop-islands; the memfn section changes ±. Limits 78 -> 82; definitions and schema are BYTE-IDENTICAL.
5. Catalogue 3.23. New check `check_b152_stamps` (landmark-walk, untestable, targets on DFA/VM, char-step, by value).
6. **Selfcheck at the new pin** (tools/selfcheck.py): `B152_FLAT` = +56 B per artifact (RX_TARGETS + the
   `match-start-reset` module name), `B152_RESID` / `B152_VALUES` / `B152_DENY` per witness (measured, attributed by
   abi step); the historical by-value checks (b108/b118/b122/b124/b126) run at cb32eda28's own build
   (`_b152_hist_bin`); altwide P1 asserted at cb32eda28 (abi 97 redefined `RX_ALTCLS_MERGES` as the alternation
   owner's merge: 1 on every altwide witness here). The targeted slice reads 496/0.

## Re-pin at cb32eda28 (abi 89 -> 93) — 2026-10-30, lane b149prep, pcrec_main's W1 sha

The WHOLE ROSTER re-pins. Canonical pin **cb32eda28** (abi 93, pcrec main, "trail fix"); `configs.toml`
`also_pins = ["614d45eb3"]` (the BEFORE of abi steps 90-93); **9ae59f5d4 LEAVES the allowlist** (refused by
name; chains naming `@9ae59f5d4`, e.g. `b147win_chain.sh`, need re-aiming). Report
docs/dev/lanes/b149prep_report.md (prediction written BEFORE the build); census
docs/dev/measurements/2026-10-30-b149prep-census.txt (+ `.tsv`, 1,600 rows).

1. **Shim floor STAYS 16; `struct rx_info` BYTE-IDENTICAL** to 614d45eb3's (`check_b149_stamps`). Abi 90-93 add no field.
2. **The ONE adapter change**: `RX_DFA_SCAN` gains the value `cover` (abi 92, the memfn kit's window search; the
   `locate` axis's order-2 row, deny `--memfn=no-window-search[,no-window-skip]`). `dfa_scan` declaration widened.
3. **abi 90 [INLINE-C] 2**: a callout artifact gains the span helpers (`PCREC_RX_SPAN_H`, +2,612 B); `RX_CODE_LANGS`
   never stamped (no code grant). **abi 91 [REQRUN-VM]**: `RX_REQ_HANDOFF` none -> K on VM artifacts, `-fno-req-handoff`
   restores it; new `fallback` row `drop-handoff`. **abi 92 S3**: `\d{2}` etc. `unanchored` -> `cover` (159+10 rows, emit
   -6.8..-2.2 KB), plus the bounded two-stream look-ahead in the required-run pre-check (`wa/wb = 128`, +368..377 B,
   5 rows). **abi 93 [K134]**: VM artifacts with a trail-writing cycle gain `RX_TRAIL_CHECK()` sites + three
   file-scope functions (+1,608..2,015 B, 93 pure rows, every one VERIFIED by stripping the trail text; on `bench/unusual`
   exactly cscan, cscan-onig, wild-sexp-balanced, wild-json-validate(-onig), both forms x caps/nocaps).
4. **Census**: 1,511 compiled-both rows: 1,186 v3-identical at 0 B (emit and code), 325 changed, 0 UNATTRIBUTED,
   0 refusal movers. v2 and v3 agree (1,186).
5. **Registries re-archived** (headers chained): axes MAIN 172 -> 176 (cover, handoff-attempts, handoff-attempts-entry,
   drop-handoff; `unanchored`/`scan-from-startpos`/`drop-prefilter`/`refuse` renumbered; memfn section +`window-search`/
   `window-skip`; four descriptions reworded; no new axis), definitions BYTE-IDENTICAL (ninth pin), limits BYTE-IDENTICAL,
   schema +1 (`file code-header`). `--list-callouts` exists now and needs an argument; not archived.
6. **`--code-header` / `--allow-code`**: never passed by any config, adapter, harness or `.rxt` set (asserted by
   `check_b149_stamps`); pcrec's known `--code-header` CLI crash cannot reach this bench.
7. Catalogue 3.22. New check `check_b149_stamps`; `check_b147_stamps` now names its own builds (614d45eb3 vs
   9ae59f5d4); the two-pin check re-aimed (canonical cb32eda28, also_pin 614d45eb3, four retired pins refused).

## Re-pin at 614d45eb3 (abi 84 -> 89) — 2026-10-27, lane b147prep, inbox I-162 / I-163 / I-166 / I-167

The WHOLE ROSTER re-pins. Canonical pin **614d45eb3** (abi 89, pcrec main; CI green
on all three shards, I-167 — it replaces I-166's 9ea9c4a76, whose CI was red on a
test-bookkeeping pin, no pcrec bug). `configs.toml` carries `also_pins =
["9ae59f5d4"]`: the BEFORE of every one of the five abi steps 85-89 (85 is
SKIPPED by pcrec, reserved for the memfn kit) and the cross-window control.
**6b2dbd3e LEAVES the allowlist** by the b142 rule (a retained pin is the
BEFORE of something the re-pin measures; it is the BEFORE of nothing here):
its build stays on disk and `testee@6b2dbd3e` is refused BY NAME. NOTE for the
manager: the NOT-RUN b142 night chains (`docs/dev/lanes/b142win_chain.sh`,
`b142win3_chain.sh`, `b142night_runbook.md`) name `@6b2dbd3e` and plain testees; at
this pin the plain names measure 614d45eb3 and the `@6b2dbd3e` entries are refused.
ONE driver build serves both pins (shim.c / driver.c / timed.* UNTOUCHED).
Report: docs/dev/lanes/b147prep_report.md; census
docs/dev/measurements/2026-10-27-b147prep-census.txt (+ `.tsv`, 1,500 rows).

1. **The shim floor STAYS 16; `struct rx_info` is BYTE-IDENTICAL to 9ae59f5d4's**
   (637 chars, `check_b147_stamps`). Abi 86-89 add no field and no `rx_info` mirror.
2. **abi 86 [EMIT-BIDI]: every artifact byte is ASCII.** Measured over the census
   emits (all with `-fcomments`, the adapter's protocol token): 1,407 of 1,407
   artifacts at 9ae59f5d4 carry a byte > 127 (pcrec's own em dashes in comment
   prose), 0 of 1,411 at 614d45eb3. The pattern echo spells every non-printable
   byte `\xNN` (`a<U+200E>b` -> `\xe2\x80\x8e`). **Comment-text probes survive**: the two
   we grep (`[OPT-5] SCAN EDGE:`, `NO RESUME FRAME AT ALL`) are ASCII and found
   at the new pin. String literals respell `\011 \012 \015` as `\t \n \r` (same
   value): the six bench rows with a backslash escape in a literal (syntax
   `esc-tab`/`esc-nl`/`esc-cr` x caps/nocaps, plain) change under program identity
   v2 AND v3 while the program is the same (identical once the escapes are respelled
   in the census's attribution rule), and `RX_VM_PROGRAM_BYTES` (a TEXT length)
   moves with them (`key\tvalue` forced-VM 330 -> 326) — a stamp that moves with no
   program change. Counted sizes -2..-4 B on those six rows, 0 elsewhere.
3. **abi 87 [SCANEDGE-SET]: a scan edge advances on a SET of byte classes.** No
   new stamp value (`RX_DFA_SCAN_EDGE` stays none/bitmap/range/mixed; the registry's
   `scan-body` rows are byte-identical). Witness `\s+$`: 0 edges / `none` at
   9ae59f5d4 -> 3 / `bitmap`, counted bytes 19,110 (code 15,565) -> 25,455
   (17,493); `-fno-scan-edge` gives 19,111 (15,566) and the OLD PROGRAM (v3
   identity) — the `.flags` denial digit is the +1. A one-class run
   (`[ \t]+$`) is unmoved. Bench movers: 38 rows (13 patterns): capability `tail-dotstar-txt`,
   `tail-ext-lower-txt`, `tail-space-eol`, `wild-logparse-base10num-grok`/
   `-noatomic`, `wild-logparse-winpath-grok`, `wild-secrets-username-password-pair`,
   `wild-datetime-datefinder-alternation`, `wild-codegrammar-json-number-extended`;
   subst `5b-mask-email`; syntax `asr-k-uc`, `cls-s-uc`, `cls-range`; +105 B ..
   +6,650 B counted. pcrec's "170 corpus artifacts" is pcrec's corpus; ours is 38
   rows (13 patterns x forms x caps/nocaps); over the compiled-both `caps` rows the
   edge-block count goes 773 -> 798 and 18 rows gain blocks, none lose any. **The
   start-set denied arms move too**: with `-fno-start-set` the plain bounded skip
   loop is back and abi 87 collapses its class run into an edge, so the b124 identity
   arms ("denied == c4c70f2c") needed `-fno-scan-edge` added to still reproduce
   c4c70f2c's executed code (5 witnesses; `check_b124_stamps`).
4. **abi 88 [INLINE-C] stage 0**: comment-only — v3-identical, counted size 0 B on
   all 1,363 identical rows.
5. **abi 89 [INLINE-C] stage 1b: callouts COMPILE, and the artifact does not LINK
   alone.** `ca(?C1)t` (bench/syntax `grp-callout`, the only callout pattern in the
   sets) moves did-not-compile -> compiles on all four rows (caps/nocaps x
   plain/whole; 24,914 B plain, 25,138 B whole). The artifact's HEADER carries
   `RX_CALLOUTS` (sites the pattern NAMES) and `RX_CALLOUT_BINDINGS` (sorted,
   distinct, comma-separated: four sites, three names -> `rx_callout_3,
   rx_callout_foo`), declares `extern const rx_callout_ref <name>;`, routes to the
   VM (`RX_ENGINE_WHY` `(?C1) at pattern offset 2`), takes no prefilter
   (`prefilter-admit` gains a `callout` row, orders 5-11 renumber), and refuses
   `--engine=dfa` and `-fprefilter` BY NAME. **The adapter supplies the binding**
   (pcrec ships none; match_api.md 11.2-11.4, I-166): `callout_binding_source()`
   writes `callout_binding.c` into the artifact's compile dir — `#include`s the
   artifact header, one `static ptrdiff_t pb_callout_pass(const rx_ctx *)`
   returning `RX_PASS` (0), one `const rx_callout_ref <name> = { pb_callout_pass,
   NULL };` per listed symbol — and adds it to the SAME gcc/clang command as
   shim.c: a SEPARATE translation unit, same compiler and flags, no LTO, so gcc
   cannot inline the call (**the timed shape: one indirect call per fire**; a
   unity build would inline it). A pattern with no callout stamp gets NO binding
   unit. The record SAYS it: two declared engine_metadata keys,
   `callout_bindings` (the stamp, text-read like `compound`) and
   `callout_binding` = `separate-tu-pass` (present only where the first is).
   libpcre2's side needs NO change: `pcre2-interp`/`pcre2-jit` run `ca(?C1)t` with
   no callout function set, which is the pass-through's equivalent (asserted:
   [2,5) over `xxcatyy`). `check_b147_stamps` (34 checks): the artifact alone has
   `rx_callout_1` UNDEFINED in the `.so` (`nm -D`), with the unit DEFINED;
   pcrec-auto / -vm / -nocaps / -vm-in answer 5 subjects exactly as the oracle;
   `cat` records no binding.
6. **Registries re-archived** (`list_*.tsv`, headers chained): axes 171/50 -> 172/50
   (six descriptions lose their em dashes; `prefilter-admit` +`callout`), definitions
   75 BYTE-IDENTICAL (the eighth pin running), limits 103 lines BYTE-IDENTICAL,
   schema 77 -> 78 data rows (+`block callout`; the `# schema-rows:` count). No new axis, no new deny flag, no
   new pinned testee.
7. **Size books**: 0 B on all 1,363 v3-identical rows (pcrec's own `--warn-emit-bytes=1`
   numbers) — no flat term this time; the movers above carry their own deltas.
   Catalogue 3.21 (`[[pin_order]]` append), 114 sidecars regenerated. Targeted
   re-aims in `tools/selfcheck.py`: the two-pin check (canonical 614d45eb3, also_pin
   9ae59f5d4, 6b2dbd3e refused by name), `check_b142_stamps` names its own builds, the
   `-fno-rev-end-onewalk` deny row (25,461 vs 22,589 B: the default arm now carries
   abi 87's edges, the denied two-seed walk takes none), the b124 edge arm.

## Re-pin at 9ae59f5d4 (abi 76 -> 84) — 2026-10-25, lane b142prep, inbox I-154 / I-158 / I-159

**Finding (b142fix, 2026-10-25): the compound's `compound` token was undeclared.** The first window's pinned sentinel cell was refused by validate.py (X15): on `wild-waf-crs-942360-concat-sqli`'s whole-subject form (a COMPOUND, `engine_metadata.compound = split`) the machine-level stamps read the token `compound` (counts -1; match_api.md 6.3.12, src/gen/stamp_kinds.c SK_MACHINE_STR/NUM), which METADATA_DECL's closed enums never listed. Fixed: `COMPOUND_MACHINE_ENUMS` (eight enums: dfa_scan, dfa_prefilter, dfa_scan_edge, dfa_start, dfa_match, dfa_table, req_why, vm_start_scan) gain `compound` (and `REGISTRY_OUTCOME_VALUES`); the three free-string pairs and two counts need no declaration change; `check_compound_iff` enforces the iff in `_check_agreement`. See docs/dev/lanes/b142fix_report.md.

The WHOLE ROSTER re-pins (I-159: "retire 6b2dbd3e as the main pin"). The canonical
pin is **9ae59f5d4** (abi 84, pcrec main after [M4-SUBST]); `configs.toml`
carries `also_pins = ["6b2dbd3e"]` — the BEFORE of every one of the eight abi
steps 77-84 and the cross-window control. **00c97769 and b8337c33 LEAVE the
allowlist** (their builds stay on disk; `testee@pin` for them is refused BY
NAME, asserted in `check_b135_two_pin_window`): the questions they answered
(I-147 ask 1, I-148's seam) closed with the b136 windows and the b142 census
reads 6b2dbd3e as the one BEFORE. ONE driver build still serves both pins
(shim.c / driver.c / timed.* are UNTOUCHED: `git diff master` empty). Claim vs
measured, step by step, is docs/dev/lanes/b142prep_report.md §1; the census is
docs/dev/measurements/2026-10-25-b142prep-census.txt (1,468 rows).

1. **The shim floor STAYS 16.** `struct rx_info` GROWS this time — three members
   APPENDED after `findings` (`const char *measures` abi 82; `rx_nextfn next`,
   `rx_nextnfn next_n` abi 84; emitted struct md5 `11f44615...` 580 chars →
   637 chars, the old body a strict PREFIX) — and the shim reads none of them
   (`check_b142_stamps`: PB_SHIM_MIN_ABI 16, no `PB_INFO.measures|next|next_n`,
   no `RX_MEASURES|RX_ITER_RETRY|RX_COMPOUND` in shim.c/driver.c). The
   abi-sabotage arms (abi 5 and abi 15) stay green, the unmodified artifact
   loads at abi 84.
2. **Three new stamps, TEXT-READ, no shim getter** (`findings`' shape): `compound`
   (`RX_COMPOUND`, abi 77: `none` / `split` / `forced-off`), `iter_retry`
   (`RX_ITER_RETRY`, abi 83/84: `none` / `retry` / `retry-budgeted`),
   `measures` (`RX_MEASURES`, abi 82: `""` everywhere — no kit row reads a set
   key before the kit's B4). `adapter.text_stamps()` reads them from the emitted
   files into the compile row's `engine_metadata`; absent below their abi. Not
   in `STAMP_SCOPE` (that table is the driver/shim's). `RX_PART_LAYOUT` /
   `_WHY` (abi 80) exist only under a `--part-layout=` / `--part-inline-rank=` /
   `--part-residual=` control no pinned config passes: asserted absent by default
   and present under a control, no adapter reader.
3. **THE SIZE DEFINITION MOVED, and the text port can no longer reproduce it.**
   Since abi 83 pcrec's emit-size measure EXCLUDES the find-all iterator's
   scaffold (`StrBuf.scaf_*`) — counted out at its emission site, with no marker
   in the emitted text — so `adapter.emit_size()` over the files overcounts by
   5,728 B (a plain DFA) to ~8.6 KB. The adapter now passes a SECOND fixed
   protocol token, `--warn-emit-bytes=1` (`WARN_PROBE_FLAG`, the `-fcomments`
   shape: never in `cfg["flags"]`, invisible in `testee_id`/`build_flags`),
   reads pcrec's OWN two numbers from the last warning line, and records
   `warned_emit_bytes` / the note only where the DEFAULT 250,000 threshold would
   have fired (`WARN_EMIT_DEFAULT`). The port stays the byte-exact CONTROL for
   artifacts below abi 83 (`SCAFFOLD_ABI`; asserted at 6b2dbd3e on all ten
   witnesses). `check_emit_size_port` now runs both binaries.
4. **Scan-edge attribution**: the `scan_edges` covariate's function table gains
   `rx__find` (the UTF-check / start-guard artifacts' search loop, 18 markers
   in the census: counted on the SEARCH side) and ignores `rx__retry*` (the
   iterator's notempty-rooted retry machine, 31 markers: never called by
   `_search`/`_match`). The function-name reader now strips `__attribute__((..))`
   before naming a head.
5. **COMPOUND artifacts** (abi 77): a `split` artifact stamps the route family's
   machine-level stamps as the token `compound` (`dfa_scan`, `dfa_scan_edge`,
   `dfa_start`, `dfa_prefilter`, `_offsets`, `dfa_table`, `dfa_match`,
   `req_why`, `req_handoff`, `vm_start_scan`, `end_window`) and the integer ones
   as -1 (`dfa_uniform_folds`, `run_words`); the parts' own stamps sit in the
   `RX__F_*` / `RX__Q_*` families. Two `_check_agreement` rules were widened
   (offsets iff, req_why iff). It compiles through the adapter and ANSWERS right
   through the driver (`x\z|^y`: four subjects, oracle-checked in
   `check_b142_stamps`). In the bench's sets it is `wild-waf-crs-942360-concat-sqli`'s
   WHOLE-subject form only (sentinel and capability, 4 rows; 402,992 → 516,567 B)
   — a form no declared regime times today.
6. **Registries re-archived** (headers chained, bodies verbatim): `list_axes.tsv`
   MAIN 164/49 → **171/50** (+ the NEW axis `rev-end-form`, orders 1-5, deny
   PCREC_NO_REV_END_ONEWALK bit 56 `-fno-rev-end-onewalk` on one-seed / tagged /
   two-seed; `fallback` +`drop-compound`, +`drop-end-mark` (later orders
   shift 6-11 → 8-13); `req-admit` rows 3/4 reworded and `set-leads` LOSES its
   deny flag (`-fno-req-set-lead`, bit 45, retired into the kit's
   `--memfn=no-pres-set-lead`; the old spelling is STILL ACCEPTED, rc 0, and the
   b124 identity arm still passes)); `#section memfn` 6 → 12 rows; TWO NEW
   `#section` blocks, `part-layout` (valued controls) and `part-layout-table`
   (the T/P/W decision tables) — read by nothing, every reader selects MAIN;
   `list_limits.tsv` 73 → **78** (`PCREC_COMPILE_STACK_BUDGET` [DD-10],
   `PCREC_MAX_TEMPLATE_GROUP` / `_NESTING` [M4-SUBST], `PCREC_MARK_PRIO_MAX_STATES`
   D164 B3, `PCREC_SPAN_WALK_SUBSETS` [KIT-VERIFY]; two descriptions reworded);
   `list_schema.tsv` 79 → **81** (`config measures`, `block mg`);
   `list_definitions.tsv` 75 **byte-identical** (the seventh pin running).
   `--list-syntax` / `--list-families` / `--list-verbs` / `--list-source`
   (not archived here): syntax's `built` column for `(*UTF)`/`(*UTF8)` moved
   unbuilt → built and two `^`/`$` descriptions; the bench/syntax SEED
   (9a1583ba) is 4 rows short of the live registry (`(*UCP)a`, `(*UTF)a`,
   `(*UTF8)a`, `${name}`) — unchanged across 6b2dbd3e → 9ae59f5d4, owed to a
   re-seed lane, not this delta.
7. **PROGRAM IDENTITY v3** (`tools/program_identity.py normalize_v3`): v2 reads
   EVERY compiled-both row CHANGED (0 of 1,375 identical — the iterator
   scaffold is in every artifact and every exported residual entry became a
   forwarder to a static twin). v3 strips the scaffold, folds the twins back
   (the VM's `_run` forwarder's prologue placed after the twin's initializer-free
   locals) and sorts the top-level items: 1,339 identical, 36 changed (all
   attributed), 93 refused-both, 0 refusal movers. v3 is CENSUS-side; the
   record field `program_sha256` stays v2 — OWED: a BD13 ruling (cross-pin null
   bands at this pair read the census, not the field). The `.text` identity arms
   of b122/b124/b126 now hash the function sections the object shares with an
   abi-<83 one (`-ffunction-sections`, the iterator's `rx_next`/`rx_next_n`/
   `rx__*` excluded).
8. **Size books** (pcrec's own bytes, census): **+106 B flat** (emit and code) on
   1,257 of the 1,339 v3-identical rows (the three stamp lines + initializer lines; +104/+114/
   +115/+116 on 14); a DFA artifact whose ITER_RETRY is `retry` (68 rows) ALSO
   counts the retry MACHINE, which copies the tables: +3,064..+4,128 B on the
   narrow DFAs, +31,585 / +60,257 / +117,601 / +237,081 B on the bounded
   `cls-upto-{512,1024,2048,4096}` WHOLE forms (emit only; code +2.0 KB), and
   612,992 vs 255,041 B on the denied (uncollapsed) 16384 rung. `B142_FLAT` and
   five `B142_RESID` rows carry it in selfcheck (measured per witness).
9. **Four DISTINCT movers, NOT one**: 18 rows the abi-78 end mark (9 tail
   patterns x caps/nocaps, plain form; `-fno-rev-end-onewalk` restores
   6b2dbd3e's program on all 18; sizes SHRINK 1.0-3.4 KB); 4 rows the abi-77
   compound; 2 rows K128 (abi 83: capability evil-alt-nested); and 12 rows
   [FLAG-SPELL] — pcrec's flagfix, merged WITHOUT an abi bump and not in I-159's
   list (VM programs whose pattern starts with an option run lose a dead label,
   -50 B; `(?i)abc` forced-VM `vm_program_bytes` 634 → 577). Stamp-only movers
   (v3-invisible): `RX_ENGINE_WHY` text (12 rows), `RX_REQ_RUN` `6174@0` →
   `436174@0/dfffff` (syntax mod-reset, mod-unset). The anchor fold (abi 81) moves
   NO bench pattern — only its witnesses `(?m)^a|\B`, `(?m)^a|\b`.
   [M4-SUBST] is NOT an abi event: 1,375 identical + 93 refused-both + 0 DIFFERS
   over every bench compile, raw text, against its first parent 600111e4e
   (`probe_b142prep_subst_noevent.py`; pcrec said 112 compiles).
10. New DENY flag `-fno-rev-end-onewalk` → `DENY_FLAGS` (`norevendonewalk`) +
    one `DENY_CONTROLS` row (emit-size pair on `\s+$`, 19,116 → 22,589 B; no
    stamp moves) and v3 identity in `check_b142_stamps`. **No new pinned
    testee**: the abi-78 AFTER is read against 6b2dbd3e; a same-pin twin
    (`pcrec-auto-norevendonewalk`, `flags = ["--features","all",
    "-fno-rev-end-onewalk"]`) is the single-variable control if the window finds a
    tail-family mover — proposed in the report's window plan, not built.
11. Catalogue **3.20** (`[[pin_order]]` + `9ae59f5d4`; the intermediate abi steps
    were never pinned); the 97 sidecars' `catalogue:` line regenerated.
    `FRONT_PIN` (Makefile) STAYS 6b2dbd3e until a window writes records at the
    new pin. No reporter change: closed-set readers pass `compound` through; a
    legend line for it, and the version bump, belong with the first report that
    carries one.

## Re-pin at 6b2dbd3e (abi 74 -> 76) — 2026-10-12, lane b136prep, inbox I-147 / I-148 section 1

The canonical pin is **6b2dbd3e** (abi 76); `configs.toml` carries
`also_pins = ["00c97769", "b8337c33"]` (00c97769 = abi 75, [REQ-HANDOFF-L1],
the AFTER of the handoff and the BEFORE of the seam step; b8337c33 = abi 74,
the BASE of I-147 ask 1). a15fb77b and 7388f1c0 left the allowlist (their
builds stay on disk). TWO abi steps, ONE driver build serves all three pins
(`check_b135_two_pin_window`: same sha256, no rebuild). `struct rx_info` is
UNCHANGED across both steps (the emitted struct, comment-stripped and
whitespace-normalised, md5 `11f44615...`, 580 chars, identical at b8337c33,
00c97769 and 6b2dbd3e): the **shim floor STAYS 16**, no shim/driver/timed
byte moved (`git diff master` empty; the abi-sabotage arms pass). ~/pcrec
lacked both new pins (read-only), so they were built from a throwaway clone,
`PCREC_SRC=/var/tmp/pcrecbench/b136prep/pcrec` (nothing written under ~/pcrec,
BD2); builds sit at the normal `build/pcrec-<pin>/`.

1. **abi 75 [REQ-HANDOFF-L1]** (I-147 section 1), all confirmed BY VALUE
   (`check_b136_stamps`, 30 checks incl. the 14-row mover table and the 15th nocaps mover):
   `RX_REQ_HANDOFF` now also carries a K for a ONE-BYTE landmark: loglines
   ipv6 "4", ipv4 "3", bounded dotted4 "3", syntax qnt-poss-brace "2",
   grp-atomic-alt "2", utf8 cls-s-ucp "4" (all `none` at b8337c33);
   `RX_DFA_PREFILTER` gains the closed-set value **`handoff`** (adapter
   `dfa_prefilter` values + source/description prose; the registry
   cross-check of declared values against the `prefilter` axis passes; the
   reporter has no closed-set reader -- the value passes through and
   `PREFILTER_VALUE_LEGEND` explains it only when a row carries it). The 14
   movers under `--features all` equal I-147's list exactly (altwide
   sfx-64/256/512, bounded dotted4, loglines ipv4/ipv6/kv-quoted, syntax
   cls-fold-pair/cls-pair-ctl/mod-i/mod-r/qnt-poss-brace, utf8
   ci-ascii-control/ci-strasse); grp-atomic-alt and cls-s-ucp take a K but
   keep `memchr`. **A 15th mover, unlisted: capability
   wild-secrets-username-password-pair under `--no-captures` only** (a VM
   artifact under caps, a DFA one under nocaps: `byte-class` -> `handoff`, K 0).
   `MEMFN_LIBC` stays `memchr` on dotted4/ipv4/ipv6/qnt-poss-brace (Kit R-15;
   the relay draft that said otherwise is superseded). `-fno-req-handoff`
   (no new bit, 46) is listed on the `prefilter` axis AND `req-use`; it is the
   no-handoff artifact, NOT main-before-L1 (it also removes K82's entry
   handoff: `to-B` on the six K-only-new patterns, `differs` on the K82
   movers). `-fno-req-run` no longer turns `REQ_HANDOFF` to `none` where a
   byte landmark exists (asserted on ipv6). Fallout in existing controls,
   repaired by value: `-fno-offset-skip` on loglines uuid and on `abc` now
   lands on `handoff` (the handoff row sits ahead of the DFA hat / memchr
   in the `prefilter` table), so the b124 uuid arm needs
   `-fno-req-handoff` to restore c4c70f2c's program; ledger ipv6 and kv-quoted
   read `handoff`.
2. **abi 76 [LOSS-REVIEW] candidate 1** (I-148 section 1): the encoding seam
   helpers (span compare, caseless span, back-step) are `static inline`, no
   longer exported. No adapter/driver/shim/tool symbol references a
   `*_span_match` / `*_back_step` (grep over testees/, tools/, pcrecbench/,
   scripts/: the only hits are selfcheck's own historical text probes of OLD
   artifacts). Census: 18 patterns x {caps, nocaps} x {plain, whole} change
   (all VM): backreference artifacts -69 B (capability doubled-word,
   dup-param-detect, phone-palindrome-6, quoted-delim-match, tag-pair-match,
   tag-depth3-bound; syntax bak-1, bak-2, bak-g-rel, bak-k-named, bak-py,
   mod-j-uc) and lookbehind artifacts -29 B (syntax lkb-pos, lkb-neg; utf8
   asr-lb-fixed/varwidth/neg/class); nothing else moves a byte. I-148's three
   predicted timing movers are inside the 18. The b126 poss-B identity arm
   (`-fno-poss-bref-first` == 60366d747's `.text`) can no longer hold at
   6b2dbd3e for a backreference pattern; it is asserted at 00c97769 and the
   pin's own denial must still move the code.
3. **Registries re-archived** (headers chained, bodies verbatim; 00c97769
   and 6b2dbd3e print BYTE-IDENTICAL registries on all four surfaces):
   `list_axes.tsv` MAIN 163/49 -> **164/49** (`prefilter` +1 row `handoff`,
   RX_DFA_PREFILTER, deny bit 46 `-fno-req-handoff`, later orders shift 5-12
   -> 6-13; the `req-use` `handoff` row's applies text reworded);
   `#section memfn` 3 -> 6 rows (`vrun-trim`, `vrun-pad`,
   `precheck-assign-byte`, [MEMFN] denies, read by nothing here);
   definitions (75) / limits (73) / schema (79) byte-identical.
4. **Size books** (measured, not assumed flat): the compile census
   (`docs/dev/measurements/2026-10-12-b136prep-census.txt`, 1,468 rows):
   L1 moves the 33 plain rows above (e.g. ipv6 31,927 -> 31,179 B, dotted4
   29,790 -> 29,042, qnt-poss-brace 24,314 -> 24,962 (+648), cls-s-ucp
   +438) and nothing else, no stamp line added; the seam moves -69/-29 B on
   the 72 rows above and nothing else. The ledger's two backreference rows
   carry `B136_RESID` (-69 B emit and code).
5. **Census** vs b8337c33 / 00c97769: step L1: 654 identical / 33 changed /
   47 refused-both / 0 refusal movers (plain); whole-subject 688 / 0 / 46 / 0
   (the handoff is a search-regime event only). Step seam: plain 651 / 36 /
   47 / 0, whole 652 / 36 / 46 / 0.
6. Four new DENY testees by the composition rule (above); the reporter's
   `PREFILTER_VALUE_LEGEND` (not a version bump; bump with the first report
   that carries `handoff`); catalogue **3.19** (`[[pin_order]]` + both pins).

## Re-pin at b8337c33 (abi 73 -> 74) — 2026-10-10, lane b135s3, inbox I-145 ([START-LANDING], state 3)

The canonical pin is **b8337c33** (abi 74); `configs.toml` carries
`also_pins = ["a15fb77b", "7388f1c0"]` (7388f1c0 is state 3's BEFORE and the
cross-window control; `testee@7388f1c0` window entries, the [B135] mechanism
unchanged). ONE abi step. `struct rx_info` is unchanged (the emitted struct,
comment-stripped and whitespace-normalised, is byte-identical to 7388f1c0's,
md5 `11f44615...`), so the **shim floor STAYS 16** and no shim/driver byte
moved (`git diff master -- testees/pcrec/{shim,driver,timed}.*` is empty;
the abi-sabotage arms pass). pcrec's source tree was not at the box's
~/pcrec checkout (its last fetch predates the pin), so the pin was built from
a throwaway clone, `PCREC_SRC=/var/tmp/b135s3/pcrec` (pin.sh's own override;
nothing written under ~/pcrec, BD2).

pcrec's claim (I-145, abi_changelog.md): the RECOVER slot gains `end-minus-
width` (every match is one byte width W) and `landing` (the start is where
the forward scan's candidate skip last landed) between `pinned` and
`reverse-pass`, first match wins; both carry no reverse machine; deny bits
53/54 masked out of `rx_info.flags`; the product of the two denials alone
reaches the reverse pass. MEASURED, all confirmed:

1. **`RX_DFA_START` / `rx_info.search_form`** closed set widened ONCE to
   `{pinned, end-minus-width, landing, reverse-pass, attempt-start}` at every
   reader I-145 lists: `adapter.py` `dfa_start` values + source/description
   prose; `list_axes.tsv` (`search-start` orders 1 pinned / 2 end-minus-width
   / 3 landing / 4 reverse-pass, plus the predicate row `attempt-start`
   order 3 of its own sequence); `selfcheck.py`'s "dfa_start is not a
   constant" hard gate (now ALL FIVE values on real artifacts) and the
   fixtures keyed on it; `report.py`'s `start=` legend
   (`START_VALUE_LEGEND`: one extra line each for the three non-original
   values, printed ONLY when a row carries the value, so no committed report
   changes by a byte; reporter version NOT bumped for that reason; a test
   pins both directions); the trend META key needs nothing (`dfa_start` is a
   free-valued key there, passed through). Each new value BY VALUE on
   witnesses (`check_b135s3_stamps`, 15 checks): `abc`, `[0-9]{4}`,
   `foo|bar` (equal-width alternation), `(?i)abc` -> `end-minus-width`;
   `\d+`, `[^\n]+` -> `landing`; `x` (byte) and `\d` under `-e utf8` -> both rows
   apply.
2. **`-fno-start-width` (bit 53) and `-fno-start-landing` (bit 54)**:
   `DENY_FLAGS` (`nostartwidth`, `nostartlanding`, appended last) and two
   `DENY_CONTROLS` rows. On a both-rows artifact (`x`) `-fno-start-width`
   alone falls to `landing`, `-fno-start-landing` alone is inert, and only
   the PRODUCT reaches `reverse-pass`; from a `pinned` W = 0 artifact (`a*`)
   all three (+ `-fno-start-pinned`) are needed (`wl` leaves `pinned`).
   Each denial reproduces 7388f1c0 where it should: census, 298 movers,
   `-fno-start-width -fno-start-landing` = 7388f1c0's v2 identity on 298 of
   298; alone, `-fno-start-width` = 7388f1c0's on the 164 end-minus-width
   rows where landing does not apply and a THIRD program on the 46 where it
   does, `-fno-start-landing` = 7388f1c0's on 88 of 88 landing rows and inert
   on the 210 end-minus-width rows. Compiled `.text` of the `wl` arm equals
   7388f1c0's on every witness, and `.flags` stays `0ULL` on every arm (the
   masks work).
3. **I-145's "298 of your 734 compiles (default + nocaps)"**: the population
   is the PLAIN form x {caps, nocaps} over all nine sets (367 patterns x 2 =
   734 rows, 47 refused at both pins). REPRODUCED EXACTLY: 298 changed = 210
   `end-minus-width` + 88 `landing`; every changed row moves `dfa_start` and
   no other row does (0 refusal movers, no other stamp moves except the FIT
   rows below). The whole-subject form (734 rows) moves NOTHING (688 identical,
   46 refused-both) -- the match regime is untouched by [START-LANDING].
   `docs/dev/measurements/2026-10-10-b135s3-census.txt`.
4. **FIT movers** (a mover that drops the reverse machine fits a size rung):
   bench rows `utf8 prp-l` and `utf8 prp-notl` (caps and nocaps, 4 rows)
   go `ENGINE_SEL size-cap-retry > selected` and `RX_DFA_MATCH
   search-filter > unwrapped`, and GROW (475,770 -> 899,193 and 494,222 ->
   878,735 B emitted); I-145's own witnesses `(\p{Xwd})` (VM, size-cap-retry
   41,213 B -> a selected hybrid, `landing`, 365,315 B) and `\p{L}+` are
   asserted by value, and `-fno-start-landing` restores the size-cap-retry
   route on both.
5. **Covariates move with the machine**: a mover that loses the reverse
   machine loses its second scan edge and its folds (`\d+`: `scan_edges`
   2 -> 1; `[0-9]{4}`: `dfa_uniform_folds` 2 -> 1, `scan_edges` 2 -> 1; the
   `wl` arm restores both) -- a reader bucketing on `scan_edges` or `folds`
   across the two pins sees these rows move BY DEFINITION.
6. **Size books**: emit_bytes shrink on every non-FIT mover, per row
   (end-minus-width median -2,765 B / ratio 0.893; landing median -3,667 B /
   0.871), re-measured per witness, never a flat term: `B135S3_RESID` holds
   the three ledger rows (`dig-upto-16` -3,805, `wild-secrets-github-pat`
   -17,037, `wild-validator-uuid-grok` -11,705) and `B135S3_CASES` the full
   (emit, code) table at all five arms; `wl` reproduces 7388f1c0's sizes
   EXACTLY on every case. `B124_LATER_DENIES` and the b124/b126 identity arms
   add the two denials (`B135_START_DENIES`) to the NEW-pin side, since
   [START-LANDING] drops the reverse machine from the very artifacts those
   arms compare against c4c70f2c/60366d747. `check_b135_stamps` now names its
   abi-73 arm 7388f1c0 BY NAME (it used the canonical pin).
7. **Registries re-archived**: `list_axes.tsv` MAIN 161/49 -> **163/49** (+2
   rows, the two start rows; `reverse-pass` moves to order 4);
   `#section memfn` gains its first THREE rows (`vrun-w32`, `vrun-w16`,
   `vrun-kb`, [MEMFN] R-13's SIMD denies, `--memfn=no-...`; nothing here
   reads them); `list_definitions.tsv` (75) / `list_limits.tsv` (73) /
   `list_schema.tsv` (79) BYTE-IDENTICAL.
8. Catalogue **3.18** (`[[pin_order]]` + `b8337c33`); the 76 sidecars'
   `catalogue:` lines. Testee count unchanged (no new pinned testee: the
   window's before/after IS the two pins, as at [B135] prep).

## Re-pin at 7388f1c0 (abi 68 -> 73) and the TWO-PIN window — 2026-10-10, lane b135prep, inbox I-140/I-142

The canonical pin is **7388f1c0** (abi 73, [OPT-REVEND] L1 + L2 with stage 2)
and **a15fb77b** (abi 72, pcrec main immediately before REVEND) is the
SECOND pin a window can measure: `configs.toml` carries `pin = "7388f1c0"`
and `also_pins = ["a15fb77b"]`. Both are built (`pin.sh a15fb77b`,
`pin.sh 7388f1c0`). FIVE abi steps past 255bcdd8 (68 -> 73) plus one
registry change that is not an abi event ([DEC-FALLBACK], I-140).
`struct rx_info` is unchanged across the whole span (28 members, compared
field by field after stripping comments at 255bcdd8, a15fb77b, 7388f1c0), so
the **shim floor STAYS 16**; the abi-sabotage arms pass.

**How a pin is chosen per run.** `Adapter.pin()` returns `configs.toml`'s
`pin`, UNLESS `$PCRECBENCH_PCREC_PIN` names one of `also_pins`
(`PIN_OVERRIDE_ENV` in adapter.py); any other value is refused BY NAME
(`... is not a declared pin`). Everything that needs the commit -- `pin.sh`,
`describe()`, the `build_flags` provenance, `rxt_source`'s message -- goes
through `pin()`, and the testee_id is derived from `describe()`'s
engine_version (the git describe of the pin), so the two pins derive
`pcrec_a15fb77b_auto-caps-simdna` / `pcrec_7388f1c0_auto-caps-simdna` from
ONE config and their records cannot collide. `scripts/run_window.sh` sets
the variable per cell from a `testee@PIN` entry in `$TESTEES`
(`pcrec-auto@a15fb77b`); a bare entry runs at the canonical pin with the
variable UNSET for that cell. `check_b135_two_pin_window` asserts all of it.

**One driver build for both pins.** The workdir is `build/work/<config id>`
(`harness.run`), which does not contain the pin, and `build_driver` rebuilds
only when `driver.c`/`timed.c`/`timed.h` are newer than the binary -- so
`pcrec-auto@a15fb77b` and `pcrec-auto` share ONE cached `pcrec_driver`, and
`check_b135_two_pin_window` asserts the second `prepare` leaves its sha256
AND mtime alone. (`pcrec-nocaps` has its own workdir and so its own driver
build from the same source and flags; the sentinel's flat `pcre2-jit` control
and the isolated timed loop are what make the two builds comparable.) The
shim is not a driver: it is compiled into each artifact, from the same
`shim.c`, at both pins. The re-pin control ([B133], above): `timed.c` /
`timed.h` are UNTOUCHED by this lane (`git diff master -- testees/pcrec/timed.*`
is empty), and `2026-10-09-b133-isolation-proof.py` reads 7 IDENTICAL / 0
DIFFERS with every shim wrapper `aligned(64)` and the positive control firing
(docs/dev/measurements/2026-10-10-b135prep-isolation-proof.txt). The TIMING
half of the control (`scripts/instrument_ab.sh`, a quiet-box A/B/A/B) is OWED
to the manager's window.

1. **68 -> 69, [DEC-VAR-ATTRIB] + [DEC-COLLAPSE-WASTE]**: two stamp VALUES
   move, none is added. A nullable `${v}` pattern reads `ENGINE_SEL`
   `selected` (it read `declined-nullable-default` at 255bcdd8, MEASURED at
   255bcdd8 / a15fb77b / 7388f1c0 by direct emit; a caller-variable artifact
   is not buildable by this shim and no bench pattern contains `${`), and a
   size-cap retry quotes the EXACT artifact's size: `-e utf8 (\p{Xwd})`
   1028613 -> 1028607 B (pcrec's own number, REPRODUCED at the abi-69
   build). No census row moves (0 of 1,365 at the step).
2. **69 -> 70, [MEMFN] R4e'.0b**: every offset-skip/pre-check function keeps
   its loop under `<fn>__body`; text only, no stamp. +139 / +141 / +280 /
   +290 / +184 / +323 B per artifact by function count (326 census rows
   change v2 text at this step alone, 442 in all).
3. **70 -> 71, [MEMFN] RQ-3**: ONE new stamp, `RX_SIMD_GUARDED_BYTES`, a
   fixed-width hex `ULL` literal on EVERY artifact of both engines, always
   0 at this pin. Read through `pb_has_simd_guarded_bytes()` /
   `pb_simd_guarded_bytes()` (shim.c), `info simd_guarded_bytes` (driver.c),
   declared in `METADATA_DECL` as an `integer`, scope `every` in
   `STAMP_SCOPE`, `INT_PAIRS`. **+52 B on every artifact** in emit_bytes and
   emit_code_bytes (`B135_SIMD_GUARDED_LINE`; 1,365 of 1,365 census rows,
   exactly), 0 in `vm_program_bytes`.
4. **71 -> 72, [MEMFN] R-12 VMLAZY**: the lazy rmin prefix respelled as a
   capped span scan + reach test; text and `vm_program_bytes` only, on VM
   programs with a lazy quantifier of rmin > 0 on the cursor rung (census:
   4 rows +58 B; `bounded` K41 witness 2's `vm_program_bytes` +1,800).
5. **72 -> 73, [OPT-REVEND] L1 + L2 with stage 2** (the AFTER): an
   end-pinned DFA body (`$`/`\Z`/`\z`, no `(?m)`, no `\G`, not optional)
   searches by the reverse-from-end walk: `RX_DFA_SCAN` gains `rev-end`
   (declared in `METADATA_DECL`), the artifact carries NO forward machine,
   `RX_DFA_PREFILTER` reads `none`, `RX_REQ_WHY` often `dominated` (the
   whole-window pre-check is not emitted). The GENERATED STAMP RULE reads a
   slot's ABSENCE value where the path asks no RECOVER: `RX_DFA_START`
   gains `attempt-start` (an `attempt` loop, the empty engine; it read
   `reverse-pass` through abi 72 -- a stamp that named a pass never run),
   and an empty body's `RX_DFA_MATCH` gains `nomatch`. An exact VM hybrid's
   inlined prefilter walks too (stage 2). New flag **`-fno-rev-end`** (the
   NEW `locate` axis, order 1 `rev-end`, bit 52): `DENY_FLAGS` +
   `DENY_CONTROLS` rows, **NO new pinned testee** (the window measures the
   two PINS, which IS the before/after; the same-pin denial is the
   byte-exact control below, available as `PCREC_LOCAL_FLAGS` for a scratch
   look).
   - I-142 section 1's stamp set is asserted BY VALUE on the five
     capability@0.2 tail patterns under BOTH `pcrec-auto` and `pcrec-nocaps`
     (LEDGER_STAMP_CASES, 10 rows) and on the literal patterns at BOTH pins
     (`B135_CASES`): engine=dfa, `rev-end`, `reverse-pass`, prefilter
     `none`, `unwrapped`; before (a15fb77b) `unanchored` +
     `byte-class-bounded` (`memchr-bounded` for `.*\.txt$`). `req_why` is
     the one stamp I-142 did not list: `dominated` on the two `.txt`
     patterns, `none` on `\d+$`, `\w+\z`, `\s+$`. Caps and nocaps artifacts
     differ in the `#include` line and `.flags` (0 vs 4) ONLY (asserted on
     all five).
   - **The denial is the BEFORE, byte for byte**: on every rev-end witness
     `-fno-rev-end` at 7388f1c0 has the SAME compiled `.text` as a15fb77b's
     default (and the default differs), and the SAME `emit_bytes` /
     `emit_code_bytes` / `vm_program_bytes` (`B135_SIZES`); on the census,
     291 of 291 compiled rev-end rows reproduce a15fb77b's v2 program
     identity under the denial, and the 1,074 non-rev-end rows are inert
     under it. Where no walk applies (`^abc$`, the empty engine, `abc`,
     forced VM) abi 73 moves no executed code (`.text` identical to a15fb77b).
   - **Size**: a rev-end artifact SHRINKS (`\d+$` 25,328 -> 20,619 B,
     `\w+\z` 32,145 -> 23,624, hybrid `(a+)+b$` 35,739 -> 32,154); census
     median -17.5 %, but 13 rows GROW because the walk's missing forward
     machine lets the size-cap retry's shed prefilter / anchored machine
     stay (altwide w-384 whole +460 KB; `engine_sel` `size-cap-retry` ->
     `selected`). **SIX refusal movers**: altwide w-1024, w-2048, s-2048,
     s-4096, clsa-1024, clsd-1024 (whole-subject form, auto) were refused
     at every build 255bcdd8 .. a15fb77b and COMPILE at 7388f1c0 -- a
     window over altwide gets new compile outcomes, not a speed delta.
6. **Registries** (docs/dev/measurements/2026-10-10-b135prep-census.txt):
   `--list-axes` MAIN 136/46 -> **161/49**: +21 rows / +2 axes are
   [DEC-FALLBACK] B7 (I-140, already in a15fb77b: 157/48; `fallback` 11 rows
   and `prefilter-admit` 10, both `kind=list` with EMPTY stamp_macro/
   stamp_value -- descriptive, never bucket on them; `engine-route` orders
   3/4 swapped), +4 rows / +1 axis are REVEND (`locate` x2, `match`
   `nomatch`, `search-start` `attempt-start`); `#section memfn` still 0
   rows. **[B131]'s reader audit** (I-140): every registry reader keys on
   (axis, candidate/cli_flag/deny_bit/stamp_*) and NONE on a numeric
   `order`; `kind` is read in ONE place (`registry_check`, which decides
   the reverse check), and the new axes cannot reach it (`fallback` /
   `prefilter-admit` carry no stamp_macro in `REGISTRY_STAMP_PAIRS`). The
   `engine-route` order swap moves nothing. `RX_DFA_SCAN` JOINS
   `REGISTRY_STAMP_PAIRS` (the `locate` axis lists `rev-end` and
   `unanchored` as `list` candidates; `attempt` / `empty` are
   `REGISTRY_OUTCOME_VALUES`). `--list-limits` 73, `--list-definitions` 75,
   `--list-schema` 79: BYTE-IDENTICAL data rows.
7. **Census** (1,468 rows, 367 patterns): 744 identical / 621 changed /
   97 refused-both / 6 refusal movers; by step 70 only 326, 70+72 2, 70+73
   114, 72 only 2, 73 only 177; steps 69 and 71 move no v2 identity.
8. **Size books**: +52 B everywhere (71), per-row residuals for 70/72
   (`B135_RESID`, 12 rows, MEASURED), `B135_SIZES` for the abi-73 witnesses,
   `ledger` / `stamps` / `DENY_CONTROLS` rows re-measured, never assumed flat.
   Three STAMP_CASES values moved (`dfa_start` `attempt-start` on the
   `attempt`, empty and K41-witness-2 rows; `dfa_match` `nomatch` on the
   empty row) and the "dfa_start is not a constant" check now asserts all
   THREE values; `B124_LATER_DENIES` gains `-fno-rev-end` (the END-view
   chain is end-pinned, so the view-edge denial alone no longer reproduced
   c4c70f2c's program).

## Re-pin at 255bcdd8 (abi 65 -> 68) — 2026-10-08, lane b126prep, inbox I-134/I-135

The pin is 255bcdd8: pcrec main with [NULLABLE-ANCH] (02db3811) and [MEMFN]
R4h's kit-text delegation (33186bc0), docs-only after -- compiler-identical
to 02db3811 (census step `final`: 0 of 1,380 rows move). THREE abi steps and
one registry change that is not an abi event. `struct rx_info` is unchanged
(the emitted `.h` of `abc` differs from 60366d747's by the abi digits and
nothing else), so the **shim floor STAYS 16**; the abi-sabotage arms pass.

1. **65 -> 66, [ART-POSS-ARMS]**: ONE new stamp, `RX_VM_POSS_ARMS`, an
   unsigned mask literal (`0x0u`) -- which possessify ARM a positive verdict
   needed: 0x1 A0 (lookahead-born gate valued with nothing known on its
   left), 0x2 A1 (gate valued by the loop's last characters' polarity), 0x4 B
   (a backreference's first character from its groups). Read through
   `pb_has_vm_poss_arms()`/`pb_vm_poss_arms()` (shim.c), `info vm_poss_arms`
   (driver.c), declared in `METADATA_DECL` as a `mask` (bit NAMES
   `POSS_ARM_A0/A1/B` are this adapter's -- pcrec names no constants),
   scope `vm` in `STAMP_SCOPE` (MEASURED both ways: present, `[]` included,
   on every forced-VM artifact and every hybrid, absent on every DFA
   artifact -- enforced at compile time by `_check_agreement` rule 7). Two
   new flags, `-fno-poss-ctx-follow` (bit 50; ENGINE-SELECTING: a possessive
   suffix arm A would discharge stays, so `(?:a\.)++\B` goes dfa -> vm under
   `auto`) and `-fno-poss-bref-first` (bit 51), both `DENY_FLAGS` entries and
   `DENY_CONTROLS` rows (registry agreement on the deliberate-mismatch
   `skip` path: the rows' stamp_value is a mask BIT, checked against
   `MASK_BITS` in `check_b126_stamps`). **NO new pinned testee**: precedent
   is [B124] -- `nostartset` got a pair because the START-SET hats were
   that window's AFTER subject and moved ~600 census rows (716 changed); the other two
   [B124] flags (`-fno-req-set-lead`, `-fno-req-handoff`) and all three
   [B122] flags got `DENY_FLAGS` only. I-134 asks for no run, and the census
   finds 18 mover rows (6 bench patterns), none of which changes engine; a
   pair costs ~2 h of window per set and the capability roster rows. Adding
   one later is two `configs.toml` entries plus `DENY_FLAGS` order (already
   in place: `nopossctxfollow`, `nopossbreffirst`, appended LAST).
   Predicted three bench movers; MEASURED six patterns (capability
   wild-logparse-syslogbase-expanded, doubled-word, currency-lookbehind-
   fixed, email-local-nodup, float-literal-bound; loglines bignum) -- a
   finding, see the lane report. In all 18 rows the two denials reproduce
   60366d747's v2 identity at the abi-66 build.
2. **66 -> 67, [MEMFN] R4h layout normalization**: five search-loop sites
   respelled. 564 census rows change v2 TEXT at this step alone; the
   compiled `.text` is identical on a 94-row stratified sample (94/94,
   docs/dev/measurements/2026-10-08-b126prep-r4h-text-identity.txt). Size
   books: NOT flat -- `B126_R4H` holds 96 per-row measured moves (DFA +30
   to +392 B, VM +22 to +3,202 B in `emit_bytes` AND `vm_program_bytes`).
   `v2` program identity is therefore blind to executed-code equality across
   abi 67: the [B122]/[B124] identity arms fall back to the compiled `.text`
   (`_b126_text_eq`) when the v2 hash differs, and `check_b126_stamps`
   uses `.text` identity throughout.
3. **67 -> 68, [NULLABLE-ANCH]**: the E1 fact `empty_admits` (a new
   `--emit-facts` row; NOTHING in this repo parses `--emit-facts`, so no
   reader changes -- asserted by value in `check_b126_stamps`). The nullable
   prefilter decline lifts where every empty match crosses a non-multiline
   start AND end anchor: capability evil-alt-nested and trim-nested-star
   (4 census rows, step 68 only) go `declined-nullable-default` -> `selected`,
   prefilter `none` -> `hybrid`, language pair `exact`, and grow by the
   hybrid pair (+3,934 B each). Controls still declined: `^(\s+)*`,
   `(\s+)*$`, `(?m)^(\s+)*$`, `(x){0,5}`, `(?=abc)x*`.
   `declined-nullable-default` is still reachable, so the
   opt42/[B26] checks stand unchanged.
4. **Registries** (not an abi event for the cf3ffaac part): `--list-axes`
   MAIN 131/44 -> 136/46 (+`poss-ctx-follow` 3 rows, `poss-bref-first` 2;
   18 `kind` cells predicate -> list, one `applies` cell corrected --
   `registry_check` reads `kind` only to decide the reverse check, and
   passes with the five start axes now `list`); `#section memfn` still 0
   rows; `--list-limits` 72 -> 73 (`PCREC_MAX_POSS_REF_DEPTH`);
   `--list-definitions`/`--list-schema`/`--list-syntax` byte-identical.
5. **Size books**: +29 B on every VM artifact (the stamp line), 0 on DFA;
   abi 68 and the final step 0 B on every asserted row.

## Re-pin at 60366d747 (abi 59 -> 65) — 2026-10-07, lane b124prep, inbox I-128..I-133

The FINAL pin is inbox I-133's 60366d747: pcrec main with lane/k93tri
merged (K93/K95, [MEMFN] R4c′'s loud internal error, C1's `#ifdef` trace).
The lane PREPARED everything at the compiler-identical k93tri tip
5ff21faca and re-diffed at the final pin: all five registry surfaces
(axes/definitions/limits/schema/syntax) byte-identical, abi 65, and every
one of the census's 1,380 artifacts v2-PROGRAM-IDENTICAL between the two
(docs/dev/lanes/b124prep_report.md §11). So every number below measured
at 5ff21faca holds at the pin. SIX abi steps,
each read in pcrec's `docs/spec/match_api.md` §6 change log:

1. **59 -> 60, [K82] (A)+(C)**: the whole-window pre-check admission is a
   first-match table, `--list-axes` axis `req-admit` (none / one-attempt /
   dominated / `set-leads` / emitted -- `RX_REQ_WHY`'s four tokens in the
   registry for the first time; `RX_REQ_WHY` now gets `registry_check`'s
   one-way check); `set-leads` (bit 45, `-fno-req-set-lead`) puts the
   rarer necessary-set byte's memchr in FRONT of the run search and moves
   NO stamp (its control is program identity). (C): pick's NONE answer
   prices size -- under `-e utf8` it moves `RX_REQ_RUN`'s `@idx` (utf8
   `alt-shared-char`, no flag).
2. **60 -> 61, [K82] (B)**: `RX_REQ_HANDOFF` on EVERY artifact (a decimal
   K or `none`; axis `req-use`, bit 46, `-fno-req-handoff`).
3. **61 -> 62, [START-SET] stage 2, the VM hat**: `RX_VM_START_SCAN` on
   EVERY artifact (`first-class` / `none` -- "none" on DFA artifacts too,
   MEASURED: I-130's "on every VM artifact" is the narrower half), a
   256-entry seek table before each VM attempt; `prefilter` axis row
   `first-class` (bit 47, `-fno-start-set`).
4. **62 -> 63, [MEMFN] R4a'**: `RX_MEMFN_FORMS` (`none` everywhere) and
   `RX_MEMFN_LIBC` (sorted libc inventory) on EVERY artifact.
5. **63 -> 64, [START-SET] stage 3, the DFA hat**: `RX_DFA_PREFILTER`
   gains `first-memchr-bounded` / `first-class-bounded` (two more
   `prefilter` rows; the old orders 5..9 are now 8..12). The same bit 47.
6. **64 -> 65, K92**: `rx_info.flags`' strategy mask DERIVED -- only the
   `.flags` literal of a `-fno-size-term` / `-fno-scan-edge` artifact
   moves (MEASURED 262144 / 2097152 -> 0 on `abc`; -6 B on the scan-edge
   deny row).

Plus [MEMFN] R4c at abi 65 (`memfn-simd` axis, bits 48/49,
`-fno-memfn-simd` the stated default -- MEASURED inert) and K93/K95 (no
abi event; MEASURED zero bench movers, pcrec's own §5 claim).

**`struct rx_info` gains no member: the shim floor STAYS 16.** The shim
reads the four new stamps (`pb_req_handoff`, `pb_vm_start_scan`,
`pb_memfn_forms`, `pb_memfn_libc`; driver `info` lines), all STAMP_SCOPE
"every".

**`--list-axes` gains a `#section memfn` block** (0 rows) after pcrec's
table -- the first pin past 5328a87d. Every reader selects the MAIN table
(`registry_main_lines`); `make check-harness` parses every section and a
synthetic 0-row and 1-row section. Registries: axes 119/41 -> **131/44
(main)** (+3 `prefilter` rows, `req-admit` 5, `req-use` 2, `memfn-simd`
2); definitions 75, limits 72, schema 79 BYTE-IDENTICAL. The deny-control
row lookup is now SPELLING-keyed (the first row CARRYING the row's named
flag), because `prefilter` carries two different flags on different rows.

Size books (`tools/selfcheck.py`): `B124_STAMP_LINES` 121 (the four lines
at `none`) + the `RX_MEMFN_LIBC` token (`B124_LIBC_ONE_CALL` 2 /
`_TWO_CALLS` 9) on every artifact; `B124_VM_START_SET` 1,811 (token +7,
table 1,468 -- excluded from code bytes -- and seek loops 336) on every
`first-class` VM artifact; K92's -6 on the scan-edge deny arm;
github-pat's handoff +178. `vm_program_bytes` unmoved (the seek sits in the
search prologue).

Controls: `check_b124_stamps` (each new deny arm == the c4c70f2c program
by v2 identity; memfn inert; K92 by value) and three `DENY_CONTROLS` rows;
`check_b122_round1_stamps`' identity arm now also denies `-fno-start-set`
(`B124_LATER_DENIES`) and reads K80's guard abi off the artifact. Ledger
movers: loglines kv-quoted / bignum `first-class-bounded` (the DFA hat),
uuid's `-fno-offset-skip` arm lands on `first-class-bounded`. New pinned
pair `pcrec-{auto,vm}-nostartset` (the table above).

Census (`docs/dev/measurements/2026-10-07-b124prep-census.txt`, 1,380
rows): 561 identical / 716 changed / 103 refused-both / **0 refusal
movers**, 0 K93-layer movers; 712 restored to c4c70f2c's program by the
three denials (start-set 596, req-handoff 86, req-set-lead 6, all three
24), the other 4 = [K82] (C) on utf8 alt-shared-char.

## Re-pin at c4c70f2c (abi 50 -> 59) — 2026-10-04, lane b122repin, inbox I-127

pcrec's [OPTLOOP] round 1 pin. I-127 named FOUR changes; the span is NINE
abi steps, every one read in pcrec's own source and `docs/spec/match_api.md`
§6 change log (not only the four):

1. **50 -> 51 -> 52 -> 53, [CLS-TREE] S2** (three abi events, merged as
   1c12395f): VM byte classes chosen by the kit's class-form ROWS (at the
   default positions only a wide class whose set is ONE interval at or below
   U+00FF moves -- bench utf8 `cls-boundary-range`/`cls-neg-allhigh`
   forced-VM); the scan edge's `kit`/`fold` bodies (`RX_DFA_SCAN_EDGE` gains
   both values, `--tune=-2/-1` ONLY -- never at this project's default
   position); and the scan edge's RANGE test respelled
   `(unsigned)(b - lo) <= span u` (-4 B per test site,
   `B122_RANGE_SITE`; 56 census movers).
2. **53 -> 54, K79 + K80**: selection decided at a canonical two-byte
   prefix (a NO-OP here: every pcrec exec in this project is `-p rx`,
   two bytes, checked by grep); the shared ABI block's guard carries the
   abi (`#define PCREC_RX_ABI_H 59`) behind a mixed-abi `#error` -- the
   shim compiles ONE artifact per TU, so it never trips it, and
   `tools/program_identity.py`'s v2 rule 2 now drops the three-line guard
   with the block (or every v2 hash would read "changed" across any abi
   step).
3. **54 -> 55, K78**: a DFA artifact's dead-group fill moves from the
   search entry to its success paths (answers unchanged; census mover:
   email `factored` auto).
4. **55 -> 56, [OPT-HYB-RESEED-FORM] A1**: `RX_VM_RESEED` gains
   `anchored` (a start-anchored hybrid; no flag; the artifact equals its
   `-fno-hyb-reseed` one byte for byte, and the deny arm's stamp ALSO
   reads `anchored`). Census mover: capability `logparse-atomic` auto
   (`adaptive-dense` -> `anchored`). pcrec K83 files its clang cost.
5. **56 -> 57, [OPT-VEDGE]** (`view-edge`, bit 42, `-fno-view-edge`): a
   counted chain touching an END (`\z`) view takes the scan edge -- the
   whole-subject `(?:[a-z]{0,n})\z` form reads `range` where it read
   `none`. No stamp of its own. 62 census movers. pcrec K81.
6. **57 -> 58, [OPT-LITSCAN] S4 C1** (`run-overlap`, bit 43,
   `-fno-run-overlap`): an exact literal run of length 3, 5-7 or 9-15 is
   compared as two overlapping word loads instead of one memcmp, on BOTH
   engines; NEW STAMP `RX_RUN_WORDS` (every artifact, a count) -- read by
   `pb_run_words()`, the `run_words` pair (STAMP_SCOPE "every", 58). 291
   census movers; the altwide island chains grow +4.5-12 KB.
7. **58 -> 59, [OPT-LITSCAN] S4 C3** (`req-run-fold`, bit 44,
   `-fno-req-run-fold`): the necessary run admits two-member CUBE
   positions (a caseless letter, a one-bit hull) -- `RX_REQ_RUN` gains a
   `/mask` suffix (`(?i)abc` -> `414243@1/dfdfdf`), `RX_REQ_BYTE` may read
   `none` beside `RX_REQ_WHY "emitted"`, so the adapter's rule 12 (the
   req_why iff) WIDENS at abi >= 59 to "none iff byte AND run are none"
   -- without that edit every caseless pattern would have raised an
   AdapterError. 30 census movers. pcrec K82 (fix in flight at abi 60).

**`struct rx_info` gains NO member across the span** (MEASURED: the
struct block of a plain `abc` artifact byte-identical to fc719ca4's) --
**the shim floor STAYS 16**.

Registries: `list_axes.tsv` 108/38 -> 119/41 (`run-overlap` 4 rows,
`req-run-fold` 2, `view-edge` 2; `scan-body` 4 -> 6 with `fold`/`kit`;
`hyb-reseed` 5 -> 6 with `anchored`; `lit-run`/`req-run` order-1 text
re-worded); `list_limits.tsv` 70 -> 72 (`PCREC_MIN_REQ_RUN_BITS` 16,
`PCREC_MAX_REQ_RUN_POS_SET` 2; `PCREC_MAX_REQ_RUN_EMIT` unit
bytes -> positions); `list_definitions.tsv` 75 and `list_schema.tsv` 79
BYTE-IDENTICAL.

Size books (`tools/selfcheck.py`): ONE flat term on every artifact,
`B122_FLAT_TERM = 224` (K80's guard lines 201 + the `RX_RUN_WORDS 0` line
23), MEASURED on DFA / VM / hybrid witnesses; `B122_RANGE_SITE` (-4 per
range site) on every scan-edge DFA; and real code where C1/C3 fire,
MEASURED per witness (`(?i)abc` forced-VM +1106, `x[ac]y` +321,
`x[@`]y` +704, router-prefix-order +138, github-pat +148, the altwide
islands +4,626-12,186 with their `vm_program_bytes`). I-43's island/chain
ratio pair re-derived: 1.3032/1.3035/1.3561 -> 1.2344/1.2375/1.2649.

Controls: `check_b122_round1_stamps` (7 checks: each round-1 mechanism by
value through the adapter, each deny arm's v2 program identity EQUAL to
the fc719ca4 artifact -- A1's default equal to fc719ca4's
`-fno-hyb-reseed` -- plus the K80 guard emitted and dropped by v2) and
three `DENY_CONTROLS` rows; three new `DENY_FLAGS` entries (`noviewedge`,
`norunoverlap`, `noreqrunfold`), NO new pinned testee.

Census (`docs/dev/measurements/2026-10-04-b122-census.txt`, every set x
auto/vm x plain/whole, 1,380 rows): 815 identical / 462 changed / 103
refused-both / **0 refusal movers**; every `changed` row attributed (398
restored to fc719ca4's program by the round-1 denials; the other 64 are
[CLS-TREE] S2 range spelling 56, A1 2, K78 2, S2's wide-class interval
4). The capability/utf8 roster gates are keyed by config NAME, so the
re-pin moves no declaration (verified: 37 byte configs block 1/64 on
capability as before, the `-utf8` configs 5/76 on utf8).

## Re-pin at fc719ca4 (abi 41 -> 50) — 2026-09-30, lane b118repin, inbox I-122

**NINE abi steps in one merge, not the one I-122's own text characterised**
(I-122 said "your last pin was d6cb0bb4" — WRONG; our prior pin was
`a32bc86e`/abi 41, so this lane absorbs every step 41 -> 50).
`git log --merges --first-parent a32bc86e..fc719ca4` names them in
order:

1. **41 -> 42, K69 fix / [PATFACTS] 3.5 close** (`768247ddad`): call
   nullability moved to a least-fixpoint computation, published before
   the E1 seal — an internal refactor, answer-identical by construction,
   ZERO movers on this bench's own corpus (confirmed:
   `check_b118_findtie_k69_noop_on_bench`). No stamp, no field.
2. **42 -> 43, [OPT-LITSCAN] F5 (D127)** (`4666ba5481`): the VM
   literal-run floor raises 2 -> 3 (a two-byte run keeps the OLD
   per-byte compare chain; S2a's P4 compare now needs three-plus).
   `RX_VM_LIT_RUNS`'s VALUE narrows on 2-byte-run witnesses; no new
   axis, no new field.
3. **43 -> 44, [FIND-TIE]** (`72e3ae41d0`): the necessary run's scanned
   member, on a byte-frequency DATA TIE, now picks the RIGHTMOST
   candidate (`pcrec_find_set_pick`'s own rule), not leftmost. No axis,
   no stamp of its own — CONFIRMED live as a real mover:
   `wild-secrets-github-pat`'s scan index moves 3 -> 7 ("hub_pat_"'s
   OWN rightmost byte, `_`), which shortens the DFA's bounded
   offset-set rung below the whole run, un-dominating it:
   `dfa_prefilter` `run-pinned-bounded` -> `offset-set-bounded`,
   `dfa_prefilter_offsets` `0,3,4,5,6*,7,8,9,10` -> `0,6*`, `req_why`
   `dominated` -> `emitted` (`tools/selfcheck.py`'s LEDGER row, updated
   in place with the attribution).
4. **44 -> 45, [UCP] U0+U1** (`68b7dd6ec2`): the `ucp` MODULE lands
   (`--ucp`, `(*UCP)`, `(?aDSWPT)`; a byte-mode Latin-1 fold table
   too). A new BIT inside the EXISTING `rx_info.flags` field,
   `PCREC_UCP` (1u<<34, unmasked — mirrors the CLI flag, reads 0 on
   every config here since no bench pattern spells `--ucp`/`(*UCP)`),
   NOT a new field; `PCREC_FEATURE_MODULES` gains `,ucp` (+4 B flat
   under this project's `--features all` protocol). A new
   `--list-limits` row. No new stamp macro.
5. **45 -> 46, [UCP] U2** (`601f2e5e87`): `A_CTX` CONTEXT NODES — a
   capture-free, assertion-free single-character lookaround (its body's
   LANGUAGE a set of one-byte members) now folds into the DFA's own
   context machinery instead of costing a VM sub-match. New deny bit
   `PCREC_NO_CTX_NODE` (bit 35, masked, `-fno-ctx-node`) — MOVES the
   EXISTING `RX_ENGINE` stamp's VALUE on qualifying witnesses (no stamp
   of its own). CONFIRMED live, both directions
   (`check_b118_ctxnode_engine_flip`, witness `(?<=a)x+`: `dfa`
   default / `vm` under `-fno-ctx-node`, byte-identical to the a32bc86e
   reading). **A pre-existing `STAMP_CASES` witness,
   `(?=x)(?:foo|bar|baz)`, is exactly this shape** (a single-character
   lookahead) and now compiles as a plain DFA under `auto` where it used
   to force the VM with an island — the row's pattern is widened to
   `(?=foo)(?:foo|bar|baz)` (a THREE-byte literal lookahead body, whose
   language is one three-byte string rather than a set of one-byte
   members, so ctx-node's predicate does not apply) so the row keeps
   testing what it always tested — VM hybrid islands under `auto`.
6. **46 -> 47, K73 ruling (a)** (`04b45c198e`): the default START now
   skips leading UTF-8 continuation bytes (an unwrapped `_match` gains
   K50's own guard). Byte encoding PROVABLY unaffected (`enc_byte.c`'s
   `start_guard = NULL`, confirmed in the pcrec source). No new
   field/stamp; this project's byte-encoding testees see no change.
7. **47 -> 48, [CLS-TREE] S4 + [OPT-CLSPACK], ONE abi event**
   (`e3ce677f2c`): wide classes get a VM decode-and-test KIT form
   (`-fno-cls-kit` bit 36), and >=11 table-read classes share ONE
   packed atom table instead of one bitmap apiece (`-fno-cls-pack` bit
   38 — `-fno-cls-kit` also denies the pack). New stamps
   `RX_VM_CLS_KIT` / `RX_VM_CLS_ATOMS` (VM-only, no `rx_info` mirror,
   D77's precedent). **Found and fixed a stale assumption in [B39]'s
   own cls-fold deny control**: `bench/altwide` ci-256 (26 classes, over
   the packing threshold) now packs into ONE shared atom table
   (`vm_cls_atoms 27`) when `-fno-cls-fold` is denied, rather than
   restoring 26 individual `class_bitmap` declarations — "the classes
   came back" is now read as bitmaps-OR-atoms, confirmed against both
   the small control (`(?i)abc`, 3 classes, under the packing
   threshold: still 3 bitmaps, 0 atoms) and the corpus witness.
8. **48 -> 49, [OPT-HYB-RESEED]** (`d6cb0bb4f3`): the VM hybrid's
   post-candidate-failure retry is now ADAPTIVE (step vs re-seed from
   the prefilter, chosen per call). New stamp `RX_VM_RESEED`, a closed
   five-token set (`exact`/`clamped`/`adaptive-dense`/`adaptive`/
   `fixed`), VM-hybrid scope, no `rx_info` mirror; `-fno-hyb-reseed`
   bit 37 (denies only the two `adaptive*` rows). **Moves REAL VM
   PROGRAM BYTES, not just a stamp line**, on witnesses whose row is
   genuinely `adaptive`/`adaptive-dense`: K41 size-cap witness 2 +139 B,
   the declined-island prefix-bearing chain +140 B, `winpath-near-miss`
   +139 B, `tag-pair-match` +140 B — individually re-measured against
   the real binary rather than assumed flat, since the growth is a real
   retry-code emission, not a comment line.
9. **49 -> 50, [UTF-VALID]** (`291c579b54`): `<prefix>_valid_upto` — a
   FUNCTION, not a struct field — ships on EVERY artifact (both
   engines, both encodings) unconditionally; `-futf-check` (bit 39, a
   FORCE, default off) and `-fstartpos-guard=align` (bit 40, the
   startpos-guard axis's third value) are both opt-in and touch nothing
   here by default; `PCREC_ERR_UTF` (-9) joins the shared error block.
   New stamp `RX_UTF_CHECK`, unconditional, a closed three-token set
   (`inert` on byte encoding, `off` on `-e utf8` at the default,
   `whole` under `-futf-check`) — the one stamp this pin adds a FLAT
   size term for on every artifact: `B118_UTF_VALID_DFA_TERM` (381),
   `_VM_TERM` (431, non-hybrid VM), `_VM_HYBRID_TERM` (460, a VM
   hybrid) — all three confirmed on hand-chosen witnesses and wired
   into every `STAMP_CASES`/`LEDGER_STAMP_CASES` row this pin touched.

**`struct rx_info` gains NO member across the whole nine-step span**
(a plain `abc` witness's struct literal differs from the a32bc86e one
only in the `.abi` digit; [UCP]'s `PCREC_UCP` bit lives inside the
EXISTING `.flags` field, and `RX_VM_CLS_KIT`/`_CLS_ATOMS`/`_RESEED`/
`RX_UTF_CHECK` all follow D77's no-rx_info-mirror precedent) — **the
shim floor STAYS 16**, confirmed at the build (`check_abi_floor_refusal`'s
two sabotage arms unchanged, abi 50 on every artifact of both engines).

**Registries: `--list-axes` grows the most it ever has in one pin, THREE
of four surfaces move.** Measured directly against both binaries
(`$BIN --list-axes/--list-definitions/--list-limits/--list-schema`),
not assumed from either lane's own report:

| surface | a32bc86e | fc719ca4 | delta |
|---|---|---|---|
| `list_axes.tsv` | 93 rows / 33 axes | 108 rows / 38 axes | +15 rows, 5 new axes: `ctx-node`, `cls-kit`, `cls-pack`, `hyb-reseed`, `utf-check` |
| `list_definitions.tsv` | 50 rows | 75 rows | +25 (ALL [UCP]'s own — the `DEF_UCP_D`/`_S`/`_W`/`_P`/`_T` producers; the first re-pin since cd371441 where this surface is NOT byte-identical) |
| `list_limits.tsv` | 64 rows | 70 rows | +6 (three [UCP] limits — `PCREC_UCP_NARROW_MAX_INTERVALS`, `PCREC_MAX_CTX_SETS`, `PCREC_MAX_CTX_ATOMS` — plus three unrelated [FINDINGS] B2/B5 rows riding the same commit range) |
| `list_schema.tsv` | 78 rows | 79 rows | +1 ([FINDINGS] B5's `bundle cpfreq` `.rxt` grammar row, not this re-pin's own) |

**D135 (`4ee4a90a73`, size-cap ladder rework, NO abi event — the
trigger I-122 named explicitly): CONFIRMED, one bench-relevant flip.**
The size-cap ladder is now one first-match table with a new LAST rung
that DROPS the VM hybrid's own prefilter rather than refusing (new
stamp `RX_VM_PREFILTER_WHY`, wired end to end in this lane's own
earlier commit); `--fast-or-fail` (bit 41) denies every degrading rung
for a caller who would rather refuse. I-122's own example,
`(\p{Xwd})` under `-e utf8`, is CONFIRMED (refused at 1,026,586 B,
compiles at 31,300 B) but is not itself a bench pattern. **Part B of
`docs/dev/measurements/probe_b118_census.py` (every `bench/*/patterns/
*.rx` across all six non-utf8 sets, both pins, pcrec-auto's real argv)
is the roster-wide flip census I-122 asked for; its run is [owed/
reported — see the lane report for the executed numbers].**

**Two derived findings re-measured, never silently patched**: the I-43
altwide island/chain code-byte ratio pair (w-256, pfx3-256) drifts
slightly outside its prior three-decimal tolerance (1.3105/1.3206 ->
1.3032/1.3035) because the `-fno-alt-island` CHAIN arm gains real bytes
beyond the flat UTF-VALID term on these two witnesses specifically
(w-256 chain 94210 -> 95073, +863) where the island arm does not;
s-256 stays within tolerance. `capability nested-comment-rec` nets a
real SHRINK (-1032 B) not traced to one single abi step of the nine
(candidates: F5's lit-run floor, [FIND-TIE]'s scan-index move) —
confirmed live and recorded as measured rather than assumed.

**No new pinned testee**: `DENY_FLAGS` gains four entries
(`-fno-ctx-node`/`noctxnode`, `-fno-cls-kit`/`noclskit`,
`-fno-cls-pack`/`noclspack`, `-fno-hyb-reseed`/`nohybreseed`) so the
new axes are reachable through `quick`/`pcrec-local` and the deny
controls, but I-122 asked only for characterisation and the flip
census, not new acceptance-review testees — the roster stays at
thirty-nine pinned pcrec configs. `check_mechanism_stamps` 129/129,
`check_deny_flag_controls` 18/18, the five `check_b118_*` functions
(utf_check_stamp, ctxnode_engine_flip, clstree_stamps, hybreseed_stamp,
findtie_k69_noop_on_bench) all green, the three registry-diff checks
green. Catalogue **3.13** (`[[pin_order]]` append, minor bump — no rule
predicate/threshold/inputs/slot moved). No store/reports write, no
timing of any kind — the measurement window is the manager's ([B117]'s
own trigger).

## Re-pin at a32bc86e (abi 39 -> 41) — 2026-09-27, lane b108repin, inbox I-113

**TWO abi steps, one merge (`Merge branch 'lane/s2a'`), against `751b9c6d`
(abi 39) as BEFORE.** `git log 751b9c6d..a32bc86e` shows exactly two
`PCREC_ARTIFACT_ABI` bumps:

- **39 -> 40 is [FINDINGS] B1**: pcrec's byte-rate accessor + the
  `src/findings/default.rxt` embedded data tier (a "block var"-shaped
  addition, not code): `<PREFIX>_FINDINGS` (a string, `"byte-rate=
  default:<16 hex>"` — a hash of the SHIPPED DEFAULT RATE TABLE, never of
  the pattern text: MEASURED identical across unrelated patterns) and
  `rx_info.findings` (a `const char *`) APPENDED at the very end of
  `struct rx_info`, inside the SAME `#ifndef PCREC_RX_ABI_H` block as
  every other field (diffed field for field on a plain `abc` witness:
  empty diff but for the one appended line). Byte-mode emitted PROGRAMS
  are UNCHANGED (pcrec's own claim, confirmed): the only artifact bytes
  this step moves are the new stamp line and its rx_info initializer,
  +385 B FLAT on both engines (MEASURED via `pcrec-local` at both pins on
  a pure-DFA witness, `foo[0-9]+bar`: 22156 -> 22541 total, 15735 -> 16120
  code — exactly pcrec's own quoted number). `PCREC_MAX_FIND_COUNT` /
  `PCREC_FIND_FLOOR_PPM` join `--list-limits` (62 -> 64 rows); no new axis,
  no new definition, no `.rxt` grammar row.
- **40 -> 41 is [OPT-LITSCAN] S2a**: a VM literal run of two-plus
  consecutive one-byte literals on one concatenation (`pcrec_lit_run`),
  and an alternation island's single-child trie chain down to its first
  branching or accepting node, is emitted as ONE `pos + L <= n` bounds
  check plus one constant-length `memcmp` (P4, `pcrec_emit_exact_compare`
  — the SAME emitter function the DFA route's own necessary-run pre-check
  already used since [OPT-LITSCAN] S1, shared CODE never a shared COUNT:
  `RX_REQ_RUN` and `RX_VM_LIT_RUNS` are two different stamps). New axis
  `lit-run` (`--list-axes` 91/32 -> 93/32: order-1 `run` predicate / order-2
  `denied`, `PCREC_NO_LIT_RUN` bit 33, `-fno-lit-run`, masked out of
  `rx_info.flags` from its own introduction). ANSWER-IDENTICAL by
  construction (the same bytes accepted; pcrec's own s2a_report.md: the
  denied program is main's pre-abi-41 program byte for byte, past the one
  new stamp line — verified there by diff on three witnesses). NULL on
  every DFA-routed cell.

**`struct rx_info` gains exactly the ONE appended `findings` member; the
shim floor STAYS 16.** `RX_VM_LIT_RUNS` has no `rx_info` mirror at all
(D77's "no run-time consumer" precedent, `vm_alt_islands`'/`vm_cls_folds`'
own shape), so abi 41 raises nothing; abi 40's one appended field is read
by no shim getter (the SAME judgement [B90] made for `vars`/`nvars` — a
table with no consumer here). Both directions confirmed at the build:
the abi-sabotage arms (`check_abi_floor_refusal`, an artifact claiming
`.abi = 15`) still refuse by name, and the unmodified artifact still
loads in the same run.

**Registries: THREE of four byte-identical, one gains two axis rows and
two limit rows — every delta diffed against the live pin, not asserted
from either lane's own report.** `list_axes.tsv` 91/32 -> **93/32** (the
two `lit-run` rows above); `list_limits.tsv` 62 -> **64**
(`PCREC_MAX_FIND_COUNT` 2^40, `PCREC_FIND_FLOOR_PPM` 2 ppm — both
[FINDINGS] B1's); `list_definitions.tsv` **50 rows byte-identical**
(neither step touches `.rxt` grammar); `list_schema.tsv` **78 rows
byte-identical**.

**The acceptance mover, CONFIRMED against BOTH binaries directly**
(`check_b108_acceptance_mover`, never assumed from I-113's own quoted
numbers): `wild-datetime-datefinder-alternation` (bench/capability) under
`--engine=vm` REFUSES at 751b9c6d ("pattern too large: 666,249 bytes of
emitted code... limit 500000" — this project's `--features all` protocol
token makes the exact byte count differ slightly from I-113's own
666,632/482,736, quoted under pcrec's bare default flags) and COMPILES at
a32bc86e (482,765 code bytes, `RX_VM_LIT_RUNS 826`).

**The compile-only census reproduces I-113's own bench manifest EXACTLY**
(`docs/dev/measurements/probe_b108_census.py`, capability@0.1's 64
patterns x pcrec's own 4-config population — `auto-caps`/`auto-nocaps`/
`vm-caps`/`vm-nocaps` — the same population S2a's own `s1_identity.py`
used): **186 identical / 63 changed / 5 refused-both / 2
refusal-mover** — digit for digit against I-113's "63 bench + 1,018
corpus" line (the corpus half is pcrec's own `tests/**/*.rxt` population,
out of scope for this project). v2 program identity (`tools/
program_identity.py`) needs NO change for [FINDINGS] B1: its rule 2
drops the whole `#ifndef PCREC_RX_ABI_H` block wholesale (`rx_info`'s own
declaration, `findings`'s appended member included) and rule 3 drops the
unreferenced initializer (`.findings = "byte-rate=..."`), so B1's own
addition is invisible to the identity by construction — this census is a
pure S2a read, archived at
`docs/dev/measurements/2026-09-27-b108-census.txt`.

**`RX_VM_LIT_RUNS` wired end to end** (`pb_has_vm_lit_runs()`/
`pb_vm_lit_runs()` in shim.c behind the same presence-question shape as
`pb_vm_cls_folds()`; `driver.c`'s `info vm_lit_runs`; adapter.py's
`INT_PAIRS`, `STAMP_SCOPE["vm_lit_runs"] = ("vm", 41)`, and a
`METADATA_DECL` entry) and asserted BY VALUE on two witnesses: a plain
3-byte literal forced VM (`abc`: runs 1 -> 0 under `-fno-lit-run`,
`vm_program_bytes` 256 -> 550 — both `check_b108_litrun_stamp` and the
new `DENY_CONTROLS` row) and `foo|bar` (an island witness: runs 2,
`vm_program_bytes` 1532 -> 1227, MEASURED — the island's own single-child
chains collapse too).

**Size books: NOT a single flat term, MEASURED per witness.** Two new
constants, `B108_FINDINGS_STAMP_LINE` (385, both engines, flat — the
findings macro + its rx_info initializer line) and
`B108_VM_LIT_RUNS_STAMP_LINE` (25, VM only, flat AT ANY run-free/denied
count — the new stamp line's own text). Where a VM artifact stamps a
literal run, P4's collapse SHRINKS the program by a witness-specific
amount that overrides the flat terms — re-measured directly rather than
derived on every affected `STAMP_CASES`/`LEDGER_STAMP_CASES` row: the
`foo|bar` island witness (+125 net, not +410), the altwide island
witnesses w-256/srt-256/pfx3-256/s-256/w-384 (vm_program_bytes falls by
34-56%), `wild-secrets-github-pat` (a HYBRID whose VM body is not exempt:
net -1150), `tag-pair-match` (+270, not +410), `nested-comment-rec` (a
net SHRINK, -154), `winpath-near-miss`'s K64 row (+271, not +410) and
`level-context`'s [SEL-1] hybrid (12,026 -> 6,805 program bytes, two
islanded level-word sets). `check_mechanism_stamps` 129/129,
`check_deny_flag_controls` 18/18.

**Two derived FINDINGS re-measured, never silently patched.** I-43's
island/chain code-byte ratio (bench/altwide, against the SAME pin's
`-fno-alt-island` arm) INVERTS at this pin: 0.856/0.812/0.764 (every
prior pin through d34c9131) -> **1.3105/1.3206/1.3561** — the island is
now LARGER than the chain it replaces, because the chain's per-branch
literal runs collapse independently and in full where the island's
shared trie dispatch cannot collapse the same way branch by branch. The
altwide VM refusal wall MOVES A SECOND TIME: [B37] held it at
384<w<=512; at this pin BOTH the forced-VM island route and the
`-fno-alt-island` chain route now compile through `w-1024` (456,072 /
318,862 code bytes, both over the 250,000 advisory but under the 500,000
cap) and refuse at `w-2048` (884,931 / 621,150 bytes) — the new wall is
**1024<w<=2048** on both arms. The DFA route's own wall (512<w<=1024,
[B42]'s [K53-SELRETRY] finding) is UNTOUCHED, since S2a is a VM-only
mechanism.

**Eight new pinned testees** for I-113 §7.1's factoring x lit-run 2x2 and
§7.2's L-sweep (the table above); three new `DENY_FLAGS` entries in
adapter.py (`-fno-req-run`/`noreqrun`, `-fno-altcls-factor`/
`noaltclsfactor`, `-fno-lit-run`/`nolitrun`, appended AFTER `noreqbyte`
so no existing `testee_id`'s parts move). Catalogue **3.12**
(`[[pin_order]]` append). No store/reports write, no timing of any kind
— the measurement window is the manager's (I-113's own instruction).

## Re-pin at 751b9c6d (abi 37 -> 39) — 2026-09-27, lane b104repin, inbox I-112

**TWO abi steps, no new stamp, no new axis, no new registry row.** Pin
`751b9c6d` = pcrec main HEAD at fetch time (`d911def7` is the merge; the
one later commit, `751b9c6d`, is a docs/plan-only commit -- `751b9c6d`
IS `d911def7`'s code, confirmed: `git diff --stat d911def7 751b9c6d`
touches only `docs/dev/plan.md`), against `02902356` (abi 37) as BEFORE.
`git log 02902356..751b9c6d` is 47 commits; two of them bump
`PCREC_ARTIFACT_ABI`:

- **37 -> 38 is [OPT-REQRUN-ENC]** (merge `43039d4e`, stage 2 --
  stage 1 was the D77 census that measured candidate R identical to
  candidate S on the whole real population and ruled R the cheaper
  build): `src/opt/reqbyte.c`'s `rn_scan_index` -- the function that
  picks WHICH member of a necessary literal RUN the emitted memchr
  tests -- had its `!bytekey` fallback (the pick used under every
  encoding `req_byte`'s own byte-frequency prior is NOT keyed to; today
  that means `-e utf8` alone) change from `return 0` (leftmost) to
  `return r->n - 1` (rightmost), matching `rb_pick`'s own `!bytekey`
  fallback (the single-BYTE pick) exactly -- "one mechanism, two call
  sites, general-mechanism rule" (the source comment). WHY: a `-e utf8`
  run is a run of complete lowered UTF-8 code-unit sequences, so its
  LEFTMOST byte is a UTF-8 LEAD BYTE whenever the run opens
  mid-character -- shared by every character in that script block, so
  the emitted memchr stopped on nearly every byte of a non-Latin
  subject instead of the rare one the literal needs (pcrec's own
  measurement: the run path fires on 12.0%/28.3% of the corpus/bench
  under `-e utf8`, and the OLD leftmost pick was a lead byte on
  12.0%/20.7% of those). The rightmost member is never this defect on a
  REAL run (a run's last byte is a lead byte only if the run is
  truncated mid-character, which pcrec's D77 census found in ZERO of
  912 real `-e utf8` runs). NO new stamp, no new declaration, no
  `rx_info` layout move -- the bump moves the emitted memchr/memcmp
  TARGET BYTE and the `RX_REQ_RUN` stamp's `@offset` VALUE on `-e utf8`
  artifacts whose run's leftmost member is not already its rightmost
  (236/1,167 bench, 763/10,818 corpus artifact-configs, pcrec's own
  count). **BYTE encoding is untouched by construction**: `!bytekey`
  gates the whole candidate difference, and `-e byte` is `bytekey=true`
  on every pattern this bench compiles outside `bench/utf8`.
- **38 -> 39 is the K68 fix** (merge `d911def7`; K68 was FILED by this
  project's OWN re-pin work, `docs/dev/known_issues.md` on pcrec's
  side, inbox I-111 fact 4/lane b101repin's own bit30 finding): the
  three `[OPTLOOP.1]` batch-1 whole-window pre-check deny bits --
  `PCREC_NO_VM_ANCHOR_BOUND` (28) / `PCREC_NO_END_WINDOW` (29) /
  `PCREC_NO_REQ_BYTE` (30) -- shipped OUTSIDE `emit_info_def`'s
  `strategy_denials` mask from `[OPTLOOP.1.impl]` BATCH 1 (pin
  8d716693) through `02902356`, moving five bytes of `rx_info.flags` on
  EVERY artifact including ones the flag cannot act on -- the identical
  defect the `-fno-prefilter-collapse` comment already measured on bit
  19. All three are ANSWER-IDENTITY-PRESERVING (their own `lib/pcrec.h`
  comments say so: the removed attempts/window/check are ones that
  would have run and failed), so they now join the mask for the mask's
  own reason. A REFLECTION-SURFACE FIX: no struct offset moves, no
  `rx_info` member is added or changed, no emitted PROGRAM byte moves
  and no answer moves on any artifact.

**`struct rx_info` is BYTE-IDENTICAL to 02902356's** (diffed field for
field on a plain `abc` witness, both binaries): **the shim floor STAYS
16**. Neither step touches a struct member; K68 is a bitmask
computation over an existing field, and [OPT-REQRUN-ENC] moves an
emitted VALUE, not a declaration.

**Registries: ALL FOUR BYTE-IDENTICAL below their source headers**
(re-archived from the 751b9c6d binary and diffed line for line against
the 02902356 archives) -- `list_axes.tsv` 91/32, `list_definitions.tsv`
50, `list_limits.tsv` 62, `list_schema.tsv` 78. Neither abi step adds,
removes or reworks an axis, a definition, a limit or a schema row --
structural confirmation that [OPT-REQRUN-ENC] is a selection-VALUE
change with no new candidate, and K68 is a mask fix with no new flag.

**Stamps by value: I-112's seven `-e utf8` `pcrec-auto` predictions,
confirmed exactly** (`tools/selfcheck.py`'s `check_b104_reqrunenc_
rightmost`, from the actual `bench/utf8` lit-* pattern texts): é@ ->
`req_byte 64` / `req_run c3a940@2`; @é -> `169` / `40c3a9@2`; `user@例え.jp`
-> `136` / `7240e4be8be38188@7`; Москва -> `176` / `d181d0bad0b2d0b0@7`;
日本語 -> `158` / `97a5e69cace8aa9e@7`; café -> `169` / `636166c3a9@4`;
Straße -> `101` / `53747261c39f65@6`. At 02902356 these read the lead
bytes 195/208/230 or `u` (the letter's own `!bytekey` leftmost-fallback
pick). **[OPT-LITSCAN] F3, NOT YET FIXED**: `dfa_prefilter` on the same
seven records `memchr` on four (é@, @é, Москва, 日本語 -- a plain,
un-offset scan) and `offset-set` on three (`user@例え.jp`, café, Straße
-- an offset-pinned scan); on EVERY one the value is still the
literal's UTF-8 LEAD byte, unmoved by the run's own rightmost pick --
the DFA candidate-start scan is a SEPARATE mechanism from the
whole-window pre-check this abi step touched, and it still scans the
common lead byte on non-Latin script text (pcrec's own finding, filed
2026-09-27, not yet fixed). Recorded by value, not asserted to a fixed
number: a fix would move it, and this check's job is to prove the
pre-check moved, not to grade the residual gap.

**K68 by value** (`check_b104_k68_flags_mask`, the `router-prefix-order`
repro `/user|/users` pcrec's own fix commit used): `.flags = 0ULL` on
the default arm AND on all three denied arms
(`-fno-vm-anchor-bound`/`-fno-end-window`/`-fno-req-byte`) -- where at
02902356 they read `1073741824`/... in turn (bit 30/29/28 set, in
turn). The `pcrec-auto-noreqbyte` twin's own adapter comment (the
[B101] entry above) is updated: the twin is now a pure `.flags`-
identical pair on every artifact with no necessary byte, closing the
one-constant residue [B101] measured.

**The compile-only census, over the SAME two populations
`probe_b101_census.py` used** (`docs/dev/measurements/probe_b104_
census.py`, two pins only -- no intermediate scratch build needed,
since neither abi step is attributable to more than one merge each and
I-112 predicts zero movement outright): I-111's bench_pop (650
artifact-configs, byte encoding, all six sets) + capability@0.1's three
configs x 64 x 2 forms (384) = 1,034 rows, v2 program identity.
**964 identical / 70 refused-both (= b101's own 59+11) / 0 changed / 0
refusal-mover** -- CONFIRMS I-112's own predicted answer ("0 changes
anywhere") on the byte-encoding population: `docs/dev/measurements/
2026-09-27-b104-census.txt`.

Catalogue **3.11** (`[[pin_order]]` append). Twenty-one pinned configs,
unchanged -- no new deny testee (neither step ships a CLI flag pcrec-
bench denies against; K68 has no flag of its own, and [OPT-REQRUN-ENC]
rides the existing `-e utf8` configs).

## Re-pin at 02902356 (abi 33 -> 37) — 2026-09-26, lane b101repin, inbox I-111

**FOUR abi steps in three codegen merges**, against `ce658cb7` (abi 33) as
BEFORE; `git log ce658cb7..02902356` is 135 commits, and the three merges
I-111 names are the only ones that bump `PCREC_ARTIFACT_ABI`:
`27a63314` (K65 fix (a) 33 -> 34 + K66 34 -> 35: on a VM route with NO DFA
scan in front -- `!pcrec_artifact_has_dfa_scan` -- the pre-check also
tests every OTHER member of the necessary set, an `rq_set[]` memchr block,
and compares a run longer than its 8-byte window WHOLE; no stamp moves),
`0bb87eda` ([OPT-LITSCAN] S1 steps 1-5, 35 -> 36: G1 widened to every
`<prefix>_ofsskip` prefilter, `RX_REQ_WHY` emitted -> `dominated` and the
run pre-check ELIDED wherever the prefilter verifies the run; two new
`RX_DFA_PREFILTER` values `run-pinned` / `run-pinned-bounded` -- the
necessary run pinned at a fixed offset from every match's start, verified
as one memcmp per candidate, `rx_info.prefilter` mirrors them -- ranked
ahead of the other seven; axis bit 32 `-fno-run-prefilter`, masked out of
`rx_info.flags`; the cx->opt->flags word widened to 64 bits), `42ee828f`
(S1 step 6, 36 -> 37: the run pre-check's inline loop becomes a
file-scope `static inline size_t rx_reqrun` / `rx_reqrun_whole` block and a
one-line call). `42ee828f..02902356` touches no `src/` file. Two non-merge
`src/` changes ride the range and move NO artifact: a comment in
`definitions.c`, and pcrec's [FINDINGS] B0 `.rxt` schema rows
(`rxt_schema.def` / `rxt_source.c`, merge 54bb1159) -- the latter IS the
`list_schema.tsv` delta below, not an abi step.

**The shim floor STAYS 16.** `struct rx_info` diffed on an `abc` witness at
both pins: byte-identical. No new stamp, so nothing new to read; the
adapter change is `dfa_prefilter`'s value set (+ the two run-pinned
values) and `OFFSET_SET_VALUES` (the `_OFFSETS` iff now spans four values;
a run-pinned stamp lists the run's own offsets individually and its scan
may be offset 0: `abc` -> `"0,1*,2"`, router `/user` -> `"0*,1,2,3,4"`).

**Registries.** `list_axes.tsv` 89 -> 91 rows / 32 axes (the two
run-pinned rows at orders 1-2 of `prefilter`, the registry's first
`|`-joined deny: `PCREC_NO_OFFSET_SKIP|PCREC_NO_RUN_PREFILTER`, `16|32`,
`-fno-offset-skip|-fno-run-prefilter` -- `check_deny_flag_controls` now
splits on `|` and takes an optional eighth element naming the spelling);
`list_definitions.tsv` 50 and `list_limits.tsv` 62 BYTE-IDENTICAL;
`list_schema.tsv` 73 -> 78 (+6 / -1 / 5 re-worded: [FINDINGS] B0's
`analysis` bundle, `data encoding`/`serves`, the provenance conjuncts --
not in I-111's text, no reader here). `--list-syntax` is byte-identical
to ce658cb7's; the syntax seed's two pre-existing deltas (`\p{L}` built,
`${name}`) are unchanged and still un-re-seeded.

**Stamps by value.** `check_mechanism_stamps`: I-111's movers as ledger
rows -- github-pat `run-pinned-bounded` / `0,3,4,5,6*,7,8,9,10` /
`dominated`, uuid-grok `offset-set` / `dominated` (only the byte check
elided), router-prefix-order `run-pinned` / `0*,1,2,3,4` / `dominated`,
and the K65/step-6 VM-route rows (tag-pair-match, dup-param-detect,
nested-comment-rec, `emitted` unmoved). `check_deny_flag_controls`: the
two new run-pinned rows on `abc` (`-fno-run-prefilter` -> `offset-set`
`0,1*`; `-fno-offset-skip` -> `memchr`; both arms `req_why` back to
`emitted`).

**Size books MEASURED per witness at all five builds, no flat term**
(docs/dev/measurements/2026-09-26-b101-sizes.txt; no stamp line is added
and the abi digit keeps its width): K65's `rq_set[]` block +245 / +244
(242 B + the member's digits: `x[ac]y`, `` x[@`]y ``, email-owasp,
tag-pair-match, tag-depth3-bound, dup-param-detect); step 6 -18 (scan member at
run index 0) / -41 (index 1, winpath-near-miss); S1BUILD -543 (`abc`),
-489 (github-pat), -131 (uuid-grok), -184 (router); every other asserted
witness 0. Constants `B101_*` in tools/selfcheck.py.

**The census** (probe_b101_census.py, compile-only, the three
intermediates as scratch builds under `/var/tmp/b101scratch`): I-111's
bench half reproduced DIGIT FOR DIGIT -- 650 = 403 identical / 59
refused-both / 10 K65K66 / 6 K65K66+S1STEP6 / 110 S1BUILD / 62 S1STEP6,
ZERO refusal movers, no S1BUILD combined with another cause -- under BOTH
pcrec's raw-`.c` rule and our v2 `program_sha256` (they agree on every
row). NOTE the population: pcrec's `bench_pop` is ALL 325 `bench/*/
patterns/*.rx` (every set), not capability alone. capability@0.1 under
our three compiled configs x 2 forms: 277 identical / 11 refused /
24 / 14 / 32 / 26.

**The `-fno-req-byte` twin: `pcrec-auto-noreqbyte`** (the [B37]/[B39]
precedent; see the table above and configs.toml). Pre-window facts on
I-111's twelve cells: docs/dev/measurements/2026-09-26-b101-twin-stamps.txt
and the lane report. The denial is NOT a pure pre-check twin where the
default carries S1's run-pinned prefilter (github-pat, router-prefix-order:
the prefilter falls back to the pre-S1 form), and `rx_info.flags` reads
1073741824 on every denied artifact (bit 30 is not in pcrec's
strategy_denials mask; `-fno-req-run`'s bit 31 is).

## Re-pin at ce658cb7 (abi 31 -> 33) — 2026-09-25, lane b90repin, inbox I-108

**TWO abi steps, not the one I-108 describes.** Pin `ce658cb7` = the merge
`Merge branch 'lane/k64fix': K64 fix A + abi 33`, against `6ef76820`
(abi 31) as BEFORE. `git log 6ef76820..ce658cb7` is 122 commits; two of
them bump `PCREC_ARTIFACT_ABI`:

- **31 -> 32 is [VAR]** (pcrec D121, the "MVP pattern half", commit
  68422ba1; NOT in I-108's text): module `vars`, `${name}` caller
  variables whose bytes the caller supplies per call (docs/spec/vars.md).
  On EVERY artifact of both engines: an `rx_var` typedef and TWO appended
  `rx_ctx` members (`vars`, `nvars`) in the shared `PCREC_RX_ABI_H` block,
  `#define PCREC_ERR_UNSET_VAR (-8)`, TWO appended `struct rx_info`
  members (`vars`, `nvars`, the variable-NAME table) and their two
  initializer lines (`.vars = NULL,` `.nvars = 0,`). **`--features all`
  (every config here) now INCLUDES `vars`**, so the byte pair `${` in a
  pattern is a variable reference -- VM-only, and a var-bearing
  artifact's `<prefix>_search` gains a trailing `vars, nvars` pair the
  shim does not pass (it would fail to BUILD, loudly). MEASURED: no
  bench pattern contains `${` (249 patterns, six sets --
  `check_vars_surface`). The [VAR] step also GENERALISED the
  backreference compare: `rx_bref_match(s, n, ref_start, ref_end, at)`
  became `rx_span_match(s, n, ref_ptr, reflen, at)` -- one encoding-seam
  entry pair shared by backreferences and variables (D121 addendum) --
  so **every backreference artifact's PROGRAM text changed**, on every
  config (measured below).
- **32 -> 33 is K64 fix A** (commit 1e6a90b0 + 7172f7f4): `[OPT-
  PRECHECK-ADMIT]`'s G2 VM arm (`req_route_one_attempt`) now declines the
  necessary-byte pre-check only when the one attempt is LINEAR -- an
  EXACT-language hybrid in front, or a frameless program (a new
  `Job.vm_frameless`). No stamp, declaration or layout change; it moves
  `RX_REQ_WHY` `one-attempt` -> `emitted` and restores the pre-check's
  code on framed, unguarded, anchored forced-VM one-attempt artifacts.

**`struct rx_info` GREW (two appended members), and the shim floor STAYS
16.** The shim reads neither new member (no consumer needs the names
table: no bench artifact carries a variable), and appending moves no
existing offset, so the abi-16 fields the floor protects are where they
were; both abi-sabotage arms of `check_abi_floor_refusal` pass
unchanged. The ONE shim edit: both `rx_ctx` builders (`pb_match_caps`,
`pb_match_caps_in`) now zero `ctx.vars` / `ctx.nvars` under `#ifdef
PCREC_ERR_UNSET_VAR` (the same abi-32 event, in the same block) -- the
stack struct would otherwise carry an indeterminate pointer. A var-free
artifact never reads `ctx->vars` (MEASURED), so this is hygiene, not a
behaviour change.

**Registries** (all four re-archived, every delta explained):
`list_axes.tsv` 89/32 BYTE-IDENTICAL ([VAR] is a module, K64 a
predicate narrowing; neither is an axis); `list_definitions.tsv` 50
BYTE-IDENTICAL (the fourteenth pin running); `list_limits.tsv` 60 -> 62
(`PCREC_MAX_VAR_NAME_LEN` 64 identifier cap, `PCREC_MAX_VAR_NEST_DEPTH`
8 compile budget -- both [VAR]'s, limits.md §3.6); `list_schema.tsv` 71
-> 73 (`block var` qualified-line + `block var-unset` token -- [VAR]'s
`.rxt` production; pcrec's own `# schema-rows:` 67 -> 69).

**Stamps BY VALUE.** No new stamp at either step; the new MACROS are
`PCREC_ERR_UNSET_VAR` (every artifact) and, on a var-bearing artifact
only, `RX_NVARS` / `RX_VAR_<NAME>` -- `check_vars_surface` asserts the
first present and the second absent on a plain witness, and `a${x}b`
refused naming module `vars` without the feature and compiling with
`RX_NVARS 1` under `--features all`. K64 fix A, the SIX forced-VM
one-attempt framed artifacts of capability@0.1 (pcrec's own K64
population: `email-nested-plus`, `ipv4-near-miss`,
`wild-datetime-moment-iso8601`, `wild-validator-email-owasp`,
`wild-validator-ipv4-owasp`, `winpath-near-miss`) are LEDGER rows under
`pcrec-vm`: `req_why "emitted"` (was `one-attempt`), `vm_frameless 0`,
`prefilter none`, `vm_program_bytes` UNMOVED; with fix A's TWO arms as
controls that keep `one-attempt`: `email-nested-plus` under `auto` (an
EXACT hybrid, framed) and `uuid-near-miss` forced-VM (frameless).

**Size books, MEASURED per witness** (the comment-excluded port, `.c` +
`.h`, both pins' own binaries): every artifact +1001 B from abi 32
(`B90_VAR_ABI_BLOCK`: `.c` +39 = the two initializer lines 34 + `,vars`
in `PCREC_FEATURE_MODULES` 5; `.h` +962 = the typedef, the four struct
members, the error code) -- the same with and without `-fcomments`
(the new lines are code lines with trailing comments; pcrec's own ritual
number, +34, is the `.c` alone at DEFAULT features). The 30 pre-existing
size expectations each gained exactly that term; the six K64 movers are
+1150 (five BYTE pre-checks: 1001 + `B90_K64_BYTE_CHECK` 153 - 4, the
stamp token 33 -> 29 B) and +1578 (the one RUN pre-check, winpath:
1001 + `B90_K64_RUN_CHECK` 581 - 4).

**The census** (compile-only, capability@0.1 x {auto-caps, auto-nocaps,
vm-caps} x 64 x 2 forms, both pins; docs/dev/lanes/b90repin_report.md):
REQ_WHY at 6ef76820 reproduces [B84]'s figures exactly (79/67/27/14,
plain form), and at ce658cb7 reads `none` 79, `emitted` 73,
`one-attempt` 21, `dominated` 14 -- exactly the six vm-caps movers,
nothing on either auto config. PROGRAM identity (normalization v2, the
[B88] field's own): 325 identical / 48 changed / 11 refused-both of 384;
the 48 are the 12 K64 rows (6 x 2 forms, vm-caps) and 36 BACKREFERENCE
rows -- `doubled-word`, `dup-param-detect`, `phone-palindrome-6`,
`quoted-delim-match`, `tag-pair-match`, `tag-depth3-bound`, on ALL three
configs, both forms -- the [VAR] seam generalisation above. **I-108's
"auto configs program-identical to 6ef76820 on the bench patterns" does
NOT hold against 6ef76820** for those six backreference patterns (pcrec
counted fix A's movers against its own abi-32 baseline, where the seam
change had already landed); it DOES hold for every non-backreference
auto artifact. Under the v1 (pair) normalization EVERY artifact reads
`changed` at this pair (the abi-32 block), which is why [B88]'s v2 exists.

**[B88] rides this re-pin**: every compile row now carries
`engine_metadata.program_sha256` (declaration type `sha256`, record
schema v1.7) -- `tools/program_identity.py`'s `program_sha256_of_files()`
imported, never re-implemented; `check_program_sha256` proves the field
equals the census's own v2 hash of a WITHOUT-`-fcomments` emission on
three artifact kinds at this pin.

Catalogue 3.8 (`[[pin_order]]` append). Twenty pinned configs,
unchanged -- no new deny testee (neither step ships a flag or an axis
bit).

## Re-pin at 6ef76820 (abi 30 -> 31) — 2026-09-23, lane b84repin, inbox I-102

**[OPT-PRECHECK-ADMIT], exactly as I-102 characterised it.** Pin
`6ef76820` = the merge `Merge branch 'lane/admitimpl'`, against `b1885a83`
(abi 30) as BEFORE (`b1885a83` was O-49's own AFTER, so this asks whether
the fix recovers what O-49 measured, not a fresh baseline). CONFIRMED:
`git diff --stat 6ef76820 origin/main -- src cli lib` is empty -- the
`repin3` docs/tests-only commit that follows on `main` (the recursion-
identity (B) pin, same shape as `repin2`'s abi-30 row) touches only
`docs/dev/` and one test script, so the compiler built here is `6ef76820`
regardless of where `main`'s tip sat at fetch time.

**`struct rx_info` is byte-identical field for field** between `b1885a83`
and `6ef76820` (diffed on a plain `abc` witness): the shim floor STAYS 16.
Neither of admitimpl's two rules (`req_route_one_attempt`,
`req_byte_dominated_by`) touches a struct member -- the fix is an
emit-time PREDICATE with four readers (whether to emit the pre-check's
text, what to say in the new stamp, and `pcrec_emit_prologue`'s
`#include <string.h>` decision), not a new field.

**The new stamp**, on the same "every"/no-rx_info-mirror terms as
`req_byte`/`end_window`/`req_run`: `<PREFIX>_REQ_WHY`, a CLOSED
four-token set -- `none` (holds IFF `req_byte` itself reads `"none"` --
pcrec's own cross-check: "found nothing" and "never ran" are one state
under `-fno-req-byte`), `emitted` (the ordinary case), `one-attempt`
(declined on a fully-anchored, single-attempt machine -- the DFA's own
`dfa_interior_dead` or the VM's `start_anchor != none`: with nothing
between attempts to skip, the whole-window pre-check would only ever
confirm what the single attempt is about to prove anyway), `dominated`
(declined because a candidate-start scan already running ahead of the
DFA route scans the SAME byte no more densely -- identity first, then
[OPT-FREQPICK]'s byte-frequency-prior comparison under plain-byte
encoding -- the ONE-BYTE form only: a necessary RUN is never dominated by
a plain byte scan, since the run dismisses strictly more). `pb_req_why()`
mirrors `pb_req_run()`'s shape in `shim.c`; `driver.c` prints it beside
`req_byte`/`end_window`/`req_run` in the same "every"-scope block;
`STAMP_SCOPE["req_why"] = ("every", 31)`; **NOT an axis** -- no flag, no
bit (pcrec's own `docs/spec/tuning.md` §2.29: "the admission as its own
subsection, explicitly NOT an axis") -- confirmed by the registry
diff below, and `_check_agreement`'s new rule 12 asserts the `none` iff
against `req_byte` on every artifact.

**All four tokens confirmed BY VALUE** on hand-chosen witnesses (`STAMP_
CASES`): `foo[0-9]+bar` (pure DFA, unanchored, the pre-check's byte 'b'
!= the DFA prefilter's own scan byte 'f') = `emitted`; `^foo[0-9]+bar`
(the anchored attempt DFA, `dfa_interior_dead`) = `one-attempt`;
`a(b|c)+d` under `auto` (VM hybrid) and under `--engine=vm` (non-hybrid
VM) = `emitted` both; `[^\x00-\xff]` (provably-empty) = `none` (the
`req_byte "none"` cross-check); and a NEW kind, `\[` (a single-byte
literal whose candidate-start scan and pre-check would scan the
IDENTICAL byte 91 -- G1's identity case, admitimpl's own §0 F2: "today
G1 fires only under identity") = `dominated`, MEASURED as exactly one
`memchr(…, 91, …)` in the emitted C, not two.

**I-102's own four named acceptance cells confirmed BY VALUE**, from
`bench/capability`'s own pattern texts: `wild-validator-email-owasp`
(one-attempt, anchored on `^`, byte '@' = 64), `winpath-near-miss` /
`email-nested-plus` (one-attempt), `wild-codegrammar-json-array-begin`
(`\[` again -- dominated, one pass not two),
`uuid-near-miss` / `ipv4-near-miss` (one-attempt -- the batch-1
recovery I-102 (d) named), `nested-comment-rec` (emitted, byte `*` = 42,
run `*/`@0 both KEPT -- exactly the no-move control's own description),
`wild-secrets-github-pat` (emitted, both `auto` and forced `--engine=vm`
-- the no-move control (g)), `router-prefix-order` / `keyword-prefix-order`
(emitted, unchanged -- the negative controls (h): no recovery here, as
predicted, since the fix's one-byte scoping does not reach the run-form
dominance defect I-103 measures separately).

**THE REQ_WHY CENSUS (I-102's own ask), the FOURTH independent
derivation.** Over `bench/capability`'s 62 compiling patterns (2 refuse:
`negation-scope-lookbehind-var` on all three configs,
`wild-datetime-datefinder-alternation` on two of three -- it compiles
under `auto-nocaps`), counted by ARTIFACT-CONFIG across the THREE
distinct compiled artifacts (`auto-caps` = `pcrec-auto`, `auto-nocaps` =
`pcrec-nocaps`, `vm-caps` = `pcrec-vm` -- `vm-in-caps` is compile-
identical to `vm-caps`, same argv, so it is not double-counted, the same
convention the reading's own figures use): **`none` 79/27, `emitted`
67/27, `one-attempt` 27/9, `dominated` 14/7 -- 187 artifact-configs, 5
refusals -- EXACT AGREEMENT** with the reading's own cited figures and
with `admitimpl_report.md`'s own corpus-wide census shape (its `--features
all` axis: 294 one-attempt + 806 dominated of 1,100 movers, 0 refused).
Ten patterns move between auto and forced-VM readings (`codegrammar-flat`/
`-xflag`, `floor-byte`, `mojibake-curly-quote`, and the four
`wild-codegrammar-json-*` members, all `dominated` under `auto` and
`emitted` under forced `--engine=vm` -- G1's dominance test is read
against the DFA route's OWN candidate-start scan, so a forced-VM artifact
with no DFA scan at all has nothing to be dominated BY).

**Registries re-archived and diffed against the pin's own live output:
ALL FOUR BYTE-IDENTICAL below their source headers** -- `list_axes.tsv`
89/32 rows unchanged (no new axis, confirming the "not an axis" claim
structurally rather than by assertion), `list_definitions.tsv` 50 rows
(the thirteenth pin running), `list_limits.tsv` 60 rows, `list_schema.tsv`
71 rows. Nothing unexplained.

**Size books: a MIXED movement, exactly as the brief predicted** -- the
fix REMOVES emitted pre-checks on `one-attempt`/`dominated` artifacts
(a real code shrink, not measured here since no committed record moves
across this re-pin) and ADDS one `#define <PREFIX>_REQ_WHY "<token>"`
stamp line on EVERY artifact, whose OWN byte cost depends on the token's
length: MEASURED directly (`#define RX_REQ_WHY "<token>"\n`) as `none`
+26 B (coincidentally the SAME length as `B80_STAMP_LINE`'s own "none"
case -- `RX_REQ_RUN` and `RX_REQ_WHY` are the same length), `emitted`
+29 B, `dominated` +31 B, `one-attempt` +33 B -- a new
`B84_STAMP_LINE_*` constant family, added alongside the existing flat
terms (never in place of them) on every `emit_bytes`/`emit_code_bytes`
assertion this pin's build moved: five `STAMP_CASES` witnesses, three
`bounded` and nine `altwide` `LEDGER_STAMP_CASES` rows (two of which,
`altwide pfx3-256` and `altwide floor`, are `emitted` rather than `none`
-- MEASURED against the pin's own binary in every case, never guessed
from the size delta alone, though the two agreed everywhere cross-
checked), and all three affected `DENY_CONTROLS` rows (`dfa_scan_edge`,
`dfa_start`, `vm_alt_islands` -- `none` on both arms of each).

**No new deny testee.** [OPT-PRECHECK-ADMIT] ships with no CLI flag and
no axis bit at all (confirmed by the byte-identical registry diff above),
so there is nothing to build a `-noreqwhy`-shaped deny axis against --
the same reasoning [B80] gave for [OPT-REQPOS] not getting one: no
acceptance review is open on this fix the way [OPT-5]/[ENG-ISL]/
[FORM-CHAR] each had one.

**Verified green standalone before the full `make check` run**:
`check_mechanism_stamps` 115/0, `check_deny_flag_controls` 15/0,
`check_cc_axis` + `check_cap_axis` + `check_noedge_axis` 41/0,
`check_emit_size_port` + `check_cflags_axis` +
`check_opt42_preempts_collapse_policy` 19/0. Catalogue **3.6**
(`[[pin_order]]` append, changelog comment included in the same commit).
Sixteen pinned configs, unchanged.

## Re-pin at b1885a83 (abi 29 -> 30) — 2026-09-23, lane b80repin, inbox I-95

**[OPTLOOP] cycle 2 batch 2, exactly as I-95 characterised it.** Pin
`b1885a83` = the merge `8e4e9c6c` + the (B) re-pin + a report;
everything after it on `origin/main` at fetch time was docs/tests-only
(CONFIRMED: `git diff --stat b1885a83 origin/main` touches only
`docs/dev/` files). Two optimizations land in one abi step:
[OPT-FREQPICK] (the emitted necessary BYTE is now the argmin of pcrec's
shipped byte-frequency prior over the necessary set, rightmost
tiebreak — byte encoding only, no new stamp) and [OPT-REQPOS] tier 2b
(the necessary literal RUN, 2-8 bytes, one memchr for the run's rarest
member plus one constant-length memcmp — `RX_REQ_RUN`, deny
`-fno-req-run` bit 31; where a run ships, `RX_REQ_BYTE` reports the
run's own scanned member, never the plain rightmost-byte pick). `struct
rx_info` is byte-identical field for field between abi 29 and 30
(diffed on a plain `abc` witness): the shim floor STAYS 16 -- neither
optimization touches a struct member.

**The new stamp**, on the same "every"/no-rx_info-mirror terms as
`req_byte`/`end_window`: `RX_REQ_RUN`, hex bytes of the run plus `@`
plus the scanned member's index (`"6875625f7061745f@3"` for
`wild-secrets-github-pat`'s "hub_pat_" run, scanned at its own index 3
-- CONFIRMED byte for byte against I-95's own prediction), or `"none"`
when no run of 2+ bytes is necessary. `pb_req_run()` mirrors
`pb_req_byte()`'s shape in `shim.c`; `driver.c` prints it beside
`req_byte`/`end_window` in the same "every"-scope block;
`STAMP_SCOPE["req_run"] = ("every", 30)`; no `REGISTRY_STAMP_PAIRS`
entry (a variable value, the `dfa_prefilter_offsets`/`req_byte` shape).

**A SEPARATE finding, the same shape as [B74]'s own: [OPT-FREQPICK]
moves `req_byte`'s VALUE on any pattern with a 2+-byte necessary run**,
which is NOT limited to new corpus patterns -- five of this project's
own pre-existing `STAMP_CASES` witnesses moved (`foo[0-9]+bar` /
`^foo[0-9]+bar`: 114 ('r') -> 98 ('b'), the run "bar"@0; `^foo` /
`\Gfoo` / `foo\z`: 111 ('o') -> 102 ('f'), the run "foo"@0) and one
`LEDGER_STAMP_CASES` witness (`altwide/pfx3-256` under `--engine=vm`:
120 ('x') -> 113 ('q'), the run "qux"@0 -- MEASURED +423 B over the
pre-[B80] total, the run's memchr+memcmp loop replacing the single-byte
guard; `vm_program_bytes` UNCHANGED at 244735, confirming the guard
lives in the shared search prologue rather than the VM program region
`req_byte`/`end_window` already sit outside of). Every other witness in
this file's corpus reads `req_run "none"` and moves by exactly
`B80_STAMP_LINE = 26` (`#define RX_REQ_RUN "none"`, flat, both
engines) -- MEASURED on 14 witnesses spanning bounded, altwide, the
hand-chosen kinds and every `DENY_CONTROLS` row, added ALONGSIDE
`B74_STAMP_LINES_DFA`/`_VM` (additive, one term per re-pin, never a
replacement).

**Two new `DENY_CONTROLS` rows.** `-fno-req-byte` now denies `req_run`
WITH it in the same flag (pcrec's own doc comment: "there is no run
check without a byte") -- MEASURED both go to `"none"` together on
`foo[0-9]+bar`. `-fno-req-run` (bit 31) is a FOURTH new deny flag,
ISOLATING the run from the byte: MEASURED the run alone goes to
`"none"` while `req_byte` stays at `"98"` -- the plain byte check still
fires independently on the run's own scan member (the bottom-up walk's
own argmin pick, not merely "the run's leftover").

**Registries re-archived and diffed against the pin's own live
output**: `list_axes.tsv` **87/31 -> 89/32** -- two rows, one new axis
(`req-run`, order 1 `run` / order 2 `none`), exactly I-95's own
description; every other row byte-identical. `list_definitions.tsv`
**50 rows, byte-identical** -- the twelfth pin running. `list_limits.tsv`
**58 -> 60** -- `PCREC_MAX_REQ_RUN_EMIT` (8 bytes, the longest run the
emitted memcmp compares) and `PCREC_MAX_REQ_RUN_SCAN` (32 bytes, the
analysis's own truncation budget), both [OPT-REQPOS] tier 2b's.
`list_schema.tsv` **71 rows, byte-identical** -- neither optimization
touches the `.rxt` grammar. `check_mechanism_stamps` 114/114,
`check_deny_flag_controls` 15/15 (all four checked standalone before
the full `make check` run). Catalogue **3.4** (`[[pin_order]]` append).
Sixteen pinned configs, unchanged -- no new testee: this project asked
for no separate `-noreqrun` deny axis, unlike `-noedge`/`-noisland`/
`-noclsfold`, because [OPT-REQPOS] is not itself under acceptance
review the way [OPT-5]/[ENG-ISL]/[FORM-CHAR] were.

**The corpus census I-95 (a) asked for**, over `bench/capability`'s 64
patterns (62 compile; two refuse for unrelated reasons --
`negation-scope-lookbehind-var`, `wild-datetime-datefinder-alternation`):
**14 of 62 stamp a run.** Length distribution: 8 patterns at 2 bytes,
3 at 3 bytes, 1 at 4 bytes, 1 at 5 bytes, 1 at 8 bytes (the
`wild-secrets-github-pat` witness, truncated from its 11-byte literal
to the 8-byte cap). Two pairs share an identical run by construction:
`tag-depth3-bound`/`tag-pair-match` both stamp `"</"@0`
(`3c2f@0`), `nested-comment-rec`/`wild-waf-crs-942500-comment-obfuscation`
both stamp `"*/"@0` (`2a2f@0`). Separately, **14 of 64 patterns move
their `req_byte` VALUE** between 8d716693 and b1885a83 -- the union of
"stamps a run" and "byte moved" is **18 patterns**, four in each
non-overlapping wedge (`keyword-prefix-order`,
`wild-secrets-github-pat`, `wild-secrets-slack-webhook-url`,
`winpath-near-miss` stamp a run whose scan byte happens to equal the
old rightmost pick, so `req_byte` itself does not move; `codegrammar-flat`,
`codegrammar-xflag`, `dup-param-detect`, `wild-validator-email-owasp`
move `req_byte` under pure [OPT-FREQPICK] with no run at all) and ten
in both (the three named witnesses plus `file-ext-order`,
`wild-semdiv-altorder-foo-foobar-rustregex`,
`wild-semdiv-dollar-trailing-newline-pcre2`). **All three of I-95's
named expectations confirmed by value**: `wild-secrets-github-pat`
stamps `RX_REQ_RUN "6875625f7061745f@3"` (hex-decodes to "hub_pat_",
scan index 3, scan byte 95 = `_`) with `RX_REQ_BYTE "95"`;
`logparse-atomic` stamps `RX_REQ_BYTE "58"` (`:`) -- and additionally a
2-byte run, `"3a20@0"` (": ", not asked for but present);
`router-prefix-order` moves from `RX_REQ_BYTE "114"` to **`"47"`**
(`/`), with a 5-byte run `"2f75736572@0"` ("/user"@0).

## Re-pin at 8d716693 (abi 27 -> 29) — 2026-09-22, lane b74repin, inbox I-87

**Two abi steps absorbed, not one.** I-87 characterised the jump as
abi 28→29 ([OPTLOOP.1] batch 1); pcrec main also crossed 27→28
UNANNOUNCED in the same 300+-commit range (pcrec's own REL-1.4:
`PCREC_VERSION` / `--version`, an abi stamp with no new `rx_info` field
this shim reads). `struct rx_info` is byte-identical field for field
between 25b1984f and 8d716693 (diffed on a plain `abc` witness): the
shim floor STAYS 16.

**A MAJOR finding orthogonal to I-87's own ask: pcrec's whole REL-1
release milestone landed in the same range (D115/D116/D118,
`v0.1.0-beta` tagged), and D118 RESHAPED THE CLI.** Positional operands
are now INPUT FILES; the literal pattern moves behind `--pattern`;
`--source FILE` is retired for a bare `FILE.rxt` operand (`docs/dev/
decisions.md` D118, pcrec `docs/spec/cli.md`). The OLD shape this
adapter's phase-1 compile call used —
`pcrec -p rx <flags> -o art.c -- 'PATTERN'` — is REFUSED outright by the
new CLI ("pcrec: PATTERN: not an existing file; a literal pattern is
given with --pattern"), because a bare positional after `--` is now a
FILE operand candidate, never a pattern. Six more direct pcrec
invocations in `tools/selfcheck.py` used the same old shape. **Fixed**:
every one of the seven call sites now spells `["-o", art, "--pattern",
pattern]` — `--pattern` takes the very next argv token unconditionally
(no `--` separator needed, confirmed on a pattern beginning with `-`
and on a raw high-byte value via a `bytes` argv element, the I-72
convention, unaffected). `--list-source` was ALREADY file-operand
shaped (`[binary, "--list-source", rxt_path]`) and needed no change.
This bench had prior warning (inbox I-84 acked the beta's `--pattern`/
file-operand/`--version` CLI shape on 2026-09-21) but had not yet
absorbed it into the adapter or `selfcheck.py`; this re-pin is where it
first had to.

**The three new stamps** ([OPT-ANCHOR-VM]/[OPT-ENDWIN]/[OPT-REQBYTE],
pcrec lane/optimpl1, merge 6ab2464e): `RX_REQ_BYTE` (the RIGHTMOST
literal byte every match must contain, as a decimal string, or `"none"`
— a bottom-up AST walk, PCRE2's own LASTCODEUNIT role) and
`RX_END_WINDOW` (when every alternative ends in `$`/`\Z`/`\z` outside
multiline AND the pattern's width is finite, the byte count beyond which
the tail cannot start a match, or `"none"`) are on EVERY artifact, both
engines (`req_byte`/`end_window`, scope `"every"`); `RX_VM_START`
(`anchored` / `gstart` / `unanchored`) is on the VM route ONLY —absent
on a DFA artifact (`vm_start`, scope `"vm"`). None has an `rx_info`
mirror. `RX_VM_START`'s three candidates are all enumerable
(`REGISTRY_STAMP_PAIRS`); `req_byte`/`end_window` carry a variable
value and are declared like `dfa_prefilter_offsets` instead. MEASURED
by value: `foo[0-9]+bar` → req_byte `"114"` (`r`), `a(b|c)+d` → `"100"`
(`d`), `foo|bar` / a 256-word alternation → `"none"` (no byte common to
every path); `^foo` under `--engine=vm` → vm_start `"anchored"`; `\Gfoo`
→ `"gstart"`; `foo\z` → end_window `"3"`. Each deny flag
(`-fno-req-byte` / `-fno-end-window` / `-fno-vm-anchor-bound`, bits
30/29/28) flips its stamp to the fallback, smoke-checked in
`check_deny_flag_controls`.

**A SEPARATE finding: unlike every prior stamp-only re-pin, two of the
three axes emit REAL CODE when they fire, not merely a `#define`
line.** MEASURED directly (`pfx3-256` forced-VM, diffed byte for byte
against its 25b1984f artifact): a non-`"none"` `req_byte` adds one
`#include <string.h>` line AND a memchr guard block ahead of the search
entry —

    /* [OPT-REQBYTE] every match of this pattern contains the byte
     * 120, so a window without it holds no match at all. */
    if (subject_length <= search_from ||
        !memchr(subject + search_from, 120, subject_length - search_from))
        return 0;

— and a non-`"none"` `end_window` likewise clamps `search_from` with
real code (the `cls-upto-32768` whole-subject witness: `end_window
"32768"` costs +217 B, far more than the three stamp lines' own ~30 B).
Consequently the per-artifact size-book addition at this pin is **NOT a
flat constant** the way every prior re-pin's was: `B74_STAMP_LINES_DFA`
(56 B: the two "every"-scope lines at their `"none"` length) and
`B74_STAMP_LINES_VM` (89 B: the same two plus `RX_VM_START`'s line)
cover the non-firing population; a witness whose OWN required byte or
end window fires carries a larger, individually MEASURED total instead
(`tools/selfcheck.py`'s own comment at each such row states which and
why — never derived from a formula). Twenty existing `emit_bytes`/
`emit_code_bytes` assertions across `STAMP_CASES`, `LEDGER_STAMP_CASES`
and `DENY_CONTROLS` moved and were re-measured and corrected; three
existing `DENY_CONTROLS` rows (`dfa_scan_edge`, `dfa_start`,
`vm_alt_islands`) needed the DFA/VM flat term added on both arms.

**Registries re-archived and diffed against the pin's own live
output**: `list_axes.tsv` **80/28 → 87/31** — seven rows, three new
axes, exactly I-87's own description (`vm-anchor-bound` 3 candidates,
`end-window` 2, `req-byte` 2); every other row byte-identical.
`list_definitions.tsv` and `list_schema.tsv` **byte-identical** — D118
changes how pcrec is INVOKED on a `.rxt` file, never the file's own
grammar, which is what `list_schema.tsv` describes. `list_limits.tsv`
**58 rows unchanged**, four rows reworded in their `override` column
only (`-D` → `flag+-D`, naming the true two-lever shape honestly) — a
CO-LANDING, unrelated change, `[LIM-OVR]` (pcrec lane admin1, commit
d2cd3c81), not [OPTLOOP.1]'s own; same shape as `[REVW.4]`'s +1 row at
the 25b1984f re-pin. `check_mechanism_stamps` (114/114) and
`check_deny_flag_controls` (14/14) verified green standalone before the
full `make check` run. Catalogue **3.3** (`[[pin_order]]` append).
Sixteen pinned configs, unchanged.

## `shim.c` includes the artifact's `.c`, and that is load-bearing

`driver.c` must not re-declare `struct rx_info` or the `<prefix>_*`
signatures — a second, drifting copy of somebody else's ABI is exactly the
failure pcrec's own `pcre2_abi.h` header comment was written about. So the
shim is compiled as ONE translation unit with the artifact and exports a
flat `pb_*` surface in terms of nothing but `<stddef.h>` types.

It includes the artifact's **`.c`**, not its `.h`, because the D46
observability stamps (`RX_ENGINE`, `RX_VM_PREFILTER`, `RX_VM_RUNGS`,
`RX_VM_STRATS`, `RX_VM_PRUNES`) are emitted into the `.c` only and never into
the `.h` (pcrec `docs/spec/match_api.md` §1, §6.3). MEASURED: a header-only
shim compiled cleanly and reported a VM artifact as carrying no mechanism
stamps at all.

## The compile-cost definition — AOT, three phases

`emit-c` (the pcrec CLI) → `gcc` (shim + artifact into a `.so`) → `load`
(dlopen). **Each trial builds its own `artifact-<trial>.so`**: the dynamic
loader caches by path, so a repeated dlopen of one path measures the cache
and not the load.

**A REFUSAL carries a cost too (KB-4, docs/dev/known_issues.md, fixed
2026-09-01, [B28]).** pcrec prints no timing on any path and has no exit
convention beyond 0/1 (inbox I-20), so a refused compile's cost is the
BENCH's own clock around the pcrec exec — `_compile_one` times phase 1
(`emit-c`) regardless of exit code and carries that number forward on
BOTH `did-not-compile` paths: pcrec's own refusal (e.g. the bounded
`cls-upto-65535` rung, `NFA exceeds 131072 states`) and a compiler
refusal one phase later (pcrec succeeded; only gcc/clang refused — see
"A clang refusal is a first-class outcome" above). The record row's
`cost` carries `total_ns` ONLY, never a `cost.phases` array: rule X12
requires `phases[].name` to equal `compile_phases` EXACTLY when the key
is present at all, and a refusal never ran every declared phase.

## The I-72 fix: raw-bytes argv, and its own accepted cost

MEASURED / FIXED 2026-09-17 (pcrec inbox I-72, traced to
`testees/pcrec/adapter.py`'s `_compile_one`, phase 1's argv): the pattern
element used to travel as `pattern.decode("latin-1")`, a `str`, which
CPython's `subprocess` then re-encodes via `os.fsencode` (UTF-8) on
POSIX — a plain latin-1 decode does not invert that, so every raw
pattern byte >= 0x80 reached pcrec's argv as a TWO-BYTE UTF-8 sequence
(`/proc/self/cmdline` carried `C2 93` for `0x93`). pcrec answered the
CORRUPTED bytes correctly, which read on this side as a wrong-answer
finding on the bench's two raw-high-byte capability patterns. **Fix**:
the pattern element is now passed as raw `bytes` in argv (POSIX
`subprocess` accepts a `bytes` element unchanged — no encode step at
all), so the artifact is built from the TRUE high bytes.

**The fix's own accepted cost, MEASURED at the cf0962e3 cross-pin AFTER**
(`docs/dev/ledgers/2026-09-18-capability-window-cf0962e3.md` §1.3):
`mojibake-curly-quote`'s `large-subject-throughput` cell reads
`slower ×2.00` on BOTH forced-VM configs after the fix
(`vm-caps` 407,560.4 → 814,717.8 ns; `vm-in-caps` 407,415.6 → 813,909.7
ns), while the `auto-caps`/`auto-nocaps`/pcre2 rows on the SAME
pattern/regime read `unchanged (within spread)`. Mechanism (the
ledger's own reading): the auto/DFA route dismisses the 1 MB subject on
a required-first-byte check that costs the same either way; the forced-VM
route now performs a genuine byte-for-byte scan against the CORRECT
two-byte sequence across the whole subject, where before the fix it
scanned for the corrupted, coincidentally-cheaper one. This is the fix
BEING correct costing something real, isolated to the one testee class
that cannot skip the byte comparison — a known, accepted price of the
fix, not a regression and not a pcrec ask.

## The MATCH regime uses a SECOND artifact — `(?:<pattern>)\z`

RULED by the manager, 2026-08-25, from the pcrec manager: pcrec has no
`PCRE2_ENDANCHORED` equivalent (a ratified but UNBUILT generation axis,
pcrec [OS-4]; this bench is recorded there as its first customer), so the
match/compliance regime compiles a SECOND artifact from `(?:<pattern>)\z`
and uses the anchored entry on it. `search_short` and `throughput` use the
PLAIN artifact. The two forms never share a row: schema v1.1's `form` enum
(`plain` | `whole-subject`) labels compile and match rows, and pcrec emits
compile rows for BOTH forms of every pattern, both timed, all phases.

`\z` and not `$`: at `options = 0`, `$` also matches before a final
newline, so `$` would silently accept a subject with a trailing `\n` that
the oracle rejects. `(?:...)` and not bare concatenation: a top-level
alternation would otherwise bind only its last branch to the anchor.

### MEASURED against pin 692c2e8, 2026-08-25 — verified, not assumed

Re-measured at the re-pin (pcrec's [DD-14] close merge; its compiler is
byte-identical to 17469b6, the [DD-14.FB] merge). "Emitted C" is the byte
size of the `artifact.c` that `pcrec -p rx <flags> -o artifact.c -- <text>`
writes.

**It DOES depend on the output file's BASENAME, by exactly that name's
length** — corrected [B16], 2026-08-28; this sentence used to end "it does
not embed the output path", which is true of the DIRECTORY and false of
the name. In the split form the CLI produces by default, the `.c` opens
with `#include "<basename>.h"`, so `-o a.c` and `-o aaaaaaaaaa.c` on one
pattern at one pin differ by 9 bytes — the difference in the names.
MEASURED at 692c2e8 as well as 35e1ab1, so it is long-standing, not new.
The consequence for anyone re-deriving these tables: use the SAME output
basename throughout, as every row here does (`artifact.c`) — which is why
the 692c2e8 column of the re-measurement below reproduces this table to
the byte.

| pattern / form | config | engine | ncaps | emitted C |
|---|---|---|---|---|
| `orig` plain | auto | **dfa** | 1 | 44 786 B |
| `orig` `\z` | auto | **dfa** | 1 | 50 199 B |
| `orig` plain / `\z` | nocaps | dfa | 1 | 44 786 / 50 199 B |
| `orig` plain / `\z` | vm | vm | 1 | 52 521 / 52 651 B |
| `factored` plain | auto | **dfa** (was vm at 8da6120) | 5 | 45 453 B |
| `factored` `\z` | auto | **dfa** (was vm at 8da6120) | 5 | 50 866 B |
| `factored` plain / `\z` | nocaps | **dfa** (was vm) | 1 | 45 076 / 50 489 B |
| `factored` plain / `\z` | vm | vm | 5 | 65 288 / 65 416 B |

**THE HEADLINE CHANGE vs 8da6120: `factored` now compiles to a DFA
artifact under `auto` AND `nocaps`, in both forms.** pcrec's wave G
([DD-14.G], merged at 08ddcbd: "dead-capture elision, prefilter restored
for call-bearing patterns") is what did it — at 8da6120 the `{0}` callee
groups were captures and forced the VM (`engine_why`: "capture group at
pattern offset 3"); at 692c2e8 the four named groups are still reported
(`ngroups` 4, `nnames` 4, `ncaps` 5 under captures-on) but the artifact is
`engine = 1`, `frame_capacity = -1`, and every frame-sizing field stamps
`0`. Consequences a reader of before/after numbers must hold in mind:

1. **`pcrec-auto` and `pcrec-nocaps` no longer give up anywhere on
   `bench/email`.** MEASURED (smoke, `--trials 1 --iters 1`, match
   regime): `pcrec-auto` at 692c2e8 answers 170/170 `matched-as-expected`;
   at 8da6120 the same cell had 5 `gave-up` (`PCREC_ERR_FRAMES`) rows on
   `factored` whole-subject (s-058, s-059, s-061, s-063, s-064). Those
   five are NOT fixed by a bigger buffer; they are fixed by a different
   engine. A before/after on `factored` under `auto` compares a VM
   artifact with a DFA artifact, not one engine's two versions.
2. **`pcrec-vm` still gives up on exactly those five** (MEASURED, same
   smoke: 5 × `giveup:-3:PCREC_ERR_FRAMES`, all `factored`
   whole-subject), so the VM-forced config is the only one on this
   sub-bench where the frame budget — and the `_in` caller-provided
   buffer — is reachable at all.
3. **`orig`'s `\z` form still selects the DFA** under `auto` and `nocaps`
   (unchanged), and now so does `factored`'s.
4. **`abi` reads 3** (was 2): `rx_info` gained `resume_frames`,
   `trail_frames`, `resume_frame_size`, `trail_frame_size` ([DD-14.FB],
   §10.4). Nothing in this adapter hardcodes the number; CONFIRMED from
   the smoke record's `engine_metadata.abi == 3` on all four compile rows.
5. **The give-up bounds did NOT change**: `PCREC_ERR_FLOOR` -5, top -2,
   `PCREC_ERR_INTERNAL` -6, read from the emitted header at 692c2e8.
   `PCREC_ERR_RECURSE` (-5) is still "reserved: no producer yet".
6. **The byte-class skip prefilter** is present on all four DFA `auto`
   artifacts and its `rx_can_begin_match` table is BYTE-IDENTICAL between
   `orig` and `factored` (same sha256 over the table body per form:
   `6404d2dc…` plain, `7164c398…` `\z`). The skip-LOOP asymmetry stands:
   the plain form skips while `scan_position < subject_length`, the `\z`
   form only while `scan_position + 1 < subject_length` — the `\z`
   prefilter can never skip the final byte. Do not read a plain-vs-`\z`
   difference as an engine-selection effect.
7. The `\z` form costs **+12.1 % emitted C** on `orig` and **+11.9 %** on
   `factored` (both DFA now; at 8da6120 `factored` was VM and paid +0.3 %).
   `RX_ALTCLS_FACTORED` stamps 2 on `orig` and 1 on `factored`.
8. **`\z` requires pcrec's `assertions` module** and `factored` still
   requires `named-groups` under the default `std1` set (re-verified at
   692c2e8: "(?<...) requires module 'named-groups' (pattern offset 3)").
   Every config passes `--features all`, so nothing changed.

### The gap this measurement found — CLOSED at the 35e1ab1 re-pin

**It said: the DFA prefilter is NOT observable through any structured
stamp, so `engine_metadata` cannot say whether it is on.** The prefilter's
presence had to be established by reading the emitted skip LOOP — prose
and code, not a stamp — which is exactly what requirements §4.2 says a
metadata pair must not be built from, while §4.2 also wants reports to
"bucket outliers by MECHANISM". It was filed to the pcrec manager, came
back as pcrec's inbox I-3, and closed as [DD-13] / [DD-13c] / [OPT-3]:
`RX_DFA_SCAN`, `RX_DFA_PREFILTER` and `RX_DFA_TABLE` are on every
artifact that CONTAINS a DFA scan — VM HYBRIDS included — and
`rx_info.scan` / `.prefilter` mirror the first two at run time. **Every
pcrec record at this pin can be filtered on its candidate-start
mechanism**, from a structured field, on both engines. See "The mechanism
stamps" below.

The part worth keeping after the closure: the VM HYBRID is the artifact
kind where the DFA scan does the WORK (the email specimen's ~23×), and it
was the one kind that could stamp nothing about it until [DD-13c]. A
bench that had settled for "DFA artifacts only" would have bucketed every
artifact by scan shape EXCEPT the ones that needed it.

## `consumed_length`, and the MATCH-regime asymmetry you must know about

`consumed_length` is the subject length the artifact's entry was given and
accepted. `<prefix>_search` takes a `size_t n` and exposes no scan
high-water mark — same convention, and same caveat, as `testees/pcre2/`.

**The one real semantic gap.** The `match` regime is whole-subject:
`PCRE2_ANCHORED | PCRE2_ENDANCHORED`. pcrec has no end-anchor option, so the
driver answers the question as `<prefix>_match_caps(...) == n`. That is a
SUFFICIENT test, not a necessary one: a pattern whose leftmost-first anchored
match is a strict prefix, but which could reach the subject's end by
backtracking, answers *no* here where PCRE2 answers *yes*. Such a
disagreement would be recorded as `did-not-match-as-expected` — a finding
about the harness, not about pcrec. **MEASURED on `bench/email`: it does not
bite. `pcrec-auto` answers 85/85 as expected on `orig` in the match regime.**
Reported to the manager as a contract gap for a future sub-bench.

## The `_in` path: the caller-provided frame buffer (pcrec match_api.md §10)

pcrec's generated matcher never allocates (§5.2): the VM's resume stack
and its undo trail are sized at compile time (`RX_RESUME_FRAMES` 2048 /
`RX_TRAIL_FRAMES` 3072 by default) and live in the entry's own stack frame,
so a deep subject returns `PCREC_ERR_FRAMES` in constant time rather than
recursing. [DD-14.FB] (pcrec 17469b6, in this pin) lets the CALLER supply
that storage instead: every artifact exports `<prefix>_search_in`,
`<prefix>_match_in`, `<prefix>_match_caps_in`, each its un-suffixed sibling
plus one argument, a descriptor

    typedef struct { void *frames; size_t nframes;   /* CAPACITY in frames */
                     void *trail;  size_t ntrail; }  /* capacity in ENTRIES */
    rx_buffers;

**The counts are capacities, not bytes** (§10.2). Both regions are required
when the descriptor is non-NULL, and pcrec's own measurement says why a
frames-only knob would be inert: on `^(a(?1)?b)$` the TRAIL binds first, at
~9 entries per nesting level against ~2 frames, so the default runs out of
trail with two thirds of the resume stack unused (pcrec
`docs/design/frame_buffer_design.md` §4). This bench's measurement below
found the same ~4.5 : 1 ratio on the email pattern.

### The four promises of §10.3 this adapter relies on

1. **`buf == NULL` IS the plain call** — "not similar to, the same call".
   The driver's no-option path calls the plain entries anyway, so the
   existing configs' output is byte-identical to before the feature.
2. **A give-up is retryable** and the buffers are **pure scratch**: nothing
   survives a call, nothing needs re-initialising, so ONE pair of regions
   per driver run, reused across every subject and iteration, is correct.
3. **`PCREC_ERR_FRAMES` does not say whose buffer ran out**, and the count
   that would have sufficed is not reported. Sizing is therefore by
   measurement (below), and a give-up under a caller buffer is recorded
   exactly as one under the default — same code, same `gave-up` outcome.
4. **On a DFA artifact the surface is present and inert**, and every
   sizing field stamps `0` — "this engine takes no buffers". §10.4's
   documented mistake is dividing by that 0; `driver.c` tests the size
   first and, when it is 0, allocates nothing, prints
   `info buffer_inert stamped-size-0`, and runs the plain path. That is
   why `pcrec-auto-in` on `bench/email` at 692c2e8 records no
   `buffer_frames` pair on any compile row: all four artifacts are DFA.

### Where the pieces live

- **`shim.c`** builds the descriptor (it is the one file that knows the
  type) and exports `pb_search_in(...)` / `pb_match_caps_in(...)` taking
  `(frames, nframes, trail, ntrail)`, plus the sizing surface READ from
  the artifact's own macros — `pb_buffer_align()`, `pb_resume_frames()`,
  `pb_trail_frames()` (the stamped defaults), `pb_resume_frame_size()`,
  `pb_trail_frame_size()` (per-artifact bytes; never hardcoded — pcrec
  documents 24 on a call-free and 40 on a call-bearing VM artifact, and
  the email `factored` VM artifact at 692c2e8 stamps **24**, see the
  findings). Everything is `#ifdef RX_BUFFER_ALIGN`-guarded: against a
  pre-FB artifact `pb_has_in_entries()` is 0, the sizes are 0, and the
  `_in` wrappers return `PB_UNSUPPORTED` (-1000000, below every pcrec
  code) — which the driver never reaches because it refuses `--buffer-*`
  on such an artifact up front.
- **`driver.c`**: `--buffer-frames N --buffer-trail M` (both or neither).
  Allocates once per run, `posix_memalign` to `pb_buffer_align()`, sized
  `N × resume_frame_size` and `M × trail_frame_size` bytes, and touches
  every page once OUTSIDE any timed loop so the first subject does not pay
  page faults for storage the match may never fill. Then the `_in` entries
  in all three modes — search, find-all, match — with the same protocol
  lines and the same give-up propagation. Prints `info resume_frames /
  trail_frames / resume_frame_size / trail_frame_size / buffer_align`
  whenever the artifact stamps them, and `info buffer_frames /
  buffer_trail` ONLY when the regions were allocated and used.
- **`adapter.py`**: `buffer_capacities(cfg)` validates the config (both
  or neither, positive integers), `buffer_args()` turns it into driver
  argv, which rides on the load-only run (so the compile row's
  `engine_metadata` says what ran) and on every `measure()` call. The
  declaration gains the six integer pairs; `describe()` puts the
  capacities in `build_flags` and `runtime_options`. The `engine_mode`
  slug (`auto-in`, `vm-in`) is what makes the derived `testee_id`
  distinct: `pcrec_692c2e8_vm-in-caps-simdna`.

### The measurement that chose 32768 / 131072 (pin 692c2e8, 2026-08-25)

On the VM artifact of `factored`'s `\z` form (the match regime's), the
five subjects that give up at the stamped default were binary-searched for
the smallest capacity of each array that matches, with the other held at
4 194 304 (`--trials 1 --iters 1`, a smoke's settings — these are
capacities, not timings):

| subject | bytes | what it is | smallest frames | smallest trail |
|---|---|---|---|---|
| s-058 | 4 011 | 2000-deep dotted local part | 4 005 | 20 020 |
| s-059 | 5 134 | 5 KB quoted string of qchars | **10 245** | **46 100** |
| s-061 | 2 008 | 500-label domain | 1 504 | 5 020 |
| s-063 | 5 135 | 5 KB quoted string, unescaped quote (expected `nomatch`) | 5 122 | 23 044 |
| s-064 | 4 110 | alternating escaped chars, 4 KB | 2 053 | 18 452 |

Trail/frames is 4.5 on every row (pcrec's ratio); the per-byte cost is
~2 frames and ~9 trail entries on the quoted-string subjects and ~1 / ~5
on the dotted and labelled ones. Power-of-two sweep on all five at once:
2048/3072 (the default) 0 of 5 answered; 4096/8192 → 1; 8192/16384 → 1;
16384/32768 → 4 (s-059 still short on TRAIL); **16384/65536 → 5 of 5**,
the smallest power-of-two pair; **32768/131072** is one doubling above it
and is the config: 32768 × 24 B + 131072 × 16 B = 2.75 MiB per run.
Every answer at those sizes agrees with the oracle's expectation (four
`match` over the whole subject, s-063 `nomatch`).

What the buffer does NOT fix, measured on the same artifacts:
`t-c-long-atom-run` (1 MB of `a`, no `@`) gives up `PCREC_ERR_STEPS` in
the throughput regime with or without the buffer — a step budget, not a
frame budget — and stays a `gave-up` row on every VM config.

## Give-ups

A budget give-up propagates to the driver as
`giveup:<code>:<NAME>` (e.g. `giveup:-3:PCREC_ERR_FRAMES`) and is not timed.

**Classification is by RANGE, never by a list** (ruled 2026-08-25): a
negative return is a give-up iff it lies in `[PCREC_ERR_FLOOR, -2]`, and
`shim.c` exports `pb_err_floor()` / `pb_err_giveup_top()` /
`pb_err_internal()` / `pb_err_name()` so the bounds come from the artifact
itself. Anything strictly below the floor — `PCREC_ERR_INTERNAL` (-6),
which the artifact states outright is not a give-up — is `crashed`. A
give-up code pcrec adds later is then classified correctly with no adapter
edit, and a reserved code can never be laundered into `gave-up`.

MEASURED at pin 692c2e8 (unchanged since 8da6120): floor -5, top -2, internal -6. `PCREC_ERR_WORK`
(-4) is inside the range; `PCREC_ERR_RECURSE` (-5) is inside it but has no
producer yet. Schema v1.1 gives these rows their own `gave-up` outcome;
until it lands they are `did-not-match-as-expected` — see
`bench/email/NOTES.md`.

**KB-29 (docs/dev/known_issues.md, fixed lane b98rider, 2026-09-26):**
`driver.c`'s find-all loop distinguishes `do_search`'s ordinary `r == 0`
("no further matches") from a genuine `r < 0` give-up at the return-value
level already, but used to discard the give-up's own code (`giveup`) in
favour of an earlier successful match whenever `count > 0` by the time it
fired -- reported as a truncated `match`, never `giveup:<code>`. `giveup`
is now ALWAYS set on `r < 0` (not gated on `count == 0`), and a nonzero
`giveup` discards the call's accumulated matches so the subject falls
through to the ordinary `giveup:<code>:<NAME>` branch above. Witnessed on
`b|(a+)+$` over `b`+35×`a`+`X` under `--engine=vm` (the first call
matches `b`; the second's `(a+)+$` alternative exhausts
`PCREC_ERR_STEPS`) -- `tools/selfcheck.py:check_kb29_find_all_giveup_
propagation`.

## Engine metadata

From STRUCTURED fields only (requirements §4.2): `rx_info`'s
`abi`/`ncaps`/`ngroups`/`nnames`/`engine`/`step_budget`/`work_budget`/
`frame_capacity`/`subject_ceiling`, plus the VM-only stamps `prefilter`,
`vm_rungs`, `vm_strats`, `vm_prunes` — the three masks recorded as ARRAYS OF
BIT NAMES, never integers (record_schema.md §7 rule 3). A mask bit the
adapter has no name for is a hard error, not a silently dropped bit.

The prose `RX_ENGINE_WHY` is **not** a metadata pair: it goes into the
compile row's unindexed `diagnostic`, exactly where record_schema.md §7 puts
it.

### The mechanism stamps, and the two rules for reading them ([B16], abi 8)

pcrec grew five pins of observability between this bench's 692c2e8 pin and
`35e1ab1`, absorbed here in ONE adapter change (pcrec asked for one rather
than five). What arrived, and where each pair comes from:

| pcrec abi | what appeared | pairs recorded here |
|---|---|---|
| 4 ([DD-13]) | `RX_ENGINE` on EVERY artifact; `RX_DFA_SCAN` / `RX_DFA_PREFILTER` on DFA artifacts | `dfa_scan`, `dfa_prefilter` (and `RX_ENGINE` as `engine`'s control) |
| 5 ([OPT-1]) | `RX_FAST_FRAMES` / `RX_FAST_TRAIL` on every VM artifact | `fast_frames`, `fast_trail` |
| 6 ([DD-13c]) | `RX_DFA_SCAN "empty"`; the two `_DFA_*` macros extended to VM HYBRIDS; `rx_info.scan` / `.prefilter` appended | (the fields are CONTROLS, not pairs) |
| 7 ([OPT-3]) | `RX_DFA_TABLE` | `dfa_table` |
| 8 ([ENG-FORM]) | nothing a consumer reads — the emitted scan loop moved | — |
| 9 ([OPT-K], [B18]) | `RX_DFA_PREFILTER` gains `offset-set` / `offset-set-bounded`; `RX_DFA_PREFILTER_OFFSETS` (`"0,8*,13"` / `"none"`) on every artifact that contains a DFA scan; `-fno-offset-skip` (bit 16) | `dfa_prefilter_offsets` (a `string` pair: a fact about the machine, not a closed set) |
| 10 ([ENG-ABS], [B18]) | `RX_DFA_MATCH` (`unwrapped` / `search-filter`) on every DFA artifact and NO VM artifact, hybrids included; `rx_info.match_form` appended (NULL where the macro is absent); `-fno-anchored-dfa` (bit 17) | `dfa_match` (the field is its CONTROL, and it raised the shim's floor to 10) |
| 11 ([ART-SIZE], [B18]) | `RX_UNROLL_K` / `RX_UNROLL_K_WHY` (seven values) / `RX_MAX_EMIT_CODE_BYTES` on every VM artifact; `RX_MAX_EMIT_BYTES` on every artifact; `-fno-size-term` (bit 18) denies the K selection, never the caps | `unroll_k`, `unroll_k_why`, `max_emit_code_bytes`, `max_emit_bytes` |
| 12 ([OPT-4], [B19]) | `RX_ENGINE_SEL` on EVERY artifact (one `engine-route` token: `selected` / `forced` / `overflowed-dfa` / `overflowed-prefilter` / `collapsed-prefilter` — O-8 6(d) ruled as a stamp); `RX_VM_PREFILTER_LANG` (`exact` / `count-collapsed`) + `RX_VM_PREFILTER_LANG_WHY` on every VM HYBRID and no other artifact; `-fno-prefilter-collapse` (bit 19) denies both retry rungs, `-fprefilter-collapse` (bit 20) forces the collapse; `--warn-emit-bytes=N` (advisory stderr line, default 250,000) | `engine_sel`, `vm_prefilter_lang`, `vm_prefilter_lang_why` (a `string`: two of its values carry a number) — and the adapter's own `emit_bytes` / `emit_code_bytes` (pcrec's size definition, ported and controlled) + `warned_emit_bytes` (present only when the warning fired) |
| 14 ([OPT-4.2] + [CC-CLANG], [B26]) | `RX_ENGINE_SEL` gains an EIGHTH value, `declined-nullable-default` — the nullability decline with NO RUNG: nothing overflowed, and the ORDINARY hybrid's own EXACT prefilter language is nullable, so the prefilter is declined. Such an artifact reads `RX_VM_PREFILTER "none"` and carries NO language pair (match_api.md §6.3's iff both ways). NO new stamp and no new axis; the `--list-axes` `engine-route` row joins at ORDER 2 (right after `forced`), renumbering the six below it. [CC-CLANG] rides the same abi with no stamp at all: its `&&label` fix is why the clang refusal set goes EMPTY here | `engine_sel` (a new VALUE in an existing pair) |
| 15 ([DD-13b.W1.2], [B26]) | `rx_info.name` and `rx_info.nentries` APPENDED after `match_form` — read-only additions, no member's offset moved. `name` is what the ARTIFACT is (as against `<prefix>`, what its symbols are CALLED); NEVER NULL by contract. `nentries` is the WHOLE `groups[]` length, of which `nnames` counts a PREFIX. NEITHER has a macro spelling | `artifact_name`, `nentries` — PROVENANCE pairs, and **the fields that raised the shim's floor to 15** |
| 16 ([OPT-5] STEP 2, [B34], pin 288d505, 2026-09-03) | `RX_DFA_START` (`pinned` / `reverse-pass` — a SELECTION FACT, match_api.md §6.3: whether the search entry is start-pinned or runs the reverse pass), `rx_info.search_form` APPENDED after `nentries` (guarded on has-dfa-scan, so hybrids stamp it; read by value off the driver beside `match_form`), `RX_VM_FRAMELESS` (0/1, VM route, unconditional — what the program CONTAINS, not what it was SIZED for: it agrees with `resume_frames == 1` on all 170 corpus VM artifacts but the `(?=abc)x+` witnesses stamp 1 with RX_RESUME_FRAMES 2 — the [B32] grep it replaces was run one last time against it, 18/18), `-fno-start-pinned` (bit 22, masked out of rx_info.flags — the deny control: cls-upto-2048 PLAIN moves `pinned` → `reverse-pass`, 16,307 → 19,807 B, scan_edges 1 → 2 — the pinned population is the PLAIN form, not the `(?:…)\z` whole-subject one: the 2026-09-04/05 window's records and `check_mechanism_stamps`'s own rows read 15 of 15 pinned artifacts plain (cls-upto-4…16384, grp-upto-1024, cls-lazy-16384 plain) and 0 of 39 whole-subject artifacts pinned; "whole" here was pcrec's I-38 prediction, corrected on the manager's reading of O-16), `RX_ALTCLS_MERGES` / `RX_ALTCLS_FACTORED` (pcrec I-39: in the COMMON stamp block since [OPT-ALTCLS], emitted before either engine is built — DFA and VM alike, a `--no-captures` build included; this shim started reading them at this pin, though pcrec has stamped them unconditionally since long before it) | `dfa_start`, `search_form`, `vm_frameless`, `altcls_merges`, `altcls_factored` — **`search_form` is the field that raises the floor to 16; the ALTCLS pair has no field mirror and does not**. Size: a pinned artifact −3,392 B total on cls-upto-16384 (16,554 → 13,162; code 13,214 → 11,492), a plain VM artifact +90 B (+51 .c, +39 .h); the −fno-scan-edge deny row roughly halved (724,939 → 367,390 B denied) because both arms are now pinned. **ALTCLS MEASURED** (`check_mechanism_stamps`, [B34] follow-up): `altcls_merges` is engine-independent (the SAME pattern reads the SAME count under `auto` and under `--engine=vm` — the pass runs before engine selection forks) and reaches both 0 and 1 on real artifacts (`a(b|c)+d`'s `(b|c)` merges to one class); bench/altwide's ORDER PAIR `w-256`/`srt-256` (identical 256 branches, generation vs sorted order — the 2026-09-03 ledger's `srt-256` ×8.87-faster-on-the-VM pair) compile to DFA artifacts that are byte-for-byte IDENTICAL except the embedded pattern-text comments and ONE line: `RX_ALTCLS_FACTORED` 11 (`w-256`) vs 57 (`srt-256`) — subset construction canonicalises the machine regardless of source order, so the factoring count is a fact about the REWRITE and not about the artifact it feeds; `sh1-64` (every branch starts `k`) factors into 3 runs, not 1 (`PCREC_MAX_ALTCLS_FACTOR_DEPTH`'s own cap); `floor` (no alternation) reads 0/0. bench/altwide/NOTES.md's **P1 HOLDS**: `altcls_merges` is 0 on every altwide witness measured |
| 13 ([OPT-5] STEP 1, [B25]) | `RX_DFA_SCAN_EDGE` (`range` / `bitmap` / `mixed` / `none`) on every artifact that CONTAINS a DFA scan — the scan family's iff, joined unchanged (match_api.md §6.3); the SCAN EDGE is a maximal run of states differing only in how many bytes of ONE fixed class have been counted, replaced by a bounded cursor loop and DELETED from the transition table (the first abi bump to move a MACHINE, not only emitted text — tuning.md §2.18); TWO registry axes (`scan-edge` per state, `scan-body` per edge); `-fno-scan-edge` (bit 21) denies the per-state axis and restores the pre-[OPT-5] machine; `PCREC_MAX_SCAN_EDGES` (4) joins `--list-limits` | `dfa_scan_edge` (the `scan-body` axis's value; no rx_info mirror) |
| 17 ([CC-DIFF] STEP 1, [B37], pin 334fd10e, 2026-09-05) | `RX_DFA_UNIFORM_FOLDS` — an INTEGER 0..6 on every artifact that CONTAINS a DFA scan (RX_DFA_TABLE's own scope, the scan family's iff a FOURTH time): how many of the artifact's DFA tables (`<m>_next_state` / `<m>_is_accepting`, two per machine it contains) had ALL-EQUAL cells and were NOT EMITTED, the accessor returning the constant. `RX_DFA_TABLE` keeps naming the encoding SELECTED, so `premultiplied` + folds 4 is an artifact with no transition table. Family (b) (discovered while emitting), a COUNT not a mask. The same step put `always_inline` on the frameless VM helpers (no stamp of its own; `RX_VM_FRAMELESS 1` now means ELIGIBLE, abi 22's shape stamp says what was emitted). No rx_info mirror; the floor does not move | `dfa_uniform_folds` (MEASURED: 4 on a pinned `unwrapped` rung, 2 on the pinned `search-filter` 16384 rung, 6 under `-fno-start-pinned`, 0 on every reverse-pass corpus DFA; a folds-4 artifact's `-O2` object carries NO `.rodata` section) |
| 18 ([ENG-ISL] STEP 1, [B37]) | `RX_VM_ALT_ISLANDS` — a COUNT on every VM artifact, hybrids included, never on a DFA one: how many flat alternations the VM lowered as an ALTERNATION ISLAND (a trie over the alternatives' literal bytes, tuning.md §2.20) rather than as vm_alt's serial resume chain; selected PER ALTERNATION on its LANGUAGE (a finite literal set within the enumeration budget), declining class-leading, prefix-bearing-under-four-words and over-budget alternations as selection outcomes. The FIRST abi bump whose change reaches the VM PROGRAM region. `-fno-alt-island` (bit 23) denies it; the registry gains the `alt-island` axis (two `predicate` rows, no stamp_value: 72/24 → 74/25) and `--list-limits` nine `VM_ISL_*` knees/budgets | `vm_alt_islands` (MEASURED: 1 on every altwide VM form incl. w-384, 0 on `floor`; 2 on level-context's and ctx-greedy-256's [SEL-1] hybrids under `auto`; the deny control on `foo\|bar` moves islands 1→0, frameless 1→0, shape forward→plain) |
| 19 / 21 ([OPT-EDGE] STEP 1 / 1.1, [B37]) | NO NEW STAMP: the scan-edge ENTRY DISPATCH (edge heads renumbered to the machine's top rows, one `<m>_is_stop` accessor, the per-edge blocks moved off the generic path; 1.1 narrowed precondition (8) and generalised the entry seed to `is_stop && !is_dead`). An edge-bearing machine's state NUMBERS and loop shape move; an edge-free artifact is byte-identical. `PCREC_MIN_SCAN_CHAIN` 2 joins `--list-limits`; `PCREC_MAX_SCAN_EDGES`'s desc is reworded (an edge costs NO compare on the generic path now) | — (the `scan_edges` / `scan_edges_match` covariate reader survives: the `[OPT-5] SCAN EDGE:` marker still sits inside `rx_search` / `rx_match`, iso-ts reads 8/4 at this pin as at 288d505) |
| 20 ([DD-13b.W1.3], [B37]) | NO NEW STAMP: .rxt COMPOSITION — on a `--source` compile `groups[]` gains rows the target did not declare, `nentries` counts the whole array, `nnames` the caller-scope prefix. Invisible on every non-composed compile, which is all this adapter does (`-p rx` from pattern text): `nentries == nnames` still holds by value | — |
| 23 ([FORM-CHAR] STEP 1, [B39], pin d34c9131, built 2026-09-06) | `RX_VM_CLS_FOLDS` — a COUNT on every VM artifact, hybrids included, never on a DFA one (`RX_VM_ALT_ISLANDS`' scope): how many of the artifact's VM class-pool entries take the ASCII-FOLD membership-test shape — a two-member set {B, B\|0x20}, both letters (what D23's parse-time caseless folding makes of every `(?i)` letter; the recognizer in `vm_cls_shape`, src/gen/emit_vm.c: `count == 2 && (lo ^ hi) == 0x20 && lo >= 'A' && lo <= 'Z'`) — tested as `(byte \| 0x20) == lower` with the class's 32-byte `<prefix>_class_bitmap<N>` table NOT EMITTED (tuning.md §2.22). `vm_cls_shape` is the ONE derivation the test emitter, the table emitter and the stamp read. Declined (never a refusal): a set not exactly two members, a two-member set not differing only in 0x20 (`[ac]`), a 0x20 pair of NON-letters. VM ROUTE ONLY — the DFA scan edge's class bodies are untouched. `-fno-cls-fold` (`PCREC_NO_CLS_FOLD`, bit 24; `--list-axes` axis `cls-fold`, rows `fold`/`denied`, no stamp_value) denies it and is in the emitter's strategy_denials mask, so a fold-free artifact is byte-identical under the flag. NO rx_info field ("No struct offset moves, no `rx_info` member is added" — the `.abi = 23` write site's note in emit_dfa.c): the floor STAYS 16. Also behind the SHA, stamping nothing: [M5.0] STAGE 2 (`-e utf8` compiles, the byte path byte-identical), `\x{...}` moved to BASE grammar (the `--list-syntax` rows move; definitions.c/registry.c untouched), [LIM-2] N1 (`PCREC_MAX_AUTO_DFA_ELEMS` joins `--list-limits`), K49 (utf8-only). | `vm_cls_folds` (MEASURED by value: 26 on altwide ci-256 forced-VM — 26 distinct letters; 3 on `(?i)abc`; 0 on every fold-free VM artifact; ABSENT on ci-256 under auto, a DFA) |
| 22 ([CC-DIFF] STEP 2 + [OPT-DIAL] STEP 0, [B37]) | `RX_VM_ENTRY_SHAPE` (a CLOSED TOKEN: `plain` / `shared` / `forward` / `inline` — the entry-chain rung the emitter TOOK, tuning.md §2.21) and `RX_VM_PROGRAM_BYTES` (the emitted VM program size, THE quantity AUTO compared against `VM_INLINE_CHAIN_MAX_BYTES` 4,096 to choose the rung: `forward` at or below, `shared` above; `inline`/`plain` where a forward rung is illegal because the program WRITES its storage — an RX_SET is enough; a FRAMED program is `plain` whatever is asked). Both on every VM artifact, hybrids included, never on a DFA one. NOT a flags bit (`--vm-entry-shape=N` is an ordinal option): no deny row, no registry axis — the four tokens are declared from match_api.md §6.3's own enum. No rx_info mirror; **the floor STAYS 16** (struct rx_info gained no member across abi 17-22) | `vm_entry_shape`, `vm_program_bytes` (MEASURED at each token: `forward` foo\|bar 1,532 B / floor 236 B; `inline` (abc)(def) 1,524 B; `plain` (a+)+b 3,079 B, K41 witness 2 144,137 B; `shared` w-256 305,686 B; claim 11: framed ⇒ plain) |

**Rule 1: never infer a fact from a stamp's ABSENCE. Read the VALUE.**
This is pcrec's own inbox I-5 hazard, which broke four of pcrec's checks
the day the stamps landed. A macro this adapter does not see is recorded
as NO PAIR, which record_schema.md §7 already defines as "not stamped" — a
state distinct from every value. The one reading taken from an absence is
the spec's own IFF and comes from a FIELD (printed on every artifact, so it
is never taken from silence): `rx_info.scan == NULL` on a VM artifact IS
"not a hybrid" (match_api.md §6, consequence 2).

The scope rules those absences obey, exactly (match_api.md §6.3 (a)):

- `RX_ENGINE` — **every** artifact pcrec emits.
- `RX_DFA_SCAN` / `_PREFILTER` / `_TABLE` — every artifact that **contains
  a DFA scan**: every DFA artifact AND every VM HYBRID, and no other. A
  non-hybrid VM artifact carries none of the three.
- `RX_FAST_FRAMES` / `_TRAIL` — every **VM** artifact, single-tier ones
  included. `RX_FAST_FRAMES == RX_RESUME_FRAMES` IS "this artifact has one
  tier", and is the only spelling of it.
- `RX_VM_PREFILTER` and `RX_DFA_PREFILTER` are **two different selections**,
  not two spellings. The first says whether the VM runs a capture-erased DFA
  ahead of its program at all; the second says what candidate-start filter
  THAT scan carries. A hybrid answers both, independently, and both are
  recorded.
- `RX_DFA_PREFILTER_OFFSETS` — the scan family's scope (abi 9): with the
  three above, hybrids included. `"none"` IFF `RX_DFA_PREFILTER` is not an
  `offset-set` value; the adapter checks that iff from both sides.
- `RX_DFA_SCAN_EDGE` — the scan family's scope again (abi 13, [B25]):
  every artifact that contains a DFA scan, hybrids included — match_api.md
  §6.3 says the iff "joins unchanged". `none` is FOUR causes, none a
  failure: no collapsible run, an `attempt` scan (label dispatch — no
  loop-carried table load to shorten), an `empty` scan, or
  `-fno-scan-edge`. MEASURED: the same `[0-9]+` run stamps `range`
  unanchored and `none` under `^` (the attempt cause, on the same
  pattern text).
- `RX_DFA_MATCH` — a DIFFERENT iff, and the difference is the fact (abi
  10, match_api.md §6.3): it describes the `_match` ENTRY, not a scan, so
  it is on every artifact whose `RX_ENGINE` is `"dfa"` and on NO VM
  artifact — a hybrid contains a DFA scan but its `_match` is the VM's own
  body. `rx_info.match_form` is NULL exactly where the macro is absent.
- `RX_UNROLL_K` / `_UNROLL_K_WHY` / `_MAX_EMIT_CODE_BYTES` — every **VM**
  artifact and no DFA one (a DFA artifact has no counter rung to have
  chosen a K for; the code-bytes cap bounds a VM quantity).
  `RX_MAX_EMIT_BYTES` — **every** artifact, both engines.
- ([B19]) `RX_ENGINE_SEL` — **every** artifact, both engines (D81:
  `"selected"` is a fact). No `rx_info` mirror; its controls are the
  CONFIG and the stamps beside it (rules 8-9 below).
- ([B19]) `RX_VM_PREFILTER_LANG` / `_LANG_WHY` — every **VM HYBRID** (where
  `RX_VM_PREFILTER` reads `"hybrid"`) and **no other artifact** — narrower
  than "every VM artifact" (I-18's wording) and narrower than the scan
  family's "contains a DFA scan" (which a plain DFA artifact satisfies):
  a DFA artifact takes no VM-prefilter decision, and a forced `--engine=vm`
  artifact has no prefilter and no language to name. MEASURED at 96e44c2
  on the forced `level-context`: `RX_VM_PREFILTER "none"`, neither macro.

**Rule 2: one derivation per column; a second spelling is spent as a
CONTROL.** pcrec publishes three facts twice and asserts on its own side
that the two agree, over its whole corpus and on both engines
(`tests/codegen/run_dfa_stamps.sh`). This adapter reads both and checks
them (`Adapter._check_agreement`), because a disagreement is a compiler or
shim bug rather than a measurement, and a record that quietly kept one of
the two would carry the bug forward as a number:

1. `<PREFIX>_ENGINE` == the string form of `rx_info.engine`.
2. `rx_info.prefilter` is never NULL (consequence 1).
3. `<PREFIX>_DFA_SCAN` present IFF `rx_info.scan` is non-NULL, and equal to
   it when both are there.
4. `rx_info.prefilter` == `<PREFIX>_DFA_PREFILTER` where a DFA scan exists,
   == `<PREFIX>_VM_PREFILTER` (`"none"`) where it does not. The field
   reports the mechanism that ACTUALLY RUNS and never the coarse `"hybrid"`
   (consequence 3).

5. ([B18]) `<PREFIX>_DFA_MATCH` present IFF `rx_info.match_form` is
   non-NULL, and equal to it.
6. ([B18]) `dfa_prefilter_offsets` is `"none"` IFF `dfa_prefilter` is not
   an offset-set value, and names a scanned offset (`*`) when it is one.
7. ([B18]) **THE SCOPE TABLE** (`adapter.STAMP_SCOPE`): at the artifact's
   own abi, every stamp pcrec emits UNCONDITIONALLY (its D81) is present
   inside its scope and absent outside an exclusive one. This is what lets
   the shim keep reading macros through `#ifdef` (so an artifact between
   the floor and a macro's abi links and records "not stamped") without
   ever letting a stamp that should be there go quietly blank: a missing
   unconditional stamp is an `AdapterError`, never a "not stamped".
8. ([B19]) `engine_sel` is `forced` IFF the config named `--engine=` —
   the stamp has no field mirror, so the CONFIG is its control (the
   registry's `engine-route` order-1 row: "the caller named the engine,
   so auto selected nothing").
9. ([B19]) `engine_sel` implies its neighbours (match_api.md §6.3's table
   read as implications): `collapsed-prefilter` → engine `vm`, prefilter
   `hybrid`, language `count-collapsed`; `overflowed-dfa` /
   `overflowed-prefilter` → engine `vm`, prefilter `none`. The language
   pair's own iff is the scope table's `vm-hybrid` row (both directions).

Each is an `AdapterError` naming both values. An absent MACRO is checked
only against the field's own absence — rule 1, applied to the control
rather than to the datum — and the scope table applies from each stamp's
own abi.

### The ABI FLOOR, and where it lives

`shim.c` reads three `rx_info` FIELDS pcrec appended after abi 2: `scan` /
`prefilter` (abi 6) and, since [B18], `match_form` (abi 10, the runtime
mirror of `RX_DFA_MATCH`, read so the macro has its control) — so **10 is
the lowest artifact it can read** and `PB_SHIM_MIN_ABI` says so ONCE. The
rule that moved it: the floor rises iff a FIELD is added to what the shim
reads; the abi 9 and abi 11 MACROS it also gained did not move it, because
a macro read through `#ifdef` has a legitimate "not stamped" absence — and
neither did abi 12's three ([B19]: `RX_ENGINE_SEL` and the language pair
have no `rx_info` mirror; an abi-10/11 artifact still links and records
them as "not stamped", the scope table saying at which abi that stops
being legitimate). **`PB_SHIM_MIN_ABI` is 16 at pin 288d505** ([B34]; it was 15 at 1989c62, [B26]): the rule's OTHER
direction fired for the second time in this file's life. It held at 10
through 96e44c2, 263b013 and a7e0bdf — [B22] added VALUES not stamps,
abi 13's `RX_DFA_SCAN_EDGE` is a macro with no rx_info mirror (`struct
rx_info` MEASURED byte-identical between 263b013 and a7e0bdf), and abi 14's
eighth `RX_ENGINE_SEL` value is a new string in an existing macro — and it
MOVED at abi 15, where `rx_info.name` and `.nentries` were appended and
this shim reads both. A `pcrec-local` binary older than abi 15 is now
REFUSED by name rather than measured. **UNCHANGED at pin 334fd10e**
([B37], abi 22): six abi steps, four new MACROS (`RX_DFA_UNIFORM_FOLDS`,
`RX_VM_ALT_ISLANDS`, `RX_VM_ENTRY_SHAPE`, `RX_VM_PROGRAM_BYTES`), no new
FIELD — `struct rx_info` is byte-identical between abi 16 and 22
(MEASURED at the re-pin), so the rule's first direction fired six times
and the floor did not move. (Why
that `#ifdef` is not an inference from absence: the scope table above.)
`driver.c` compares `pb_abi()` against it before reading anything else and
refuses a lower artifact by name (`error abi-below-shim-floor: …`, carrying
both numbers, exit 3); `adapter.py` recognises that line and re-raises it
as a clean `AdapterError` **without keeping a second copy of the number**.
An artifact older still (abi < 10) does not link this shim at all — the
field access is a compile error, which is the loudest form of the same
refusal and cannot be mistaken for a measurement. Consequence for the
edit-test loop: `pcrec-local` pointed at a pcrec before 808740c (abi 10)
is refused — at gcc for abi < 10 (no `match_form` member), never as a
number.

`make check-harness`'s `abi floor` block is the SABOTAGE that keeps the
path exercised: a real artifact's `.abi = 11` edited to `5` in a copy, built
with the ordinary shim and run by the ordinary driver, must be refused by
name — with the unmodified artifact loading in the same run as the positive
control, the floor the refusal must name read out of `shim.c` by the check
rather than retyped, and the token the adapter watches for checked against
the diagnostic the driver actually produced (two copies of one string, in
two languages, with nothing else enforcing that they agree).

### MEASURED at pin 35e1ab1, 2026-08-28 — one artifact of each KIND

Asserted by VALUE in `make check-harness` (`check_mechanism_stamps`), on
small hand-chosen patterns rather than on `bench/email`'s: a check whose
witness is a corpus pattern stops being a check the day engine selection
moves under it, which is exactly what happened to `factored` between
8da6120 and 692c2e8.

| kind | pattern / config | stamps |
|---|---|---|
| pure DFA | `foo[0-9]+bar`, auto | `engine=dfa`, `dfa_scan=unanchored`, `dfa_prefilter=memchr`, `dfa_table=premultiplied`; no `fast_*` |
| VM HYBRID | `a(b\|c)+d`, auto | `engine=vm`, `prefilter=hybrid`, `dfa_scan=unanchored`, `dfa_prefilter=memchr`, `dfa_table=premultiplied`, `fast_frames=1`, `fast_trail=3` |
| VM, no DFA scan | `a(b\|c)+d`, `--engine=vm` | `engine=vm`, `prefilter=none`, NO `_DFA_*` pair, `fast_frames=1`, `fast_trail=3` |
| provably-empty | `[^\x00-\xff]`, auto | `engine=dfa`, `dfa_scan=empty`, `dfa_prefilter=none`, `dfa_table=none` |

`abi` reads **8** on all four. `--engine=vm` disabling the DFA prefilter
(so the VM derives the whole span independently) is visible directly for
the first time: the same pattern is a HYBRID under `auto` and carries no
DFA scan at all under `--engine=vm`.

**`dfa_table` needs its own control, and has one.** pcrec's form census
measured `indexed` and `mixed` at ZERO corpus population — every ordinary
pattern is small enough that the pre-multiplied form wins — so a check that
only ever sees `premultiplied` cannot tell a working stamp from a constant,
and this bench would then be filtering on a column that never varies.
`check_deny_flag_controls` (`check_dfa_table_deny_flag` until [B18]) uses
`-fno-premul-table` (tuning.md §2.13, an answer-identity-preserving deny
flag) through `pcrec-local` to reach `indexed` on the census's own witness
pattern — and, since [B18], the same shape for every stamp the re-pin
added a deny flag for (next section).

### MEASURED at pin 36d5963, 2026-08-29 — the abi 9-11 stamps ([B18])

Asserted by VALUE in `make check-harness` (`check_mechanism_stamps`), on
the four kinds above plus an anchored `attempt` one, and — new — on the
bench's OWN patterns, because these are the rows pcrec's inbox
I-15/I-16/I-17 made predictions about (`LEDGER_STAMP_CASES`): on those a
corpus witness moving IS the finding.

| kind / pattern | config | engine | dfa_prefilter | offsets | dfa_match | K / why | caps (code / total) |
|---|---|---|---|---|---|---|---|
| `foo[0-9]+bar` | auto | dfa | memchr | none | **unwrapped** | — | — / 1,000,000 |
| `a(b\|c)+d` (hybrid) | auto | vm | memchr (the scan's) | **none** (present: a hybrid has the scan) | **absent**, `match_form` NULL | 8 / default | 500,000 / 1,000,000 |
| `a(b\|c)+d` | `--engine=vm` | vm | — (no scan) | absent | absent, NULL | 8 / default | 500,000 / 1,000,000 |
| `[^\x00-\xff]` (empty) | auto | dfa | none | none | **search-filter** | — | — / 1,000,000 |
| `^foo[0-9]+bar` (attempt) | auto | dfa | none | none | **search-filter** | — | — / 1,000,000 |
| loglines `uuid` | auto, nocaps | dfa | **offset-set-bounded** | **`0,8*,13`** | unwrapped | — | — / 1,000,000 |
| loglines `iso-ts` | auto, nocaps | dfa | **offset-set** | **`0,4*`** | unwrapped | — | — / 1,000,000 |
| loglines `stack-frame` | auto, nocaps | dfa | **offset-set-bounded** | **`0,1*`** | unwrapped | — | — / 1,000,000 |
| loglines `ipv6` | auto | dfa | byte-class | none | unwrapped | — | — / 1,000,000 |
| loglines `kv-quoted`, `bignum`, `hex32-id` | auto | dfa | byte-class-bounded | none | unwrapped | — | — / 1,000,000 |
| loglines `ipv4` | auto | dfa | byte-class | none | unwrapped | — | — / 1,000,000 |
| loglines `http-5xx` | auto | dfa | memchr-bounded | none | unwrapped | — | — / 1,000,000 |
| loglines `level-context` | **auto, nocaps** | **vm** (was did-not-compile at 35e1ab1) | — (no scan; `RX_VM_PREFILTER none`) | absent | absent, NULL | 8 / default | 500,000 / 1,000,000 |
| email `orig`, `factored` | auto, nocaps | dfa | byte-class (plain) / byte-class-bounded (`\z`) | **none** (declined: `@` sits at a variable offset) | unwrapped | — | — / 1,000,000 |
| email `floor` | auto, nocaps | dfa | memchr / memchr-bounded | none | unwrapped | — | — / 1,000,000 |
| every pattern | `--engine=vm` | vm | — | absent | absent, NULL | **8 / default** | 500,000 / 1,000,000 |

`abi` reads **11** on all of them. The `\z` form of every DFA artifact
carries the same offsets as its plain form and the `-bounded` prefilter
value (the [B16] asymmetry, unchanged: `iso-ts` is `offset-set` plain and
`offset-set-bounded` under `\z`); `uuid` and `stack-frame` are `-bounded`
in BOTH forms because their `\b` is a word-context accept.

**Every I-15/I-16/I-17 prediction about a stamp VALUE held**: the three
offset strings, the six declined loglines rows, both email patterns
declined, `unwrapped` on every DFA artifact of both sub-benches,
`K=8`/`default` on every VM artifact, 54/54 emits accepted, and
`level-context` under `auto` compiling as a VM artifact whose diagnostic
is `RX_ENGINE_WHY: dfa overflowed: >32000 states at pattern offset 0`
(the [SEL-1] fallback; Frank's ask (b) has its first row). Three things
the inbox said that the artifacts and the spec say differently:

1. **`RX_MAX_EMIT_CODE_BYTES` is NOT on every artifact.** I-17 (4) and
   pcrec `limits.md` §8 say both caps are stamped "on every artifact";
   the artifacts (and `match_api.md` §6.3 + `artifact_size_term.md` §7.1,
   which say "VM-artifact-scoped for the first two … `_MAX_EMIT_BYTES` is
   on BOTH engines") put `_CODE_BYTES` on VM artifacts only. The adapter
   follows the artifacts; `limits.md` §8's sentence is the stale one.
2. **The registry's `size-term` axis carries no `stamp_value`** for
   `RX_UNROLL_K_WHY` (both rows empty), although the macro is name-valued
   (seven values). `unroll_k_why`'s declared set is therefore the spec's,
   and `registry_check` cannot cover it. Likewise the `table` axis lists
   only the two candidates the selector walks; `none` (an `attempt` /
   `empty` scan, measured above) and `mixed` are OUTCOME values the
   registry does not enumerate (`adapter.REGISTRY_OUTCOME_VALUES`).
3. **Registry.md §6 says "45 rows / 18 axes"**; the live dump at 36d5963
   prints 47 / 19 (I-17's number), the `size-term` axis being the new one.

### The deny-flag controls at 36d5963 ([B18])

Each of the four stamps whose corpus population is one-sided has a deny
flag that reaches the OTHER value on a real artifact, and
`check_deny_flag_controls` proves each, through `pcrec-local` at the
pin's binary, with the flag's SPELLING read from `list_axes.tsv` (the
axis's order-1 row) rather than typed:

| axis / flag (bit) | witness | default | denied |
|---|---|---|---|
| `table` / `-fno-premul-table` (15) | `(?:[a-z]+)@(?:[a-z]+)` | `dfa_table premultiplied` | `indexed` |
| `prefilter` / `-fno-offset-skip` (16) | loglines `uuid` | `offset-set-bounded`, offsets `0,8*,13` | `byte-class-bounded`, offsets `none` (TWO pairs move: the iff seen from the flag's side) |
| `match` / `-fno-anchored-dfa` (17) | email `floor` | `dfa_match unwrapped` | `search-filter` (and the artifact is 4,824 B smaller: the third machine is gone) |
| `size-term` / `-fno-size-term` (18) | email `orig`, `--engine=vm` | `unroll_k_why default`, K 8 | `denied`, K 8 (the flag denies the SELECTION; nothing was selected here, so K does not move) |

`--unroll=4` on the same VM artifact reads `unroll_k 4` / `option`, the
third value reachable on this corpus; `size-model`, `size-model-declined`,
`cap-rescue` and `capacity-declined` need a pattern over the 120,000-code-
byte threshold, which nothing in either sub-bench is ([B11.4]
bounded-repeat is where they will first be seen).

### MEASURED at pin 96e44c2, 2026-08-30 — the abi-12 stamps ([B19])

Asserted by VALUE in `make check-harness` (`check_mechanism_stamps`), on
the kinds above plus two new ones, and on the ledger rows pcrec's inbox
I-18 made predictions about. `abi` reads **12** on all of them;
`PB_SHIM_MIN_ABI` stays 10.

| kind / pattern | config | engine / `engine_sel` | `prefilter` | `vm_prefilter_lang` / `_why` | emit / code bytes |
|---|---|---|---|---|---|
| `foo[0-9]+bar`, `[^\x00-\xff]`, `^foo[0-9]+bar`, every loglines/email DFA row | auto | dfa / **selected** | — | absent (not a hybrid) | e.g. email `orig` 81,673 / 13,146 |
| `a(b\|c)+d` (hybrid) | auto | vm / selected | hybrid | **exact** / `no counted repeat` | 26,267 / 22,745 |
| `a(b\|c){2,5}d` (hybrid, a counted repeat) | auto | vm / selected | hybrid | **exact** / `exact` | 26,317 / 22,795 |
| `a(b\|c)+d`, email `orig`, loglines `level-context` | `--engine=vm` | vm / **forced** | none | **absent** (no prefilter, no language) | `level-context` 29,270 / 28,807 |
| loglines `level-context` | **auto, nocaps** | vm / **collapsed-prefilter** | **hybrid** (was `none` at 36d5963) | **count-collapsed** / `dfa overflow retry, exact nfa 462` | 75,812 / 33,983 |
| bounded `cls-upto-32768` (`[a-z]{0,32768}`) | auto | vm / **collapsed-prefilter** | hybrid | count-collapsed / `dfa overflow retry, exact nfa 65538` | 32 KB (a `[a-z]*` prefilter; the set's predicted first refusal, RESCUED) |
| bounded `cls-upto-16384`, plain | auto | dfa / selected | — | absent | **724,699 / 11,589 — WARNS** (`warned_emit_bytes 724699`; over `--warn-emit-bytes=250000`; outcome `compiled`) |
| bounded `cls-upto-16384`, `\z` form | auto | vm / **collapsed-prefilter** | hybrid | count-collapsed / `dfa overflow retry, exact nfa 32771` | 26,128 / 22,617 — the K7 element budget, not the state cap (`RX_ENGINE_WHY "dfa overflowed: subset construction exceeds 48000000 state-set elements"`) |
| K41's fuzz-gate witness 2 (the SIZE-CAP rung) | auto | vm / **selected** | hybrid | count-collapsed / `size cap retry, exact 671050 > 500000` | 158,756 / 152,409 (the exact artifact was refused at 671,050 code bytes) |

**I-18 (ii)'s prediction for `level-context` HELD to the letter**: engine
`vm`, `_ENGINE_SEL collapsed-prefilter`, `_LANG count-collapsed`,
`_LANG_WHY "dfa overflow retry, exact nfa 462"` (the `\z` form reads
`463`). So did (v)'s class-ladder rows the check reaches (32768 rescued as
a collapsed-prefilter hybrid at `exact nfa 65538`; 16384 a DFA that
warns; the emitted byte count differs from the table's 725,692 because
the adapter names its files `artifact.c`/`.h` and the count includes the
emitted `#include` line). Four things the inbox said that the artifacts
and the spec say differently — each now a check that asserts what IS
true:

1. **The language pair is NOT on every VM artifact.** I-18 (2) says "on
   every VM artifact"; match_api.md §6.3 ("on every artifact with a VM
   PREFILTER DECISION that came out hybrid … and on no DFA artifact") and
   the forced artifacts say VM HYBRIDS only. `STAMP_SCOPE`'s `vm-hybrid`
   scope is exclusive in both directions, and the [B18]-style scope check
   proves it on 5 hybrids vs 17 others. The letter's "`--engine=vm` →
   `sel=forced`, `lang=exact`" is therefore half right: `forced`, and NO
   `lang` at all.
2. **`-fno-prefilter-collapse` does not turn every rescue into a
   refusal.** limits.md §8 says which: the [SEL-1] rung's alternative is
   NO PREFILTER, the size-cap rung's is the cap's refusal. Measured:
   `level-context` denied → `overflowed-dfa` / `prefilter none` / no
   language pair (the 36d5963 shape; still `compiled`); K41 witness 2
   denied → `did-not-compile`, "pattern too large: 671050 bytes of
   emitted code (limit 500000)". Both are `check_deny_flag_controls` rows.
3. **The size-cap rescue stamps `engine_sel "selected"`**, not
   `collapsed-prefilter` — match_api.md's table reserves that token for a
   DFA BUILD overflow, and an emitted-size refusal is not one. Frank's
   ask (b) bucket (`_ENGINE_SEL not in (selected, forced)`) therefore does
   NOT see this rescue; its only structured trace is `_LANG_WHY`'s
   `size cap retry` prefix, which is why `vm_prefilter_lang_why` is
   recorded as its own pair and the reporter's legend note names the gap.
   The `bucket:` check asserts the bucket is exactly the two state-cap
   rescues and that the size-cap witness is outside it. An outbox item.
4. **`_LANG_WHY` has a sixth value**, `no counted repeat` (a hybrid with
   nothing to collapse), beside I-18's `exact`; a `string` pair, not an
   enum.

**The two source-bytes pairs and the warning ((d), (e)).** `emit_bytes` /
`emit_code_bytes` are measured by `adapter.emit_size()`, a port of pcrec
`src/core/compile.c`'s `emit_size_measure` (the ONE definition the two
caps enforce and the size log / [ART-SIZE] census use: total minus comment
bytes; that minus `static const … rx_*[N] = {` initializers, a
computed-goto jump table's one-liner included), summed over the `.c` and
`.h` as pcrec sums its two buffers. The control that the port IS the
definition: `_emit_facts` refuses any compile whose `--warn-emit-bytes`
line disagrees with it, and `check_emit_size_port` forces that line at
`--warn-emit-bytes=1` on four kinds × two forms (a table-dominated DFA, an
`attempt` DFA with the one-line jump table, a hybrid, a forced-collapse
hybrid) — 8/8 byte-exact — plus a hand-classified probe (a comment inside
a table, a `= {` that is not `static const`, a block comment closing on a
later line). `warned_emit_bytes` is present ONLY where the line fired; the
line itself is appended to the compile row's `diagnostic` after
`RX_ENGINE_WHY`; the exit code and the artifact are what they would have
been (limits.md §8: never a refusal). On both flat sets nothing warns at
the default 250,000; on bounded, `cls-upto-16384`'s plain form does.

### The deny-flag controls at 96e44c2 ([B19])

`check_deny_flag_controls` grew a sixth column (`deny` / `force`) because
the `prefilter-lang` axis's order-1 row carries BOTH spellings in one
`cli_flag` cell (`-fno-prefilter-collapse / -fprefilter-collapse`): the
flag is picked by prefix, and the registry's `stamp_value` is checked
against the arm in which that candidate was CHOSEN (the default arm of a
deny, the flagged arm of a force). The four [B18] rows are unchanged.

| axis / flag (bit) | witness | default | flagged |
|---|---|---|---|
| `prefilter-lang` / `-fno-prefilter-collapse` (19) | loglines `level-context` | `count-collapsed` / `dfa overflow retry, exact nfa 462`, `collapsed-prefilter`, `hybrid` | language pair ABSENT, `overflowed-dfa`, `none` — the [SEL-1] rung denied drops the prefilter (THREE pairs move: the scope iff seen from the flag's side) |
| `prefilter-lang` / `-fno-prefilter-collapse` (19) | K41 witness 2 | `count-collapsed` / `size cap retry, exact 671050 > 500000` | **REFUSED**, `did-not-compile` "pattern too large … (limit 500000)" — the size-cap rung denied restores the cap's refusal |
| `prefilter-lang` / `-fprefilter-collapse` (20) | `a(b\|c){2,5}d` | `exact` / `exact`, `selected` | `count-collapsed` / `forced`, `selected` (the route token does not move: nothing overflowed) |

`overflowed-prefilter` (the VM already chosen, only its prefilter's DFA
overflowed) is the one `engine_sel` value no witness in reach produces —
noted, not asserted (still true at 263b013 and a7e0bdf, one of SEVEN
values).

### MEASURED at pin 263b013, 2026-08-31 — the [OPT-4.1] + [LIM-1] VALUES ([B22])

The pin adds NO stamp and NO abi (still 12); it adds two `RX_ENGINE_SEL`
VALUES, one `_LANG_WHY` value, and the `--list-limits` surface. Asserted
by VALUE in `check_mechanism_stamps` on the I-21-corrected DECLINE/KEEP
sets (stamped 11/11 as pcrec predicted — inbox I-23/I-25):

| kind / pattern (form) | `engine_sel` | `prefilter` | lang / why | notes |
|---|---|---|---|---|
| bounded `cls-upto-32768` plain AND whole | **`declined-nullable`** | none | **absent** (no pair) | was a 32 KB `collapsed-prefilter` hybrid at 96e44c2 — the artifact CHANGED KIND (I-22 (ii)); emit = code = 18,291 / 18,496 B (no table initializers at all) |
| bounded `cls-upto-16384` whole, `cls-lazy-16384` whole | `declined-nullable` | none | absent | the two other nullable declines; their PLAIN forms are unchanged (16384 = the DFA that WARNS, 724,699 B) |
| bounded ctx rungs ×4, plain | `collapsed-prefilter` | hybrid | count-collapsed / `dfa overflow retry, exact nfa 174 / 558 / 558 / 2094` | the KEEP set: minw 8, non-nullable |
| bounded `nest2-64` / `nest3-16` whole | `collapsed-prefilter` | hybrid | count-collapsed / `exact nfa 8258` / `8466` | minw 1, non-nullable (the I-21 CORRECTION's two rows; nest3-16 is still the corpus's one K mover: K=1 / size-model) |
| loglines `level-context`, auto | `collapsed-prefilter` | hybrid | count-collapsed / `exact nfa 462` | unchanged from 96e44c2 |
| K41 witness 2 (the size-cap rung) | **`size-cap-retry`** | hybrid | count-collapsed / `size cap retry, exact N > cap` | [LIM-1]: its OWN token, replacing the `selected` mislabel O-8/O-10 flagged ([B19] finding 3, CLOSED) |
| `(x){0,5}` under `-fprefilter-collapse` | `selected` | hybrid | **exact** / **`nullable collapsed language`** | the flag reached a POLICY, not the collapse: the prefilter is kept on the EXACT language (tuning.md §2.17); a `check_deny_flag_controls` force row (`reg_arm skip`) |

Three readings a consumer of 263b013 records needs:

1. **The fallback bucket reads the VALUE, and nothing else.** Frank's
   ask (b) (`engine_sel not in (selected, forced)`) now covers all FIVE
   fallbacks, the size-cap rescue included; the [B19]-era rule that also
   bucketed a `selected` artifact on its `_LANG_WHY`'s `size cap retry`
   prefix (I-19 (3)) is RETIRED (inbox I-25). `ENGINE_SEL_FALLBACK` has
   five members; the reporter's `_engine_sel_display` follows.
2. **The plain and `\z` forms of the declined class rungs overflow by
   DIFFERENT caps**, read in `RX_ENGINE_WHY` (the diagnostic): plain
   `dfa overflowed: >32000 states` (`PCREC_MAX_DFA_STATES_TABLE`), whole
   `subset construction exceeds 48000000 state-set elements (K7)`
   (`PCREC_MAX_SUBSET_ELEMS`) — both now resolvable by name against
   `list_limits.tsv`. Asserted distinct.
3. **A declined artifact is read by "nullable AND no prefilter", never
   minw alone** (I-22 (iv)'s census caveat: three nullable hybrids have
   WORKING prefilters — the `$`-view shapes; `(x){0,5}` above is the
   in-reach witness of a nullable hybrid whose prefilter exists).

The REGISTRY moved 54 → 63 rows / 21 axes (the diff is list_axes.tsv's
header): `engine-route` 5 → 7 (the two new values), `size-term` 2 → 7
with `stamp_value` on every row ([B18]'s documented gap CLOSED — so
`RX_UNROLL_K_WHY` joined `REGISTRY_STAMP_PAIRS` and the `-fno-size-term`
flag row moved off order 1, which `check_deny_flag_controls` now finds
by its `cli_flag` cell), `table` 2 → 4 (the `none`/`mixed` OUTCOME rows;
`REGISTRY_OUTCOME_VALUES` is now empty). `list_definitions.tsv` is
byte-identical below its header. The same-pin emit-size re-comparison
(I-22 (ii)) is `check_emit_size_port`'s fifth witness: the declined
`{0,32768}` artifact, both forms, the pin's own `--warn-emit-bytes=1`
numbers vs the port, byte-exact, counting rule stated (comment-excluded,
`.c` + `.h` summed — pcrec opt41_report.md §15's "split `.c` + `.h`"
reading). `year4`'s +4,096 B (I-22 (iii)) is CLOSED by derivation:
docs/dev/measurements/2026-08-31-year4-elf-page-alignment.txt — ELF page
alignment triggered by the [B19] SHIM's own +384 B, pcrec's source +33 B,
and a one-shim control building both pins byte-identical.

### MEASURED at pin a7e0bdf, 2026-08-31 — the abi-13 stamp ([B25], [OPT-5] STEP 1)

The pin bumps the abi 12 → 13 for ONE new stamp, `RX_DFA_SCAN_EDGE`, and
is the first bump that changed a MACHINE: on any DFA scan whose machine
carries a counted class run, the run's interior states are deleted and
one in-loop bounded scan block replaces them. Asserted by VALUE in
`check_mechanism_stamps` on every stamp/ledger case (`abi` reads **13**
on all of them; `PB_SHIM_MIN_ABI` stays 10):

| witness | `dfa_scan_edge` | why that value |
|---|---|---|
| `foo[0-9]+bar`, `a(b|c){2,5}d` (hybrid), loglines `iso-ts`, `http-5xx`, bounded `nest2-64` plain + both nest wholes, bounded `grp-upto-1024` | **`range`** | a contiguous-class run collapsed — down to the unbounded ONE-STATE form (`[0-9]+`), tuning.md §2.18's own example |
| loglines `ipv6` | **`bitmap`** | the ONLY `bitmap` witness in reach: its hex class is not contiguous, so the edge's test is a 256-byte membership read (VALUE-addressed — the cursor stays the only loop-carried register) |
| `^foo[0-9]+bar` (attempt), `[^\x00-\xff]` (empty), K41 witness 2 (its prefilter scan is an `attempt` scan) | `none` | no loop-carried table load to shorten — the same `[0-9]+` run that stamps `range` unanchored |
| loglines `uuid`, `stack-frame`, `kv-quoted`, `bignum`, `ipv4`, `hex32-id`, both email patterns, `level-context`'s collapsed prefilter, the four bounded ctx rungs, `a(b|c)+d` | `none` | no run the pass takes (`hex32-id`'s 32-count hex run stays `none` where `ipv6`'s stamps `bitmap` — the selection is per RUN, pcrec's boundary to explain) |
| every `--engine=vm` artifact, every `declined-nullable` artifact | **absent** | no DFA scan, no stamp — the scope iff, both directions |

`mixed` is the one value no witness in reach produces (like
`overflowed-prefilter` among the route tokens) — noted, not asserted; the
registry's `scan-body` axis enumerates it as a `predicate` row, so
`registry_check` still covers the declared enum both ways.

**THE HEADLINE, and the acceptance window's size half (I-27 (2)/(5),
verified per rung):** the counted class ladder's emitted source is now
FLAT where it was linear in the count. Same method as every table here
(`artifact.c` naming; comment-excluded port bytes, `.c`+`.h` summed),
263b013 → a7e0bdf, plain forms under `auto`:

| rung | 263b013 emit/code | a7e0bdf emit/code | Δ total |
|---|---|---|---|
| `cls-upto-64` | 21,045 / 12,399 | 19,481 / 14,468 | −1,564 (−7.4 %) |
| `cls-upto-256` | 32,566 / 12,400 | 19,488 / 14,475 | −13,078 (−40 %) |
| `cls-upto-1024` | 80,228 / 12,401 | 19,495 / 14,482 | −60,733 (−76 %) |
| `cls-upto-4096` | 185,828 / 11,588 | 16,347 / 13,007 | −169,481 (−91 %) |
| `cls-upto-16384` | 724,699 / 11,589 | **16,352 / 13,012** | −708,347 (**−97.7 %, ×44**) |
| `grp-upto-1024` | 80,235 / 12,408 | 19,502 / 14,489 | −60,733 (O-11's ≡ cls-upto-1024 holds at this pin too) |
| `cls-atleast-4096` | 171,183 / 11,855 | 18,630 / 13,828 | −152,553 (−89 %) |

CODE bytes RISE ~+1.4-2.1 KB per rung (the edge's in-loop block is code
where the deleted states were table). Consequently **the DFA that WARNS
is gone**: `cls-upto-16384` plain compiled 724,699 B with the advisory
warning at every pin since [B19]; at a7e0bdf it is 16,352 B, silent, and
the warn-capture path's positive witness moved to the `-fno-scan-edge`
deny row (below). Its `dfa_prefilter none` / `dfa_match search-filter`
were already so at 263b013 (RE-MEASURED against the old binary — only
size, the warning and the new stamp moved). Compile TIME did not move
(~7 s both arms, MEASURED): the cost is DFA construction, which still
builds the run before `scanedge.c` deletes it.

**What did NOT move, asserted (I-27 (3): the caps fire DURING
construction, before the edge can act — [OPT-5] STEP 3, unchartered, is
the rung that moves them):** the four `declined-nullable` rows
byte-identical (18,291 / 18,496 / both 16384 wholes), the six
`collapsed-prefilter` keeps at the same exact-nfa whys (174 / 558 / 558 /
2094 / 8258 / 8466), the plain-vs-`\z` overflow ROUTES still distinct
(state cap vs K7), `cls-upto-65535` still refused by
`PCREC_NFA_MAX_STATES` 131072 with identical wording (now asserted BY
NAME in `check_mechanism_stamps` — the day that check fails with a
compiled artifact is the day STEP 3 lands), and every emit-size port
comparison byte-exact (10/10 + probe; K41 witness 2's `_LANG_WHY` count
moved 671,050 → 671,082, the stamp line's own bytes, absorbed by the
regex). Every hybrid/DFA artifact grows ~+32-38 B (the stamp line);
VM non-hybrids and declined artifacts do not move at all.

### The deny-flag control at a7e0bdf ([B25])

| axis / flag (bit) | witness | default | denied |
|---|---|---|---|
| `scan-edge` / `-fno-scan-edge` (21) | bounded `cls-upto-16384` plain | `dfa_scan_edge range`, 16,352 B, no warning | `none`, **724,737 B, the warning RETURNS** (`warned_emit_bytes 724737`) — the one DFA axis whose denial changes the MACHINE: the denied build is the pre-[OPT-5] compiler plus the stamp line |

The flag's registry row (the `scan-edge` axis's order-1 candidate)
carries NO `stamp_value` — the stamp lives on the companion `scan-body`
axis — which is the deny-table's "no stamp_value" note path, exercised
for the first time.

**Emitted-C size, 36d5963 → 96e44c2.** I-18 (1): "nothing that compiled
at 36d5963 changes language, size or speed by default" — true of every
artifact whose route is `selected` or `forced` (the abi-12 stamps are
three `#define` lines). The exception is the [SEL-1] fallback itself,
which now KEEPS a prefilter: `level-context` under `auto` went from a
32,761 B plain-VM `.c` to a 88,438 B hybrid (a count-collapsed prefilter
DFA's tables), `.so` 39,448 vs 26,480 for the forced VM. Not surveyed
beyond that row; the window's `emit bytes` column is the survey.

### RE-MEASURED at 35e1ab1: `bench/email`'s own artifacts

Compile-only facts (no timing, no measurement window). The `692c2e8`
column reproduces the table under "MEASURED against pin 692c2e8" above to
the byte, which is what makes the deltas trustworthy: same method, same
box, same command shape.

| pattern / form / config | 692c2e8 | 35e1ab1 | Δ | stamps at 35e1ab1 |
|---|---|---|---|---|
| `orig` plain / auto, nocaps | 44,786 | 74,593 | +29,807 (+66.6 %) | dfa, unanchored, byte-class, premultiplied |
| `orig` `\z` / auto, nocaps | 50,199 | 85,060 | +34,861 (+69.4 %) | dfa, unanchored, **byte-class-bounded**, premultiplied |
| `orig` plain / vm | 52,521 | 57,595 | +5,074 (+9.7 %) | vm, `RX_VM_PREFILTER none`, no DFA scan |
| `orig` `\z` / vm | 52,651 | 57,725 | +5,074 (+9.6 %) | as above |
| `factored` plain / auto | 45,453 | 75,260 | +29,807 (+65.6 %) | dfa, unanchored, byte-class, premultiplied |
| `factored` `\z` / auto | 50,866 | 85,727 | +34,861 (+68.5 %) | dfa, unanchored, **byte-class-bounded**, premultiplied |
| `factored` plain / vm | 65,288 | 70,362 | +5,074 (+7.8 %) | vm, `none`, no DFA scan |
| `floor` plain / auto | 13,318 | 16,466 | +3,148 (+23.6 %) | dfa, unanchored, **memchr**, premultiplied |
| `floor` `\z` / auto | 14,280 | 18,324 | +4,044 (+28.3 %) | dfa, unanchored, **memchr-bounded**, premultiplied |
| `floor` plain / vm | 19,647 | 19,739 | +92 (+0.5 %) | vm, `none`, no DFA scan |

Four things a reader of the re-pin's numbers needs:

1. **Engine selection did NOT move.** Every `auto` and `nocaps` artifact
   of all three patterns is still a DFA artifact, both forms — so
   `pcrec-auto-in` stays INERT on this sub-bench and the roster note above
   stands. `--engine=vm` still yields a NON-hybrid artifact
   (`RX_VM_PREFILTER "none"`), the corpus-wide behaviour pcrec documents
   for that flag, which is why the `vm` configs carry no `_DFA_*` stamps.
2. **The `\z` form's prefilter is now READABLE, and it is a different
   mechanism, not a different pattern.** The plain form stamps
   `byte-class` and the `\z` form `byte-class-bounded` (and `floor`:
   `memchr` vs `memchr-bounded`). That IS the plain-vs-`\z` skip-loop
   asymmetry the [B8] measurement had to establish by reading the emitted
   loop — under a `$`/`\Z`/`\z` view every skip stops one byte short and
   the `memchr` arm loses its early-out. A reader comparing the two forms
   must not attribute that difference to engine selection; the stamp now
   says so in the record.
3. **DFA artifacts grew far more than pcrec's I-11 predicted.** That note
   said "DFA artifacts +~5 KB (the accept table grows ×classes)"; measured
   here it is **+29.8 KB plain / +34.9 KB `\z`** on both email patterns
   (+66 %..+69 %) and +3.1/+4.0 KB (+24 %/+28 %) on the much smaller
   `floor` pattern. The span covers five pins, not [OPT-3] alone — see
   the attribution below.
4. **VM artifacts grew +5,074 B, flat**, on both patterns and both forms
   (and +92 B on `floor`), which is [OPT-1]'s deep tier as a second
   noinline function — I-11's "+1-2 KB" for the VM side, also low.

#### Where the growth came from (attributed pin by pin)

Compiled at each of the four pins that span the re-pin, in a scratch build
root, same command shape throughout (`orig` and `floor`, plain form):

| artifact | 692c2e8 (abi 3) | 6e8edfb (abi 6) | 3e0b256 (abi 7) | 35e1ab1 (abi 8) |
|---|---|---|---|---|
| `orig` / auto (DFA) | 44,786 | 44,957 **+171** | 72,452 **+27,495** | 74,593 **+2,141** |
| `orig` / vm | 52,521 | 57,595 **+5,074** | 57,595 **+0** | 57,595 **+0** |
| `floor` / auto (DFA) | 13,318 | 13,481 **+163** | 14,327 **+846** | 16,466 **+2,139** |
| `floor` / vm | 19,647 | 19,739 **+92** | 19,739 **+0** | 19,739 **+0** |

- **abi 4-6 costs a DFA artifact ~170 B** — the three stamps and the two
  `rx_info` pointers, which is what one would expect of them.
- **abi 7 ([OPT-3], the pre-multiplied tables) is the whole story on the
  DFA side, and it is not "+~5 KB": +27,495 B on `orig` (+61 %)** against
  +846 B on the much smaller `floor` pattern. It scales with the machine,
  as the mechanism says it should (the accept table grows ×classes) — the
  prediction in pcrec's I-11 appears to have been made against a pattern
  the size of `floor` rather than of `orig`. A VM artifact is untouched by
  it, because `--engine=vm` yields a NON-hybrid artifact here and a
  non-hybrid VM artifact contains no DFA table at all.
- **abi 8 ([ENG-FORM]) costs ~2.14 KB per DFA artifact, FLAT** (+2,141 on
  `orig`, +2,139 on `floor`) — the file-scope typedef and inline accessor
  block per machine. I-13 said "nothing you read" moved, which is true of
  every VALUE, and is what that note was about; the artifact still grew.
- **[OPT-1]'s deep tier costs a VM artifact +5,074 B on `orig`** and only
  +92 B on `floor` (a single-tier artifact: its stamped default already
  fits a page), and nothing after abi 6 moves a VM artifact at all.

The consequence for a re-pin report: the compile-cost columns will move on
the DFA rows by much more than the ±5 % pcrec's notes predict, and
`artifact bytes` ([B14] R7) is the column that says why.

### RE-MEASURED at 36d5963 ([B18], 2026-08-29): emitted-C size, 35e1ab1 → 36d5963

Compile-only, same method both columns (`-o artifact.c`, the bench's own
flag sets, the size of the `.c` as written — comments INCLUDED, which is
why these read ~1.4× pcrec's own `bench_acceptance.sh` numbers, which
count comment-excluded bytes: its `level-context` 22,905 B is this
table's 32,761 B). Every number here is 4 B below the [B16] table's
method on every row (a pattern-text difference in how the two scripts
invoked the CLI), so the DELTAS are the comparable quantity.

| pattern / form / config | 35e1ab1 (abi 8) | 36d5963 (abi 11) | Δ |
|---|---|---|---|
| `orig` plain / auto, nocaps | 74,589 | 88,719 | **+14,130 (+18.9 %)** |
| `orig` `\z` / auto, nocaps | 85,056 | 101,061 | **+16,005 (+18.8 %)** |
| `orig` plain / vm | 57,587 | 57,740 | +153 (+0.3 %) |
| `factored` plain / auto | 75,256 | 89,386 | +14,130 (+18.8 %) |
| `factored` `\z` / auto | 85,723 | 101,728 | +16,005 (+18.7 %) |
| `factored` plain / vm | 70,354 | 70,507 | +153 (+0.2 %) |
| `floor` plain / auto | 16,462 | 21,433 | +4,971 (+30.2 %) |
| `floor` `\z` / auto | 18,320 | 24,147 | +5,827 (+31.8 %) |
| `floor` plain / vm | 19,731 | 19,884 | +153 (+0.8 %) |
| loglines `uuid` plain / auto (offset-set) | 28,279 | 40,596 | +12,317 (+43.6 %) |
| loglines `iso-ts` plain / auto (offset-set) | 25,520 | 36,068 | +10,548 (+41.3 %) |
| loglines `stack-frame` plain / auto (offset-set) | 52,944 | 73,286 | +20,342 (+38.4 %) |
| loglines `ipv4` plain / auto (declined) | 23,053 | 30,345 | +7,292 (+31.6 %) |
| loglines `http-5xx` plain / auto (declined) | 40,096 | 59,177 | +19,081 (+47.6 %) |
| loglines `level-context` plain / auto | did-not-compile | 32,761 | now a VM artifact ([SEL-1]) |
| every VM artifact, both sets | | | **+153 B flat** (I-16 said +63 for abi 10, artifact_size_term.md +128 for abi 11) |

**DFA artifacts grew far more than I-15 + I-16 predicted** ("+1.4-1.9 KB
where the k-set is selected, +40 B declined" and "+2,605 B source median,
p99 +6.7 KB"): +14.1 KB on both email patterns (declined), +5.0 KB on
`floor`, +7-20 KB across loglines, with the `http-5xx` control (declined)
growing +19.1 KB. The pin-by-pin attribution is below; the reading is the
same as [B16]'s finding 3 — pcrec's medians are over a corpus of small
patterns, and the [ENG-ABS] third machine scales with the machine. The
`.o` delta is the smaller quantity (I-16: 2-11 % of the source delta —
the anchored table is verbose decimal C), and `artifact bytes` ([B14] R7)
is the column that says which.

#### Where the growth came from (attributed pin by pin)

Compiled at each of the three pins that span the re-pin, in a scratch
build root (`pin.sh --build-root`), same command shape throughout:

| artifact | 35e1ab1 (abi 8) | 8ab6152 (abi 9, [OPT-K]) | 808740c (abi 10, [ENG-ABS]) | 36d5963 (abi 11, [ART-SIZE]) |
|---|---|---|---|---|
| `orig` plain / auto (DFA, declined) | 74,589 | 74,629 **+40** | 88,685 **+14,056** | 88,719 **+34** |
| `orig` `\z` / auto | 85,056 | 85,096 **+40** | 101,027 **+15,931** | 101,061 **+34** |
| `floor` plain / auto (DFA, declined) | 16,462 | 16,502 **+40** | 21,399 **+4,897** | 21,433 **+34** |
| loglines `uuid` / auto (offset-set `0,8*,13`) | 28,279 | 30,488 **+2,209** | 40,562 **+10,074** | 40,596 **+34** |
| loglines `iso-ts` / auto (offset-set `0,4*`) | 25,520 | 27,222 **+1,702** | 36,034 **+8,812** | 36,068 **+34** |
| loglines `stack-frame` / auto (offset-set `0,1*`) | 52,944 | 53,061 **+117** | 73,252 **+20,191** | 73,286 **+34** |
| loglines `http-5xx` / auto (declined) | 40,096 | 40,136 **+40** | 59,143 **+19,007** | 59,177 **+34** |
| loglines `ipv4` / auto (declined) | 23,053 | 23,093 **+40** | 30,311 **+7,218** | 30,345 **+34** |
| `orig` plain / vm | 57,587 | 57,587 **+0** | 57,612 **+25** | 57,740 **+128** |
| `floor` plain / vm | 19,731 | 19,731 **+0** | 19,756 **+25** | 19,884 **+128** |
| loglines `level-context` / auto ([SEL-1] VM fallback) | did-not-compile | 32,608 | 32,633 **+25** | 32,761 **+128** |

- **abi 9 ([OPT-K]) costs exactly what I-15 said**: +40 B on every
  declined DFA artifact (the stamp line), +2.2 KB / +1.7 KB where the
  k-set is selected on `uuid` / `iso-ts` (I-15: "+1.4-1.9 KB") — and only
  +117 B on `stack-frame`, whose `0,1*` set has one verified offset. A VM
  artifact does not move (+0). It is also the pin at which
  `level-context` under `auto` starts compiling ([SEL-1]).
- **abi 10 ([ENG-ABS]) is the whole story on the DFA side**: +4.9 KB on
  the tiny `floor` pattern, +14.1 KB on both email patterns, +7.2 KB to
  +20.2 KB across loglines — the third (anchored) machine's table,
  scaling with the machine. I-16's "+2,605 B source median, p99 +6.7 KB"
  was over pcrec's corpus; every DFA artifact of both sub-benches but
  `floor` is above that p99. A VM artifact pays +25 B (I-16 said +63).
- **abi 11 ([ART-SIZE]) is +34 B per DFA artifact and +128 B per VM
  artifact, FLAT** — the design note's own estimate for the VM side
  (artifact_size_term.md §7: "≈ 130 B … +128 B on 1,689 artifacts") to
  the byte.

### MEASURED at pin 1989c62, 2026-09-01 — abi 14 + 15 in one change ([B26])

Two pcrec pins absorbed at once: cc/o42 (abi 14) and w12 (abi 15). Six
findings, each measured at the re-pin against the a7e0bdf binary in the
same run.

**1. THE EIGHTH ROUTE TOKEN HAS NO CUSTOMER IN THIS CORPUS.** The whole
`RX_ENGINE_SEL` census — 77 patterns × 2 forms (plain, `(?:…)\z`) × 3
engine modes (auto, nocaps, vm) = 462 cells per pin, across all four
sub-benches — is **byte-identical between a7e0bdf and 1989c62**:

| value | cells (both pins) |
|---|---|
| `selected` | 220 |
| `forced` | 130 |
| `collapsed-prefilter` | 24 |
| `declined-nullable` | 8 |
| `declined-nullable-default` | **0** |
| (pcrec refused) | 80 |

The predicted population — the `cls-*` hybrids O-10 measured at 1.2-9.9×
loss — does NOT stamp it, and the reason is structural: those patterns are
chosen as the DFA **engine** under `auto`, so they never reach a VM
prefilter decision to have one declined. [OPT-4.2] is real and works; this
corpus simply contains no shape that exercises it. **Consequence for the
window: there is no cls-* AFTER to read for [OPT-4.2].** A set that wants
one needs a VM-forcing construct (lookaround or a backreference) wrapped
around a nullable body.

**2. THE BY-VALUE WITNESS, and its one-character control** (hand-chosen,
in `STAMP_CASES` — the corpus has none):

| pattern | a7e0bdf | 1989c62 | emit total/code |
|---|---|---|---|
| `(?=abc)x*` | `selected`, hybrid, `lang=exact`, `dfa_prefilter none` | **`declined-nullable-default`**, prefilter `none`, **no language pair** | 25,897/22,605 → **18,682/18,682** (−27.8 %) |
| `(?=abc)x+` | `selected`, hybrid, `lang=exact`, `dfa_prefilter memchr` | unchanged | 26,272/22,952 → 25,967/22,647 |

The lookahead forces the VM and leaves the artifact hybrid-eligible; the
only thing that moves between the two rows is whether the body is
NULLABLE. The a7e0bdf row is exactly the useless filter [OPT-4.2] exists to
remove — a hybrid whose `dfa_prefilter` reads `none`. Both directions of
match_api.md §6.3's iff are asserted (prefilter `none`, language pair
ABSENT), and the `\z` form behaves identically (26,813 → 18,794).

**3. THE OLD RUNG-SCOPED VALUE IS STILL DISTINGUISHABLE.** All four
[B22] `declined-nullable` artifacts still stamp `declined-nullable` at this
pin — `cls-upto-32768` plain and whole, `cls-upto-16384` whole,
`cls-lazy-16384` whole — so the two values are told apart on real
artifacts, not by construction. The plain-vs-`\z` overflow ROUTES are
still distinct (state cap vs K7), and `cls-upto-65535` still refuses by
`PCREC_NFA_MAX_STATES` 131072 with identical wording.

**4. `nullable collapsed language` IS NOW UNREACHABLE — an ask for
pcrec.** [B22]'s force control for the collapse POLICY (`(x){0,5}` under
`-fprefilter-collapse` → `lang=exact` / `_why "nullable collapsed
language"`) FAILS at this pin, because [OPT-4.2] declines the prefilter one
step EARLIER: both arms now read `declined-nullable-default` with no
language pair, so the flag moves nothing. The gap is structural, not
accidental — the collapse lowers `X{m,n}` to `X{min(m,1),}`, which can only
introduce nullability when `m == 0`, and such a pattern's EXACT language is
nullable too. MEASURED over ten shapes chosen to separate the two
nullabilities (`(x){0,5}`, `a(x){0,5}`, `(x){0,5}a`, `(x){0,5}\1`,
`(?=y)(x){0,5}`, `(x){0,5}?y`, `(?:x|){0,5}`, `(x{0,3}){0,5}`,
`a(b|c){0,5}d`, `(x){0,5}(?:)`): every one either declines under [OPT-4.2]
or collapses cleanly with `_why "forced"`. None reaches the documented
value. The force-control row is RETIRED and
`check_opt42_preempts_collapse_policy` records the new behaviour in its
place, including the assertion that the flag is INERT on the witness — so
the day a reachable witness exists again (or pcrec retires the value) a
check says so by name. `-fprefilter-collapse` still works where the
language is non-nullable (`a(b|c){2,5}d` → `count-collapsed (forced)`),
which is what makes this a finding and not a broken flag.

**5. THE SIZE BOOKS MOVED UP, NOT DOWN — the brief's expectation was the
wrong sign.** w12's 519 B/artifact comment fix cannot move `emit_bytes` at
all: the measure EXCLUDES comment bytes by definition (`emit_size_measure`,
what the caps enforce). What DOES move it is abi 15's two new `rx_info`
members and their initialisers, and the movement is **+202 B, flat, on
every artifact whose route did not change** — measured on eleven ledger
patterns × two forms, on both engines, on hybrids and plain DFAs alike, and
on both arms of the `-fno-scan-edge` control:

| artifact | a7e0bdf | 1989c62 | Δ |
|---|---|---|---|
| `cls-upto-16384` plain (the collapsed DFA) | 16,352 / 13,012 | 16,554 / 13,214 | **+202** |
| the same, `-fno-scan-edge` (the warning returns) | 724,737 | **724,939** | **+202** |
| ctx rungs ×4, `level-context`, `nest2-64` / `nest3-16` wholes | — | — | **+202 each** |
| `year4` plain / whole | 20,855 / 21,608 | 21,057 / 21,810 | **+202** |
| `cls-upto-32768` plain / whole (declined) | 18,291 / 18,496 | **17,889 / 18,094** | **−402** |
| `cls-lazy-16384` whole (declined) | 18,615 | 18,720 | **+105** |

The DOWNWARD movement the brief predicted is real but is o42's, not w12's,
and it lands only where a prefilter is declined — dramatically on the
witness above (−27.8 %), modestly and unevenly on the already-declined
`cls-*` rungs. **Every expected number in `check_mechanism_stamps` and the
deny-flag table was re-derived at this pin**; the emit-size port agrees
with pcrec's own `--warn-emit-bytes` numbers byte-exactly on all 10
witness/form pairs plus the hand-counted probe.

**6. THE CLANG REFUSAL SET IS EMPTY.** `check_cc_axis`'s named
expected-refusal arm reports **0 refused / 8 agreed** at 1989c62 (clang
21.1.8) — at a7e0bdf it was the frameless-VM `&&label` incompatibility on
every artifact that never pushes a resume frame. [CC-CLANG] step 1 is in
this pin, and the three `-clang` configs now compile every artifact KIND.
The gcc and clang `.so` of each kind agree on every smoke row — answer,
span AND captures — and the agreement arm is non-vacuous (four VM kinds
among the eight).

**Also re-verified at this pin:** the `--features all` refusal wording
(`(?<...) requires module 'named-groups' (pattern offset 3)`; `\Q requires
module 'quoting'`), and the three registry archives (axes 69 → **70** rows
/ 23 axes, ONE new `engine-route` row at order 2 renumbering the six below
it; limits **45 rows byte-identical**; definitions **50 rows
byte-identical** — o42 and w12 added no numeric limit and no definition).

**[B39] at d34c9131 (abi 23) — 2026-09-06, the eleventh session.** A prep
lane (`b39prep`, 2026-09-05) drafted this re-pin from pcrec's source diff
334fd10e..d34c9131 before any build existed; the pin then ADVANCED from
the prep's 37f5ae02 to d34c9131 on Frank's ruling (inbox I-52; delta =
test/doc/check repairs + one `--list-syntax` description, abi 23
unchanged), was BUILT (`pin.sh d34c9131`, build/pcrec-d34c9131), and
every prediction the prep made held at the build. Registries: axes
74/25 → **76/26** (ONE new axis `cls-fold`, two `predicate` rows with no
stamp_value — axes_dump.c's only change), definitions **50 byte-identical**
for the sixth pin running (definitions.c / registry.c untouched; the
`\x{...}` move is parse.c's and `--list-syntax`'s), limits 55 → **56**
(`PCREC_MAX_AUTO_DFA_ELEMS` 30,000,000 inserted after
`PCREC_MAX_SUBSET_ELEMS` — [LIM-2] N1 — and FOUR rows re-worded: three as
raise-able via the new `--max-nfa-states` / `--max-dfa-states-goto` /
`--max-subset-elems` flags, values unchanged; `PCREC_MAX_DFA_STATES_TABLE`
desc "NOT RAISABLE"). Shim floor STAYS 16 (abi 23 adds one macro, no
rx_info field): the abi-sabotage arms and every pre-existing stamp row
passed unchanged. `RX_VM_CLS_FOLDS` measured on 35 VM artifacts incl.
hybrids (values {0, 3, 26}), never on 26 DFA ones. Witness `(?i)abc`
forced-VM: folds 3, three `(byte | 0x20) == lower` test sites, 0
class_bitmap tables, emit 18,045 B; under `-fno-cls-fold`: folds 0, 3
bitmap tables, emit 18,196 B (+151); controls `x[ac]y` / `` x[@`]y ``
forced-VM: folds 0, emit 18,261 B each. The corpus census confirms
`(?i)` appears in altwide's ci-256 / ci-512 ONLY (no other two-letter
class anywhere else), so no other corpus artifact stamps folds > 0
under `auto`. Corpus witness altwide ci-256 forced-VM: folds 26,
program 351,053 B, emit 359,502 B (from 451,050 at 334fd10e: −20.3 %,
the fold-pair lowering's own shrink — pcrec's I-49 witness reported
__TEXT −31 % on its own box), 1,842 test sites over 26 constants, 0
bitmap tables; under the denial folds 0 (size back up). Size books:
every fold-free VM artifact +26 B exactly (the `RX_VM_CLS_FOLDS` stamp
line), every DFA artifact UNMOVED (`.abi = 23` is the same length).
The ONE finding the prep did not predict: bounded cls-upto-32768's
`(?:...)\z` whole-subject form under auto now overflows on [LIM-2]
N1's 30,000,000-element budget (`RX_ENGINE_WHY` names it) where
334fd10e read a 48,000,000-element K7 budget — 30M < 48M so N1 fires
first; same outcome (declined-nullable, VM built), a different limits
row by name, artifact +4 B (18,485 → 18,489); the plain form's >32000
STATE-cap route is unmoved — an ask for pcrec (outbox O-18). The
`--features all` refusal wordings, ci-512's refusals, the DECLINE/KEEP
sets and the 65535 wall are all unchanged from 334fd10e; every other
334fd10e stamp value held.

**[B37] at 334fd10e (2026-09-05), the abi 17-22 re-pin.** Registries:
axes 72/24 → **74/25** (ONE new axis, `alt-island`, two `predicate` rows
with no stamp_value — the macro is a count); definitions **50 rows
byte-identical** for the fifth pin running; limits 45 → **55** (nine
`VM_ISL_*` / `VM_INLINE_CHAIN_MAX_BYTES` knees and budgets, [OPT-EDGE] STEP
1.1's `PCREC_MIN_SCAN_CHAIN` 2, and `PCREC_MAX_SCAN_EDGES`'s desc reworded:
an edge costs NO compare on the generic path since the dispatch). The
`--features all` refusal wordings re-verified (`named-groups` offset 3,
`quoting` offset 0). The size books: +275 B flat on every plain frameless
VM artifact (three stamp lines + the `forward` chain), +31 B on every
edge-free DFA artifact (the folds line), the edge dispatch's own bytes on
edge-bearing machines (iso-ts +1,468 over 8+4 edges; `foo[0-9]+bar` +384),
and the fold witnesses SHRINK in the OBJECT rather than the source
(cls-upto-4's `-O2` object: `.text` 681 → 537, `.rodata` 580 → NONE;
dig-upto-16 forced-VM `.text` 1,449 → 633 — I-41 predicted 627 → 47 and
1,561 → 1,417 on pcrec's own gcc; the direction reproduces, the numbers are
this box's). The `-fno-scan-edge` deny row's denied arm 367,390 → 252,587
(folds 2 → 1: the restored tables fold where uniform) and STILL warns at
the 250,000 default, by 2,587 B. The clang refusal set stays EMPTY. The
65535 NFA wall, the plain/`\z` overflow routes and every 288d505 stamp
value are unchanged.

**[B42] restart step (4) at cd371441 (abi 25) — 2026-09-16, lane
b42repin.** Two real pcrec abi steps past d34c9131's 23, NOT zero as
inbox I-68 first stated — read verbatim from pcrec's own (read-only)
history rather than diagnosed: abi 23→24 is [K50-NULLGATE]'s
caller-startpos boundary guard (`RX_STARTPOS_GUARD` + the shared
`PCREC_ERR_STARTPOS` = −7); abi 24→25 is [PORTFIX], a gcc-16-vs-clang21
label-then-declaration portability fix in the DFA scan-edge emission.
Registries: axes 76/26 → **78/27** (ONE new axis, `startpos-guard`, two
`predicate` rows — `guarded`/`permissive`, no stamp_value, deny
`-fno-startpos-guard` bit 25); definitions **50 rows byte-identical**
for the SEVENTH pin running; limits 56 → **57** (`PCREC_STARTPOS_GUARD_
TEXT_MAX` 1024, `identifier cap`). `struct rx_info` is byte-identical
(no member added — diffed field for field at the build): the shim floor
STAYS 16. `--list-schema` archived for the FIRST TIME (the SEVENTH
registry surface; cd371441 is the pin that shipped the query). On BYTE
encoding (this bench compiles no other) `RX_STARTPOS_GUARD` reads
`"permissive"` on every artifact and no runtime guard is emitted at all
(match_api.md §3.1: "costs a byte-compiled caller nothing").

**THE SIZE BOOKS, decomposed into two named, independently-measured
additions** (every affected `tools/selfcheck.py` witness re-derived by
compiling both pins with a MATCHING output basename and diffing
comment-excluded `emit_size()` directly — not by inference; see
`B42_STARTPOS_GUARD_LINES` / `B42_PORTFIX_SEMI_PER_MACHINE` there):

- **+161 B FLAT, both engines, any route** — one new macro line in the
  `.c` (`#define RX_STARTPOS_GUARD "permissive"`, 39 B with its
  newline) and one new shared error-code line in the `.h`
  (`#define PCREC_ERR_STARTPOS (-7)  /* ... */`, 122 B with its
  newline) — NEITHER line is prose by `emit_size()`'s own rule (a line
  is prose only when its first non-blank byte OPENS a block comment;
  both open with `#define`), so both count in full, in BOTH
  `emit_bytes` and `emit_code_bytes`. Verified on a non-hybrid
  forced-VM witness (`foo|bar`, no DFA scan at all: 18,637 → 18,798)
  and on both VM-declined-nullable bounded ledger rows (18,280 →
  18,441; 18,489 → 18,650).
- **+2 B PER DFA SCAN-EDGE-BEARING MACHINE** ([PORTFIX]'s own fix: one
  trailing `;` added to each of that machine's two labels,
  `<mach>_scan_views:` and `<mach>_scan_edge:`) — MEASURED on
  `[a-z]{0,64}` (pinned, so no reverse machine, but TWO scan-edge
  machines: forward search + the anchored match-here one): all four
  labels gain a `;`, +4 B on top of the flat 161 (16,558 → 16,723,
  +165 total) — and on bounded's `cls-upto-16384` (`dfa_match
  search-filter` + `dfa_start pinned`: exactly ONE scan-edge machine,
  its anchored one never built and its reverse one elided): only that
  machine's two labels move, +2 B on top of 161 (13,305/11,828 →
  13,468/11,991, +163 total AND code). A non-hybrid VM artifact and a
  declined-nullable one have NO DFA scan machine at all, hence 0× this
  term — confirmed above.

**THE ADAPTER-SIDE finding, and why the check crashed before this
lane's fix.** Match_api.md §6.3's `size-cap-retry` table CHANGED between
d34c9131 and cd371441 ([K53-SELRETRY], 2026-09-10): a SECOND rung now
reaches the value, on a DFA artifact whose OPTIONAL anchored
match-here machine was dropped to fit an emitted-size cap (legible as
`RX_DFA_MATCH "search-filter"`, no VM prefilter at all) — distinct from
the pre-existing VM-hybrid rung (`RX_VM_PREFILTER "hybrid"` +
`_LANG "count-collapsed"`), and mutually exclusive with it by ENGINE.
`_check_agreement`'s single-armed check (unchanged since [B22]) refused
every real `size-cap-retry` artifact whose route is the new DFA rung —
crashing `check_mechanism_stamps` before it could print a single FAIL
line. Fixed as a two-armed OR exclusive by engine, citing the updated
table verbatim in the code comment at the point of the check. No
committed record is affected (this pin has not been measured into
`store/` yet); the crash was compile-time only, inside `make
check-harness`.

**[B42] runbook step 4 at a770139e (abi 25 UNCHANGED) — 2026-09-16
evening, the manager (inbox I-71, the O-29 fix pin).** The pin advances
cd371441 → a770139e carrying pcrec's two batteried merges: `lane/o29fix`
(the `--list-source` S0 blank/comment attachment close now runs the
general RXT_CLOSE_FRAME loop instead of a bare depth reset, so every
block's pending `provenance`/`variant` sub-block reaches its `#section`
rows — the O-29 silent loss; `cases` and aux `ext` measured immune on
pcrec's side) and `lane/k57fix` (a block-scalar content line shallower
than the first line's depth now REFUSES by name, class `value-shape` —
the K57 caveat lifts). PARSE-LAYER ONLY, measured not assumed: rx_info
abi reads 25 on the plain `abc` witness, the shim floor STAYS 16, and
all four registry surfaces (axes 78/27, definitions 50, limits 57,
schema 70) are BYTE-IDENTICAL below their re-stamped source headers to
the cd371441 archives — no axis, limit, definition or schema row moved,
so every stamp table, size book and deny-control row above stands
unedited at this pin. Verified on our side by the O-29 verify chain
(docs/dev/measurements/2026-09-16-o29-verify-a770139e.txt): the 3-block
repro 3/3, the 64-block corpus dump 64/64 provenance rows, all four
#section kinds present per block, the NUL refusal unchanged, and the
K57 positive witness refusing with its control loading. Catalogue 1.3
(`[[pin_order]]` append). Sixteen pinned configs, unchanged.

**[B42]-tail re-pin at cf0962e3 (abi 26) — 2026-09-17, lane b45repin
(inbox I-73, the dial+K59 checkpoint pin).** The pin advances
a770139e → cf0962e3 carrying pcrec's `lane/k59rung` merge (which itself
carries `lane/dialimpl`): [OPT-DIAL] `--tune` end-to-end (the ratified
five-position table, the `RX_TUNE` stamp, the file-wins-over-CLI
diagnostic, abi 25→26) plus K59 FIXED by the premul drop-ladder rung
with its ladder-wide verbose rescue note. Certified by pcrec's own solo
battery (`battery_20260917_102334`, 10:23–16:53 EDT: strict/axes/san/
lint/mech all rc=0, mech 261 rows with 0 unexpected/0 anomalies). rx_info
abi reads 26 on the plain `abc` witness (`#define RX_TUNE "balanced"`
present); the shim floor STAYS 16 (no `rx_info` field moved — [OPT-DIAL]
and K59 are a stamp macro plus a compile-time selection rung, neither a
struct member). THREE of the four registry surfaces are BYTE-IDENTICAL
below their re-stamped source headers to the a770139e archives:
`list_axes.tsv` (78/27, unchanged), `list_definitions.tsv` (50 rows, the
ninth pin running), `list_limits.tsv` (57 rows — the dial's knees, if
any, are not in `limits.def`). **`list_schema.tsv` gained ONE row**, 70
→ 71 data rows (`# schema-rows: 66` → `67`): `config tune <position>`, a
config-scoped `.rxt` directive at wave 1 — [OPT-DIAL]'s OWN grammar
addition (docs/spec/rxt_format.md's "tune <position>" section, D93's
file-wins rule), landing in the same train as the stamp. This is the
ONE registry delta this re-pin found beyond the stamp+abi-digit movers
I-73 predicted, and it is EXPLAINED (verified against pcrec's own
read-only `docs/spec/rxt_format.md`), not absorbed silently.

**Corpus-wide byte identity, confirmed twice.** pcrec's own sweep
(`docs/dev/dialtrain_byteid.md`, read-only: 1,500 of 3,938 pattern lines
built at both the branch point and the merge move, every one by exactly
+27 bytes, zero exceptions, zero newly-fixed/newly-broken patterns) is
corroborated here on four bench-representative witnesses spanning every
artifact kind this file's tables track — a forced-VM non-hybrid
(`foo|bar`), a plain DFA, a VM HYBRID (`a(b|c)+d`), and a scan-edge-
bearing DFA with TWO scan-edge machines (`[a-z]{0,64}`, pinned): all
four read +27 B on the `.c`, +0 on the `.h`, and a byte diff shows only
the `RX_TUNE` macro line and the `.abi` digit (25→26, same character
count) moving. **The size books move by a SINGLE flat constant,
`B45_RX_TUNE_STAMP_LINE = 27`** (`tools/selfcheck.py`), added exactly
once per artifact regardless of engine, route or scan-edge-machine
count — simpler than the previous re-pin's two-term decomposition
(`B42_STARTPOS_GUARD_LINES` + `B42_PORTFIX_SEMI_PER_MACHINE`), because
this stamp is a single file-scope `#define` rather than a per-machine
label edit. The cap-adjacent size-drop rescue I-73 promised WAS
observed — by the full `make check`'s own [B31] premise arm, not by
the four witnesses (none sits near a cap): altwide `wb-512` under
`pcrec-auto`, the cap control's refusal witness since cd371441, now
COMPILES at the default cap (905,834 emit-measure bytes, 917,086 file
bytes, 2.3 s) under BOTH drop-ladder rungs — the [K53-SELRETRY]
anchored match-here machine drop AND K59's new premultiplied-table
drop, each with its own `pcrec: note:` line, plus the 250,000
advisory warning. The control's auto arm moved `wb-512` → `w-1024`
(refuses at 1,243,275 B in 5.6 s; compiles under the 8 MiB raise at
1,263,319 B in 2.8 s — both premises re-measured at the pin;
`tools/selfcheck.py` `_CAP_PAIRS`). The wider altwide
refusal-boundary re-derivation belongs to the next altwide window,
not this re-pin. Catalogue **1.4** (`[[pin_order]]` append:
`cf0962e3`). Sixteen pinned configs, unchanged.

**Re-pin at 25b1984f (abi 27) — 2026-09-20, lane b58repin (inbox I-77
(1), the [EMIT-VERB]/D112 pin).** The pin advances cf0962e3 → 25b1984f
carrying pcrec's [EMIT-VERB] change: emitted comments are OFF BY
DEFAULT (only the provenance line, now naming the abi, and the
`rx_info` ABI-block doc-comments survive); `-fcomments` restores the
full set, `-fno-comments` is the explicit default spelling, both
ordinary `axes.def` rows (D111: `axes.def` is now the ONE source
`--list-axes` reads). Also in this pin, landing in the same 332-commit
range: [REVW.4] (a CLI/config refactor pcrec states carries "no
surface change" for CLI diagnostics — true of wording, not of every
registry surface, below) and a new witness corpus
(`tests/base/opt41_rung_nullable_decline.rxt`).

**Registries.** `struct rx_info` is BYTE-IDENTICAL (diffed field for
field on the plain `abc` witness): the shim floor STAYS 16. Three of
the four surfaces move, all EXPLAINED by name, none silently absorbed:

- `list_axes.tsv`: 78/27 → **80/28**. TWO rows added, a new `comments`
  axis exactly matching I-77's own description — order 1
  `essential-only` (`PCREC_NO_COMMENTS`, deny bit 26, `-fno-comments`,
  THE DEFAULT) and order 2 `full` (`PCREC_FORCE_COMMENTS`, force bit
  27, `-fcomments`). Every other row byte-identical (one PROSE-ONLY
  edit inside pcrec's own header comment, `src/parse/axes_dump.c` →
  `src/dump/axes_dump.c` — the unrelated [REVW.3] dump-tier file move,
  not a machine-read column).
- `list_limits.tsv`: 57 → **58**. ONE row added, `PCREC_SIZE_TERM_BAR`
  (75, unit `percent`, kind `selection knee`, override `none`) —
  traced to pcrec commit `0b16b98c` ([REVW.4] item 1/F2), NOT
  [EMIT-VERB]: an already-live `#define SIZE_TERM_BAR_DEFAULT 75`
  (beside its one reader in `src/core/compile.c`) given a `limits.def`
  row so `--list-limits` reports it — pcrec's own commit message: "no
  value moved, no compile behaves differently, and what changed is
  that `--list-limits` now reports it," corroborated by its own
  `emit_sweep.py` self-check (0 movers at full corpus reach). `percent`
  also joins `limits.def`'s unit vocabulary as its first ratio-shaped
  unit.
- `list_definitions.tsv`: 50 rows, BYTE-IDENTICAL — the tenth pin
  running.
- `list_schema.tsv`: 71 rows, BYTE-IDENTICAL (the `config tune`
  directive [B45] added at cf0962e3 is unmoved).

**Size books: PROVEN UNCHANGED, not merely re-derived.** `emit_bytes` /
`emit_code_bytes` (`adapter.emit_size()`, the port of pcrec's own
comment-EXCLUDED `emit_size_measure`) were ALREADY a comment-excluded
metric at every prior pin, so the ~36% raw-source shrink [EMIT-VERB]
makes corpus-wide does not reach this project's size books at all —
MEASURED directly on four witness kinds (`foo|bar` forced-VM, `@`
plain DFA, `a(b|c)+d` VM hybrid, `[a-z]{0,64}` two-scan-edge-machine
DFA): `emit_size()` reads IDENTICAL totals at cf0962e3 and 25b1984f on
every one, while the RAW `.c`+`.h` byte count drops 34-38% (consistent
with pcrec's own -36.3% corpus figure). The compiled OBJECT is
byte-identical too: a `gcc -O2 -std=gnu11 -fPIC -shared` build of
`shim.c` over both comment styles of the `foo|bar` forced-VM witness
produces `.so` files that agree on every section (`.rodata`, `.data`,
`.symtab`, `.strtab`, `.dynsym`, `.dynstr`, `.comment`) with the SOLE
difference being one byte inside `.text` — the `abi` literal embedded
in a returned constant (`b81a000000` → `b81b000000`, 26 → 27, same
instruction length), which is the ordinary, expected consequence of
ANY re-pin and orthogonal to [EMIT-VERB]. `tools/selfcheck.py`'s
existing size-book constants (`B42_STARTPOS_GUARD_LINES`,
`B45_RX_TUNE_STAMP_LINE`, `B42_PORTFIX_SEMI_PER_MACHINE`) therefore
need NO new term at this pin — confirmed live: `bounded/cls-upto-64`'s
plain form (a witness with exactly this shape) measured
`emit_bytes=16750` through the real harness, matching
`16558 + B42_STARTPOS_GUARD_LINES(161) + B45_RX_TUNE_STAMP_LINE(27) +
2*B42_PORTFIX_SEMI_PER_MACHINE(2)` to the byte.

**The comment-text-grep hit list, and the fix.** Two probes in this
project read emitted COMMENT TEXT pcrec no longer writes by default,
neither with a stamp replacement: `adapter.py`'s `SCAN_EDGE_MARKER`
(`b"[OPT-5] SCAN EDGE:"`, the [B32] `scan_edges`/`scan_edges_match`
covariate — MEASURED: 2 → 0 occurrences on the `[a-z]{0,64}` witness
under the new default) and `tools/selfcheck.py`'s `"NO RESUME FRAME AT
ALL"` grep control on `RX_VM_FRAMELESS` (MEASURED: present → absent on
a forced-VM `foo|bar` witness). Neither has a pcrec integer-count
stamp to move to (`RX_DFA_SCAN_EDGE` is one SHAPE token per artifact,
not a count — see `scan_edge_counts()`'s own docstring for why that
matters). **Fix**: `EMIT_COMMENTS_FLAG = "-fcomments"` is now a FIXED
PROTOCOL TOKEN on every phase-1 `pcrec` exec (`adapter.py`, beside
`-p`/`rx`, never inside `cfg["flags"]`), restoring exactly the prior
comment behaviour. Proven inert on every measured quantity (the object
and size-book identity above), and invisible in testee identity by
construction: `build_flags`'s "pcrec flags" clause renders
`cfg["flags"]` only (the same reason `-p`/`-o`/`--` never appear
there), so `-fcomments` never reaches `config_extra`, `testee_id` or
`runtime_options`. Verified end to end via `quick` on
`bounded/cls-upto-64`: `scan_edges=1`, `scan_edges_match=1` (the
pre-pin value), `build_flags` carries no `-fcomments` clause.

**Grep census (the full hit list, step 5 of the ritual).** Searched
`pcrecbench/`, `testees/`, `tools/`, `catalogue/`, `schema/`, `bench/`
for emitted-comment-text dependence: the two hits above are the
COMPLETE set — no other check, probe or generator in this project
greps pcrec's emitted `.c`/`.h` for comment prose (`RX_ENGINE`-style
`#define` stamps and `rx_info` field reads, which this project depends
on far more heavily, are CODE, not comments, and are untouched by
[EMIT-VERB] by construction).

Catalogue **3.1** (`[[pin_order]]` append: `25b1984f`, MINOR — no
rule predicate/threshold/inputs/slots moved). Sixteen pinned configs,
unchanged.

## The engine-encoding axis: `-e utf8` ([B77] U2; utf8_set_v1.md §7.1/§7.2, F-C1)

pcrec compiles a pattern for ONE subject encoding, chosen per compile:
`-e byte` (the default, every config before [B77]) or `-e utf8` (UD §9.2
stage 2: a character is a UTF-8 sequence, `.` and classes step by
character, `(?i)` folds non-ASCII). `bench/utf8` needs the usual four
(`auto`, `nocaps`, `vm`, `vm-in`) compiled `-e utf8`, and those are four
NEW testees, not the old four measured on new text: two records that
differ only in encoding are two artifacts.

**Visible, never a protocol token.** `-e utf8` is spelled in each
config's `flags` — the ONE list feeding pcrec's argv, `build_flags` and
`runtime_options` (`{"name": "-e", "value": "utf8"}`) — the opposite of
`-fcomments`, which is deliberately invisible in `testee_id`.

**But `flags` alone would have COLLIDED (F-C1, the design panel's
blocker).** The id is derived from `config_extra` whole (record_schema.md
§6.4, X5), and before U2 no part of `compose_config_extra` scanned
`flags` for an encoding (`DENY_FLAGS` and `CAP_KEYS` are closed tuples
that do not know `-e`), so `pcrec-auto-utf8` and `pcrec-auto` would have
derived the SAME id and landed on top of each other in the store.
`effective_encoding(testee_id, flags)` is the recognition, in the shape
of `effective_denies` / `effective_caps`: it reads `-e X`,
`--encoding=X` and `--encoding X` off the EFFECTIVE flags (so
`$PCREC_LOCAL_FLAGS="-e utf8"` reaches `pcrec-local`'s id too), returns
the token `utf8` (an explicit `-e byte` is pcrec's default and the same
artifact: no token), and REFUSES by name an unknown encoding, two
spellings that disagree, or a trailing `-e`. The token is
`compose_config_extra`'s FIFTH part, LAST in chartering order (after
`cc`, the caps, the denials, `cflags`) — the slug only ever grows by
appending. `pcrec-auto-utf8` derives `pcrec_<pin>_auto-caps-simdna_utf8`.

**Nothing moved for the old configs**, checked by `make
check-harness`'s `check_encoding_axis`: a FROZEN table of every
pre-existing config's id shape and `config_extra` (all 25, every engine —
the six pcrec families plain/`-bigcap`/`-clang`/`-noedge`/`-align64`/
`-noisland`+`-noclsfold`, the `-in` pair and `pcrec-local` included), a
FROZEN COPY of the pre-U2 four-part composition checked against every
pcrec config's live `config_extra`, and every COMMITTED record a
pre-existing config derives re-deriving byte-identically (`build_flags`,
`runtime_options`, `config_extra`). The control: `^.$` over `é` (C3 A9)
answers `match [0,2)` on `pcrec-auto-utf8` / `pcrec-vm-utf8` and
`nomatch` on their byte siblings, as the UTF and byte oracles do.

**Capability declaration**, witnessed per (config, token) before
shipping — `docs/dev/measurements/2026-09-25-b77u2-utf8-witness-census.txt`
(the declaration table at its end is what `bench/utf8`'s `ext bench`
matrix transcribes): `utf8-encoding` and `ascii-class-scope` SATISFIED on
all four (`\w`/`\d`/`\s`/`[[:alpha:]]` ASCII-scoped under `-e utf8`);
`unicode-class-scope` NOT — pcrec has no UCP axis (UD §4.5) and the set's
`(*UCP)` spelling is refused (`(*...) requires module 'verbs'`, even under
`--features all`). Every Script / Script_Extensions spelling compiles and
answers EXACTLY as the libpcre2 oracle, U+0342 included (bare `\p{Greek}`
reads Script_Extensions, as PCRE2); `\p{InGreek}` refuses by name.
`unicode-properties` is DECLARED on all four, but on `pcrec-vm-utf8` /
`pcrec-vm-in-utf8` `\p{L}` and `\P{L}+` REFUSE at the 500,000-byte
emitted-CODE cap (563,569 / 1,117,090 B) — a SIZE refusal, not a missing
capability: utf8_set_v1.md §15 R4 / P7's finding, which the set must see
as first-class `did-not-compile` rows (the probe's size rule), never as a
declared absence. Under `auto` AND `nocaps`, `-e utf8` `\P{L}+` takes
41.1 s to EMIT (one DFA, 487,011 B, over the advisory
`--warn-emit-bytes`) and its `(?:…)\z` form 62.0 s (501,987 B) — one
timed run each, not a measurement, but a compile cost every trial of the
first window pays (`\p{L}`: 0.2 s, 767,323 B, also warns). Declarations: 14/20 (`auto`, `vm`, `vm-in`),
13/20 (`nocaps`, no `captures`); `non-utf8-subject` NOT by rule (a UTF-8
config's subject contract is valid UTF-8; the utf8 set runs none).

## `--utf8`: the character-boundary find-all advance ([B77] U1)

The driver protocol's `--utf8` flag (`pcrecbench/adapters.py`'s header;
`docs/design/utf8_set_v1.md` 8.4) switches the find-all EMPTY-MATCH
advance from `start + 1` to the next CHARACTER boundary -- pcrec
match_api.md S3.1.1's normative utf8 rule: from `start + 1`, skip every
byte in 0x80-0xBF, stop at the first byte outside that range or at the
subject's end (`utf8_next_start` in the driver, the same rule as
`oracle_pcre2.next_start`). `adapter.py` passes it iff the harness set
the handle's `utf8_advance`, which it does iff the pattern's ORACLE
OPTION WORD carries PCRE2_UTF (a set declaring `[expectations] encoding
= "utf8"`) -- so on every byte set the argv and the advance are exactly
what they were. Checked by `make check-harness`'s
`check_utf8_find_all_advance` (`x*` over a 1/2/3/4-byte-character
subject: 6 positions with `--utf8`, the UTF oracle's count; 12 without).

The flag moves the advance only; the artifact's encoding is its `-e`
at compile time (`-e utf8` configs are lane U2's, `utf8_set_v1.md` 7.2).
The rule coded in `driver.c` is the one a `-e utf8` artifact's own
`<prefix>_next_pos` implements; it is coded once per driver rather than
called, so every engine steps by the same code shape.

[B129] (2026-10-09): the driver takes `--prime` (driver protocol,
pcrecbench/adapters.py): one untimed execution of the timed loop's own
operation per subject, immediately before the first clock reading; absent,
byte-for-byte unchanged. Scratch tier only; `check_prime_flag`.

## The substitution tier ([B140] step 3, lane b140pcrec, 2026-10-25, pin 9ae59f5d4 / abi 84)

pcrec is the last library driver of the substitution set (`bench/subst`,
docs/design/subst_bench_v1.md 3.1). The contract is pcrec's
`docs/spec/subst_api.md` at the pin. A substitution cell compiles a NEW
artifact kind in `_compile_one(subst=...)`, three pcrec execs and one gcc:

1. the rx artifact for the case's PATTERN (the config's flags, as always);
2. `pcrec -p sub [--features subst-extended] -o sub.c --subst-file T` - the
   TEMPLATE, rendered by the harness in PCRE2's dialect (`${N}`,
   `\U${N}\E`, `${N:+yes:no}`; subst_api.md 2 is libpcre2 10.46's, D26)
   and read from `workdir/p-<case>/template`; `--features subst-extended` iff
   `workdir/p-<case>/template.flags` says `extended` (a one-line file
   `substrun.write_template` now writes beside the template), because every
   other pcrec option is REFUSED with `--subst`;
3. `pcrec --emit-support -o support.h`, included by `subst_shim.c` with
   `PCREC_SUPPORT_STATIC` (a private copy, no link clash);
4. `shim.c` + `subst_shim.c` into one `.so`. The `emit-c` compile phase is
   the SUM of the three pcrec execs (the compile row's diagnostic says so).

**Roster** (`Adapter.subst_support`): `pcrec-auto`, `pcrec-vm` and the two
size-first arms `pcrec-auto-sizefirst`, `pcrec-vm-sizefirst` (`subst_only`,
`subst_sizing = "first"`, `config_extra` word `sizefirst`, composed LAST).
Every other config is refused BY NAME with its reason - `pcrec-nocaps` (the
check refuses `ncaps == 0`, subst_api.md 3 para 10; cases 4/6/7 read groups),
the `-in` arms (replace-all drives `rx_info.next_n`, which takes no caller
buffer), `-utf8`, `-clang`, `-bigcap`, `-align64`, `-o<n>` and every deny arm
(crossing a matching-tier axis with the substitution tier makes cells no
comparison can attribute, BD3), `pcrec-dfa*` (a forced DFA refuses every
capturing pattern), `pcrec-local` (scratch tier). Widen the roster only when
a question needs an axis; the refusal text names this section.

**Sizing arms** (subst_bench_v1.md 3.1.1): bound = ONE `pb_subst_all` call
into a buffer of `n + 8 * oracle count + 1`; size-first = `out == NULL,
cap == 0` (the whole find-all renders its pieces once and sums them), then the
real call with `cap` = the returned length. Same artifact, same bytes; the
arms differ by the second find-all.

**Verified on acc-small** (check_subst.py section 12): all 8 cases agree by
sha256 on all four arms; case 6 (`\U$1\E`, `subst-extended`) and case 7
(the conditional, VM route: `RX_ENGINE vm`, `selected` under auto) are
`verified-small` in `bench/subst/divergences.tsv`; WITHOUT the module case 6
COMPILES (a backslash is an ordinary byte) and is a wrong answer the gate
catches. Under `pcrec-auto` the engine is dfa on cases 1, 3, 5b and vm on
2, 4, 5, 6, 7.

## The caller-VARIABLES path ([B148] L7, docs/design/unusual_set_v1.md 3.3; pcrec docs/spec/vars.md)

pcrec runs the `vars` members of bench/unusual NATIVELY (`--features all` includes `vars`): one compile, a var-bearing
artifact (`RX_NVARS` defined; VM route only, vars.md 7), the per-call `rx_var` array passed to `<prefix>_search` /
`_search_in`'s trailing `vars, nvars` pair. Changes (all additive; a var-free artifact's code is unchanged -- `PB_NOVARS`
expands to nothing there):
- `shim.c`: `PB_NOVARS` makes the pre-existing `pb_search` / `pb_search_in` link on a var-bearing artifact (they pass NO
  variables, so a bare `${name}` answers `PCREC_ERR_UNSET_VAR`); new exports at the END of the file `pb_vars_n`,
  `pb_unset_var_code`, `pb_vars_search`, `pb_vars_search_in`, with a `_Static_assert` that the driver's mirror struct
  has `rx_var`'s layout (a pcrec layout change is a build error). The shim floor stays 16.
- `driver.c`: four `dlsym`s, `run_calls_vars()` (same shape as `run_calls`), dispatch when the `--list` file has a
  fourth column (`vars_list_has_bindings`); a vars list on an artifact with no variables is refused BY NAME
  ("no caller variables"). `timed_calls_vars.c/.h` is the timed replay (its own translation unit, BD16; `timed.c` and
  `timed_calls.c` untouched): per call ONE search on the call's LINE alone (`buf + offset`, length, start 0) with the
  call's variable array (built once outside the clock by `testees/common/vars_io.h`); `PCREC_ERR_UNSET_VAR` is token
  `r` (a REFUSED call, nothing attempted), any other negative code a give-up. pcrec's per-call name resolution against
  the array is INSIDE the clock (it is pcrec's cost of the feature).
- `adapter.py`: `timed_calls_vars.c` joins the driver's `extra_sources` (two places; `tools/selfcheck.py`'s hand-built
  driver too). Capability: the `vars` token and one `unusual-va-*` per member are declared in bench/unusual's `ext bench`
  block for the six native configs (`pcrec-auto/-nocaps/-vm/-vm-in` + the two `deep` arms); `-utf8` and forced-DFA
  siblings are not on that roster (fail closed). Measured: pcrec answers all 6 (stream, member) pairs of the five
  streams as the oracle does, on `pcrec-auto`, `pcrec-vm-in` (the caller-buffer entry) and `pcrec-vm-deep`.

## The call-stream regime and the `deep` arm ([B148] L4, docs/design/unusual_set_v1.md 6.2-6.5, 7.1-7.3)

- **`--mode calls`** (`timed_calls.c`/`.h`): `pb_search` (or `pb_search_in` with a caller
  buffer) at each call's OFFSET; `--anchor-explicit` uses the anchored entry
  (`match_caps`, which returns a LENGTH: `e = off + rc`). Tokens/`stream` line via
  `testees/common/calls_io.h`. `pcrec` does not declare `conditionals`, so it runs
  `cscan-onig` (the syntax-only variant), never `cscan`.
- **`pcrec-auto-deep` / `pcrec-vm-deep`** (`engine_mode` `auto-in`/`vm-in`, `unusual_only`,
  `lim-ceil1g`): `buffer_bytes = 1073741824` -- the driver splits it into resume frames and
  trail entries (`F = B / (frame_size + 4 * trail_size)`, trail `4F`) left UNTOUCHED before
  the clock (6.2: first-use faults are inside iteration 1); step/work budgets
  9223372036854775807. `--limits` reads `lim_storage_bytes` (the buffer actually provided;
  1,073,741,760 B on cscan-onig) beside the existing `step_budget`/`work_budget`.
  MEASURED: `pcrec-auto` (stack-resident frames, 131,072 B) gives up `PCREC_ERR_FRAMES` on
  100/256 (seg-s) and 1,723/4,096 (seg-l) calls; `pcrec-vm-deep` matches both stream hashes.
- **`--mem-pass`** `canary`: the `_in` buffer is canary-filled before the call and scanned
  after it (exact bytes written). Needs a buffer, so the stack-resident default arm has NO
  method (`mem_method` None, the pass is skipped and the readout says so; its frame count
  is not on the shim's surface -- OWED).

All of it is additive (BD16): the timed source is untouched and the linked timed function is instruction-identical at the same address mod 64 (docs/dev/measurements/2026-10-27-b148l4-instrument-additivity.txt). Checked by `make check-harness`'s `check_calls_set` (tools/check_calls.py).

## The callout arms ([B148] L5, bench/unusual only)

When `harness.run_cell` passes the `callouts` compile option (a bench/unusual callout arm),
`_compile_one` writes the REAL binding instead of [B147]'s pass-through:
`callee_binding_source()` binds every `<PREFIX>_CALLOUT_BINDINGS` symbol (`rx_callout_<N>`
-> `&ub_slots[N]`, `rx_callout_<name>` -> `&ub_named[k].slot`; an unbound site refused BY
NAME) to ONE `noinline, aligned(64)` wrapper that builds the engine-neutral view from
`rx_ctx` and calls the slot's callee; a constructor parses the baked spec. That unit, the
binding parser and the ONE `callees.o` link into the artifact `.so` (separate TUs:
match_api.md 11.2-11.4); `artifact-count.so` links `callees_count.o` for the fire pass.
`callout_binding` = `separate-tu-callee` (new enum value); RETURN-CODE MAPPING is the
identity (RX_FAIL -1 fails the candidate, >0 consumes -- the netstr callee FAILs an
overlong length). A callout pattern compiled WITHOUT the option (every other set) keeps
`separate-tu-pass`, byte for byte. The driver and shim are untouched (BD16).
