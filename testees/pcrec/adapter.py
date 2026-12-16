"""testees/pcrec/adapter.py -- the pcrec adapter (harness contract 3).

Provides `pcrec-auto`, `pcrec-nocaps`, `pcrec-vm`, their clang siblings
`pcrec-auto-clang` / `pcrec-nocaps-clang` / `pcrec-vm-clang`, their
raised-emitted-size-cap siblings `pcrec-auto-bigcap` / `pcrec-vm-bigcap`,
the scan-edge-denied `pcrec-auto-noedge`, the alternation-island-denied
`pcrec-auto-noisland` ([B37]), the ASCII-fold-class-test-denied pair
`pcrec-auto-noclsfold` / `pcrec-vm-noclsfold` ([B39], pin d34c9131), the
function-alignment sibling
`pcrec-auto-align64`, and the caller-provided frame-buffer variants
`pcrec-auto-in` / `pcrec-vm-in`, all at the pin in `configs.toml` -- and
`pcrec-local`, a PROVIDED binary at no pin at all.

THE COMPILEE TOOLCHAIN AXIS ([B24]; pcrec [CC-CLANG]). pcrec emits C and
stops, so the compiler that turns that C into a .so is OURS -- phase 2 below
-- and it is a property of the testee, spelled `cc = "gcc" | "clang"` in
configs.toml (whose comment carries the ruling and the precedence). A config
that declares none behaves exactly as it did before the key existed ($CC,
else gcc; no `config_extra`; the same build_flags string). A config that
declares one PINS it: `config_extra = "cc-<name>"` joins the derived
testee_id, build_flags names the compiler and its `--version` first line, and
a conflicting `$CC` is refused rather than allowed to make the id lie. The
timing driver is built by `build_driver()` from `$CC` on every config, so a
clang testee differs from its gcc sibling in exactly one variable.

THE EMITTED-SIZE CAP AXIS ([B31]; pcrec [ART-SIZE], limits.md 8). pcrec's
two size caps are raise-only per compile, and a config may raise them:
`max_emit_bytes = N` / `max_emit_code_bytes = N`, both optional, both
BYTES. Absent, nothing changes -- no flag on the argv, no clause in
build_flags, no `config_extra`, the same derived testee_id. Present, the
flags ride in `flags` (one list feeds argv, build_flags and
runtime_options), the VALUES join `config_extra`, and a value below
pcrec's archived default is refused BY NAME before anything is measured.
It is an AXIS and not a gate removed: a raise also moves the size-term
ladder's own abort bound, so two artifacts built under different caps are
two artifacts. `compose_config_extra` is the ONE place `config_extra`'s
parts are ordered -- the axes in chartering order, so the slug only ever
grows by appending.

THE COMPILEE-FLAGS AXIS ([B35]; pcrec inbox I-39 (v)). A config may carry
`cflags = ["-falign-functions=64", ...]`, extra `$CC` flags for OUR OWN
phase-2 compile (the artifact + shim into a .so) -- appended after the
fixed `-O2 -fPIC -shared` set, never passed to pcrec's own argv. Absent,
nothing changes -- byte-identical argv, build_flags and testee_id. Present,
the flags join build_flags NAMED and a deterministic slug (`cflags_token`:
strip leading dashes and a leading bare `f`, non-alnum runs to `-`,
prefixed `cf-`) joins `config_extra` LAST, after `cc`, the caps and the
[B32] denials. The timing driver never carries these flags, so a `cflags`
testee differs from its plain sibling in exactly one variable.

THE LOCAL TESTEE (Frank's I-4 (c), [B10]; record_schema.md 6.2 and 6.8).
`$PCREC_BIN` names the binary, `$PCREC_LOCAL_FLAGS` adds flags; pin.sh is
never called. `describe()` reports `engine_version = local:<first 12 hex of
the binary's sha256>`, plus `+<git describe --always --dirty --tags>` when a
repository sits beside the binary (walking up from its directory to a `.git`
FILE or directory -- a pcrec worktree has a file; a `git archive` pin has a
`PIN.tsv` and no repository, and the walk stops there), `engine_commit` =
HEAD when that tree is clean and null when it is dirty, `tier: scratch`, and
`testee.binary` = {path, sha256}. SCRATCH BY CONSTRUCTION: the harness reads
`tier()` before it gates or measures, and the store refuses the record into
the canonical tree. `engine_mode` and `captures` are DERIVED from the
effective flags (`--engine=vm` -> `vm`, `--no-captures` -> `off`) so the
testee_id says what ran -- and so are the two emitted-size caps, from the
same flag list. Everything after describe() -- emit-c / gcc / load,
shim.c, driver.c, the metadata, the `_in` buffers -- is the same code path as
the pinned testees: `binary_for()` is the one place the binary is chosen.

THE `_in` TESTEES (pcrec docs/spec/match_api.md 10, [DD-14.FB]): a config
carrying `buffer_frames = N` and `buffer_trail = M` -- CAPACITIES in frames
and trail entries, never bytes -- makes the driver allocate two regions once
per run and call `<prefix>_search_in` / `<prefix>_match_caps_in` with them in
every regime. The sizes are THE KNOB and they go in the record twice: as
`testee.runtime_options` (the configuration) and as the `buffer_frames` /
`buffer_trail` engine_metadata pairs on the compile row (what the driver
actually ran with; ABSENT means the stamped default storage ran, which is
also what happens on a DFA artifact, whose stamped frame size is 0 and which
takes no buffers at all -- 10.4). requirements 4.2: it is a separate
(engine, version, configuration) triple, hence a separate roster entry with
its own engine_mode slug (`auto-in`, `vm-in`) so the derived testee_id is
distinct.

COMPILE COST -- AOT, THREE PHASES (requirements 3: "pattern -> C -> gcc ->
loadable object, all phases, each timed"):

    emit-c   the `pcrec` CLI turning the pattern into artifact.c/.h   [python]
    gcc      $CC -O2 -fPIC -shared shim.c (which #includes artifact.c)
             -> artifact-N.so                                         [python]
    load     dlopen of that .so                                       [driver]

Each TRIAL builds its own `artifact-<trial>.so`. That is not tidiness: the
dynamic loader caches by path, so a second dlopen of one path is free and a
per-trial `load` number taken that way would be a measurement of the cache.

ENGINE METADATA comes from the artifact's STRUCTURED fields only
(requirements 4.2) -- `rx_info` read through `shim.c`, and the D46 `RX_VM_*`
preprocessor stamps read the same way. The prose `RX_ENGINE_WHY` is
explicitly NOT a metadata pair: it lands in the compile row's unindexed
`diagnostic`, which is where record_schema.md 7 puts it.

THE ABI FLOOR AND THE TWO SPELLINGS ([B16], pin 35e1ab1 = pcrec abi 8).
pcrec grew five pins' worth of observability between this bench's 692c2e8
pin and 35e1ab1, and this adapter absorbs all of it at once:

  abi 4 ([DD-13])   `RX_ENGINE` on EVERY artifact; `RX_DFA_SCAN` /
                    `RX_DFA_PREFILTER` on DFA artifacts.
  abi 5 ([OPT-1])   `RX_FAST_FRAMES` / `RX_FAST_TRAIL` on every VM artifact
                    -- the two-tier default entry's fast capacities.
  abi 6 ([DD-13c])  `RX_DFA_SCAN "empty"`; the two `_DFA_*` macros extended
                    to VM HYBRIDS; `rx_info.scan` / `.prefilter` appended.
  abi 7 ([OPT-3])   `RX_DFA_TABLE`.
  abi 8 ([ENG-FORM]) nothing a consumer reads -- the emitted scan loop moved.

[B18] (pin 36d5963 = pcrec abi 11) absorbed three more in one change:

  abi 9 ([OPT-K])    `RX_DFA_PREFILTER` gains `offset-set` /
                     `offset-set-bounded`; `RX_DFA_PREFILTER_OFFSETS`
                     (`"0,8*,13"` / `"none"`) on every artifact that
                     contains a DFA scan; `-fno-offset-skip` (bit 16).
  abi 10 ([ENG-ABS]) `RX_DFA_MATCH` (`unwrapped` / `search-filter`) on every
                     DFA artifact and NO VM artifact, hybrids included;
                     `rx_info.match_form` appended as its mirror (NULL where
                     the macro is absent); `-fno-anchored-dfa` (bit 17).
  abi 11 ([ART-SIZE]) `RX_UNROLL_K` / `RX_UNROLL_K_WHY` (seven values) and
                     `RX_MAX_EMIT_CODE_BYTES` on every VM artifact;
                     `RX_MAX_EMIT_BYTES` on every artifact; `-fno-size-term`
                     (bit 18) denies the K selection, never the caps.

[B19] (pin 96e44c2 = pcrec abi 12, inbox I-18) absorbed one more, plus two
adapter-side facts that are not stamps at all:

  abi 12 ([OPT-4])   `RX_ENGINE_SEL` on EVERY artifact, both engines -- one
                     token from the registry's `engine-route` axis
                     (`selected` / `forced` / `overflowed-dfa` /
                     `overflowed-prefilter` / `collapsed-prefilter`): the
                     decision `RX_ENGINE_WHY` narrates, as a closed set
                     (O-8 6(d), RULED). `RX_VM_PREFILTER_LANG` (`exact` /
                     `count-collapsed`) and `RX_VM_PREFILTER_LANG_WHY` on
                     every VM HYBRID -- where `RX_VM_PREFILTER` reads
                     `hybrid` -- and on NO other artifact (match_api.md 6.3;
                     I-18 said "every VM artifact", the artifacts and the
                     spec say hybrids: a forced `--engine=vm` artifact has
                     no prefilter and stamps neither). `-fno-prefilter-
                     collapse` (bit 19) denies both retry rungs;
                     `-fprefilter-collapse` (bit 20) forces the collapse.
  (adapter)          `emit_bytes` / `emit_code_bytes`: the artifact's C
                     source measured by pcrec's OWN definition (compile.c's
                     `emit_size_measure`, ported to `emit_size()` below and
                     CONTROLLED against the pin's `--warn-emit-bytes`
                     message, which prints both numbers, wherever it fires):
                     total bytes minus comment bytes (the size log's
                     quantity, what `RX_MAX_EMIT_BYTES` caps), and that
                     minus table initializers (what `_CODE_BYTES` caps).
                     Both files pcrec emits (.c + .h) are summed, as pcrec
                     sums them. `warned_emit_bytes`: present ONLY when the
                     compile printed the advisory `--warn-emit-bytes` line
                     (default 250,000; the warning is NEVER a failure, the
                     exit code is 0 and the artifact is what it would have
                     been); the value is the total the message names, and
                     the line itself is appended to the row's diagnostic.

[B22] (pin 263b013, still abi 12; inbox I-21 correction / I-22 / I-25)
absorbed two new VALUES and one new surface -- no new stamp, no abi bump:

  (values)           `RX_ENGINE_SEL` gains `declined-nullable` ([OPT-4.1]:
                     a retry rung OFFERED the count-collapsed prefilter and
                     DECLINED it because the collapsed language is nullable;
                     no prefilter survives, so the artifact reads
                     `RX_VM_PREFILTER "none"` and carries NO language pair
                     -- the 6.3 iff, both directions) and `size-cap-retry`
                     ([LIM-1]: the [OPT-4] size rung's SUCCESS, which
                     stamped `selected` at 96e44c2 -- the mislabel O-8/O-10
                     flagged, closed; the fallback bucket reads the VALUE
                     now, never the `_LANG_WHY` prefix). And
                     `RX_VM_PREFILTER_LANG_WHY` gains `nullable collapsed
                     language` (`-fprefilter-collapse` with no rung: the
                     flag reached a POLICY, the prefilter is kept and built
                     from the EXACT language -- pcrec tuning.md 2.17).
  (surface)          `pcrec --list-limits`, the 44-row numeric-limits table
                     (pcrec D90), archived as `list_limits.tsv` -- the
                     THIRD registry archive target beside list_axes /
                     list_definitions.

[B25] (pin a7e0bdf = pcrec abi 13, inbox I-27) absorbed one more:

  abi 13 ([OPT-5])   `RX_DFA_SCAN_EDGE` on every artifact that CONTAINS a
                     DFA scan -- the scan family's own iff, joined
                     unchanged (match_api.md 6.3): HOW the scan tests the
                     class of a SCAN EDGE, the address-only bounded-scan
                     block that replaced a counted class run's interior
                     states (STEP 1; the states are DELETED, so this is
                     the first abi bump that moved a MACHINE and not only
                     emitted text). `range` (contiguous class: subtract-
                     and-compare, no memory but the subject) / `bitmap`
                     (a 256-byte membership read, VALUE-addressed) /
                     `mixed` (machines took both forms) / `none` (no
                     collapsible run; `attempt` / `empty` scans; or
                     denied). TWO registry axes (tuning.md 2.18, D82):
                     `scan-edge` (per state -- what `-fno-scan-edge`,
                     bit 21, denies) and `scan-body` (per edge -- what
                     the stamp reports); `PCREC_MAX_SCAN_EDGES` (4)
                     joined --list-limits (45 rows). No rx_info mirror
                     (struct rx_info byte-identical 12 -> 13), so the
                     shim floor stays 10.

[B26] (pin 1989c62 = pcrec abi 15, inbox I-29/I-30) absorbs TWO pins in one
adapter change -- cc/o42 (abi 14) and w12 (abi 15):

  abi 14 ([OPT-4.2]) an EIGHTH `RX_ENGINE_SEL` value and nothing else a
                     consumer sees: `declined-nullable-default` -- the same
                     nullability policy as [OPT-4.1]'s `declined-nullable`
                     with NO RUNG involved. Nothing overflowed; the ORDINARY
                     hybrid's own EXACT prefilter language is nullable (it
                     matches the empty string, so the forward+reverse pair
                     could never dismiss a position), so the prefilter is
                     declined: the artifact reads `RX_VM_PREFILTER "none"`
                     and carries NO language pair -- match_api.md 6.3's iff
                     both ways, asserted in both directions here. The
                     `--list-axes` engine-route row joins at ORDER 2, right
                     after `forced`, and every later row's order shifts by
                     one (the only registry movement at this pin). pcrec's
                     [CC-CLANG] `&&label` fix rides the same abi and adds no
                     stamp: its bench-visible consequence is that every VM
                     artifact now compiles under clang ([B24]'s refusal set
                     goes EMPTY).
  abi 15 ([DD-13b.W1.2]) `rx_info.name` and `rx_info.nentries` APPENDED
                     after `match_form` -- read-only additions, no existing
                     member's offset moved. The FIRST rx_info growth since
                     abi 10, so the standing floor rule ("it rises iff a
                     FIELD joins what the shim reads") fires for the second
                     time in this file's life: shim.c reads both, and
                     `PB_SHIM_MIN_ABI` goes 10 -> 15. They are PROVENANCE,
                     not selection: `artifact_name` is what the artifact IS
                     as against what its symbols are called (never NULL by
                     contract -- asserted), `nentries` is the whole
                     `groups[]` length of which `nnames` counts a prefix
                     (`nentries >= nnames` asserted; equality is today's
                     MEASURED fact, checked by value in selfcheck rather
                     than assumed here). Neither has a macro spelling, so
                     neither is a two-spellings pair.
  (sizes)            NOT a stamp change, but the size books move at this pin
                     in two predicted ways: w12's 519 B/artifact comment fix
                     lowers `emit_bytes` tree-wide, and an artifact whose
                     language o42 declines SHRINKS dramatically. Both are
                     re-derived here against the pin's own
                     `--warn-emit-bytes` numbers, so a movement that is NOT
                     one of those two fails by name.

[B34] (pin 288d505 = pcrec abi 16, inbox I-38) absorbs ONE pin carrying
TWO new surfaces, one per (a)/(b) family:

  abi 16 ([OPT-5] STEP 2) `RX_DFA_START` on every artifact that CONTAINS a
                     DFA scan -- the scan family's iff for the THIRD time
                     (match_api.md 6.3), and NOT `RX_DFA_MATCH`'s narrower
                     one, so a VM hybrid carries it. HOW the search entry
                     recovers the match START: `pinned` (the forward
                     machine's start state accepts UNCONDITIONALLY -- at
                     every position, under every view, in every class
                     context -- so every accept belongs to a thread that
                     began at `search_from`, the post-loop block writes
                     that offset directly, and THE ARTIFACT CARRIES NO
                     REVERSE MACHINE AT ALL: no reverse transition, accept,
                     byte-class, stay or scan-edge table, no
                     `<prefix>_reverse_*` accessor block, no backwards scan
                     loop) / `reverse-pass` (that backwards scan). Its
                     rx_info MIRROR `search_form` is APPENDED after
                     `nentries`, so the floor rule fires a THIRD time:
                     `PB_SHIM_MIN_ABI` 15 -> 16. The registry gains a whole
                     new axis, `search-start` (two rows, 70/23 -> 72/24),
                     whose order-1 row carries the DENY flag
                     `-fno-start-pinned` (PCREC_NO_START_PINNED, bit 22) --
                     the control that keeps the stamp distinguishable from
                     a constant.
  abi 16 ([OPT-VMFL]) `RX_VM_FRAMELESS`, riding the same bump rather than
                     taking one of its own. A (b) ACTIVITY fact and the
                     only NON-string stamp in that family besides the
                     capacities: `1` iff the emitted VM program contains no
                     `RX_PUSH` site and no linked call, so the fail label
                     has no pop-and-resume `goto *` dispatch; `0`
                     otherwise. UNCONDITIONAL on every VM artifact, HYBRIDS
                     INCLUDED, and never on a pure-DFA one -- both values
                     spelled, so nothing is read from absence. No rx_info
                     mirror (D77), so it does not touch the floor. For this
                     bench it is [B32]'s covariate: it REPLACES the
                     `NO RESUME FRAME AT ALL` grep over emitted C, which
                     was reading a program's shape out of its text.
  (sizes)            NOT a stamp change, but [OPT-5] STEP 2 DELETES a
                     machine, so the size books move DOWN where the start
                     pins and up by a constant elsewhere. Re-derived here
                     against the pin's own `--warn-emit-bytes` numbers, so
                     a movement that is neither is a failure by name.
  (two folds)        A CONSEQUENCE with no new stamp: `RX_DFA_TABLE` and
                     `RX_DFA_SCAN_EDGE` fold over the machines the artifact
                     CONTAINS, and a pinned artifact contains one fewer, so
                     a `mixed` that meant "the two machines differ" can
                     read the forward machine's own value at this pin with
                     no machine having changed. Read as a fold moving, not
                     as a selection moving.
  ([OPT-ALTCLS])     `RX_ALTCLS_MERGES` / `RX_ALTCLS_FACTORED` (pcrec inbox
                     I-39) -- COUNTS, not booleans, of how many alternation
                     runs src/opt/altcls.c merged into one class / prefix-
                     factored. NOT NEW AT THIS PIN: they have been in
                     pcrec's COMMON stamp block since [OPT-ALTCLS], emitted
                     unconditionally in the shared prologue before either
                     engine is built (so a `--no-captures` DFA artifact
                     carries them too) -- what is new here is only that
                     this shim reads them. No rx_info mirror, so the floor
                     does not move for this addition (unlike `dfa_start`
                     above, riding the SAME pin). Scope "every": both
                     engines, no DFA-scan precondition -- the one pair in
                     this pin's additions that is not scoped to the scan
                     family or to the VM.

[B37] (pin 334fd10e = pcrec abi 22, inbox I-43/I-44) absorbs SIX abi steps
(17-22) in ONE adapter change. FOUR new macros, no new rx_info field (so the
floor STAYS 16 -- struct rx_info is byte-identical between abi 16 and 22,
MEASURED at the re-pin), one new deny bit, and two abi steps that stamp
nothing at all:

  abi 17 ([CC-DIFF] STEP 1) `RX_DFA_UNIFORM_FOLDS` -- an INTEGER 0..6 on
                     every artifact that CONTAINS a DFA scan (RX_DFA_TABLE's
                     own scope, the scan family's iff a FOURTH time): how
                     many of the artifact's DFA tables had ALL-EQUAL cells
                     and were NOT EMITTED, the accessor returning the
                     constant. Family (b): not a mode chosen upstream but a
                     thing the emitted machine turned out to CONTAIN. A
                     COUNT, not a mask (a whole-artifact total with no
                     per-A_REP axis). RX_DFA_TABLE keeps naming the encoding
                     SELECTED even when every table folded, so
                     `premultiplied` + folds 4 is an artifact with NO table
                     -- the [B33] (3) size witnesses. The same step put
                     `always_inline` on the frameless VM helpers (no stamp;
                     `RX_VM_FRAMELESS 1` now means ELIGIBLE, the shape stamp
                     below says what was emitted).
  abi 18 ([ENG-ISL] STEP 1) `RX_VM_ALT_ISLANDS` -- a COUNT on every VM
                     artifact, hybrids included, never on a DFA one: how
                     many flat alternations the VM lowered as an
                     ALTERNATION ISLAND (a trie dispatch over literal
                     alternatives, tuning.md 2.20) rather than as vm_alt's
                     serial resume chain. Selected PER ALTERNATION on the
                     LANGUAGE (a finite literal set within the enumeration
                     budget); declines class-leading, prefix-bearing-under-
                     four-words and over-budget alternations as selection
                     outcomes, never refusals. The registry gains ONE axis,
                     `alt-island` (two `predicate` rows, no stamp_value --
                     the macro is a count; 72/24 -> 74/25), whose order-1
                     row carries the deny flag `-fno-alt-island`
                     (PCREC_NO_ALT_ISLAND, bit 23): the control, and the
                     `pcrec-auto-noisland` sibling's one variable. The first
                     abi bump whose change reaches the VM PROGRAM region.
  abi 19 / 21 ([OPT-EDGE] STEP 1 / 1.1) NO NEW STAMP: the scan-edge ENTRY
                     DISPATCH (edge heads renumbered to the machine's top
                     rows, one `_is_stop` accessor, the per-edge blocks
                     moved off the generic path onto an edge path; 1.1
                     narrowed precondition (8) and generalised the entry
                     seed). An edge-bearing artifact's emitted state NUMBERS
                     and loop shape move; an artifact with no edge is
                     byte-identical. The `scan_edges` COVARIATE reader
                     ([B32]) survives it (the `[OPT-5] SCAN EDGE:` marker
                     still sits inside rx_search / rx_match -- iso-ts reads
                     8/4 at this pin as at 288d505, MEASURED), and
                     `PCREC_MIN_SCAN_CHAIN` 2 joins --list-limits.
  abi 20 ([DD-13b.W1.3]) NO NEW STAMP: .rxt COMPOSITION -- `groups[]` gains
                     rows on a `--source` compile, `nentries` counts the
                     whole array, `nnames` the caller-scope prefix.
                     Invisible on every non-composed compile, which is all
                     this adapter does (`-p rx` from pattern text), so
                     `nentries == nnames` still holds by value at this pin.
  abi 22 ([CC-DIFF] STEP 2 + [OPT-DIAL] STEP 0) `RX_VM_ENTRY_SHAPE` (a
                     CLOSED TOKEN: `plain` / `shared` / `forward` /
                     `inline` -- the rung the emitter TOOK for the six
                     entries, tuning.md 2.21) and `RX_VM_PROGRAM_BYTES`
                     (the emitted VM program size in bytes, THE quantity
                     AUTO compared against VM_INLINE_CHAIN_MAX_BYTES 4,096
                     to choose the rung), both on every VM artifact,
                     hybrids included, never on a DFA one. TWO stamps and
                     not one because four artifacts can read `plain` for
                     four reasons (framed, forward-illegal above the term,
                     tiered, asked for); `vm_frameless` separates the first
                     -- a framed artifact is `plain` by construction, the
                     one implication the adapter asserts (claim 11) -- and
                     the size against the term the rest (asserted by value
                     in tools/selfcheck.py on the AUTO rule, which every
                     pinned config runs under: nothing passes
                     `--vm-entry-shape=N`). NOT a flags bit: an ordinal
                     option with no deny row and no registry axis, so the
                     four tokens are declared from match_api.md 6.3's own
                     enum and there is no registry row to check them
                     against. VM_INLINE_CHAIN_MAX_BYTES lands in
                     --list-limits (45 -> 55 rows with the nine [ENG-ISL]
                     knees and budgets and PCREC_MIN_SCAN_CHAIN).
  (sizes)            Re-derived against the pin's own `--warn-emit-bytes`
                     numbers as always. Every VM artifact moved (+275 B on
                     a plain frameless one: the three new stamp lines and
                     the entry chain), every DFA artifact by +31 B (the
                     folds line) plus, on edge-bearing machines, the
                     dispatch's own bytes (iso-ts +1,468 over 8+4 edges);
                     the fold witnesses SHRINK in the OBJECT, not the
                     source (cls-upto-4's .rodata gone whole, its four
                     tables folded); the island witnesses shrink in both
                     (w-256's VM form 341,201 -> 292,043, srt-256's
                     302,047 -> 292,043 -- byte-identical to each other now).

[B39] (pin d34c9131 = pcrec abi 23, inbox I-49/I-50) -- drafted from
pcrec's src/gen/emit_vm.c, src/gen/emit_dfa.c, src/parse/axes_dump.c,
src/core/limits.def, docs/spec/match_api.md 6.3 and docs/spec/tuning.md
2.22 by a prep lane (b39prep, 2026-09-05) before any build existed;
BUILT 2026-09-06 (pin.sh d34c9131, inbox I-52), `make check` run, and
every claim below confirmed on real artifacts. ONE new macro, no new
rx_info field (the emitter's own abi-bump note at the `.abi = 23` write
site: "No struct offset moves, no `rx_info` member is added" -- so the
floor STAYS 16, confirmed by the abi-sabotage arms), one new deny bit:

  abi 23 ([FORM-CHAR] STEP 1) `RX_VM_CLS_FOLDS` -- a COUNT on every VM
                     artifact, hybrids included, never on a DFA one
                     (`vm_alt_islands`' scope, the VM-only iff a fourth
                     time): how many of the artifact's VM class-pool
                     entries take the ASCII-FOLD membership-test shape -- a
                     two-member set {B, B|0x20}, both letters, what D23's
                     parse-time caseless folding makes of every `(?i)`
                     letter -- tested as `(byte | 0x20) == lower` with NO
                     32-byte `<prefix>_class_bitmap<N>` table emitted for
                     it. `vm_cls_shape` (emit_vm.c) is the ONE derivation
                     the test emitter, the table emitter and the stamp all
                     read, so a test and its table cannot disagree. Family
                     (b): what the emitted program turned out to CONTAIN.
                     The registry gains ONE axis, `cls-fold` (two
                     `predicate` rows `fold` / `denied`, no stamp_value --
                     the macro is a count; measured 74/25 -> 76/26), whose
                     order-1 row carries `-fno-cls-fold` (PCREC_NO_CLS_FOLD,
                     bit 24): the control, and the `-noclsfold` siblings'
                     one variable. The flag joins emit_info_def's
                     strategy_denials mask on pcrec's side (bit 23's own
                     precedent), so an artifact with NO fold pair is
                     byte-identical under the flag, rx_info.flags included.
                     VM ROUTE ONLY (tuning.md 2.22): the DFA scan edge's
                     class bodies are deliberately untouched, so an `auto`
                     cell only sees the fold where auto selects the VM --
                     which is why the deny sibling comes in BOTH an `auto`
                     and a `vm` form. The second abi bump whose change
                     reaches the VM PROGRAM region (the island was the
                     first).
  (also behind the SHA, stamping nothing this adapter reads) [M5.0] STAGE
                     2 -- `-e utf8` compiles; the byte path byte-identical
                     at the gate; and `\\x{...}` moved from module-gated to
                     BASE grammar, range-checked per encoding: the
                     `--list-syntax` rows move ([B36]'s re-seed), while
                     src/parse/definitions.c and registry.c are UNCHANGED
                     between the pins, so `--list-definitions` is measured
                     byte-identical (50) for the sixth pin running. [LIM-2]
                     N1 landed too: limits.def gains PCREC_MAX_AUTO_DFA_ELEMS
                     (30,000,000, the AUTO route's own DFA-attempt work
                     budget) and re-words three rows as raise-able via the
                     new `--max-nfa-states` / `--max-dfa-states-goto` /
                     `--max-subset-elems` flags (measured 55 -> 56). K49
                     (utf8 lookbehind mid-character match) is stage-2 utf8
                     only -- nothing the byte-path sets touch.
  (sizes, MEASURED) every VM artifact gains one stamp line, `#define
                     RX_VM_CLS_FOLDS <n>` -- +26 B of comment-excluded source
                     for a one-digit count -- and nothing else where no pool
                     class is a fold pair; every DFA artifact is
                     byte-identical but for the `.abi` digit (same length).
                     Fold-bearing VM artifacts SHRINK: per fold class one
                     32-byte bitmap declaration gone and every test site
                     `(<prefix>_class_bitmap<N>[(b) >> 3] >> ((b) &
                     7)) & 1` -> `(b | 0x20) == <lower>`; measured
                     altwide ci-256 forced-VM 451,050 -> 359,502 B, -20.3 %
                     (I-49's own witness reported __TEXT -31 % on pcrec's
                     box). The bench's fold witnesses are altwide's ci-256 /
                     ci-512 and NO other (the corpus census: no `(?i)` and no
                     two-letter class anywhere in email, loglines or
                     bounded), so under `auto` -- which took the DFA on
                     ci-256 at 334fd10e -- no corpus artifact stamps
                     folds > 0; under `--engine=vm` ci-256 stamps 26 (26
                     distinct letters in its 256 words, one pool class per
                     distinct fold pair); `(?i)abc` forced-VM stamps 3.

Two rules govern how they are read, and both exist because they were paid
for on the pcrec side first:

1. NEVER INFER A FACT FROM A STAMP'S ABSENCE (pcrec I-5: it broke four of
   pcrec's own checks the day the stamps landed). READ THE VALUE. A macro
   this adapter does not see is recorded as no pair at all -- which
   record_schema.md 7 already defines as "not stamped", a fact distinct
   from every value. The single reading that IS taken from an absence is
   the spec's own iff and comes from a FIELD, printed on every artifact so
   it is never taken from silence: `rx_info.scan == NULL` on a VM artifact
   IS "not a hybrid" (match_api.md 6, consequence 2).
2. ONE DERIVATION PER COLUMN, and where pcrec publishes a fact TWICE the
   two spellings are CHECKED AGAINST EACH OTHER rather than both recorded.
   `engine` is `rx_info.engine`, checked against `RX_ENGINE`; `dfa_scan` /
   `dfa_prefilter` are the macros, checked against `rx_info.scan` /
   `.prefilter`; `dfa_match` is the macro, checked against
   `rx_info.match_form`; ([B34]) `dfa_start` is the macro, checked against
   `rx_info.search_form`, whose NULL rule is `scan`'s and NOT
   `match_form`'s -- so on one VM hybrid `match_form` is NULL while
   `search_form` is not, and the two checks are deliberately separate.
   A disagreement is an AdapterError naming both
   values -- pcrec asserts field == macro on every artifact of both engines
   (`tests/codegen/run_dfa_stamps.sh`), so a disagreement seen here is a
   pcrec bug or a shim bug and is worth stopping for, not averaging.
3. AN UNCONDITIONAL STAMP THAT IS MISSING IS A CONTRACT VIOLATION, NOT A
   BLANK ([B18]). pcrec stamps its selection facts whether or not they
   fired (its D81), each with a scope and the abi it landed at.
   `STAMP_SCOPE` states both per pair; `_check_agreement` asserts that at
   the artifact's own abi every such pair IS present within its scope and
   ABSENT outside it (the exclusive scopes: `dfa_match` on no VM artifact,
   the size term's VM-only trio on no DFA artifact, [B19]'s language pair
   on no artifact that is not a VM hybrid). The shim still reads
   the macros through #ifdef so an artifact between the floor and a
   macro's abi links and records "not stamped" -- and this rule is what
   keeps that #ifdef from ever hiding a stamp that should have been there.
4. A STAMP WITH NO MIRROR IS CHECKED AGAINST WHAT IT IMPLIES ([B19]).
   `RX_ENGINE_SEL` has no rx_info field, so its control is the CONFIG and
   the stamps beside it: `forced` IFF the testee named `--engine=`;
   `collapsed-prefilter` implies a VM hybrid whose language is
   `count-collapsed`; the two `overflowed-*` values, ([B22])
   `declined-nullable` and ([B26]) `declined-nullable-default` imply a VM
   artifact with no prefilter -- and the two DECLINE values imply the
   absence of the language pair as well, the iff's other direction
   (match_api.md 6.3's table, read as implications). ([B22]/[B42])
   `size-cap-retry` USED to imply the same vm/hybrid/count-collapsed
   triple; at cd371441 ([K53-SELRETRY], absorbed by [B42] restart step
   (4)/b42repin) match_api.md 6.3 gained a SECOND rung reaching this same
   value on a DFA artifact (no VM prefilter, `<PREFIX>_DFA_MATCH
   "search-filter"` -- the anchored match-here machine dropped to fit an
   emitted-size cap), so the check is now a two-armed OR exclusive by
   engine. See `_check_agreement`'s own comment at the point of the
   check for the citation.
5. A FIELD WITH NO STAMP IS CHECKED AGAINST ITS OWN CONTRACT ([B26]).
   `rx_info.name` and `.nentries` (abi 15) are spelled nowhere else, so
   there is no second spelling to check them against; what the spec DOES
   give is a contract per field -- `name` is never NULL, and `nnames`
   counts a PREFIX of `groups[]` so `nentries >= nnames`. Both are
   asserted. The stronger fact (they are EQUAL on every artifact pcrec
   emits today) is deliberately NOT asserted here: it is true of this
   pin's corpus and is checked by value in tools/selfcheck.py, so `.rxt`
   composition landing later separates the two without the adapter
   refusing the first artifact that does it.

The ABI FLOOR lives in `shim.c` (`PB_SHIM_MIN_ABI`, 16 since [B34] -- the
abi that appended `search_form`, the sixth field it reads, and UNCHANGED at
[B37]'s abi 22: six abi steps, four new macros, no new field -- and at
[B39]'s abi 23, unchanged again: one macro, no field; 15 from [B26]
for `name` and `nentries`, 10 from [B18] for `match_form`, 6 before that
for `scan` / `prefilter`) and UNCHANGED AGAIN at [B42] restart step (4)'s
cd371441 re-pin (abi 25 -- TWO real steps past d34c9131's 23, not zero as
inbox I-68 first stated: abi 23->24 is [K50-NULLGATE]'s
`RX_STARTPOS_GUARD` macro + the shared `PCREC_ERR_STARTPOS` code, abi
24->25 is [PORTFIX]'s clang-portability label fix; struct rx_info is
byte-identical to d34c9131's -- diffed field for field at the build, no
member added) and is enforced in `driver.c`, which
refuses a lower artifact by name before printing anything else. This file
does NOT keep a second copy of the number: it recognises the driver's
refusal line and re-raises it as an AdapterError carrying pcrec's own two
numbers. Two copies of one floor is exactly the shape of check that has
failed this project before.
"""

import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))

from pcrecbench import adapters as _ad                       # noqa: E402
from pcrecbench import record as _rec                        # noqa: E402
from pcrecbench import callees as _co                        # noqa: E402  [B148] L5
from pcrecbench.driverrun import (C_ENV, build_driver,       # noqa: E402
                                  one_trial, per_trial, run_driver)

HERE = os.path.dirname(os.path.abspath(__file__))
PIN_SH = os.path.join(HERE, "pin.sh")

# [B88] (BD13, schema v1.7): the program-identity hash is computed by the
# census tool's OWN function (tools/program_identity.py `normalize_one`, its
# v2 normalization) -- imported, never re-implemented, so a record's
# `program_sha256` and a census row's `new_sha256` are one computation.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "tools"))
import program_identity as _pid                              # noqa: E402
# pcrec's checkout: $PCREC_SRC, else the first that exists of ~/pcrec (the
# old box) and ~/projects/pcrec (the dev box, [B138]); pin.sh and
# tools/frontpage.py resolve it the same way.
PCREC_SRC = os.environ.get("PCREC_SRC") or next(
    (d for d in (os.path.expanduser("~/pcrec"),
                 os.path.expanduser("~/projects/pcrec")) if os.path.isdir(d)),
    os.path.expanduser("~/pcrec"))
BENCH_ROOT = os.path.dirname(os.path.dirname(HERE))

# record_schema.md 6.3's registry for pcrec: what `--engine=` may name.
ENGINE_MODES = ("auto", "dfa", "vm")

# record_schema.md 7's worked example, as a DECLARATION. Every pair the
# driver can emit is here with its type, scope and SOURCE; an undeclared pair
# is a validator error (X15), so this table and shim.c move together.
RXINFO_SRC = "rx_info.%s, read through testees/pcrec/shim.c's pb_%s()"
METADATA_DECL = {
    "engine": {
        "type": "enum", "scope": "pattern", "values": ["dfa", "vm", "unknown"],
        "source": "rx_info.engine (PCREC_ENGINE_DFA=1 / PCREC_ENGINE_VM=2), "
                  "read through pb_engine(); CHECKED against <PREFIX>_ENGINE "
                  "(pb_engine_stamp(), unconditional since pcrec abi 4) -- "
                  "the macro is not a second pair, it is this one's control",
        "description": "the engine the artifact was built with",
    },
    "abi": {"type": "integer", "scope": "pattern",
            "source": RXINFO_SRC % ("abi", "abi"),
            "description": "the reflection struct's layout version"},
    "ncaps": {"type": "integer", "scope": "pattern",
              "source": RXINFO_SRC % ("ncaps", "ncaps"),
              "description": "caps[] slot count, all-in (== <PREFIX>_NCAPS)"},
    "ngroups": {"type": "integer", "scope": "pattern",
                "source": RXINFO_SRC % ("ngroups", "ngroups"),
                "description": "capturing groups in the pattern TEXT, a "
                               "lexical fact independent of --no-captures"},
    "nnames": {"type": "integer", "scope": "pattern",
               "source": RXINFO_SRC % ("nnames", "nnames"),
               "description": "named groups in rx_info.groups[]"},
    # -- the abi-15 PROVENANCE fields ([DD-13b.W1.2], pin 1989c62, [B26]).
    # Neither has a macro spelling, so neither is a two-spellings pair: they
    # are recorded, and their own contracts (`name` never NULL, `nentries >=
    # nnames`) are what `_check_agreement` asserts instead of a stamp.
    "artifact_name": {
        "type": "string", "scope": "pattern",
        "source": RXINFO_SRC % ("name", "info_name"),
        "description": "what the ARTIFACT is, as against what its symbols "
                       "are CALLED (`<prefix>`): a `.rxt` definition built "
                       "under three configs is three prefixes and ONE name, "
                       "which is what a consumer walking several "
                       "`<prefix>_info` symbols in one binary needs. NEVER "
                       "NULL by contract -- a compile that supplies no name "
                       "stamps its own `<prefix>` -- so a NULL is a contract "
                       "violation, not an `unnamed` artifact. On this bench "
                       "every artifact is compiled `-p rx` from pattern "
                       "TEXT, never from a `.rxt` source, so the value is "
                       "`rx` on every record until a set charters one",
    },
    "nentries": {
        "type": "integer", "scope": "pattern",
        "source": RXINFO_SRC % ("nentries", "info_nentries"),
        "description": "rows in rx_info.groups[], ALL of them. `nnames` "
                       "counts the PRIMARY pattern's own named groups, which "
                       "are a PREFIX of the array, so `nentries >= nnames` "
                       "always (asserted) and the two are EQUAL on every "
                       "artifact pcrec emits today (measured, not assumed -- "
                       "what will separate them is `.rxt` composition "
                       "injecting a definition's own named groups, "
                       "[DD-13b.W1.3])",
    },
    "step_budget": {"type": "integer", "scope": "pattern",
                    "source": RXINFO_SRC % ("step_budget", "step_budget"),
                    "description": "backtrack resumptions before "
                                   "PCREC_ERR_STEPS; -1 = none"},
    "work_budget": {"type": "integer", "scope": "pattern",
                    "source": RXINFO_SRC % ("work_budget", "work_budget"),
                    "description": "forward work units before PCREC_ERR_WORK; "
                                   "-1 = none"},
    "frame_capacity": {"type": "integer", "scope": "pattern",
                       "source": RXINFO_SRC % ("frame_capacity", "frame_capacity"),
                       "description": "resume-stack capacity; -1 = unbounded"},
    "subject_ceiling": {"type": "integer", "scope": "pattern",
                        "source": RXINFO_SRC % ("subject_ceiling", "subject_ceiling"),
                        "description": "stamped honest ceiling, 0 = unset"},
    "prefilter": {
        "type": "enum", "scope": "pattern", "values": ["hybrid", "none"],
        "source": "<PREFIX>_VM_PREFILTER, read through pb_vm_prefilter()",
        "description": "the [M4.6f] prefilter decision, in the VM's OWN "
                       "vocabulary: does the VM run a capture-erased DFA "
                       "ahead of its program at all. VM artifacts ONLY -- a "
                       "DFA artifact emits no such stamp, and an ABSENT pair "
                       "is not an error. It is a DIFFERENT SELECTION from "
                       "`dfa_prefilter`, not a coarser spelling of it "
                       "(match_api.md 6.3 (a)): a hybrid answers both, and "
                       "the answers are independent",
    },
    "vm_rungs": {
        "type": "mask", "scope": "pattern",
        "bits": ["PCREC_VM_RUNG_CURSOR", "PCREC_VM_RUNG_FRAMES_BOUNDED",
                 "PCREC_VM_RUNG_FRAMES_UNBOUNDED", "PCREC_VM_RUNG_REVDET",
                 "PCREC_VM_RUNG_COUNTER"],
        "source": "<PREFIX>_VM_RUNGS (D46), read through pb_vm_rungs()",
        "description": "the rungs used, OR'd per quantifier body",
    },
    "vm_strats": {
        "type": "mask", "scope": "pattern",
        "bits": ["PCREC_VM_STRAT_POSSESSIVE", "PCREC_VM_STRAT_BACKTRACKING"],
        "source": "<PREFIX>_VM_STRATS, read through pb_vm_strats()",
        "description": "the ladder's first-rung strategy, per quantifier",
    },
    "vm_prunes": {
        "type": "mask", "scope": "pattern",
        "bits": ["PCREC_VM_PRUNE_CLAMPED", "PCREC_VM_PRUNE_UNCLAMPED"],
        "source": "<PREFIX>_VM_PRUNES, read through pb_vm_prunes()",
        "description": "length-prune form, per quantifier",
    },
    # -- THE DFA SCAN's own selection facts ([DD-13] abi 4, extended to VM
    # HYBRIDS at [DD-13c] abi 6; [OPT-3]'s table at abi 7). match_api.md 6.3
    # (a) states the scope as an IFF: these are on every artifact that
    # CONTAINS a DFA scan -- every DFA artifact AND every VM hybrid -- and on
    # no other artifact. An absent pair therefore means "this artifact has no
    # DFA scan" OR "this pcrec did not stamp it"; the adapter never collapses
    # the two, and never reads either as an engine. `rx_info.scan` /
    # `.prefilter` are the runtime mirrors and are used as the CONTROL on the
    # two macros, not recorded a second time.
    "dfa_scan": {
        "type": "enum", "scope": "pattern",
        "values": ["unanchored", "attempt", "empty", "rev-end", "cover",
                   "landmark-walk", "char-step"],
        "source": "<PREFIX>_DFA_SCAN, read through pb_dfa_scan(); CHECKED "
                  "against rx_info.scan (pb_info_scan(), abi 6+); `rev-end` "
                  "joined at abi 73 ([OPT-REVEND] L2, [B135]) and is the "
                  "`locate` axis's order-1 row (`-fno-rev-end`, bit 52); `cover` "
                  "joined at abi 92 ([MEMFN] D172 S3, [B149]) and is the "
                  "`locate` axis's order-2 row (`--memfn=no-window-search`); "
                  "`landmark-walk` joined at abi 95 ([LANDWALK] stage 1, "
                  "[B152]) and is the `locate` axis's order-3 row "
                  "(`-fno-landmark-walk`, bit 57; `unanchored` 3 -> 4); "
                  "`char-step` (the CHARACTER-STEPPED DFA a UCP \\b/\\B "
                  "takes under -e utf8, cli.md 1.9p7, match_api.md 6.3.2) "
                  "is in the set since [B152]: measured on utf8 asr-b-cyr-ucp "
                  "(abi 112), not an axis row",
        "description": "WHICH DFA scan this artifact contains: the O(n) "
                       "forward+reverse table pair (`unanchored`), the "
                       "per-start computed-goto loop an anchored pattern "
                       "takes (`attempt`), a provably-empty body that is "
                       "one `return 0` (`empty`), or -- abi 73, [OPT-REVEND] "
                       "-- the REVERSE-FROM-END walk an end-pinned body takes "
                       "(`rev-end`: every match ends at the subject's end or "
                       "just before a final newline, so the search reads the "
                       "tail from the end until the reverse machine dies and "
                       "carries no forward machine), or -- abi 92, [MEMFN] D172 S3 -- "
                       "the memfn kit's WINDOW SEARCH (`cover`: every match is "
                       "one fixed-width window, reported [c, c + k) with no "
                       "automaton run), or -- abi 95, [LANDWALK] -- the "
                       "LANDMARK WALK (`landmark-walk`: each occurrence of a "
                       "rare byte-class landmark L is found, the reverse "
                       "machine of the prefix P then L walks back from it to "
                       "the leftmost start, and one anchored run decides the "
                       "match there). Different loops with "
                       "different cost curves, and nothing else a consumer "
                       "can read distinguishes them",
    },
    "dfa_prefilter": {
        "type": "enum", "scope": "pattern",
        "values": ["none", "memchr", "byte-class", "memchr-bounded",
                   "byte-class-bounded", "offset-set", "offset-set-bounded",
                   "run-pinned", "run-pinned-bounded",
                   "first-memchr-bounded", "first-class-bounded",
                   "handoff"],
        "source": "<PREFIX>_DFA_PREFILTER, read through pb_dfa_prefilter(); "
                  "CHECKED against rx_info.prefilter (pb_info_prefilter()); "
                  "the value set is CHECKED against `pcrec --list-axes` "
                  "(testees/pcrec/list_axes.tsv, axis `prefilter`)",
        "description": "the CANDIDATE-START mechanism that DFA scan carries. "
                       "`none`'s largest cause is that the start state "
                       "ACCEPTS (no skip is sound), not that no filter was "
                       "wanted. The two `-bounded` values are a real "
                       "difference in what the mechanism buys under a "
                       "$/\\Z/\\z view -- every skip stops one byte short "
                       "and the memchr arm loses its early-out -- and not a "
                       "spelling of the unbounded pair. The two `offset-set` "
                       "values ([OPT-K], pcrec abi 9) scan for ONE byte at a "
                       "chosen offset k* inside the fixed-length prefix and "
                       "verify the other offsets per candidate; WHICH offsets "
                       "is `dfa_prefilter_offsets`. The two `run-pinned` "
                       "values ([OPT-LITSCAN] S1, pcrec abi 36) are the "
                       "offset-set block with the necessary run (`req_run`) "
                       "as ONE term at its fixed offset from every match's "
                       "start, verified as one memcmp per candidate -- the "
                       "run pre-check is then not emitted (`req_why` "
                       "`dominated`); removed by -fno-run-prefilter OR "
                       "-fno-offset-skip. The two `first-*-bounded` "
                       "values ([START-SET] stage 3, THE DFA HAT, pcrec "
                       "abi 64) are a SEEDED machine's (a `\\b`, a "
                       "lookbehind, a `(?m)` context) bounded skip testing "
                       "the pattern's START SET where it is a proper "
                       "subset of the start state's escape set -- one byte "
                       "by memchr, several by a 256-entry table -- and "
                       "re-seeding the scan state where the skip moved; "
                       "always `-bounded` (a seeded machine carries the "
                       "D11 bound); removed by -fno-start-set. `handoff` "
                       "([REQ-HANDOFF-L1], pcrec abi 75, [B136]) is the "
                       "forward scan that RE-ENTERS the pre-check's "
                       "handoff at each restart (re-finds the landmark, "
                       "moves to hit - K when that is ahead); removed by "
                       "-fno-req-handoff, which is listed on this axis AND "
                       "on `req-use`",
    },
    "dfa_prefilter_offsets": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_DFA_PREFILTER_OFFSETS ([OPT-K], pcrec abi 9+), "
                  "read through pb_dfa_prefilter_offsets(); same scope as "
                  "dfa_scan (every artifact that CONTAINS a DFA scan, VM "
                  "hybrids included); CHECKED to be \"none\" iff "
                  "dfa_prefilter is not an offset-set or run-pinned "
                  "value (OFFSET_SET_VALUES)",
        "description": "WHICH byte offsets from the candidate's own start the "
                       "offset-set filter tests, ascending, comma-separated, "
                       "`*` marking the one the scan searches for -- "
                       "`0,8*,13` on the uuid shape -- or `none` on every "
                       "artifact whose dfa_prefilter is not one of the two "
                       "offset-set or (pcrec abi 36+) two run-pinned values. A fact about the individual "
                       "MACHINE (free text), deliberately not folded into "
                       "dfa_prefilter's closed value set",
    },
    "dfa_scan_edge": {
        "type": "enum", "scope": "pattern",
        "values": ["none", "range", "fold", "kit", "bitmap", "mixed"],
        "source": "<PREFIX>_DFA_SCAN_EDGE ([OPT-5] STEP 1, pcrec abi 13+), "
                  "read through pb_dfa_scan_edge(); same scope as dfa_scan "
                  "(every artifact that CONTAINS a DFA scan, VM hybrids "
                  "included -- match_api.md 6.3: the iff joined unchanged); "
                  "no rx_info mirror; the value set is CHECKED against "
                  "`pcrec --list-axes` (axis `scan-body`)",
        "description": "HOW that scan tests the class of a SCAN EDGE -- a "
                       "maximal run of states differing only in how many "
                       "bytes of ONE fixed class have been counted, "
                       "replaced by a bounded cursor loop whose only "
                       "loop-carried value is the cursor and DELETED from "
                       "the transition table (tuning.md 2.18): `range` "
                       "(every edge tests a contiguous byte range -- "
                       "subtract-and-compare against two immediates), "
                       "`bitmap` (at least one edge's class is not "
                       "contiguous: a 256-byte membership read, addressed "
                       "by the byte just read, never by a previous load's "
                       "result), `fold` / `kit` (pcrec abi 52/53, "
                       "[CLS-TREE] S2: at the size-leaning --tune=-2/-1 "
                       "positions only, an ASCII case pair tested as "
                       "`(byte | 0x20) == x` / a class tested by its "
                       "static inline kit matcher where that is smaller "
                       "than the table -- never at this project's default "
                       "position), `mixed` (an artifact-level composition: "
                       "its machines took both forms), `none` (no machine "
                       "carries a collapsible run, an `attempt`/`empty` "
                       "scan, or -fno-scan-edge). The stamp reports the "
                       "`scan-body` axis; the companion `scan-edge` axis "
                       "(per STATE: edge at all?) is the one the deny "
                       "flag removes",
    },
    "dfa_start": {
        "type": "enum", "scope": "pattern",
        "values": ["pinned", "end-minus-width", "landing", "reverse-pass",
                   "attempt-start"],
        "source": "<PREFIX>_DFA_START ([OPT-5] STEP 2, pcrec abi 16+; "
                  "`attempt-start` is the ABSENCE value the abi-73 "
                  "generated stamp rule writes where the search path asks "
                  "no RECOVER -- an `attempt` loop or the empty engine; "
                  "`end-minus-width` and `landing` are the two abi-74 "
                  "[START-LANDING] RECOVER rows, between `pinned` and "
                  "`reverse-pass`, first match wins, and carry no reverse "
                  "machine), read "
                  "through pb_dfa_start(); CHECKED against "
                  "rx_info.search_form (pb_info_search_form()), which is "
                  "NON-NULL on exactly the artifacts the macro is defined "
                  "on. Same scope as dfa_scan (every artifact that CONTAINS "
                  "a DFA scan, VM hybrids included -- match_api.md 6.3: the "
                  "iff joins unchanged), and deliberately NOT dfa_match's "
                  "narrower one; the value set is CHECKED against `pcrec "
                  "--list-axes` (axis `search-start`)",
        "description": "HOW the SEARCH entry recovers the match START "
                       "(tuning.md 2.19): `pinned` (the forward machine's "
                       "start state accepts UNCONDITIONALLY -- at every "
                       "position, under every position view, in every class "
                       "context -- so a match exists wherever the search "
                       "begins, every accept the forward loop records "
                       "belongs to a thread that began at `search_from`, "
                       "and the post-loop block writes that offset "
                       "directly; THE ARTIFACT THEN CARRIES NO REVERSE "
                       "MACHINE AT ALL -- no reverse transition, accept, "
                       "byte-class, stay or scan-edge table, no "
                       "`<prefix>_reverse_*` accessor block and no "
                       "backwards scan loop) or, [START-LANDING] abi 74, "
                       "`end-minus-width` (every match is one byte width W, "
                       "so the start is the verified end minus W) or "
                       "`landing` (the start is where the forward scan's "
                       "candidate skip last landed, stepped past an "
                       "ill-formed character under utf8) -- both carry NO "
                       "reverse machine either, first match wins in that "
                       "order -- or `reverse-pass` (the second, "
                       "backwards scan over that machine, from the match "
                       "end to the furthest-back accepting position; the "
                       "fallback). The "
                       "two forms are ANSWER-IDENTICAL -- caps[0][0]'s "
                       "absolute-offset contract and the zero-length-match "
                       "convention hold under both, the pinned form "
                       "DEPENDING on them rather than altering them -- so "
                       "this axis is a COST and SIZE fact only",
    },
    # [B74] (pin 8d716693, abi 29, [OPTLOOP.1] batch 1): three new stamps,
    # none with an rx_info mirror (struct rx_info byte-identical to abi 27
    # -- the shim floor stays 16). `req_byte` and `end_window` are on
    # EVERY artifact, both engines; `vm_start` is the VM route's own axis.
    "req_byte": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_REQ_BYTE ([OPT-REQBYTE], pcrec abi 29+), read "
                  "through pb_req_byte(); scope \"every\" (every artifact, "
                  "both engines); no rx_info mirror",
        "description": "the RIGHTMOST literal byte every match of the "
                       "pattern must contain, as a decimal string (a "
                       "bottom-up AST walk: concatenation unions, "
                       "alternation intersects, a min-0 quantifier "
                       "contributes nothing, a one-byte class is a "
                       "singleton, a backreference/call/assertion is "
                       "empty) -- one memchr over [search_from, "
                       "subject_length) then answers NOMATCH for the whole "
                       "call, the same role as PCRE2's own LASTCODEUNIT. "
                       "\"none\" when no byte is necessary on every path "
                       "(an alternation with no common literal, a "
                       "caselessly folded literal, a nullable quantifier), "
                       "or under -fno-req-byte",
    },
    "end_window": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_END_WINDOW ([OPT-ENDWIN], pcrec abi 29+), read "
                  "through pb_end_window(); scope \"every\" (every "
                  "artifact, both engines); no rx_info mirror",
        "description": "when every alternative ends in $/\\Z/\\z outside "
                       "multiline AND the pattern's maximum width is "
                       "finite, the byte count (a decimal string) beyond "
                       "which the subject's tail cannot start a match -- "
                       "both search entries raise search_from to "
                       "subject_length minus this bound (eps folded in: 1 "
                       "for $/\\Z's final-newline allowance, 0 for \\z). "
                       "\"none\" when the pattern is not end-anchored, its "
                       "width is unbounded, it contains \\G, the encoding "
                       "has non-boundary positions, or under "
                       "-fno-end-window",
    },
    "vm_start": {
        "type": "enum", "scope": "pattern",
        "values": ["anchored", "gstart", "unanchored"],
        "source": "<PREFIX>_VM_START ([OPT-ANCHOR-VM], pcrec abi 29+), read "
                  "through pb_vm_start(); scope \"vm\" (the VM route only "
                  "-- absent on a DFA artifact, which has no VM attempt "
                  "loop to bound); no rx_info mirror; the value set is "
                  "CHECKED against `pcrec --list-axes` (axis "
                  "`vm-anchor-bound`)",
        "description": "the VM attempt loop's proven start bound: "
                       "`anchored` (every alternative begins with ^ "
                       "outside multiline or \\A, so only offset 0 can "
                       "start a match and the loop stops after one pass), "
                       "`gstart` (every alternative begins with \\G, so "
                       "only the caller's own search_from can start a "
                       "match and the loop stops after one pass), or "
                       "`unanchored` (the fallback: nothing was proved "
                       "about where a match begins, or the deny flag -- "
                       "the loop runs to subject_length as it always has)",
    },
    # [B80] (pin b1885a83, abi 30, [OPTLOOP] cycle 2 batch 2, [OPT-REQPOS]
    # tier 2b): a FOURTH stamp on the same "every"/no-rx_info-mirror terms
    # as req_byte/end_window above -- the necessary literal RUN, one
    # word-grain generalisation of req_byte's single byte. Where a run
    # ships, req_byte itself reports the run's own scanned member (its
    # emitted memchr moves to the run's rarest byte; the one-byte check
    # is subsumed, never emitted alongside it).
    "req_run": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_REQ_RUN ([OPT-REQPOS] tier 2b, pcrec abi 30+), "
                  "read through pb_req_run(); scope \"every\" (every "
                  "artifact, both engines, same as req_byte/end_window); "
                  "no rx_info mirror",
        "description": "the NECESSARY LITERAL RUN of two or more "
                       "contiguous bytes every match of the pattern must "
                       "contain (the same bottom-up walk as req_byte with "
                       "a second accumulator: a concatenation joins the "
                       "left factor's guaranteed suffix to the right "
                       "factor's guaranteed prefix, an alternation keeps "
                       "only the branches' common prefix and suffix, "
                       "nothing joins across a repeat's iterations), as "
                       "LOWERCASE HEX bytes plus \"@\" plus the scanned "
                       "member's index -- one memchr for the run's "
                       "rarest member plus one constant-length memcmp per "
                       "hit answers NOMATCH for the whole call where the "
                       "byte alone could not. Truncated to the lowest-"
                       "frequency window of at most 8 bytes containing "
                       "the scan byte on a longer run (PCREC_MAX_REQ_RUN_"
                       "EMIT). \"none\" when no run of two or more bytes "
                       "is necessary (a single literal between non-"
                       "literals, a caselessly folded literal, an "
                       "alternation with no common affix), or under "
                       "-fno-req-run or -fno-req-byte (no run check "
                       "without a byte)",
    },
    # [B84] (pin 6ef76820, abi 31, [OPT-PRECHECK-ADMIT], inbox I-102): a
    # FIFTH stamp on the same "every"/no-rx_info-mirror terms as req_byte/
    # end_window/req_run above -- NOT a further analysis but a question
    # about the SAME analysis's two siblings: whether the derived
    # req_byte/req_run check was actually EMITTED into the artifact, and
    # why not when it was not. Deliberately NOT an axis (no flag, no bit;
    # pcrec docs/spec/tuning.md 2.29) -- list_axes.tsv gains no row for it,
    # confirmed byte-identical against the pin at re-pin time.
    "req_why": {
        "type": "enum", "scope": "pattern",
        "values": ["none", "emitted", "one-attempt", "dominated",
                   "untestable"],
        "source": "<PREFIX>_REQ_WHY ([OPT-PRECHECK-ADMIT], pcrec abi 31+; "
                  "`untestable` joined at abi 106, [RUN-POS-SET] stage 3, "
                  "[B152]: the `req-admit` table's order-4 row), "
                  "read through pb_req_why(); scope \"every\" (every "
                  "artifact, both engines, same as req_byte/end_window/"
                  "req_run); no rx_info mirror; not an axis -- no "
                  "list_axes.tsv row, no deny flag",
        "description": "why the req_byte/req_run analysis's derived "
                       "check does or does not appear in the artifact. "
                       "\"none\" HOLDS IFF req_byte itself reads \"none\" "
                       "(the pair's own cross-check: no byte was derived "
                       "on every path, or under -fno-req-byte, so "
                       "\"found nothing\" and \"never ran\" are one "
                       "state). \"emitted\" -- the check fired as "
                       "written, the ordinary case. \"one-attempt\" -- "
                       "declined on a fully-anchored machine (the DFA's "
                       "own dfa_interior_dead or the VM's start_anchor != "
                       "none): with nothing between attempts to skip, "
                       "the whole-window pre-check would only ever "
                       "confirm what the single attempt is about to "
                       "prove anyway. \"dominated\" -- declined because a "
                       "candidate-start scan already running ahead of "
                       "the DFA route scans the SAME byte no more "
                       "densely than the pre-check would (identity "
                       "first, then a byte-frequency-prior comparison "
                       "under plain-byte encoding): the ONE-BYTE form "
                       "only -- a necessary RUN is never dominated by a "
                       "plain byte scan, since the run dismisses "
                       "strictly more than the byte alone. \"untestable\" "
                       "-- (abi 106) a run is stated but the memfn kit's run "
                       "decision declines it on the pre-check (no findable "
                       "position) and no necessary-set member leads: the "
                       "pre-check would test nothing",
    },
    # [B37] (pin 334fd10e, abi 17, [CC-DIFF] STEP 1): a COUNT on
    # RX_DFA_TABLE's own scope -- the scan family's iff a fourth time. A
    # family-(b) activity fact under a family-(a) scope, which is why it
    # sits here beside the DFA selection stamps rather than with the
    # VM-only trio below.
    "dfa_uniform_folds": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_DFA_UNIFORM_FOLDS ([CC-DIFF] STEP 1, pcrec abi "
                  "17+), read through pb_dfa_uniform_folds() behind "
                  "pb_has_dfa_uniform_folds(); same scope as dfa_table "
                  "(every artifact that CONTAINS a DFA scan, VM hybrids "
                  "included -- match_api.md 6.3: `on exactly the same "
                  "footing and under exactly the same IFF as _DFA_TABLE`); "
                  "no rx_info mirror (D77), so there is no second spelling "
                  "to check it against -- what IS checked is its scope "
                  "(STAMP_SCOPE) and, in tools/selfcheck.py, its VALUE on "
                  "the [B33] (3) fold witnesses (4 on a pinned "
                  "cls-upto-N rung with an anchored machine, 2 on a "
                  "pinned search-filter one, 0 on every reverse-pass "
                  "corpus DFA) and the OBJECT-size consequence (a folds-4 "
                  "artifact's -O2 object has NO .rodata section)",
        "description": "how many of this artifact's DFA tables "
                       "(`<m>_next_state` / `<m>_is_accepting`, two per "
                       "machine the artifact CONTAINS: the forward machine "
                       "always, the reverse one unless the search is "
                       "start-pinned, the anchored one under "
                       "`dfa_match unwrapped` -- so 0..6) had ALL-EQUAL "
                       "cells and were therefore NOT EMITTED, the accessor "
                       "returning the constant instead (`65535` under "
                       "`premultiplied`, `-1` under `indexed`) while "
                       "keeping its state and class parameters so a call "
                       "site's `subject[pos++]` is still evaluated. "
                       "`dfa_table` keeps naming the encoding that was "
                       "SELECTED -- the selection still happens and still "
                       "fixes the folded constant's value -- so "
                       "`premultiplied` beside folds 4 is an artifact that "
                       "carries NO transition table at all. A COUNT and "
                       "deliberately not a mask: a whole-artifact total "
                       "with no per-quantifier axis to mix. 0 is a value "
                       "(every table had a varying cell), and so is it on "
                       "an `attempt`/`empty` scan (no table to fold)",
    },
    "dfa_match": {
        "type": "enum", "scope": "pattern",
        "values": ["unwrapped", "search-filter", "nomatch"],
        "source": "<PREFIX>_DFA_MATCH ([ENG-ABS], pcrec abi 10+; `nomatch` "
                  "joined at abi 73: the empty engine's `<prefix>_match` "
                  "answers -1 at once), read "
                  "through pb_dfa_match(); CHECKED against rx_info.match_form "
                  "(pb_info_match_form()), which is NULL wherever the macro "
                  "is absent. Scope: every artifact whose engine is `dfa`, "
                  "and NO VM artifact, hybrids included -- it describes the "
                  "_match ENTRY, not a scan (match_api.md 6.3)",
        "description": "HOW `<prefix>_match` / `_match_caps` answer on a DFA "
                       "artifact: `unwrapped` (a THIRD, anchored forward "
                       "machine run from ctx->pos -- no reverse pass, a "
                       "failing probe stops at the first byte that cannot "
                       "continue a match here) or `search-filter` (the "
                       "unanchored search with non-pos starts rejected: "
                       "`attempt` and `empty` scans, an anchored machine "
                       "over PCREC_ANCHORED_MAX_STATES, or -fno-anchored-dfa)",
    },
    "unroll_k": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_UNROLL_K ([ART-SIZE], pcrec abi 11+), read "
                  "through pb_unroll_k(); VM artifacts only",
        "description": "the unroll factor the VM counter rung was emitted "
                       "at (8 by default); `unroll_k_why` says who chose it",
    },
    "unroll_k_why": {
        "type": "enum", "scope": "pattern",
        "values": ["default", "option", "denied", "size-model",
                   "size-model-declined", "cap-rescue", "capacity-declined"],
        "source": "<PREFIX>_UNROLL_K_WHY ([ART-SIZE], pcrec abi 11+), read "
                  "through pb_unroll_k_why(); VM artifacts only. The seven "
                  "values are match_api.md 6.3's / limits.md 8's; since pin "
                  "263b013 the registry's `size-term` axis carries a "
                  "stamp_value on every row ([B18]'s documented gap, closed "
                  "by pcrec [REG-SV]), so the value set is CHECKED against "
                  "`pcrec --list-axes` like the other name-valued macros",
        "description": "WHY unroll_k is what it is: `default` (the term ran, "
                       "the artifact was under its 120,000-code-byte "
                       "threshold), `option` (--unroll=K), `denied` "
                       "(-fno-size-term), `size-model` (the ladder's K was "
                       "taken), `size-model-declined` (the materiality bar "
                       "rejected it), `cap-rescue` (a size cap took it "
                       "anyway), `capacity-declined` (the K it wanted would "
                       "have lowered the declared frame_capacity / "
                       "subject_ceiling below the default's -- limits.md 8a)",
    },
    "max_emit_code_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_MAX_EMIT_CODE_BYTES ([ART-SIZE], pcrec abi 11+), "
                  "read through pb_max_emit_code_bytes(); VM artifacts only, "
                  "like the quantity it bounds",
        "description": "the EFFECTIVE cap on comment-excluded C bytes OUTSIDE "
                       "table initializers this artifact was built under "
                       "(500,000 by default; --max-emit-code-bytes=N is "
                       "raise-only). An emergency failsafe, not a tuned "
                       "threshold (pcrec D84)",
    },
    "max_emit_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_MAX_EMIT_BYTES ([ART-SIZE], pcrec abi 11+), read "
                  "through pb_max_emit_bytes(); EVERY artifact, both engines",
        "description": "the EFFECTIVE cap on total comment-excluded emitted "
                       "bytes this artifact was built under (1,000,000 by "
                       "default; --max-emit-bytes=N is raise-only), so an "
                       "artifact that fitted is distinguishable from one "
                       "built with a raised cap without the command line",
    },
    # -- [OPT-4] (pcrec abi 12, [B19]): the engine ROUTE as a closed set,
    # and the prefilter LANGUAGE pair. The route is on EVERY artifact; the
    # language pair is on every VM HYBRID and no other artifact -- a THIRD
    # independent selection beside `prefilter` (does the VM run a DFA ahead
    # of its program) and `dfa_prefilter` (what candidate-start filter that
    # DFA's scan carries): WHICH LANGUAGE that DFA recognises.
    "engine_sel": {
        "type": "enum", "scope": "pattern",
        "values": ["selected", "forced", "overflowed-dfa",
                   "overflowed-prefilter", "collapsed-prefilter",
                   "declined-nullable", "size-cap-retry",
                   "declined-nullable-default",
                   # [B156] (pin 8ebbb8813, [CHECKERS] U3 D206, NOT an abi
                   # step: a stamp VALUE): the lookaround DFA crossed its
                   # cells budget or a DFA/size limit and was DECLINED; the
                   # artifact is the -fno-long-lookaround-dfa one and the
                   # value OUTRANKS any fallback value it would carry
                   # (match_api.md 6.3). [B159] (pin 9d90cb691, U3 step 4):
                   # the lookaround DFA is the DEFAULT, so this value is
                   # reachable under plain `pcrec` (the budget/limit decline
                   # of the DEFAULT route); it was lever-only at 8ebbb8813.
                   "declined-lookaround-dfa"],
        "source": "<PREFIX>_ENGINE_SEL ([OPT-4], pcrec abi 12+; two values "
                  "added at 263b013 -- [OPT-4.1]'s `declined-nullable` and "
                  "[LIM-1]'s `size-cap-retry` -- with no abi bump, and an "
                  "EIGHTH at abi 14 -- [OPT-4.2]'s "
                  "`declined-nullable-default`), read "
                  "through pb_engine_sel(); EVERY artifact, both engines; no "
                  "rx_info mirror -- CHECKED against the config (`forced` iff "
                  "--engine= was named) and against the prefilter stamps it "
                  "implies; the value set is CHECKED against `pcrec "
                  "--list-axes` (axis `engine-route`)",
        "description": "HOW the engine was chosen, as one token: `selected` "
                       "(auto chose on the AST and nothing overflowed -- the "
                       "common case on both engines), `forced` (--engine=vm "
                       "or =dfa, so auto selected nothing), `overflowed-dfa` "
                       "(auto, the DFA was to be the ENGINE, its build "
                       "overflowed a cap and no prefilter survived -- "
                       "[SEL-1]), `overflowed-prefilter` (auto, the VM was "
                       "already chosen and only its prefilter's DFA "
                       "overflowed, so the prefilter was dropped), "
                       "`collapsed-prefilter` (auto, a DFA build overflowed "
                       "a STATE cap and the [SEL-1] retry KEPT a prefilter "
                       "by rebuilding it from the count-collapsed language "
                       "-- [OPT-4]), `declined-nullable` (auto, a [SEL-1] OR "
                       "[OPT-4] retry OFFERED the count-collapsed prefilter "
                       "and DECLINED it because the collapsed language is "
                       "NULLABLE -- it matches the empty string, so the "
                       "filter could never dismiss a position; no prefilter "
                       "survives -- [OPT-4.1]), `size-cap-retry` (auto, an "
                       "emitted-SIZE cap refused the exact artifact and the "
                       "[OPT-4] size rung's count-collapsed prefilter "
                       "SURVIVED -- [LIM-1], replacing the `selected` "
                       "mislabel this bench's O-8/O-10 flagged), and "
                       "`declined-nullable-default` (abi 14, [OPT-4.2]: the "
                       "SAME nullability policy with NO rung involved -- "
                       "nothing overflowed, and the ORDINARY hybrid's own "
                       "EXACT prefilter language is nullable, so the "
                       "prefilter is declined; like `declined-nullable` the "
                       "artifact reads prefilter `none` and carries no "
                       "language pair). FIVE of the eight are `fell back` "
                       "in pcrec's own reading (match_api.md 6.3 excludes "
                       "`declined-nullable-default` from that five: nothing "
                       "overflowed on that path). THIS BENCH'S ask-(b) "
                       "bucket is the WIDER one Frank spelled -- `not in "
                       "(selected, forced)`, so the eighth value IS in it: "
                       "the question the bucket answers is `did auto end up "
                       "somewhere other than its ordinary choice`, and a "
                       "declined prefilter is such a place whether or not a "
                       "cap was hit. The divergence from pcrec's five is "
                       "DELIBERATE and stated here so a reader of the "
                       "report is never left to guess which reading the "
                       "column took. Since 263b013 the bucket reads the "
                       "VALUE and nothing else (never the `_why` prefix: "
                       "the size-cap rescue has its own token now)",
    },
    "vm_prefilter_lang": {
        "type": "enum", "scope": "pattern",
        "values": ["exact", "count-collapsed"],
        "source": "<PREFIX>_VM_PREFILTER_LANG ([OPT-4], pcrec abi 12+), read "
                  "through pb_vm_prefilter_lang(); every VM HYBRID (where "
                  "`prefilter` reads `hybrid`) and NO other artifact -- "
                  "match_api.md 6.3's own iff for this pair, checked in "
                  "both directions by STAMP_SCOPE; the value set is CHECKED "
                  "against `pcrec --list-axes` (axis `prefilter-lang`)",
        "description": "WHICH LANGUAGE the VM's prefilter DFA recognises: "
                       "`exact` (the pattern's own -- the DEFAULT under "
                       "ruling B, prefilter_count_independence.md 10a) or "
                       "`count-collapsed` (a sound SUPERSET: every X{m,n} "
                       "lowered to X{min(m,1),}, so the machine does not "
                       "scale with the count; the filter's rejection is "
                       "still sound and the answers identical, but it "
                       "cannot bound the match END, so the artifact reads "
                       "`RX_VM_PRUNE_CEILING subject-end`). Reached only by "
                       "-fprefilter-collapse or by a retry rung of "
                       "compile_driver's ladder -- `vm_prefilter_lang_why` "
                       "says which",
    },
    "vm_prefilter_lang_why": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_VM_PREFILTER_LANG_WHY ([OPT-4], pcrec abi 12+), "
                  "read through pb_vm_prefilter_lang_why(); same scope as "
                  "vm_prefilter_lang. FREE TEXT (two of its values carry a "
                  "number), so a `string` pair rather than an enum",
        "description": "WHY the language is what it is: `exact` / `no "
                       "counted repeat` (the default, nothing to collapse "
                       "or nothing collapsed), `forced` (-fprefilter-"
                       "collapse), `dfa overflow retry, exact nfa N` (the "
                       "[SEL-1] rung: a DFA STATE cap overflowed and the "
                       "retry rebuilt the prefilter from the collapsed "
                       "language -- N is the exact prefilter NFA's state "
                       "count), `size cap retry, exact N > cap` (the "
                       "[OPT-4] rung: an emitted-size cap refused the exact "
                       "artifact at N bytes), `nullable collapsed language` "
                       "([OPT-4.1], 263b013: -fprefilter-collapse asked for "
                       "the collapse and the POLICY declined it -- the "
                       "collapsed language is nullable -- so the prefilter "
                       "is kept and built from the EXACT language; exists "
                       "ONLY under that flag, because on a ladder rung the "
                       "same decline leaves no prefilter at all and stamps "
                       "`engine_sel declined-nullable` instead -- pcrec "
                       "tuning.md 2.17). The two `retry` prefixes are "
                       "the RESCUES; `-fno-prefilter-collapse` denies both "
                       "rungs (the state-cap one then drops the prefilter, "
                       "the size-cap one then REFUSES the pattern -- "
                       "[B118]/D135: UNLESS the size-cap ladder's own LAST "
                       "rung then rescues it a second way, dropping the "
                       "prefilter rather than refusing; see "
                       "`vm_prefilter_why` below, which is what that "
                       "second rescue stamps and this one does not",
    },
    # [B118] (D135, [PF-DROP], pcrec fc719ca4's ancestor 4ee4a90a73): the
    # size-cap ladder's LAST, general rung -- when an emitted-size cap
    # refuses a VM HYBRID that still carries a prefilter, the rung drops
    # it (ORs PCREC_NO_PREFILTER into the retry) rather than refusing the
    # pattern outright. The SAME `engine_sel "size-cap-retry"` token as
    # the pre-existing [LIM-1]/[OPT-4] rescue, but this one's artifact
    # reads `prefilter "none"` and carries NO language pair -- a THIRD
    # shape `_check_agreement`'s size-cap-retry conjunct must accept
    # beside the two match_api.md 6.3 already names (the VM-hybrid
    # collapsed-prefilter survivor, the DFA anchored/premultiplied-table
    # drop).
    "vm_prefilter_why": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_VM_PREFILTER_WHY ([PF-DROP], pcrec abi "
                  "unchanged -- D135 ships with NO abi event), read "
                  "through pb_vm_prefilter_why() behind "
                  "pb_has_vm_prefilter_why(); no rx_info mirror. PRESENT "
                  "ONLY WHERE THE RUNG FIRED (not unconditional on every "
                  "hybrid the way vm_prefilter_lang/_why are), so it "
                  "carries no STAMP_SCOPE row -- MEASURED: `(\\p{Xwd})` "
                  "under -e utf8, default settings, stamps it; the same "
                  "pattern under --engine=vm (no auto retry ladder at "
                  "all) does not",
        "description": "the size-cap ladder's LAST rung firing: "
                       "'size cap retry, hybrid N > CAP' -- N the last "
                       "REFUSED attempt's emitted byte count, CAP the "
                       "limit it exceeded. The artifact that carries this "
                       "line is a VM hybrid whose prefilter was DROPPED "
                       "to fit (`vm_prefilter \"none\"`, `engine_sel "
                       "\"size-cap-retry\"`, no language pair) -- the one "
                       "population where `engine_sel` reads "
                       "`size-cap-retry` on an artifact with NO surviving "
                       "prefilter at all. Witness: `(\\p{Xwd})` under "
                       "`-e utf8`, refused at 1,027,978 B under "
                       "`--engine=vm`'s non-hybrid form, ships at 31,300 B "
                       "under `auto`'s default cap via this rung "
                       "(pcrec's own lane report; the exact byte count is "
                       "this project's `--features all` protocol's own, "
                       "not pcrec's bare-default number)",
    },
    # -- the ADAPTER's own two size facts and the warning ([B19], I-18
    # (iv)/(3)): not stamps, measured on the emitted files by pcrec's own
    # definition. Every compiled artifact carries the first two.
    "emit_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "adapter.emit_size() over the emitted .c and .h -- a port "
                  "of pcrec src/core/compile.c's `emit_size_measure` (total "
                  "minus comment bytes; tests/lib/size_count.sh's rule), "
                  "CONTROLLED byte-exactly against the `--warn-emit-bytes` "
                  "message's first number wherever that warning fires",
        "description": "the artifact's emitted C source in bytes, comments "
                       "EXCLUDED, .c + .h summed as pcrec sums them -- the "
                       "quantity `max_emit_bytes` caps and the size log / "
                       "[ART-SIZE] census measure; beside `artifact_bytes` "
                       "(the .so) so gcc time and object size can be read "
                       "against the source that produced them",
    },
    "emit_code_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "adapter.emit_size() -- `emit_bytes` minus every byte of "
                  "a `static const ... rx_*[N] = {` initializer (the table "
                  "rule of artifact_size_term.md 4.2); CONTROLLED against "
                  "the `--warn-emit-bytes` message's second number",
        "description": "the comment-excluded bytes OUTSIDE table "
                       "initializers -- the quantity `max_emit_code_bytes` "
                       "caps (the one that tracks gcc time; a table-"
                       "dominated DFA artifact has a large `emit_bytes` "
                       "and a small one of these)",
    },
    # -- [B88] (BD13, record schema v1.7): THE PROGRAM IDENTITY. Not a
    # stamp: a hash of the emitted text under the census tool's own v2
    # normalization, so two compile rows of one config at two pins are
    # PROGRAM-IDENTICAL iff their values are equal -- the null-control
    # band's population read off the records instead of a re-emit census.
    "program_sha256": {
        "type": "sha256", "scope": "pattern",
        "source": "tools/program_identity.py `program_sha256_of_files()` "
                  "over the emitted .c and .h (the census's v2 "
                  "normalization, imported: C comments removed and blank "
                  "runs collapsed -- so `-fcomments` cannot move it -- the "
                  "pin-constant PCREC_RX_ABI_H declaration block, the "
                  "unread rx_info reflection initializer and every #define "
                  "no emitted line references dropped; everything else "
                  "compared verbatim)",
        "description": "sha256 of the artifact's normalized PROGRAM text: "
                       "equal on two rows of one config iff the emitted "
                       "program did not change (the null band's identity, "
                       "docs/design/null_band_v1.md; BD13). A pin-wide ABI "
                       "or shim change is NOT in it -- a pin covariate, "
                       "inside the band by design",
    },
    # -- [B145] (BD13 amendment, record schema 1.10): the SECOND program
    # hash. `program_sha256` above stays normalization v2 forever; this one
    # is v3 (the find-all scaffold and the forwarder/twin pairs of abi
    # 77-84 folded away), so it reads "the same program" across those abi
    # steps. A reader never picks between them: pcrecbench/identity.py
    # `same_program` is the ONE chooser.
    "program_sha256_v3": {
        "type": "sha256", "scope": "pattern",
        "source": "tools/program_identity.py `program_sha256_v3_of_files()` "
                  "over the emitted .c and .h (normalization v3 = v2 plus "
                  "the iterator-scaffold chunks dropped by name, exported "
                  "forwarder/twin pairs folded, chunks sorted)",
        "description": "sha256 of the artifact's v3-normalized PROGRAM "
                       "text: equal on two rows of one config iff the "
                       "emitted program did not change, ACROSS abi 77-84's "
                       "scaffold and forwarder changes. Compared only with "
                       "another v3 value, only through "
                       "pcrecbench/identity.py (BD13 amendment, [B145])",
    },
    "warned_emit_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "the `pcrec: warning: large artifact: B bytes ...` line on "
                  "the emit-c step's stderr (limits.md 8, `--warn-emit-"
                  "bytes`, default 250,000; exit code unchanged), parsed by "
                  "WARN_RE; the whole line is also appended to the row's "
                  "diagnostic",
        "description": "PRESENT ONLY when pcrec printed its advisory "
                       "large-artifact warning for this compile; the value "
                       "is the total the message names (== emit_bytes, "
                       "checked). ABSENT means no warning -- never a "
                       "failure either way",
    },
    # -- [B115] THE FINDINGS STAMP (pcrec [FINDINGS] B1, abi 40;
    # docs/spec/findings.md 5-7). Read from the emitted TEXT, not through
    # shim.c (no shim getter reads rx_info.findings -- D77's "no run-time
    # consumer" precedent, unchanged since [B108] first noted the field's
    # arrival); the value is a static string fixed at emit time, so the
    # source already open for `emit_bytes` carries it byte for byte.
    "findings": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_FINDINGS, read from the emitted .c/.h text by "
                  "FINDINGS_RE (adapter.findings_stamp()); unconditional on "
                  "every artifact this pin emits (abi >= 40)",
        "description": "which FINDINGS bundle and byte-rate digest "
                       "answered this compile: `byte-rate=<bundle>:<16-hex "
                       "digest>` (docs/spec/findings.md 5). `default` on "
                       "every artifact with no --analysis/-I named; the "
                       "bundle a DECLARED or PROFILED cell claims must be "
                       "cross-checked against this field before the cell's "
                       "number is trusted -- `pcrec --list-analysis NAME` "
                       "prints the identical digest for the same (query, "
                       "encoding) ([B115], inbox I-118 S2)",
    },
    # -- [B142] (pin 9ae59f5d4, abi 77..84): THREE unconditional text-read
    # stamps, `findings`' shape (a static string fixed at emit time, read off
    # the emitted text the size port already opens; NO shim getter, NO driver
    # line, so the shared driver binary does not change and one build still
    # serves every pin). Each is stamped on EVERY artifact of both engines at
    # its abi (MEASURED over the census, tools/selfcheck.py check_b142_stamps).
    "compound": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_COMPOUND ([COMPOUND] B4, pcrec abi 77+), read "
                  "from the emitted .c/.h text by TEXT_STAMP_RES "
                  "(adapter.text_stamps()); no rx_info mirror",
        "description": "whether the artifact is a COMPOUND (a pin-only "
                       "pattern split into a controller and two bounded "
                       "parts, compound.md): `none` (the plain artifact), "
                       "a compound row's name (`split`), or `forced-off` "
                       "(pcrec's harness-only lever; never set by this "
                       "bench). No CLI deny flag exists; the "
                       "`drop-compound` size-cap fallback is the only "
                       "off-ramp",
    },
    "iter_retry": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_ITER_RETRY ([FINDALL-NEXT] I1, pcrec abi "
                  "83/84), read from the emitted text by TEXT_STAMP_RES; no "
                  "rx_info mirror",
        "description": "how the find-all iterator `<prefix>_next` retries "
                       "after an empty match at the iterator's start "
                       "(match_api.md 6.3.13): `none`, `retry` or "
                       "`retry-budgeted` (the abi-84 names; abi 83 spelled "
                       "them dfa-root / vm-guard). The iterator is scaffold: "
                       "this bench's protocol calls `_search`/`_match`, "
                       "never `_next`",
    },
    "measures": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_MEASURES ([MEASURE-SET] M0, pcrec abi 82+) and "
                  "its rx_info.measures mirror, read from the emitted text "
                  "by TEXT_STAMP_RES",
        "description": "the measurement set a compile consulted, as "
                       "`id@rev:digest16`, or the empty string when none "
                       "was read (measures.md 4). `\"\"` on every artifact "
                       "at this pin: no memfn-kit row reads a set key "
                       "before the kit's B4",
    },
    # -- [B152] (pin d6c5e71a5, abi 98, [XARCH-DEV] units U2 + U3): a FOURTH
    # unconditional text-read stamp, the same shape as the three above (NO
    # shim getter, NO driver line -- the shared driver binary is unchanged).
    "targets": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_TARGETS ([XARCH-DEV] U2+U3, pcrec abi 98+), "
                  "read from the emitted text by TEXT_STAMP_RES; no "
                  "rx_info mirror; on EVERY artifact of both engines",
        "description": "the compile's ONE CPU target as stated to the memfn "
                       "kit, `family:members` -- `none:generic` at the "
                       "default (no -fmemfn-simd), which is every testee "
                       "this bench pins; a SIMD target (-fmemfn-simd[=LIST]) "
                       "names its family and level and the artifact then "
                       "carries the kit's family guard and target region "
                       "(match_api.md 6.3.10)",
    },
    # -- [B147] (pin 614d45eb3, abi 89, [INLINE-C] stage 1b, match_api.md
    # 11.2-11.4): CALLOUTS COMPILE, and a callout artifact does not LINK on
    # its own. The binding is OURS to supply (pcrec ships no helper), so the
    # record says WHICH shape was timed.
    "callout_bindings": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_CALLOUT_BINDINGS (match_api.md 11.2 para 3), "
                  "read from the emitted .h text by TEXT_STAMP_RES; present "
                  "only on a callout-bearing artifact (abi >= 89)",
        "description": "the binding symbols the artifact declares `extern` "
                       "and needs at link time, sorted, comma-separated "
                       "(`rx_callout_1`). Counts what the pattern NAMES, "
                       "reachable or not (11.2 para 3)",
    },
    "callout_binding": {
        "type": "enum", "scope": "pattern",
        "values": ["separate-tu-pass", "separate-tu-callee", "inline"],
        "source": "adapter.callout_binding_source(): the binding unit this "
                  "adapter generates and compiles beside shim.c; PRESENT "
                  "only where callout_bindings is",
        "description": "the SHAPE the callout cells are timed in: "
                       "`separate-tu-pass` = each listed symbol defined as "
                       "`const rx_callout_ref <name> = { pass_fn, NULL }` in "
                       "its OWN translation unit (callout_binding.c, same "
                       "compiler and flags as the shim, no LTO), pass_fn "
                       "returning RX_PASS (0) -- so each fire is one "
                       "INDIRECT call that gcc cannot inline (a unity build "
                       "would inline it; I-166's timing-shape note). "
                       "Equivalent to libpcre2 with NO callout function set, "
                       "which is how every libpcre2 testee runs the same "
                       "pattern. `separate-tu-callee` ([B148] L5, the "
                       "unusual set's callout arms): each symbol bound to "
                       "the bench's WRAPPER in its own unit, which builds "
                       "the shared view and calls the set's callee (the "
                       "`pass` arm's stub or the `real` arm's) from the ONE "
                       "callees.o (callee_binding_source). `inline` ([B148] "
                       "inline arm part 2, the `pcrec-*-inline` testees): the "
                       "callee body is C source INSIDE the pattern (an `.rxt` "
                       "fragment block compiled with `--allow-code=c "
                       "--include-block`), so the artifact has NO binding "
                       "symbol at all and NO binding unit is linked; "
                       "`callout_bindings` is absent/empty on such a row and "
                       "`code_langs` is `c`. The inline row carries NO "
                       "`callout_fires` (the fire pass has no counting "
                       "analogue: a counting segment would need a header)",
    },
    "code_langs": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_CODE_LANGS (pcrec abi 90+, rxt_format 1.1/"
                  "match_api.md 11.2), read from the emitted .c/.h text by "
                  "TEXT_STAMP_RES; stamped ONLY on an artifact that reached "
                  "code, which this bench grants (`--allow-code=c`) only on "
                  "the inline testees",
        "description": "the languages of the C-family code the artifact "
                       "embeds (`c`); ABSENT on every artifact compiled "
                       "without a code grant. [B148] part 2 reads it as the "
                       "witness that the inline route really compiled code "
                       "(callout_binding `inline` is set from it)",
    },
    # -- [B32] THE SCAN-EDGE COUNT: the covariate the full-suite regression
    # family needs. `dfa_scan_edge` is one token per artifact and cannot
    # separate a pattern with eight edges from one with a single edge;
    # pcrec's I-33 says the cost is one compare per edge per scan-loop
    # iteration, so the COUNT is the regressor. Split by machine because
    # the cost showed in the SEARCH band and a hybrid's edges are all on
    # that side.
    "scan_edges": {
        "type": "integer", "scope": "pattern",
        "source": "adapter.scan_edge_counts() -- pcrec's own `[OPT-5] SCAN "
                  "EDGE:` marker (src/gen/emit_dfa.c `emit_scan_edge`, one "
                  "block per edge per machine) counted in the emitted .c, "
                  "attributed to the function it lands in: `rx_search` (a "
                  "DFA artifact's search loop, both scan directions) and "
                  "`rx_prefilter` (a VM hybrid's inlined candidate-start "
                  "scan, called only from `rx_search_run`). A marker in any "
                  "other function is an AdapterError, never a dropped edge",
        "description": "how many [OPT-5] SCAN EDGES this artifact's "
                       "SEARCH-side machines carry. 0 is a real value and "
                       "is recorded on every artifact that emitted -- a "
                       "forced-VM one, a `-fno-scan-edge` build, and a scan "
                       "with no collapsible run all read 0 -- so the pair "
                       "is a REGRESSOR (the per-iteration compare count) "
                       "and not a filter. Beside `dfa_scan_edge`, which "
                       "says what SHAPE the edges took",
    },
    "scan_edges_match": {
        "type": "integer", "scope": "pattern",
        "source": "adapter.scan_edge_counts() -- the same marker counted in "
                  "`rx_match`, the ANCHORED machine",
        "description": "how many [OPT-5] SCAN EDGES the anchored machine "
                       "carries -- the `match` regime's half of the count, "
                       "kept apart from `scan_edges` because the measured "
                       "[OPT-EDGE] regression is in the SEARCH band and a "
                       "hybrid puts every edge it has on that side (its "
                       "`_match` entry is the VM's own body, so this reads "
                       "0 there). 0 is a real value, as above",
    },
    "dfa_table": {
        "type": "enum", "scope": "pattern",
        "values": ["premultiplied", "indexed", "mixed", "none"],
        "source": "<PREFIX>_DFA_TABLE ([OPT-3], pcrec abi 7+), read through "
                  "pb_dfa_table(). NO rx_info mirror exists, deliberately "
                  "(match_api.md 6.3 records the trigger that would make one "
                  "owed), so this macro is the only surface and its absence "
                  "means an artifact from a pcrec before abi 7",
        "description": "the ENCODING of that scan's transition table: "
                       "`premultiplied` (the step is table[state + class]), "
                       "`indexed` (the step multiplies -- the form pcrec "
                       "emitted before [OPT-3]), `mixed` (forward and "
                       "reverse machines took different forms), or `none` "
                       "(no numeric transition table at all: an `attempt` or "
                       "`empty` scan)",
    },
    # -- the two-tier default entry's fast capacities ([OPT-1], abi 5).
    # 6.3 family (b): VM artifacts ONLY, and NEVER ABSENT on one. The
    # un-suffixed entries run on this tier and escalate to the stamped
    # default on PCREC_ERR_FRAMES (match_api.md 10.9), so a subject above the
    # boundary pays two runs; the `_in` entries never had a tier.
    "fast_frames": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_FAST_FRAMES ([OPT-1], pcrec abi 5+), read "
                  "through pb_fast_frames()",
        "description": "the resume capacity, in FRAMES, that the un-suffixed "
                       "entries' fast tier runs on. Equal to `resume_frames` "
                       "IS the statement `this artifact has one tier` -- and "
                       "is the only spelling of it",
    },
    "fast_trail": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_FAST_TRAIL ([OPT-1], pcrec abi 5+), read through "
                  "pb_fast_trail()",
        "description": "the fast tier's trail capacity, in ENTRIES; the "
                       "companion of `fast_frames`",
    },
    "vm_frameless": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_FRAMELESS ([OPT-VMFL], pcrec abi 16+), read "
                  "through pb_vm_frameless() behind pb_has_vm_frameless(); "
                  "no rx_info mirror (D77: no run-time consumer yet), so "
                  "there is no second spelling to check it against -- what "
                  "IS checked is its scope (every VM artifact, hybrids "
                  "included; no DFA artifact) and, in tools/selfcheck.py, "
                  "its agreement with resume_frames by value",
        "description": "1 iff the artifact's emitted VM program contains NO "
                       "RX_PUSH site and no linked call -- so the fail "
                       "label carries no pop-and-resume `goto *` dispatch "
                       "and the program never pushes a resume frame -- and "
                       "0 otherwise. A (b) ACTIVITY fact in match_api.md "
                       "6.3's split: nothing upstream CHOSE a frameless "
                       "mode, it is what the emitted program turned out to "
                       "CONTAIN, discovered by emitting. A SCALAR boolean "
                       "and not a mask (the rung/strategy/prune masks are "
                       "per-quantifier; `did any site emit a push` is a "
                       "whole-artifact fact with no axis to mix). It is the "
                       "STAMPED form of what [B32] read by grepping the "
                       "emitted C for `NO RESUME FRAME AT ALL`",
    },
    # -- [B37] (pin 334fd10e): the abi-18 and abi-22 VM-only stamps, on
    # `vm_frameless`'s scope (every VM artifact, hybrids included; no DFA
    # artifact) and for its reason -- family (b), what the emitted program
    # turned out to CONTAIN, discovered by emitting. Three pairs: a COUNT
    # (the islands), a CLOSED TOKEN (the entry-chain rung) and the
    # INTEGER that rung was chosen from (the program size). The token is
    # the one enum in this file with NO registry row to check its value
    # set against: `--vm-entry-shape=N` is an ordinal option, not a flags
    # bit (tuning.md 2.21), so the four values come from match_api.md 6.3's
    # own enumeration and a fifth would fail X15 on the first record.
    "vm_alt_islands": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_ALT_ISLANDS ([ENG-ISL] STEP 1, pcrec abi "
                  "18+), read through pb_vm_alt_islands() behind "
                  "pb_has_vm_alt_islands(); no rx_info mirror; scope "
                  "checked by STAMP_SCOPE (every VM artifact, hybrids "
                  "included, no DFA artifact) and the VALUE in "
                  "tools/selfcheck.py on bench/altwide's witnesses (1 on "
                  "w-256/srt-256/pfx3-256/s-256/sh1-64 under --engine=vm, 0 "
                  "on floor; 2 on loglines level-context's [SEL-1] hybrid "
                  "under auto) with `-fno-alt-island` (--list-axes "
                  "`alt-island`, bit 23) as the deny control that reaches 0",
        "description": "how many of this artifact's flat alternations the "
                       "VM lowered as an ALTERNATION ISLAND -- a trie over "
                       "the alternatives' literal bytes (a byte compare at "
                       "a one-child node, a `switch` at a many-child node, "
                       "one try site per node where an alternative ends) "
                       "-- rather than as vm_alt's serial resume chain of "
                       "one frame per untried branch (tuning.md 2.20). "
                       "Selected PER ALTERNATION on the alternation's "
                       "LANGUAGE (a finite set of literal byte strings "
                       "within the emitter's enumeration budget), so a "
                       "COUNT rather than a boolean: a pattern with two "
                       "alternations can take it for one and decline the "
                       "other. Declined -- a selection outcome, never a "
                       "refusal -- for a class-leading alternation (a "
                       "caseless one is class-leading by D23), a "
                       "prefix-bearing one under four words, or one over "
                       "2x the chain's estimated size or over the cap. 0 "
                       "is a value: no alternation qualified, or a "
                       "`-fno-alt-island` build. The first abi bump whose "
                       "change reaches the VM PROGRAM region itself: on an "
                       "artifact stamping > 0 the emitted program changed "
                       "shape, and a PREFIX-FREE island pushes nothing, so "
                       "its artifact comes out `vm_frameless 1` where the "
                       "chain's was 0 (MEASURED on `foo|bar`)",
    },
    "vm_entry_shape": {
        "type": "enum", "scope": "pattern",
        "values": ["plain", "shared", "forward", "inline"],
        "source": "<PREFIX>_VM_ENTRY_SHAPE ([CC-DIFF] STEP 2 / [OPT-DIAL] "
                  "STEP 0, pcrec abi 22+), read through "
                  "pb_vm_entry_shape() behind pb_has_vm_entry_shape() "
                  "(one presence question for it and vm_program_bytes: one "
                  "emitter call lands both); no rx_info mirror; the value "
                  "set is match_api.md 6.3's own closed enum (`fixed at "
                  "four by the emitter's own enum`) -- NOT a --list-axes "
                  "row, since --vm-entry-shape=N is an ordinal option and "
                  "not a flags bit (tuning.md 2.21). Checked: the scope "
                  "(STAMP_SCOPE), claim 11 (a framed artifact, "
                  "vm_frameless 0, is `plain` by construction), and by "
                  "value in tools/selfcheck.py on the AUTO rule with a "
                  "witness at each of the four tokens",
        "description": "the rung the emitter TOOK for this artifact's six "
                       "entries (tuning.md 2.21): `plain` = one body, six "
                       "framed entries, no attribute anywhere; `shared` = "
                       "the body `noinline` (one copy, called) behind "
                       "three un-suffixed entries that FORWARD to their "
                       "`_in` siblings through a static empty descriptor "
                       "(no frame, no canary); `forward` = the same "
                       "forwards with the body inlined -- THREE copies, in "
                       "the three `_in` entries, no canary anywhere; "
                       "`inline` = six copies, what [CC-DIFF] STEP 1(a) "
                       "shipped. AUTO (every pinned config: nothing passes "
                       "--vm-entry-shape) takes `forward` at or below "
                       "VM_INLINE_CHAIN_MAX_BYTES (4,096) program bytes and "
                       "`shared` above it; where a forward rung is illegal "
                       "(the artifact WRITES its working storage -- an "
                       "RX_PUSH, a linked call or an RX_SET, so a "
                       "capturing group is enough) it takes `inline` below "
                       "the term and `plain` above; a FRAMED artifact "
                       "(`vm_frameless 0`) is `plain` whatever is asked. "
                       "ANSWER-IDENTICAL across every value -- the "
                       "matcher program is byte-identical, only the entry "
                       "scaffolding above `goto <prefix>_L0;` moves -- so "
                       "a COST and SIZE fact, never a correctness one",
    },
    "vm_program_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_PROGRAM_BYTES ([CC-DIFF] STEP 2, pcrec abi "
                  "22+), read through pb_vm_program_bytes() behind the "
                  "same pb_has_vm_entry_shape(); no rx_info mirror",
        "description": "the artifact's emitted VM PROGRAM size in bytes -- "
                       "THE exact quantity VM_INLINE_CHAIN_MAX_BYTES was "
                       "compared against when AUTO chose `vm_entry_shape`. "
                       "The second stamp of the pair and not decoration: "
                       "four artifacts can read `plain` for four different "
                       "reasons (framed, forward-illegal above the term, "
                       "tiered, asked for), and the shape alone does not "
                       "distinguish them -- `vm_frameless` separates the "
                       "first, this number against the stamped term the "
                       "rest. NOT the same quantity as `emit_code_bytes` "
                       "(the emitter's own count of the program region; "
                       "the caps' definition counts the whole file outside "
                       "table initializers) and can exceed it (MEASURED: "
                       "w-256's VM form stamps 305,686 against 292,043 "
                       "comment-excluded emitted bytes). pcrec I-50 1 "
                       "reconciled the two TO THE BYTE: this stamp is the "
                       "raw length of the VM emitter's program scratch "
                       "buffer -- the PROGRAM REGION ONLY, with its "
                       "COMMENTS INCLUDED (the island trie writes a "
                       "per-node role comment on every interior node, so "
                       "a wide alternation's program region carries most "
                       "of the file's comment mass) -- while "
                       "`emit_code_bytes` is the WHOLE .c+.h with every "
                       "comment EXCLUDED, the definition "
                       "`--max-emit-code-bytes` enforces. Different "
                       "population AND different comment policy; neither "
                       "number is wrong. For CAP reasoning use the code "
                       "bytes; this is a VM-region activity number",
    },
    # [B39] (pin d34c9131, abi 23, [FORM-CHAR] STEP 1): the fourth VM-only
    # activity count, on `vm_alt_islands`' scope and for its reason.
    "vm_cls_folds": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_CLS_FOLDS ([FORM-CHAR] STEP 1, pcrec abi "
                  "23+), read through pb_vm_cls_folds() behind "
                  "pb_has_vm_cls_folds(); no rx_info mirror (match_api.md "
                  "6.3: `on the same precedent and for the same reason` "
                  "as _VM_ALT_ISLANDS, D77); scope checked by STAMP_SCOPE "
                  "(every VM artifact, hybrids included, no DFA artifact) "
                  "and the VALUE in tools/selfcheck.py on the bench's own "
                  "witnesses (altwide ci-256 under --engine=vm, MEASURED "
                  "26; 0 on every VM artifact with no fold pair) with "
                  "`-fno-cls-fold` (--list-axes `cls-fold`, bit 24) as the "
                  "deny control that reaches 0 and restores the tables",
        "description": "how many of this artifact's VM class-pool entries "
                       "take the ASCII-FOLD membership-test shape: a "
                       "two-member set {B, B|0x20} with both members "
                       "letters -- exactly what D23's parse-time caseless "
                       "folding makes of every `(?i)` letter, and nothing "
                       "else in the base grammar makes -- tested as "
                       "`(byte | 0x20) == lower` (one or-mask and one "
                       "compare; gcc -O2 emits mask + compare + sete with "
                       "NO LOAD) with the class's 32-byte "
                       "`<prefix>_class_bitmap<N>` table NOT EMITTED "
                       "(tuning.md 2.22). Selected PER POOL CLASS by "
                       "`vm_cls_shape`, the one derivation the test "
                       "emitter, the table emitter and this stamp read, so "
                       "a COUNT rather than a boolean: a pattern mixes "
                       "fold-pair positions with bitmap classes, and "
                       "distinct pool entries are distinct sets with "
                       "distinct compare constants. Declined -- a selection "
                       "outcome, never a refusal -- for any set that is not "
                       "exactly two members, a two-member set not differing "
                       "only in bit 0x20 (`[ac]`), and a 0x20-pair of "
                       "NON-letters (the compare would be exact, but the "
                       "pair is not a FOLD). 0 is a value: no pool class "
                       "was a fold pair, or a `-fno-cls-fold` build. "
                       "ANSWER-IDENTICAL either way (`(b | 0x20) == (lo | "
                       "0x20)` holds for exactly the pair's two bytes; "
                       "22,488/22,488 on pcrec's sweep) -- a SIZE and cost "
                       "fact: fold-bearing VM artifacts shrink by the "
                       "tables and the test text. VM route only: the DFA "
                       "scan edge's class bodies never consult "
                       "vm_cls_shape",
    },
    # [B108] (pin a32bc86e, abi 41, [OPT-LITSCAN] S2a): the fifth VM-only
    # activity count, on `vm_cls_folds`'/`vm_alt_islands`' scope and for
    # the same reason -- a mechanism DISCOVERED WHILE EMITTING, never a
    # mode chosen upstream.
    "vm_lit_runs": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_LIT_RUNS ([OPT-LITSCAN] S2a, pcrec abi "
                  "41+), read through pb_vm_lit_runs() behind "
                  "pb_has_vm_lit_runs(); no rx_info mirror (D77: no "
                  "run-time consumer); scope checked by STAMP_SCOPE "
                  "(every VM artifact, hybrids included, no DFA artifact) "
                  "and the VALUE in tools/selfcheck.py on a hand-chosen "
                  "literal-run witness and on bench/capability's own "
                  "`wild-secrets-aws-access-key-id` (auto/vm hybrid, "
                  "MEASURED 7 runs, matching pcrec's own s2a_report.md "
                  "§7.1 (a') exactly) with `-fno-lit-run` (--list-axes "
                  "`lit-run`, bit 33) as the deny control that reaches 0 "
                  "and restores the pre-abi-41 per-byte compare chain",
        "description": "how many EMISSION-CONTIGUOUS runs of two or more "
                       "consecutive one-byte literals on one concatenation "
                       "(`pcrec_lit_run`, a pure node-grain fact over "
                       "A_CLASS singleton elements) -- and, on the SAME "
                       "terms, an alternation island's single-child trie "
                       "chain down to its first branching or accepting "
                       "node -- this artifact emits as ONE bounds check "
                       "(`pos + L <= n`) plus one constant-length `memcmp` "
                       "(P4, `pcrec_emit_exact_compare`), instead of the "
                       "per-byte compare chain every pin before abi 41 "
                       "wrote. A COUNT rather than a boolean: a pattern "
                       "mixes runs with single-byte and multi-byte class "
                       "positions, and each run is charged as ONE step "
                       "(D51: forward progress within a run is free) so "
                       "denying the flag can only make a give-up happen "
                       "no earlier. 0 is a value: no run of two-plus "
                       "qualified, or a `-fno-lit-run` build. "
                       "ANSWER-IDENTICAL either way (the same bytes "
                       "accepted; pcrec's own s2a_report.md: the denied "
                       "program is main's pre-abi-41 program byte for "
                       "byte, past the one new stamp line) -- a SIZE and "
                       "cost fact only. NULL on every DFA-routed cell: the "
                       "DFA route's own necessary-run pre-check shares P4 "
                       "as an emitter function but has its own stamp, "
                       "`RX_REQ_RUN` -- the two counts are never one",
    },
    # [B118] (pcrec fc719ca4, abi 47, [CLS-TREE] S4 + [OPT-CLSPACK], ONE
    # abi event for both rows): the sixth and seventh VM-only activity
    # counts, `vm_lit_runs`'/`vm_cls_folds`'/`vm_alt_islands`' own scope.
    "vm_cls_kit": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_CLS_KIT ([CLS-TREE] S4, pcrec abi 48+), "
                  "read through pb_vm_cls_kit() behind pb_has_vm_cls_kit(); "
                  "no rx_info mirror (D77); scope checked by STAMP_SCOPE "
                  "(every VM artifact, hybrids included, no DFA artifact) "
                  "and the VALUE in tools/selfcheck.py on a hand-chosen "
                  "wide-class witness (`\\p{L}+` under `-e utf8 "
                  "--engine=vm`, MEASURED 1) with `-fno-cls-kit` "
                  "(--list-axes `cls-kit`, bit 36) as the deny control "
                  "that reaches 0 and pushes the artifact's emitted code "
                  "past the 500,000-byte cap (846,556 B, refused) on the "
                  "same witness -- the K55/K53-family refusal retirement "
                  "this axis itself names",
        "description": "how many of this artifact's VM wide-class "
                       "matchers (a class whose members decode deeper "
                       "than one code unit, more than one member, under "
                       "an encoding with a one-character decode entry) "
                       "take the KIT decode-and-test shape (src/gen/"
                       "clskit.c) instead of the byte-alternation form "
                       "every earlier pin wrote. A COUNT on "
                       "`vm_alt_islands`'s own precedent (family (b): "
                       "what the emitted program turned out to CONTAIN). "
                       "0 is a value: no wide-class matcher took the kit "
                       "shape, or a `-fno-cls-kit` build. Inert under "
                       "byte encoding -- no class is wide there (tuning.md "
                       "2.33), MEASURED 0 on every byte-mode artifact",
    },
    "vm_cls_atoms": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_VM_CLS_ATOMS ([OPT-CLSPACK], pcrec abi 48+, "
                  "the SAME merge as vm_cls_kit), read through "
                  "pb_vm_cls_atoms() behind pb_has_vm_cls_atoms(); no "
                  "rx_info mirror; scope checked by STAMP_SCOPE (every VM "
                  "artifact, hybrids included, no DFA artifact) and the "
                  "VALUE in tools/selfcheck.py on a hand-built 11-bracket-"
                  "class byte-mode witness forced VM (MEASURED 12) with "
                  "`-fno-cls-pack` (--list-axes `cls-pack`, bit 38) as "
                  "the deny control that reaches 0 (`-fno-cls-kit` "
                  "denies this row too, its own control)",
        "description": "the shared atom-table atom count when this "
                       "artifact's VM byte-class pool has AT LEAST 11 "
                       "table-read classes (no singleton/range/fold-pair "
                       "compare covers them) whose combined byte "
                       "partition fits 64 atoms -- those classes then "
                       "share ONE 256-byte byte->atom table plus a "
                       "64-bit mask per class instead of a 32-byte "
                       "bitmap each (src/gen/clskit.c TAB_ROWS) -- else 0. "
                       "A COUNT on `vm_cls_kit`'s own scope and shape, "
                       "but UNLIKE it not wide-class-only: it can fire on "
                       "a plain byte-mode pattern with enough table-read "
                       "classes. No pattern in this project's own "
                       "pre-[B118] corpus reaches the 11-class threshold "
                       "(MEASURED 0 on every pre-existing witness), so "
                       "this pair's first nonzero reading in the store "
                       "is a corpus pattern this axis has not yet been "
                       "witnessed on, not a regression",
    },
    "vm_reseed": {
        "type": "enum", "scope": "pattern",
        "values": ["exact", "clamped", "anchored", "adaptive-dense",
                   "adaptive", "fixed"],
        "source": "<PREFIX>_VM_RESEED ([OPT-HYB-RESEED], pcrec abi 48+), "
                  "read through pb_vm_reseed() behind pb_has_vm_reseed(); "
                  "no rx_info mirror; scope checked by STAMP_SCOPE "
                  "(vm-hybrid: the SAME iff as vm_prefilter_lang, "
                  "EXCLUSIVE) and the VALUE in tools/selfcheck.py against "
                  "the closed six-token set (exact/clamped/anchored/"
                  "adaptive-dense/adaptive/fixed; `anchored` since pcrec "
                  "abi 56, [OPT-HYB-RESEED-FORM] A1) on a hand-chosen hybrid "
                  "witness (`(?<=a|\\xc3\\xa9)x` under `-e utf8`'s "
                  "default selection, MEASURED `adaptive`) with "
                  "`-fno-hyb-reseed` (--list-axes `hyb-reseed`, bit 37) "
                  "as the deny control that lands on `fixed`",
        "description": "which of six rows governs this VM HYBRID's "
                       "retry after a failed prefilter candidate: `exact` "
                       "(the prefilter answers for the pattern's own "
                       "language, nothing gained), `clamped` (an MRL "
                       "clamp already re-seeds every failure), `anchored` "
                       "(abi 56: a start-anchored hybrid -- vm_start not "
                       "`unanchored` -- whose attempt loop stops after "
                       "one attempt, so no retry runs and the pre-abi-49 "
                       "retry text is emitted; the artifact equals its "
                       "-fno-hyb-reseed sibling byte for byte), "
                       "`adaptive-dense` / `adaptive` (a calibrated "
                       "byte-rate crossover chooses between a short step "
                       "probation and an immediate re-seed), or `fixed` "
                       "-- the DENY's OWN LANDING ROW (today's pre-abi-48 "
                       "retry byte for byte), not a sixth independent "
                       "mechanism. A CLOSED TOKEN, `vm_entry_shape`'s own "
                       "shape: the six-row set IS the fact. "
                       "ANSWER-IDENTICAL by construction (the row governs "
                       "cost, never which candidate is accepted)",
    },
    "utf_check": {
        "type": "enum", "scope": "pattern",
        "values": ["inert", "whole", "off"],
        "source": "<PREFIX>_UTF_CHECK ([UTF-VALID], pcrec abi 49->50+), "
                  "read through pb_utf_check() behind pb_has_utf_check(); "
                  "no rx_info mirror; scope checked by STAMP_SCOPE (every "
                  "artifact, both engines -- the widest scope any pair in "
                  "this table carries, `engine`'s own) and the VALUE in "
                  "tools/selfcheck.py on a plain byte-mode `abc` witness "
                  "(MEASURED `inert`) and an `-e utf8` one (MEASURED "
                  "`off`, this project's default -- `-futf-check` and "
                  "`-fstartpos-guard=align` are both default OFF on every "
                  "config this project builds)",
        "description": "a THREE-token closed set naming what this "
                       "artifact's entries do about an ILL-FORMED subject "
                       "sequence: `inert` (this encoding has no "
                       "ill-formed byte strings -- every byte-mode "
                       "artifact), `whole` (`-futf-check`: every entry "
                       "refuses PCREC_ERR_UTF on an ill-formed sequence), "
                       "`off` (THE DEFAULT under `-e utf8`: invalid-"
                       "tolerant, PCRE2_MATCH_INVALID_UTF's own "
                       "semantics). The companion per-artifact FUNCTION "
                       "`<prefix>_valid_upto(s, n, startpos)` is emitted "
                       "on every artifact regardless of this value but is "
                       "NOT called by this shim's protocol (neither flag "
                       "this project builds needs it -- the [B90] "
                       "vars/nvars judgement, restated)",
    },
    # [B122] (pcrec c4c70f2c, abi 57->58, [OPT-LITSCAN] S4 C1; widened at
    # abi 59 by S4 C3): `utf_check`'s widest "every" scope, `vm_lit_runs`'
    # COUNT shape -- the run compare is ONE emitter for both engines
    # (src/gen/runcmp.c), so its activity count is not VM-only.
    "run_words": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_RUN_WORDS ([OPT-LITSCAN] S4 C1, pcrec abi "
                  "58+), read through pb_run_words() behind "
                  "pb_has_run_words(); no rx_info mirror (D77); scope "
                  "checked by STAMP_SCOPE (every artifact, both engines) "
                  "and the VALUE in tools/selfcheck.py on a hand-chosen "
                  "overlap-length literal run with `-fno-run-overlap` "
                  "(--list-axes `run-overlap`, bit 43) as the deny "
                  "control that reaches 0",
        "description": "how many literal-run compares this artifact "
                       "wrote through the run compare's WORD rows "
                       "(match_api.md 6.3): `overlap` -- an exact run of "
                       "length 3, 5-7 or 9-15, which a constant memcmp "
                       "decomposes into 2-4 pieces, compared as two "
                       "overlapping natural-width word loads -- and, "
                       "since abi 59, `words` -- a MASKED (caseless) "
                       "necessary run compared word-wise under its mask. "
                       "Counted once per compare whichever engine wrote it "
                       "(the DFA scan's run term and run pre-check, the "
                       "VM's literal runs and island chains); every other "
                       "run compare is a memcmp and is not counted. `0` "
                       "where none is written and under -fno-run-overlap. "
                       "ANSWER-IDENTICAL by construction",
    },
    # [B124] (pin 60366d747, abi 59 -> 65): FOUR more unconditional
    # stamps, all `run_words`' "every" scope (match_api.md 6.3 family (a),
    # Frank's 2026-10-05 ruling quoted there: "a stamp varies by engine
    # family, never by presence within one; 'does not apply' is a value"),
    # none with an rx_info mirror (D77).
    "req_handoff": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_REQ_HANDOFF ([K82] (B), pcrec abi 61+), read "
                  "through pb_req_handoff() behind pb_has_req_handoff(); "
                  "no rx_info mirror; scope checked by STAMP_SCOPE (every "
                  "artifact, both engines) and the VALUE in "
                  "tools/selfcheck.py on a hand-chosen run-bearing DFA "
                  "(`\\bfoo`, MEASURED \"0\") with `-fno-req-handoff` "
                  "(--list-axes `req-use`, bit 46) as the deny control "
                  "that lands on \"none\"",
        "description": "where the search body's scan begins relative to "
                       "the emitted pre-check's first landmark hit c (abi 75, "
                       "[REQ-HANDOFF-L1]: the run window where `req_run` is "
                       "not `none`, else the ONE necessary byte `req_byte` -- "
                       "a one-byte landmark now carries a K too); a "
                       "decimal K (the `req-use` table's `handoff` row -- "
                       "the scan starts at max(startpos, c - K), K the "
                       "window's maximum BYTE offset from the attempt "
                       "start) or \"none\" (the scan starts at startpos: "
                       "no run pre-check, no DFA scan to move, a "
                       "count-collapsed prefilter, or -fno-req-handoff). A "
                       "VARIABLE value (`req_byte`'s shape), not a closed "
                       "enum. ANSWER- and GIVE-UP-IDENTICAL by construction "
                       "(it skips positions a necessary literal proved "
                       "cannot begin a match)",
    },
    "vm_start_scan": {
        "type": "enum", "scope": "pattern",
        "values": ["none", "first-class"],
        "source": "<PREFIX>_VM_START_SCAN ([START-SET] stage 2, pcrec abi "
                  "62+), read through pb_vm_start_scan() behind "
                  "pb_has_vm_start_scan(); no rx_info mirror; scope "
                  "checked by STAMP_SCOPE (EVERY artifact, both engines -- "
                  "MEASURED \"none\" on DFA artifacts, not absent: I-130's "
                  "\"every VM artifact\" is the narrower half of match_api.md "
                  "6.3's \"on EVERY artifact pcrec emits\"); the value set "
                  "CHECKED against `pcrec --list-axes` (axis `prefilter`, "
                  "the `first-class` row; `none` an outcome value, "
                  "REGISTRY_OUTCOME_VALUES) and by value in "
                  "tools/selfcheck.py with `-fno-start-set` (bit 47) as the "
                  "deny control",
        "description": "whether a VM attempt loop SEEKS the next start-set "
                       "byte before each attempt: `first-class` (a VM "
                       "artifact with no DFA prefilter, an unanchored "
                       "pattern, and a start set that cannot match empty "
                       "with fewer than 256 members -- one 256-entry table "
                       "walk before the first attempt and after each "
                       "failed one) or `none` (every DFA artifact, every "
                       "VM hybrid -- whose prefilter is its start test -- "
                       "every anchored or \\G-start pattern, and "
                       "-fno-start-set). ANSWER-IDENTICAL by construction; "
                       "a give-up the skipped attempts would have hit may "
                       "become the answer (match_api.md 3.1)",
    },
    "memfn_forms": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_MEMFN_FORMS ([MEMFN] R4a', pcrec abi 63+, "
                  "written by pcrec-memory-functions), read through "
                  "pb_memfn_forms() behind pb_has_memfn_forms(); no "
                  "rx_info mirror; scope checked by STAMP_SCOPE (every "
                  "artifact, both engines)",
        "description": "the search-code kit's SIMD-on form ids that make "
                       "this artifact differ from its -fno-memfn-simd "
                       "compile, comma-joined in site order, or \"none\". "
                       "OPAQUE ids (bucket on none / not-none, never parse "
                       "one); \"none\" on every artifact until the kit's "
                       "first SIMD-on form ships (D147 addendum 10, Q55) "
                       "-- MEASURED \"none\" on every artifact at this pin",
    },
    "memfn_libc": {
        "type": "string", "scope": "pattern",
        "source": "<PREFIX>_MEMFN_LIBC ([MEMFN] R4a', pcrec abi 63+), "
                  "read through pb_memfn_libc() behind "
                  "pb_has_memfn_libc(); no rx_info mirror; scope checked "
                  "by STAMP_SCOPE (every artifact, both engines)",
        "description": "the C library functions the artifact's source "
                       "calls, sorted (byte order), distinct, comma-joined "
                       "with no space, or \"none\": a SOURCE-LEVEL "
                       "INVENTORY of the whole artifact, not a promise of a "
                       "dispatched call (a name is listed where the "
                       "compiler later inlines it), a constant 1-8 byte "
                       "memcpy excluded. A SIMD-off artifact listing "
                       "`memchr` delegates that search to the C library's "
                       "own dispatch",
    },
    # [B135] (pin 7388f1c0, abi 71, [MEMFN] RQ-3): ONE new unconditional
    # stamp on EVERY artifact of both engines, directly after
    # `RX_MEMFN_LIBC`: the artifact's CPU-guarded byte count. A COUNT
    # (`run_words`' shape). Reads 0 everywhere at this pin -- no SIMD form
    # exists and `-fmemfn-simd` is inert -- so the by-value assertion is
    # "0 on every kind", not a movement.
    "simd_guarded_bytes": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_SIMD_GUARDED_BYTES ([MEMFN] RQ-3, pcrec abi "
                  "71+; a fixed-width hex ULL literal in the artifact), "
                  "read through pb_simd_guarded_bytes() behind "
                  "pb_has_simd_guarded_bytes(); no rx_info mirror; scope "
                  "checked by STAMP_SCOPE (every artifact, both engines)",
        "description": "how many bytes of the artifact sit under a CPU "
                       "feature guard (match_api.md 6.3.10 p8). `0` on every "
                       "artifact at pcrec 71-73: no SIMD form exists and "
                       "-fmemfn-simd is inert. Every length decision "
                       "(emitted-size caps, the entry-shape knee) reads the "
                       "SIMD-off length, which equals the old reading "
                       "wherever nothing is guarded",
    },
    # [B126] (pin 255bcdd8, abi 66, [ART-POSS-ARMS]): ONE new stamp, a
    # MASK like `vm_strats` -- the per-ARM half of its POSSESSIVE bit.
    "vm_poss_arms": {
        "type": "mask", "scope": "pattern",
        "bits": ["POSS_ARM_A0", "POSS_ARM_A1", "POSS_ARM_B"],
        "source": "<PREFIX>_VM_POSS_ARMS ([ART-POSS-ARMS], pcrec abi "
                  "66+), read through pb_vm_poss_arms() behind "
                  "pb_has_vm_poss_arms(); no rx_info mirror; scope checked "
                  "by STAMP_SCOPE (VM artifacts, hybrids included, never a "
                  "DFA-only one); the bit values are match_api.md 6.3's "
                  "paragraph, NOT named constants, so the bit NAMES here "
                  "are this adapter's; the registry's stamp_values "
                  "(`poss-ctx-follow` a0 0x1 / a1 0x2, `poss-bref-first` "
                  "group-text 0x4) CHECKED against MASK_BITS in "
                  "tools/selfcheck.py, with -fno-poss-ctx-follow (bit 50) "
                  "and -fno-poss-bref-first (bit 51) as the deny controls "
                  "that reach 0",
        "description": "which possessify ARM a positive verdict needed: "
                       "A0 (a lookahead-born context gate in a "
                       "quantifier's follow valued with nothing known on "
                       "its left), A1 (a gate valued by the polarity of "
                       "the loop's LAST characters; the verdict was decided "
                       "by A1 alone), B (a backreference's first character "
                       "read from its groups). For A0 and B the same "
                       "compile with that arm denied counts fewer positive "
                       "verdicts. `[]` where no arm was needed, including "
                       "every artifact built with both arms denied. "
                       "-fno-poss-ctx-follow is ENGINE-SELECTING (a "
                       "discharged possessive suffix stays, so RX_ENGINE can "
                       "move to vm); answers are unchanged",
    },
    # -- the ALTERNATION -> CLASS NORMALIZATION stamps ([OPT-ALTCLS], pcrec
    # inbox I-39; [B34], pin 288d505). COMMON scope: on EVERY artifact,
    # BOTH engines, unconditionally -- a family of its own beside
    # match_api.md 6.3's (a)/(b) split, neither the scan family (no DFA
    # scan required) nor a VM-only activity fact. pcrec's own reason
    # (lib/pcrec.h, src/gen/emit_dfa.c): the rewrite runs in
    # `pcrec_emit_prologue`, BEFORE either engine is built, so the stamp
    # lands once per file on the DFA-only path and the VM path alike --
    # even a `--no-captures` build carries it (match_api.md 2082). COUNTS,
    # not booleans (RX_VM_RUNGS's own reasoning, one level up): a pattern
    # can carry more than one mergeable/factorable alternation RUN, and a
    # scalar would lie on a multi-run pattern by picking one run's answer
    # to speak for all of them. NO rx_info mirror -- these macros predate
    # every abi this bench has ever pinned; the shim only started READING
    # them at abi 16, which is why STAMP_SCOPE's "since" below is 16 even
    # though pcrec has stamped them unconditionally since long before that.
    "altcls_merges": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_ALTCLS_MERGES (in pcrec's COMMON stamp block "
                  "since [OPT-ALTCLS]; this shim reads it since pcrec abi "
                  "16 / [B34]), read through pb_altcls_merges() behind "
                  "pb_has_altcls(); no rx_info mirror, so there is no "
                  "second spelling to check it against -- what IS checked "
                  "is its scope (STAMP_SCOPE: every artifact, both "
                  "engines) and, in tools/selfcheck.py, its VALUE against "
                  "real bench/altwide witnesses",
        "description": "how many alternation runs of SINGLE-CHARACTER "
                       "branches src/opt/altcls.c merged into one character "
                       "class (stage 1) -- incremented at the exact point "
                       "the rewrite acts (`job->altcls_merges`), so the "
                       "stamp cannot disagree with what the rewrite did. 0 "
                       "is a value, stamped honestly on a pattern with "
                       "nothing to merge, and -- by construction, the pass "
                       "checks the deny flag before touching the counter, "
                       "never after -- on a `-fno-altcls-merge` build too",
    },
    "altcls_factored": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_ALTCLS_FACTORED (same COMMON block, same abi "
                  "as altcls_merges), read through pb_altcls_factored() "
                  "behind the same pb_has_altcls()",
        "description": "how many alternation runs src/opt/altcls.c "
                       "prefix-factored (stage 2, run on stage 1's OUTPUT, "
                       "so denying stage 1 alone still lets stage 2 factor "
                       "an all-single-char run's literal spelling), "
                       "emitting no new capturing groups. 0 on a pattern "
                       "with nothing to factor, or -- by construction -- "
                       "on a `-fno-altcls-factor` build",
    },
    # -- the caller-provided frame buffer's sizing surface (match_api.md
    # 10.4, abi 3). Stamped on EVERY artifact at abi 3, both engines; a DFA
    # artifact stamps 0 for all four ("this engine takes no buffers").
    "resume_frames": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_RESUME_FRAMES (== rx_info.resume_frames at abi 3), "
                  "read through pb_resume_frames()",
        "description": "the stamped DEFAULT resume-stack capacity, in FRAMES; "
                       "0 on a DFA artifact",
    },
    "trail_frames": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_TRAIL_FRAMES (== rx_info.trail_frames at abi 3), "
                  "read through pb_trail_frames()",
        "description": "the stamped DEFAULT trail capacity, in ENTRIES; 0 on "
                       "a DFA artifact",
    },
    "resume_frame_size": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_RESUME_FRAME_SIZE (== rx_info.resume_frame_size "
                  "at abi 3), read through pb_resume_frame_size()",
        "description": "bytes per resume frame FOR THIS ARTIFACT (per-artifact: "
                       "24 or 40 measured so far); 0 = the engine takes no "
                       "buffers",
    },
    "trail_frame_size": {
        "type": "integer", "scope": "pattern",
        "source": "<PREFIX>_TRAIL_FRAME_SIZE (== rx_info.trail_frame_size at "
                  "abi 3), read through pb_trail_frame_size()",
        "description": "bytes per trail entry FOR THIS ARTIFACT; 0 = the "
                       "engine takes no buffers",
    },
    # -- what the driver actually ran with. Present ONLY when a caller-
    # provided buffer was in use for this artifact.
    "buffer_frames": {
        "type": "integer", "scope": "pattern",
        "source": "the driver's --buffer-frames, from configs.toml "
                  "`buffer_frames`, echoed as `info buffer_frames` only when "
                  "the regions were allocated and the _in entries used",
        "description": "the caller-provided resume-frame CAPACITY (frames, "
                       "not bytes) this testee ran with; ABSENT means the "
                       "default stamped buffers were used",
    },
    "buffer_trail": {
        "type": "integer", "scope": "pattern",
        "source": "the driver's --buffer-trail, from configs.toml "
                  "`buffer_trail`, echoed as `info buffer_trail` only when "
                  "the regions were allocated and the _in entries used",
        "description": "the caller-provided trail CAPACITY (entries, not "
                       "bytes) this testee ran with; ABSENT means the default "
                       "stamped buffers were used",
    },
}

#: [B142] follow-up (b142fix): the MACHINE-level stamps whose declared value
#: set is a closed enum and which read the token `compound` on a COMPOUND
#: artifact (pcrec abi 77, [COMPOUND] B4; docs/spec/match_api.md 6.3.12's
#: "machine (string)" row, src/gen/stamp_kinds.c SK_MACHINE_STR). A compound
#: controller is no machine, so these take the defined compound value and the
#: parts keep their own under `<p>__f_`/`<p>__q_`. Free-string pairs
#: (COMPOUND_MACHINE_STRINGS) carry no value list, so they need no
#: declaration change; the two counts (COMPOUND_MACHINE_COUNTS) read -1.
#: The VM's own string stamps are in the same catalogue row but are VM-only
#: and a compound shell is a DFA artifact, so none reaches a record.
COMPOUND_MACHINE_ENUMS = ("dfa_scan", "dfa_prefilter", "dfa_scan_edge",
                          "dfa_start", "dfa_match", "dfa_table", "req_why",
                          "vm_start_scan")
COMPOUND_MACHINE_STRINGS = ("dfa_prefilter_offsets", "end_window",
                            "req_handoff")
COMPOUND_MACHINE_COUNTS = ("dfa_uniform_folds", "run_words")
for _k in COMPOUND_MACHINE_ENUMS:
    METADATA_DECL[_k]["values"] = list(METADATA_DECL[_k]["values"]) + ["compound"]

# The bit VALUES, from pcrec docs/spec/match_api.md 2 (the emitted
# PCREC_RX_ABI_H block). record_schema.md 7 rule 3: a `mask` value is an
# ARRAY OF BIT NAMES, never the integer -- the reporter must not need pcrec's
# bit table to filter on it.
MASK_BITS = {
    "vm_rungs": [("PCREC_VM_RUNG_CURSOR", 0x1),
                 ("PCREC_VM_RUNG_FRAMES_BOUNDED", 0x2),
                 ("PCREC_VM_RUNG_FRAMES_UNBOUNDED", 0x4),
                 ("PCREC_VM_RUNG_REVDET", 0x8),
                 ("PCREC_VM_RUNG_COUNTER", 0x10)],
    "vm_strats": [("PCREC_VM_STRAT_POSSESSIVE", 0x1),
                  ("PCREC_VM_STRAT_BACKTRACKING", 0x2)],
    "vm_prunes": [("PCREC_VM_PRUNE_CLAMPED", 0x1),
                  ("PCREC_VM_PRUNE_UNCLAMPED", 0x2)],
    # [B126] (abi 66): match_api.md 6.3's own paragraph, not a named
    # constant block -- 0x1 A0, 0x2 A1, 0x4 B.
    "vm_poss_arms": [("POSS_ARM_A0", 0x1), ("POSS_ARM_A1", 0x2),
                     ("POSS_ARM_B", 0x4)],
}
INT_PAIRS = ("abi", "ncaps", "ngroups", "nnames", "nentries", "step_budget",
             "work_budget", "frame_capacity", "subject_ceiling",
             "resume_frames", "trail_frames", "resume_frame_size",
             "trail_frame_size", "buffer_frames", "buffer_trail",
             "fast_frames", "fast_trail", "vm_frameless",
             "altcls_merges", "altcls_factored",
             "dfa_uniform_folds", "vm_alt_islands", "vm_program_bytes",
             "vm_cls_folds", "vm_lit_runs",
             # [B118] (pcrec fc719ca4, abi 47, [CLS-TREE] S4 + [OPT-CLSPACK]):
             # two more VM-only activity counts, `vm_lit_runs`'s own shape.
             "vm_cls_kit", "vm_cls_atoms",
             # [B122] (pcrec c4c70f2c, abi 58, [OPT-LITSCAN] S4 C1): the
             # run compare's word-row count, BOTH engines.
             "run_words",
             "unroll_k", "max_emit_code_bytes", "max_emit_bytes",
             "emit_bytes", "emit_code_bytes", "warned_emit_bytes",
             "scan_edges", "scan_edges_match",
             # [B135] (pin 7388f1c0, abi 71): the CPU-guarded byte COUNT,
             # every artifact (`run_words`' scope).
             "simd_guarded_bytes")

#: The `info` names carrying a STRING-valued pair, and the declared name each
#: lands under. Kept beside INT_PAIRS so a pair can never be printed by the
#: driver and silently dropped here (`engine_stamp` was, from abi 4 until
#: [B16]: the driver printed it and `_metadata` had no line for it, so the
#: unconditional engine stamp reached no record for five pins).
STR_PAIRS = ("engine", "prefilter", "dfa_scan", "dfa_prefilter", "dfa_table",
             "dfa_prefilter_offsets", "dfa_scan_edge", "dfa_start",
             "dfa_match", "unroll_k_why", "artifact_name",
             "engine_sel", "vm_prefilter_lang", "vm_prefilter_lang_why",
             "vm_entry_shape",
             # [B74] (pin 8d716693, abi 29, [OPTLOOP.1] batch 1): three new
             # stamps, none with an rx_info mirror.
             "req_byte", "end_window", "vm_start",
             # [B80] (pin b1885a83, abi 30, [OPTLOOP] cycle 2 batch 2): a
             # fourth, same terms.
             "req_run",
             # [B84] (pin 6ef76820, abi 31, [OPT-PRECHECK-ADMIT]): a fifth,
             # same terms -- a closed enum this time, unlike its three
             # variable-valued siblings.
             "req_why",
             # [B118] (pcrec fc719ca4): `vm_reseed` is a sixth closed-enum
             # pair, `vm_prefilter_lang`'s own vm-hybrid scope; `utf_check`
             # is the widest-scope string pair of all -- every artifact.
             "vm_reseed", "utf_check",
             # [B118] (D135, [PF-DROP]): the size-cap ladder's LAST rung
             # own reason line -- present only where that rung fired
             # (NOT unconditional the way every other pair in this tuple
             # is), so it carries no STAMP_SCOPE row of its own,
             # `vm_prefilter_lang_why`'s own "variable value" shape.
             "vm_prefilter_why",
             # [B124] (pin 60366d747, abi 61-63): four more, all
             # unconditional on every artifact -- a variable K, a closed
             # two-token enum and the kit's two inventory strings.
             "req_handoff", "vm_start_scan", "memfn_forms", "memfn_libc")

#: THE SCOPE TABLE ([B18]): for every stamp pcrec emits UNCONDITIONALLY
#: (its D81 -- a selection fact is stamped whether or not it fired), the abi
#: it landed at and the artifact population it is on. `_check_agreement`
#: asserts, at the artifact's own abi, presence INSIDE the scope and -- for
#: the exclusive scopes -- absence OUTSIDE it. Scopes:
#:   every     every artifact, both engines
#:   dfa-scan  every artifact that CONTAINS a DFA scan: rx_info.scan non-NULL
#:             (every DFA artifact and every VM hybrid; match_api.md 6.3 (a))
#:   dfa       every artifact whose engine is `dfa` -- and NO other, hybrids
#:             included (RX_DFA_MATCH describes the _match ENTRY, 6.3)
#:   vm        every VM artifact -- and no DFA artifact (6.3 family (b);
#:             the size term's VM-only trio)
#:   vm-hybrid ([B19]) every VM artifact whose `prefilter` reads `hybrid` --
#:             and NO other artifact: not a forced-VM one (no prefilter at
#:             all), not a DFA one (6.3, [OPT-4]: "on every artifact with a
#:             VM PREFILTER DECISION that came out hybrid"). Exclusive.
#: The abi thresholds are the spec's (match_api.md 6.3, limits.md 8): the
#: `dfa-scan` rows start at 6 because before [DD-13c] hybrids did not stamp.
STAMP_SCOPE = {
    "engine":                ("every",    4),
    "dfa_scan":              ("dfa-scan", 6),
    "dfa_prefilter":         ("dfa-scan", 6),
    "dfa_table":             ("dfa-scan", 7),
    "dfa_prefilter_offsets": ("dfa-scan", 9),
    "dfa_scan_edge":         ("dfa-scan", 13),
    "dfa_start":             ("dfa-scan", 16),
    "dfa_match":             ("dfa",      10),
    "fast_frames":           ("vm",       5),
    "fast_trail":            ("vm",       5),
    "unroll_k":              ("vm",       11),
    "unroll_k_why":          ("vm",       11),
    "max_emit_code_bytes":   ("vm",       11),
    "max_emit_bytes":        ("every",    11),
    "engine_sel":            ("every",    12),
    "vm_prefilter_lang":     ("vm-hybrid", 12),
    "vm_prefilter_lang_why": ("vm-hybrid", 12),
    "vm_frameless":          ("vm",       16),
    # [B34] ([OPT-ALTCLS], pcrec I-39): scope "every" like `engine` and
    # `max_emit_bytes` above -- both engines, no DFA-scan precondition.
    # The "since" here is 16 because that is when THIS SHIM started
    # reading a macro pcrec has stamped unconditionally since long before
    # this pin (see the METADATA_DECL comment above): it is the abi at
    # which the bench can assert the scope, not the abi at which pcrec
    # began emitting it.
    "altcls_merges":         ("every",    16),
    "altcls_factored":       ("every",    16),
    # [B37] (pin 334fd10e, abi 17-22): four macros, three scopes' worth of
    # rows and nothing new in the scope vocabulary -- the fold count on
    # RX_DFA_TABLE's `dfa-scan` iff (match_api.md 6.3: "on exactly the
    # same footing"), the island count and the entry-shape pair on
    # `vm_frameless`'s VM-only one. Each "since" is the abi pcrec began
    # stamping it, so an abi-16..21 artifact (a `pcrec-local` binary
    # between the two pins) records the later ones as "not stamped"
    # without tripping this table.
    "dfa_uniform_folds":     ("dfa-scan", 17),
    "vm_alt_islands":        ("vm",       18),
    "vm_entry_shape":        ("vm",       22),
    "vm_program_bytes":      ("vm",       22),
    # [B39] (pin d34c9131, abi 23, [FORM-CHAR] STEP 1): the fold count on
    # `vm_alt_islands`' VM-only scope
    # (match_api.md 6.3: "UNCONDITIONAL on every VM artifact, hybrids
    # included, and never defined on a pure-DFA artifact"). An abi-22
    # artifact (a `pcrec-local` binary at the previous pin) records it as
    # "not stamped" without tripping this table.
    "vm_cls_folds":          ("vm",       23),
    # [B74] (pin 8d716693, abi 29, [OPTLOOP.1] batch 1): `req_byte` /
    # `end_window` are "every" like `engine` / `max_emit_bytes` above --
    # MEASURED present on a plain DFA `abc` witness as well as on every
    # forced-VM one. `vm_start` is "vm" like `unroll_k` / `fast_frames` --
    # MEASURED absent on a plain DFA artifact, present under
    # `--engine=vm`.
    "req_byte":              ("every",    29),
    "end_window":            ("every",    29),
    "vm_start":              ("vm",       29),
    # [B80] (pin b1885a83, abi 30, [OPTLOOP] cycle 2 batch 2,
    # [OPT-REQPOS] tier 2b): "every" like `req_byte` / `end_window`
    # beside it -- MEASURED present on a plain DFA `abc` witness as well
    # as on every forced-VM one.
    "req_run":               ("every",    30),
    # [B84] (pin 6ef76820, abi 31, [OPT-PRECHECK-ADMIT]): "every" like its
    # three siblings above -- MEASURED present on a plain DFA `abc`
    # witness, a forced-VM one, an anchored one-attempt VM one, and a
    # dominated DFA one; the closed four-token set holds on all four.
    "req_why":               ("every",    31),
    # [B108] (pin a32bc86e, abi 41, [OPT-LITSCAN] S2a): the fifth VM-only
    # activity count, on `vm_cls_folds`'/`vm_alt_islands`' own scope and
    # for the same reason (family (b): what the emitted program turned
    # out to CONTAIN, discovered while emitting). An abi-39/40 artifact
    # (a `pcrec-local` binary at the previous pin) records it as "not
    # stamped" without tripping this table.
    "vm_lit_runs":           ("vm",       41),
    # [B118] (pcrec fc719ca4, abi 41 -> 50, NINE abi steps in one re-pin):
    # `vm_cls_kit` / `vm_cls_atoms` are the sixth and seventh VM-only
    # activity counts, on `vm_lit_runs`'/`vm_cls_folds`'/`vm_alt_islands`'
    # own scope (abi 48, [CLS-TREE] S4 + [OPT-CLSPACK], ONE abi event for
    # both -- MEASURED present, and 0, on a forced-DFA `abc` witness;
    # nonzero on a forced-VM `\p{L}+` / an 11-bracket-class witness
    # respectively). `vm_reseed` is the SECOND `vm-hybrid`-scoped pair
    # (abi 48, [OPT-HYB-RESEED] -- the SAME iff as `vm_prefilter_lang`,
    # MEASURED: absent on a forced-VM non-hybrid artifact, present on
    # `(?<=a|\xc3\xa9)x` under `-e utf8`'s default hybrid selection).
    # `utf_check` is the WIDEST scope any pair in this table carries --
    # "every", like `engine` -- MEASURED present (`inert`) on a plain
    # BYTE-mode `abc` witness as well as every VM/DFA/hybrid kind, since
    # abi 49->50 stamps it unconditionally on both engines.
    "vm_cls_kit":            ("vm",       48),
    "vm_cls_atoms":          ("vm",       48),
    "vm_reseed":             ("vm-hybrid", 49),
    "utf_check":             ("every",    50),
    # [B122] (pcrec c4c70f2c, abi 50 -> 59, NINE abi steps): ONE new pair.
    # `run_words` (abi 58, [OPT-LITSCAN] S4 C1) is "every" like
    # `utf_check` -- the run compare is one emitter for both engines, so
    # the count is stamped unconditionally on DFA and VM artifacts alike
    # (MEASURED at the build: present, 0, on a plain DFA witness with no
    # overlap-length run; nonzero on both routes on an overlap-length one).
    "run_words":             ("every",    58),
    # [B124] (pin 60366d747, abi 59 -> 65): four more, all "every"
    # (match_api.md 6.3 family (a)). MEASURED at the build on a plain DFA
    # (`abc`), a forced VM (`abc --engine=vm`) and a VM hybrid
    # (`a(b|c)+d`): all four present on all three -- `vm_start_scan`
    # included, which reads "none" on the DFA and the hybrid ("does not
    # apply" is a value), so it is NOT a `vm`-scoped pair despite its name
    # and I-130's "on every VM artifact".
    "req_handoff":           ("every",    61),
    "vm_start_scan":         ("every",    62),
    "memfn_forms":           ("every",    63),
    "memfn_libc":            ("every",    63),
    # [B126] (pin 255bcdd8, abi 66, [ART-POSS-ARMS]): "vm" -- match_api.md
    # 6.3 "emitted on every VM artifact, never on a DFA-only one"; the
    # scope iff (both ways, hybrids included) MEASURED in tools/selfcheck.py
    # check_b126_stamps, not assumed from the sentence.
    "vm_poss_arms":          ("vm",       66),
    # [B135] (pin 7388f1c0, abi 71, [MEMFN] RQ-3): "every" -- match_api.md
    # 6.3.10 p8 table row `all`; MEASURED present (0) on a plain DFA, a
    # forced VM, a VM hybrid and a rev-end DFA artifact in
    # tools/selfcheck.py check_b135_stamps.
    "simd_guarded_bytes":    ("every",    71),
}

#: The scopes an artifact OUTSIDE of must NOT carry the pair (the others,
#: `every` and `dfa-scan`, have no outside worth asserting on: `dfa-scan`'s
#: iff is checked directly against rx_info.scan in _check_agreement 3).
EXCLUSIVE_SCOPES = ("dfa", "vm", "vm-hybrid")

#: Frank's ask-(b) bucket: the `engine_sel` values that are NOT the ordinary
#: outcome -- spelled by him as `not in (selected, forced)`, and kept as an
#: explicit tuple so the set is greppable and a new pcrec value cannot join
#: it by accident. SIX values since pin 1989c62 (abi 14): the three 96e44c2
#: values, [OPT-4.1]'s `declined-nullable` (the collapse offered and refused
#: as useless -- a DIFFERENT outcome from `overflowed-dfa`, where no rescue
#: was available), [LIM-1]'s `size-cap-retry` (the size rung's SUCCESS,
#: which stamped the `selected` mislabel until 263b013 -- O-8/O-10's
#: finding, closed), and [OPT-4.2]'s `declined-nullable-default`.
#:
#: THE EIGHTH VALUE AND PCREC'S OWN FIVE: A DELIBERATE DIVERGENCE, [B26].
#: match_api.md 6.3 says of `declined-nullable-default` that it is
#: "deliberately NOT among the five" -- nothing overflowed on that path, so
#: in pcrec's vocabulary it did not FALL BACK. This bench's bucket is the
#: WIDER predicate Frank actually asked for, and the eighth value is in it:
#: an artifact whose own prefilter a policy declined did not get auto's
#: ordinary answer, and a reader comparing it against its `selected`
#: siblings needs to see that. So the bucket's RENDERING carries the
#: distinction rather than hiding it (report.py's legend names the two
#: readings), and the value is never silently folded into "a cap was hit".
#: The reporter derives its `DFA fallback tripped` bucket from this set, and
#: since 263b013 the bucket reads the VALUE and nothing else -- the
#: [B19]-era `vm_prefilter_lang_why` `size cap retry` prefix special-case is
#: RETIRED (inbox I-25: "your bucket reads the value now, not the _LANG_WHY
#: prefix").
#: [B156] (pin 8ebbb8813): SEVEN -- `declined-lookaround-dfa` joins the
#: bucket (it is `not in (selected, forced)`, and match_api.md 6.3 says a
#: consumer asking "did this compile fall back?" also tests it, because it
#: HIDES whatever fallback value the declined artifact would carry). It is
#: NOT in pcrec's five (ENGINE_SEL_OVERFLOW_FALLBACK) and carries no
#: route implication here: the artifact's other stamps say what it is.
ENGINE_SEL_FALLBACK = ("overflowed-dfa", "overflowed-prefilter",
                       "collapsed-prefilter", "declined-nullable",
                       "size-cap-retry", "declined-nullable-default",
                       "declined-lookaround-dfa")

#: The subset of ENGINE_SEL_FALLBACK that pcrec itself calls "fell back" --
#: its five, the ones where a CAP was hit (match_api.md 6.3). The complement
#: within the bucket is [OPT-4.2]'s rungless nullability decline. Kept
#: separate so the reporter can name which reading a cell is in, and so the
#: two sets are checked against each other rather than drifting.
ENGINE_SEL_OVERFLOW_FALLBACK = ("overflowed-dfa", "overflowed-prefilter",
                                "collapsed-prefilter", "declined-nullable",
                                "size-cap-retry")

#: `dfa_prefilter` values for which `dfa_prefilter_offsets` is NOT "none"
#: (match_api.md 6.3's iff, checked from both sides). [B101] (pcrec abi 36,
#: [OPT-LITSCAN] S1): the two `run-pinned` values joined the iff -- the
#: offsets stamp lists every offset the run-pinned test covers, the run's
#: own offsets individually (`abc` at 02902356: "0,1*,2"), and its scan may
#: be offset 0 (`0*`), which no older value's scan is.
OFFSET_SET_VALUES = ("offset-set", "offset-set-bounded",
                     "run-pinned", "run-pinned-bounded")

#: The committed copy of `pcrec --list-axes` at the pin -- the FOURTH
#: registry surface (pcrec docs/spec/registry.md 6; I-15 (5)). The stamp
#: value sets declared above are CHECKED against it (`registry_check`), and
#: `make check-harness` diffs this copy against the pin's live output, so a
#: candidate pcrec adds appears here as a failing check by name rather than
#: as an X15 rejection of the first record that carries it.
LIST_AXES_TSV = os.path.join(HERE, "list_axes.tsv")

#: Which declared pair each registry `stamp_macro` lands in. Only the
#: NAME-valued macros (a registry row with a non-empty `stamp_value`);
#: the count-valued ones (`RX_FAST_FRAMES`, `RX_ALTCLS_MERGES`, ...) and
#: the masks (`RX_VM_RUNGS`/`_STRATS`) are declared with their own types.
REGISTRY_STAMP_PAIRS = {
    "RX_ENGINE": "engine",
    "RX_VM_PREFILTER": "prefilter",
    "RX_DFA_PREFILTER": "dfa_prefilter",
    "RX_DFA_TABLE": "dfa_table",
    "RX_DFA_MATCH": "dfa_match",
    # [B19] (abi 12): both `predicate` axes, so the registry gets the
    # one-way check (every registry value declared); the reverse direction
    # is the by-value witnesses in tools/selfcheck.py.
    "RX_ENGINE_SEL": "engine_sel",
    "RX_VM_PREFILTER_LANG": "vm_prefilter_lang",
    # [B22] (pin 263b013): the `size-term` axis's rows now carry
    # stamp_values (pcrec [REG-SV] closed [B18]'s documented gap), so
    # RX_UNROLL_K_WHY joins the checked macros -- a `predicate` axis, the
    # one-way check.
    "RX_UNROLL_K_WHY": "unroll_k_why",
    # [B25] (abi 13, [OPT-5]): the `scan-body` axis enumerates all four
    # values -- `range`/`bitmap` as `list` candidates, `none`/`mixed` as
    # `predicate` outcome rows -- so both directions of the check cover
    # the whole declared set. (The companion `scan-edge` axis carries no
    # stamp_macro: it is the per-state selection `-fno-scan-edge` denies,
    # and the deny-control row reads its flag spelling from it.)
    "RX_DFA_SCAN_EDGE": "dfa_scan_edge",
    # [B34] (abi 16, [OPT-5] STEP 2): the `search-start` axis's two rows
    # are both `list` candidates carrying stamp_values, so the check runs
    # in both directions over the whole declared set -- and the order-1
    # row is also where DENY_FLAGS reads `-fno-start-pinned`'s spelling.
    "RX_DFA_START": "dfa_start",
    # [B74] (pin 8d716693, abi 29, [OPT-ANCHOR-VM]): the `vm-anchor-bound`
    # axis's three rows ALL carry a stamp_value ("anchored" / "gstart" /
    # "unanchored"), a genuinely closed set -- unlike `req_byte` /
    # `end_window`, whose registry rows carry a variable value (the byte
    # or the window width) on their order-1 candidate and are therefore
    # NOT here, the same shape as `dfa_prefilter_offsets`.
    "RX_VM_START": "vm_start",
    # [B118] (pcrec fc719ca4, abi 48/49-50): both new closed-enum axes
    # carry a stamp_value on every row (`hyb-reseed`'s five, `utf-check`'s
    # three), so both directions of the check run -- unlike
    # `RX_VM_CLS_KIT`/`RX_VM_CLS_ATOMS`, which are counts with an EMPTY
    # stamp_value on `cls-kit`/`cls-pack`'s rows, `vm_alt_islands`'s own
    # precedent, and so are NOT here.
    "RX_VM_RESEED": "vm_reseed",
    "RX_UTF_CHECK": "utf_check",
    # [B124] (pcrec abi 62, [START-SET] stage 2): the `prefilter` axis's
    # `first-class` row is the one row whose stamp_macro is
    # RX_VM_START_SCAN -- a `list` row, so both directions run, and the
    # stamp's other value `none` is an OUTCOME the candidate list does not
    # enumerate (REGISTRY_OUTCOME_VALUES). And (pcrec abi 60, [K82] (A))
    # the new `req-admit` axis puts RX_REQ_WHY's four tokens in the
    # registry for the first time ([B84]: "not an axis" -- it is now a
    # `predicate` first-match table, still with no flag of its own but
    # `set-leads`' `-fno-req-set-lead`), so the closed enum gets the
    # one-way check. RX_REQ_HANDOFF (a decimal K) and RX_MEMFN_FORMS (an
    # opaque id list) carry variable values, `req_byte`'s shape: NOT here.
    "RX_VM_START_SCAN": "vm_start_scan",
    "RX_REQ_WHY": "req_why",
    # [B135] (pcrec abi 73, [OPT-REVEND] L2): the new `locate` axis puts
    # RX_DFA_SCAN's `rev-end` and `unanchored` in the registry as `list`
    # candidates; `attempt` / `empty` are OUTCOMES (REGISTRY_OUTCOME_VALUES).
    "RX_DFA_SCAN": "dfa_scan",
}

#: The committed copy of `pcrec --list-definitions | grep -v '^#'` at the
#: pin -- the FIFTH registry surface ([DD-11], pcrec registry.md 9; I-18
#: (4)): one row per construct DEFINED in terms of another (`\d` = `[0-9]`,
#: the POSIX classes, `\R`, ...). Nothing this adapter reads depends on it;
#: it is archived beside `list_axes.tsv` under the same rule (re-archive at
#: every re-pin, the diff is what moved) and `make check-harness` diffs it
#: against the pin's live output. The bench's own `#` source header is
#: skipped by the same rule as list_axes.tsv's; pcrec's own `#` comment
#: lines are NOT in this file (the grep strips them), so the data rows are
#: the whole body.
LIST_DEFINITIONS_TSV = os.path.join(HERE, "list_definitions.tsv")

#: The committed copy of `pcrec --list-limits` at the pin -- the SIXTH
#: registry surface (pcrec D90 / [LIM-1], table_contract.md) and the THIRD
#: archive target ([B22], inbox I-25): one row per numeric limit in pcrec's
#: src/core/limits.def (44 at 263b013; 45 at a7e0bdf -- [OPT-5]'s
#: PCREC_MAX_SCAN_EDGES joined; 55 at 334fd10e, [B37] -- the nine
#: [ENG-ISL] / [CC-DIFF] STEP 2 knees and budgets and [OPT-EDGE] STEP
#: 1.1's PCREC_MIN_SCAN_CHAIN), in the table's own order. Nothing a
#: RECORD carries is read from it (every cap and capacity a record needs is
#: STAMPED per artifact); archived under the same rule as the other two
#: (re-archive at every re-pin, the diff is what moved) and diffed against
#: the pin's live output by `make check-harness`
#: (`check_list_limits_registry`).
#:
#: ONE thing does read it, and only to REFUSE ([B31]): the raise-only
#: check on a config's `max_emit_bytes` / `max_emit_code_bytes` needs the
#: pin's built-in defaults to say "below the default" in the bench's own
#: words, and the archive is the pin's own printout of exactly those two
#: numbers. Reading them here rather than typing them keeps this repo from
#: holding a second copy of a pcrec constant that could fall out of step --
#: the same rule the abi floor is written to (`_compile_one`'s comment).
LIST_LIMITS_TSV = os.path.join(HERE, "list_limits.tsv")

#: Declared values the registry's candidate lists do NOT enumerate because
#: they are OUTCOMES rather than candidates the selector walks. EMPTY from
#: pin 263b013 (the `table` axis gained `none` / `mixed` OUTCOME rows -- kind
#: `predicate` beside the two `list` candidates, I-18 (iii), pcrec [REG-SV]
#: -- so [B18]'s two entries became ordinary registry rows) until [B124]:
#: `vm_start_scan`'s `none` is the next outcome value a stamp carries with
#: no registry row of its own.
REGISTRY_OUTCOME_VALUES = {
    # [B124] (pcrec abi 62): `vm_start_scan`'s only registry row is the
    # `prefilter` axis's `first-class` candidate; `none` is what every
    # other artifact stamps, an outcome no candidate list carries.
    "vm_start_scan": {"none"},
    # [B135] (pcrec abi 73): the `locate` axis enumerates the two candidate
    # scans an ordinary body can take; an `attempt` loop (anchored pattern)
    # and the provably-empty body are not candidates the selector walks.
    # [B152] (pcrec abi 112): `char-step`, the character-stepped DFA a UCP
    # \b/\B takes under -e utf8 (cli.md 1.9p7), is forced by the pattern's
    # set, not chosen by the `locate` selector -- no axis row carries it.
    "dfa_scan": {"attempt", "empty", "char-step"},
}
# [B142] follow-up: `compound` is an outcome no candidate list carries.
for _k in COMPOUND_MACHINE_ENUMS:
    REGISTRY_OUTCOME_VALUES.setdefault(_k, set()).add("compound")

#: [B135] The environment variable that selects one of configs.toml's
#: `also_pins` for a process (`Adapter.pin`). `scripts/run_window.sh` sets it
#: per cell from a `testee@pin` TESTEES entry.
PIN_OVERRIDE_ENV = "PCRECBENCH_PCREC_PIN"

#: The driver's refusal token for an artifact below shim.c's PB_SHIM_MIN_ABI.
#: The NUMBER lives in shim.c and nowhere else; this is only how the refusal
#: is recognised.
ABI_FLOOR_TOKEN = "abi-below-shim-floor"


#: The advisory large-artifact line pcrec writes to stderr past both caps
#: (limits.md 8, `--warn-emit-bytes=N`, default 250,000; 0 disables): the
#: two numbers are the SAME two quantities `emit_size()` computes, in the
#: same order, which is what makes the message a control on that port.
WARN_RE = re.compile(
    r"pcrec: warning: large artifact: (\d+) bytes of emitted C source "
    r"\((\d+) of code\), over --warn-emit-bytes=(\d+)\.")


def _emit_size_table_open(ln):
    """Does this line open a table initializer? pcrec's rule verbatim
    (src/core/compile.c `emit_size_table_open`): after leading blanks the
    line starts `static const `, has a `[` somewhere after that, and an
    `=` followed (blanks allowed) by `{` somewhere after the `[` -- not
    necessarily at the line's end, because the emitter writes a
    computed-goto jump table (`static const void *const rx_targets_7[11] =
    { &&rx_s1, ... };`) on ONE line. Anchored on `static const ` rather
    than on a type spelling, for the reason pcrec's own comment gives (a
    type pattern is what its first instrument could not cross)."""
    kw = b"static const "
    p = ln.lstrip(b" \t")
    if not p.startswith(kw):
        return False
    lb = p.find(b"[")
    if lb < 0:
        return False
    q = lb
    while True:
        q = p.find(b"=", q)
        if q < 0:
            return False
        r = q + 1
        while r < len(p) and p[r:r + 1] in (b" ", b"\t"):
            r += 1
        if r < len(p) and p[r:r + 1] == b"{":
            return True
        q += 1


def emit_size(paths):
    """-> (emit_bytes, emit_code_bytes) over the emitted files, by pcrec's
    OWN definition -- a port of src/core/compile.c's `emit_size_measure`
    ([ART-SIZE], artifact_size_term.md 4.2; tests/lib/size_count.sh's
    comment rule), summed over the files the way pcrec sums its .c and .h
    buffers before it compares them with the caps or prints the warning.

    The rules, verbatim from the C: every line counts its bytes INCLUDING
    its newline; a line whose first non-blank opens a block comment is
    PROSE in full, and a block opener that does not close on its own line
    runs to the line that closes it; a `//` line is prose; a line that
    opens a table initializer (`_emit_size_table_open`) is TABLE, and so
    is every line until the braces balance (the closing line included).
    total = the artifact minus its prose (the size log's quantity, what
    `max_emit_bytes` caps); code = that minus its tables (what
    `max_emit_code_bytes` caps). Bytes, never characters (K35: the
    emitter's comments carry multi-byte punctuation), which is why the
    files are read in binary.

    Why a port and not the size log's awk: the C is the definition the
    caps and the warning ENFORCE, the awk only the size log's half of it
    (no table split). The control that the port IS the C: wherever the
    `--warn-emit-bytes` line fires, `_compile_one` asserts its two numbers
    equal this function's, and tools/selfcheck.py forces the warning at
    `--warn-emit-bytes=1` on artifacts of each kind (a table-dominated DFA,
    a one-line jump table, a VM hybrid) for the same comparison."""
    total = prose = tables = 0
    for path in paths:
        with open(path, "rb") as f:
            src = f.read()
        in_comment = False
        in_table = 0
        i, n = 0, len(src)
        while i < n:
            j = src.find(b"\n", i)
            if j < 0:
                ln, lb, i = src[i:], n - i, n
            else:
                ln, lb, i = src[i:j], j - i + 1, j + 1
            total += lb
            t = ln.lstrip(b" \t")
            if in_comment:
                prose += lb
                if b"*/" in ln:
                    in_comment = False
            elif t.startswith(b"/*"):
                prose += lb
                # closed on its own line? the C scans from two past the
                # opener, so `/*/` does not count as closed.
                k = (len(ln) - len(t)) + 2
                if b"*/" not in ln[k:]:
                    in_comment = True
            elif t.startswith(b"//"):
                prose += lb
            elif in_table:
                tables += lb
                in_table += ln.count(b"{") - ln.count(b"}")
                if in_table < 0:
                    in_table = 0
            elif _emit_size_table_open(ln):
                tables += lb
                d = ln.count(b"{") - ln.count(b"}")
                in_table = d if d > 0 else 0
    tot = total - prose
    return tot, (tot - tables if tot > tables else 0)


#: [B58] EMIT_COMMENTS_FLAG. Since pcrec 25b1984f (abi 27, [EMIT-VERB]/
#: D112) emitted comments are OFF BY DEFAULT -- only the essential
#: provenance line and the rx_info ABI block survive; `-fcomments`
#: restores the full set. This adapter passes it as a FIXED PROTOCOL
#: TOKEN on every phase-1 exec (alongside `-p rx`, never inside
#: `cfg["flags"]`), for one reason: SCAN_EDGE_MARKER below and
#: tools/selfcheck.py's `NO RESUME FRAME AT ALL` grep both read comment
#: TEXT pcrec no longer emits by default, and pcrec has no integer-count
#: stamp that would let scan_edge_counts() count `iso-ts`'s edges apart
#: from `ipv6`'s (RX_DFA_SCAN_EDGE is one SHAPE token per artifact, not
#: a count -- see that function's own docstring). MEASURED at the
#: re-pin: `-fcomments` changes no answer, no object byte (a `foo|bar`
#: forced-VM witness: identical .so, sha256-verified) and no
#: comment-excluded `emit_bytes`/`emit_code_bytes` (both are already a
#: comment-EXCLUDED measure, at this pin as at every earlier one -- I-77
#: (1)'s own claim, reproduced here on four artifact kinds) -- so
#: forcing it on is provably a no-op on every quantity this project
#: measures, and keeps `build_flags`'s "pcrec flags" clause (which
#: renders `cfg["flags"]` only, never the fixed protocol tokens `-p`/
#: `-o`/`--`) exactly as it read before this pin. Omitted from
#: `cfg["flags"]`/`config_extra`/`runtime_options` on purpose: it is
#: harness instrumentation, not a testee-identity axis, and giving it
#: one would falsely suggest two artifacts differ.
EMIT_COMMENTS_FLAG = "-fcomments"

#: [B142] THE SIZE PROBE: a second fixed protocol token (the `-fcomments`
#: shape -- never in `cfg["flags"]`, invisible in testee_id / build_flags),
#: `--warn-emit-bytes=1`, makes pcrec print its OWN two size numbers on every
#: compile ("warn, never refuse": no answer, no byte of the artifact moves).
#: WHY (pin 9ae59f5d4, abi 83/84 [FINDALL-NEXT]): pcrec's emit-size
#: definition now EXCLUDES the find-all iterator's scaffold (StrBuf.scaf_*,
#: src/core/sb.c `pcrec_sb_size_decide`), and the scaffold carries no marker
#: in the emitted text -- twin names' second `_`, forwarder bodies, the
#: iterator's functions are counted out at their EMISSION site -- so a text
#: port over the emitted files overcounts by 5,728 B (a plain DFA) up to
#: ~8.6 KB, MEASURED over 400 artifacts (docs/dev/measurements/
#: 2026-10-25-b142prep-census.txt). The numbers the caps enforce are
#: therefore read from pcrec's own line; the port (`emit_size`) stays the
#: byte-exact control for artifacts that predate the scaffold (abi < 83).
#: The advisory line itself is recorded (`warned_emit_bytes`, the note) only
#: where the DEFAULT threshold would have fired it.
WARN_PROBE_FLAG = "--warn-emit-bytes=1"
WARN_EMIT_DEFAULT = 250000      # list_limits.tsv PCREC_DEFAULT_WARN_EMIT_BYTES
SCAFFOLD_ABI = 83               # first abi whose size definition is scaffold-blind

#: [B32] THE SCAN-EDGE MARKER. pcrec's emitter writes one comment block
#: beside every scan edge it emits -- once per edge per MACHINE, which its
#: own comment bounds at twelve per artifact (src/gen/emit_dfa.c,
#: `emit_scan_edge`: "It is emitted once per edge per machine, i.e. up to
#: twelve times per artifact") -- and both spellings of that block, the
#: `span < 0` one and the other, open with this text.
#:
#: WHY THE MARKER AND NOT THE LOOP. The loop's shape is what
#: `RX_DFA_SCAN_EDGE` already names (`range` subtracts and compares,
#: `bitmap` reads a 256-byte table), so counting loop bodies would mean
#: keeping a second copy of the body taxonomy here and re-deriving it at
#: every pin. The marker is ONE line the emitter writes unconditionally
#: beside each edge, whatever body it chose.
SCAN_EDGE_MARKER = b"[OPT-5] SCAN EDGE:"

#: The artifact's symbol prefix. `_compile_one` passes `-p rx` on every
#: exec, and the scan-edge attribution below reads function names, so the
#: two must not drift: this constant is the one place it is spelled.
ARTIFACT_PREFIX = "rx"

#: A top-level C function DEFINITION in an emitted artifact: a line whose
#: first byte is neither blank nor a newline, and whose first
#: identifier-followed-by-`(` is the function's name. A line ending in `;`
#: is a DECLARATION and names nothing; a column-0 line that matches neither
#: (`}`, `#define`, a table opener, a comment) ENDS the current function,
#: which is what makes a marker outside every function detectable.
_C_DEF_RE = re.compile(rb"^[A-Za-z_][^;]*?\b([A-Za-z_][A-Za-z0-9_]*)\s*\(")

#: WHICH MACHINE a scan edge belongs to, read from the emitted function it
#: lands in. MEASURED at pin 1989c62 (2026-09-02) over bench/loglines and
#: bench/email, both forms, three engine modes, plus eleven hand-cut shapes
#: (a pure DFA, an anchored `attempt` DFA, four VM hybrids, a forced VM, a
#: denied build): every marker in that corpus lands in exactly one of these
#: three functions and no marker ever lands anywhere else.
#:
#:   `<prefix>_search`     the DFA artifact's own search loop -- BOTH scan
#:                         directions are emitted into it (`iso-ts` puts 4
#:                         forward and 4 reverse edges there)
#:   `<prefix>_prefilter`  a VM HYBRID's inlined candidate-start scan. It is
#:                         called from `<prefix>_search_run` and from
#:                         NOWHERE else (measured: the hybrid's `_match`
#:                         path is the VM's own body), so a hybrid's edges
#:                         are a cost of the SEARCH band, not the match one
#:   `<prefix>_match`      the anchored machine, which `<prefix>_match`
#:                         entries walk
#:
#: Anything else is an AdapterError rather than a silently dropped edge:
#: pcrec moving the loop into a fourth function is exactly the event this
#: covariate would otherwise mis-attribute, and a mis-attributed covariate
#: is worse than none (the [B16] `engine_stamp` lesson -- a pair the driver
#: printed and this file had no line for reached no record for five pins).
SCAN_EDGE_SEARCH_FNS = ("search", "prefilter")
SCAN_EDGE_MATCH_FNS = ("match",)

#: [B142] (pin 9ae59f5d4, abi 83/84, [FINDALL-NEXT]): two MORE functions
#: carry the marker, MEASURED over the 1,468-row census (every bench pattern
#: x {plain, whole} x {caps, nocaps}, `-fcomments`): `<prefix>__find`
#: (18 markers, utf8 only: abi 83 moves `_search`'s body into this static
#: twin where the entry's caller-position prologue writes anything -- a UTF
#: check or an encoding start guard -- and `_search` calls it, so its edges
#: ARE the search band's and join SCAN_EDGE_SEARCH_FNS as `_find`), and
#: `<prefix>__retry` (31 markers: the find-all iterator's notempty-rooted
#: retry machine, called by `_next`/`_next_n` only -- NEVER by the
#: `_search`/`_match` entries this bench's protocol times -- so it is
#: scaffold and is counted in NEITHER column).
SCAN_EDGE_SEARCH_FNS = SCAN_EDGE_SEARCH_FNS + ("_find",)
SCAN_EDGE_ITER_FNS = ("_retry",)

#: [B156] (pin 8ebbb8813, abi 115, [CHECKERS] U3 3d-C "ONE TWIN RULE",
#: pcrec abi_changelog 115 / checkers.md step 3d-C): an entry another emitted
#: entry calls (`_search`, `_match`, `_match_caps`, `_next`, and on the VM's
#: FORWARD/SHARED rungs the three `_in` entries) is now written ONCE as
#: `static <prefix>__<entry>` and the exported `<prefix>_<entry>` is a
#: one-line FORWARDER to it (no marker can land in a forwarder). So the
#: machine body that USED to be `<prefix>_match` is `<prefix>__match`: the
#: twin is classified as the entry it is the body of. MEASURED at the
#: build: lookflip end-lb-c-z under pcrec-auto-lookprod carries its edge in
#: `rx__match`. `__find` / `__retry` are NOT entry twins (no exported
#: `_find`/`_retry`) and keep their [B142] rows above.
SCAN_EDGE_TWIN_ENTRIES = ("search", "match", "match_caps", "next",
                          "search_in", "match_in", "match_caps_in")
_ATTR_RE = re.compile(rb"__attribute__\(\(.*?\)\)")


def scan_edge_counts(paths, prefix=ARTIFACT_PREFIX):
    """-> (scan_edges, scan_edges_match) over the emitted files ([B32]).

    The number of [OPT-5] SCAN EDGES in this artifact's SEARCH-side
    machines, and in its anchored one. This is a COVARIATE, not a stamp:
    `RX_DFA_SCAN_EDGE` says what SHAPE the edges took and whether there are
    any at all, and the full suite at 1989c62 found the regression family
    it names (every loglines pattern stamping a non-`none` edge is slower,
    every one stamping `none` is flat) -- but the stamp is one token per
    artifact, so it cannot separate `iso-ts` from `ipv6`. pcrec's I-33 gives
    the mechanism: one compare per edge PER SCAN-LOOP ITERATION, so it is
    the COUNT that predicts the cost. This function is that count.

    0 is a real value and is recorded as one, on every artifact that
    emitted: a forced-VM artifact (no DFA scan at all), a `-fno-scan-edge`
    build, and an artifact whose scans had no collapsible run all carry 0
    -- which is what makes the covariate usable as a regressor rather than
    a filter."""
    search = match = 0
    for path in paths:
        fn = None
        with open(path, "rb") as f:
            for ln in f:
                head = ln[:1]
                if head == b"}":
                    # a column-0 close brace ENDS the function; the opening
                    # `{` is on its own line too and must NOT (it is the
                    # line right after the signature this reader just read)
                    fn = None
                elif head.isalpha() or head == b"_":
                    if ln.rstrip().endswith(b";"):
                        fn = None                 # a declaration names none
                    else:
                        m = _C_DEF_RE.match(_ATTR_RE.sub(b"", ln))
                        fn = (m.group(1).decode("ascii", "replace")
                              if m else None)
                if SCAN_EDGE_MARKER not in ln:
                    continue
                base = None
                if fn and fn.startswith(prefix + "_"):
                    base = fn[len(prefix) + 1:]
                if base and base.startswith("_") \
                        and base[1:] in SCAN_EDGE_TWIN_ENTRIES:
                    base = base[1:]               # abi 115 twin ([B156])
                if base in SCAN_EDGE_SEARCH_FNS:
                    search += 1
                elif base in SCAN_EDGE_MATCH_FNS:
                    match += 1
                elif base in SCAN_EDGE_ITER_FNS:
                    continue                      # iterator scaffold ([B142])
                else:
                    raise _ad.AdapterError(
                        "%s carries a %s marker inside %s, which is neither "
                        "a SEARCH-side machine (%s) nor the anchored one "
                        "(%s). pcrec has moved the [OPT-5] scan-edge loop; "
                        "the `scan_edges` covariate would mis-attribute it, "
                        "so it is refused here rather than recorded wrong "
                        "(testees/pcrec/adapter.py SCAN_EDGE_SEARCH_FNS)."
                        % (path, SCAN_EDGE_MARKER.decode(),
                           ("`%s`" % fn) if fn else "no function this "
                           "reader could name",
                           "/".join("%s_%s" % (prefix, s)
                                    for s in SCAN_EDGE_SEARCH_FNS),
                           "/".join("%s_%s" % (prefix, s)
                                    for s in SCAN_EDGE_MATCH_FNS)))
    return search, match


# ---------------------------------------------------------------------------
# [B115] THE FINDINGS STAMP -- `<PREFIX>_FINDINGS` (pcrec [FINDINGS] B1, abi
# 40; docs/spec/findings.md 5). Unconditional on every artifact this pin
# emits, byte-mode or utf8 (MEASURED at f7f5a143 on a bare `foo`, no
# `--analysis`: "byte-rate=default:1822fb973b95a4da"). [B108]'s own re-pin
# note ("abi 40 adds no claim of any kind: rx_info.findings has no macro
# pair this adapter reads at all -- D77's reason again -- no consumer needs
# the analysis-provenance string") is exactly right that no SHIM getter
# existed; [B115] is the first consumer, and the value is a static string
# fixed at emit time, so it is read off the emitted TEXT this file already
# opens for `emit_bytes` -- the same shape as SCAN_EDGE_MARKER above --
# rather than by adding a live rx_info getter to shim.c for a fact the
# compile-time text already carries byte for byte.
FINDINGS_RE = re.compile(
    r'^#define\s+%s_FINDINGS\s+"([^"]*)"' % re.escape(ARTIFACT_PREFIX.upper()))


def findings_stamp(emit_files):
    """-> the <PREFIX>_FINDINGS macro's VALUE (e.g.
    "byte-rate=weblog:6b85ed6b33993164") read from the emitted .c/.h text,
    or None on an artifact too old to carry it (abi < 40). Refuses if the
    macro appears with two disagreeing values across the files handed to
    it -- worse than not knowing which bundle answered is claiming the
    wrong one, which is exactly the cross-check [B115]'s DECLARED/PROFILED
    arms need against `pcrec --list-analysis NAME` (inbox I-118 S2)."""
    values = set()
    for path in emit_files:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                m = FINDINGS_RE.match(line)
                if m:
                    values.add(m.group(1))
    if not values:
        return None
    if len(values) > 1:
        raise _ad.AdapterError(
            "the emitted files disagree about <PREFIX>_FINDINGS: %s"
            % ", ".join(sorted(values)))
    return values.pop()


#: [B142] the three text-read stamps (see METADATA_DECL "compound" ..):
#: declared name -> macro suffix. Each is `#define RX_<SUFFIX> "<value>"`.
TEXT_STAMPS = {"compound": "COMPOUND", "iter_retry": "ITER_RETRY",
               "measures": "MEASURES",
               # [B147] abi 89: in the .h, callout-bearing artifacts only
               "callout_bindings": "CALLOUT_BINDINGS",
               # [B148] inline arm part 2: abi 90+, only on an artifact that
               # reached code (the inline testees' --allow-code=c grant)
               "code_langs": "CODE_LANGS",
               # [B152] abi 98 ([XARCH-DEV] U2+U3): every artifact, both
               # engines -- the compile's CPU target, `family:members`
               "targets": "TARGETS"}
TEXT_STAMP_RES = {
    k: re.compile(r'^#define\s+%s_%s\s+"([^"]*)"'
                  % (re.escape(ARTIFACT_PREFIX.upper()), v))
    for k, v in TEXT_STAMPS.items()}


def text_stamps(emit_files):
    """-> {declared name: value} for each [B142] text-read stamp the emitted
    files carry; a stamp an artifact (abi < its introduction) lacks is simply
    absent. Refuses two disagreeing values for one stamp, like
    `findings_stamp`."""
    seen = {}
    for path in emit_files:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.startswith("#define"):
                    continue
                for k, rx in TEXT_STAMP_RES.items():
                    m = rx.match(line)
                    if m:
                        seen.setdefault(k, set()).add(m.group(1))
    out = {}
    for k, vals in seen.items():
        if len(vals) > 1:
            raise _ad.AdapterError(
                "the emitted files disagree about <PREFIX>_%s: %s"
                % (TEXT_STAMPS[k], ", ".join(sorted(vals))))
        out[k] = next(iter(vals))
    return out


#: [B147] the binding unit's shape, as recorded in `callout_binding`.
CALLOUT_BINDING_SHAPE = "separate-tu-pass"


def callout_binding_source(symbols, header_name):
    """-> C text of the pass-through binding unit for an artifact whose
    <PREFIX>_CALLOUT_BINDINGS names `symbols` (a comma-separated string),
    per match_api.md 11.2/11.4 and inbox I-166. One function, one
    `const rx_callout_ref` per symbol, `.user` NULL. A TRANSLATION UNIT of
    its own: the shim never sees the function body, so gcc cannot inline the
    call (the timed shape)."""
    syms = [x for x in symbols.split(",") if x]
    out = ['/* generated by testees/pcrec/adapter.py callout_binding_source()',
           ' * ([B147]): pass-through callout bindings, shape %s. */'
           % CALLOUT_BINDING_SHAPE,
           '#include <stddef.h>',
           '#include "%s"' % header_name,
           'static ptrdiff_t pb_callout_pass(const rx_ctx *c)',
           '{ (void)c; return %s_PASS; }' % ARTIFACT_PREFIX.upper()]
    for sym in syms:
        out.append('const rx_callout_ref %s = { pb_callout_pass, NULL };' % sym)
    return "\n".join(out) + "\n"


#: [B148] L5 the unusual set's binding shape (callee_binding_source).
CALLEE_BINDING_SHAPE = "separate-tu-callee"
#: [B148] inline arm part 2: the callee is C source inside the pattern.
INLINE_BINDING_SHAPE = "inline"


def callee_binding_source(symbols, header_name, spec):
    """-> C text of the [B148] L5 binding unit: every symbol of
    <PREFIX>_CALLOUT_BINDINGS bound to ONE wrapper whose `.user` is the
    site's slot (testees/common/ub_bind.h) -- `rx_callout_<N>` the slot of
    site N, `rx_callout_<name>` the named slot -- the spec parsed by a
    constructor before any match. The wrapper builds the shared view from
    the rx_ctx and calls the slot's callee through its pointer. THE
    RETURN-CODE MAPPING is the identity: UB_CONTINUE 0 = RX_PASS, UB_FAIL
    -1 = RX_FAIL, a CONSUME k > 0 = consume k bytes (match_api.md 11.4).
    A symbol the spec does not bind is an AdapterError, never a silent
    default."""
    syms = [x for x in symbols.split(",") if x]
    pairs = _co.spec_pairs(spec)
    named = [k for k, _ in pairs if not k[:1].isdigit()]
    numbered = {k for k, _ in pairs if k[:1].isdigit()}
    pfx = "%s_callout_" % ARTIFACT_PREFIX
    out = ['/* generated by testees/pcrec/adapter.py callee_binding_source()',
           ' * ([B148] L5): callout bindings to the shared callees, shape %s. */'
           % CALLEE_BINDING_SHAPE,
           '#include <stddef.h>',
           '#include <stdio.h>',
           '#include <stdlib.h>',
           '#include "%s"' % header_name,
           '#include "%s"' % os.path.join(_ad.TESTEES_ROOT, "common", "ub_bind.h"),
           'static const char pb_spec[] = "%s";'
           % spec.replace("\\", "\\\\").replace('"', '\\"'),
           '__attribute__((constructor)) static void pb_bind(void) {',
           '    char err[256];',
           '    if (ub_bind_parse(pb_spec, err, sizeof err)) {',
           '        fprintf(stderr, "callee binding: %s\\n", err);',
           '        abort();',
           '    }',
           '}',
           '__attribute__((noinline, aligned(64)))',
           'static ptrdiff_t pb_callee(const rx_ctx *c) {',
           '    const struct ub_slot *s = (const struct ub_slot *)c->user;',
           '    struct ub_view v = { c->subject, c->len, c->pos, c->ncap, c->caps, s->user };',
           '    return (ptrdiff_t)s->fn(&v);',
           '}']
    for sym in syms:
        if not sym.startswith(pfx):
            raise _ad.AdapterError("callout binding %s: not %s<site>" % (sym, pfx))
        key = sym[len(pfx):]
        if key[:1].isdigit():
            if key not in numbered:
                raise _ad.AdapterError("callout site %s is not bound by %r" % (key, spec))
            slot = "&ub_slots[%d]" % int(key)
        else:
            if key not in named:
                raise _ad.AdapterError("callout site %r is not bound by %r" % (key, spec))
            slot = "&ub_named[%d].slot" % named.index(key)
        out.append('const rx_callout_ref %s = { pb_callee, (void *)%s };' % (sym, slot))
    return "\n".join(out) + "\n"


#: [B148] inline arm part 2 (docs/dev/lanes/b148inline_report.md 3-4): the
#: inline route's table -- one row per (arm, form) -- written by
#: bench/unusual/gen_inline.py; fragment/entry paths are relative to
#: bench/unusual.
INLINE_DIR = os.path.join(_co.REPO, "bench", "unusual", "inline")
INLINE_BLOCKS = os.path.join(INLINE_DIR, "blocks.tsv")
#: blocks.tsv spells the whole-subject form `whole`, the harness `whole-subject`
INLINE_FORM = {_ad.FORM_PLAIN: "plain", _ad.FORM_WHOLE_SUBJECT: "whole"}


def inline_rows():
    """-> {(arm, form): row dict} from blocks.tsv ({} when the file is absent,
    which is every checkout without the inline arm's sources)."""
    out = {}
    try:
        with open(INLINE_BLOCKS, "r", encoding="utf-8") as f:
            head = f.readline().rstrip("\n").split("\t")
            for line in f:
                if line.strip():
                    r = dict(zip(head, line.rstrip("\n").split("\t")))
                    out[(r["arm"], r["form"])] = r
    except FileNotFoundError:
        pass
    return out


def inline_route(cfg, pattern_id, form, co):
    """-> the blocks.tsv row an INLINE compile of (pattern, form) uses, or None
    for the ordinary `--pattern` route. Inline only for a config spelled
    `callout_spelling = "inline"`, on a callout member of the unusual set
    (`co` set) that has a block: twin arms (no site) and non-callout patterns
    keep `--pattern`."""
    if cfg.get("callout_spelling") != "inline" or not co:
        return None
    return inline_rows().get((pattern_id, INLINE_FORM[form]))


def _sha_file(path):
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def inline_argv_tail(row):
    """-> (argv tail, facts) for the inline compile: `--include-block
    FRAGMENT:LINE ENTRY` (cli.md 1.23), the paths absolute. `--pattern` is
    NOT passed (the block is the run's pattern). The fragment's digest is
    recomputed here and must equal blocks.tsv's: a stale table is an
    AdapterError, never a silently different block. `--allow-code=c` is the
    config's own flag (the grant is visible in build_flags/runtime_options)."""
    base = os.path.dirname(INLINE_DIR)
    frag = os.path.join(base, row["fragment"])
    entry = os.path.join(base, row["entry"])
    fsha, esha = _sha_file(frag), _sha_file(entry)
    if fsha != row["fragment_sha256"]:
        raise _ad.AdapterError(
            "inline block %s/%s: %s digests to %s but blocks.tsv says %s "
            "(re-run bench/unusual/gen_inline.py)"
            % (row["arm"], row["form"], row["fragment"], fsha,
               row["fragment_sha256"]))
    return (["--include-block", "%s:%s" % (frag, row["line"]), entry],
            {"inline_entry_sha256": esha, "inline_fragment_sha256": fsha})


def inline_user_source(member_arg):
    """-> C text of `inline_user.c`: the data symbol `ub_inline_user` the
    member segment reads (ctx->user is NULL at a code site, match_api.md
    11.9), set before any match by a constructor from the set's own member
    file. A TU of the same .so, beside callees.o (which holds
    ub_member_new)."""
    path = os.path.join(os.path.dirname(INLINE_DIR), member_arg)
    lit = path.replace("\\", "\\\\").replace('"', '\\"')
    return "\n".join([
        "/* generated by testees/pcrec/adapter.py inline_user_source() */",
        "#include <stdio.h>",
        "#include <stdlib.h>",
        '#include "%s"' % os.path.join(_co.SRC_DIR, "callees.h"),
        "void *ub_inline_user;",
        "__attribute__((constructor)) static void pb_inline_user(void) {",
        '    ub_inline_user = ub_member_new("%s");' % lit,
        '    if (!ub_inline_user) { fprintf(stderr, "inline member set: cannot load %s\\n", "' + lit + '"); abort(); }',
        "}", ""])


_ABI_INIT_RE = re.compile(r"^\s*\.abi\s*=\s*(\d+)\s*,", re.M)


def artifact_abi(emit_files):
    """-> the emitted artifact's rx_info.abi (its `.abi = N,` initializer),
    or None when absent ([B142]: which size definition applies)."""
    for path in emit_files:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            m = _ABI_INIT_RE.search(f.read())
        if m:
            return int(m.group(1))
    return None


def parse_warn_line(stderr_text, last=False):
    """-> (warned_total, warned_code, threshold, line) for pcrec's advisory
    large-artifact warning on `stderr_text`, or None when it did not
    fire. The warning is NOT a failure (limits.md 8: exit code unchanged,
    nothing emitted differently); it is a fact about the artifact and is
    recorded as one. `last=True` ([B142]) takes the LAST such line: under
    the size probe every attempt of a size-cap ladder prints one, and the
    artifact that shipped is the final attempt's."""
    found = None
    for line in (stderr_text or "").splitlines():
        m = WARN_RE.search(line)
        if m:
            found = (int(m.group(1)), int(m.group(2)), int(m.group(3)),
                     line.strip())
            if not last:
                return found
    return found


# ------------------------------------------------ the compilee toolchain axis
#
# [B24] (pcrec [CC-CLANG], their docs/testing.md "CLANGGEN"). pcrec emits C
# and stops; whoever runs a C compiler on that C is the COMPILEE toolchain,
# and here that is this file's phase 2. So the axis is a property of the
# TESTEE and lives in configs.toml as `cc`, whose long comment carries the
# ruling. Two functions, because the resolution and the naming are asked for
# separately (describe() wants both, _compile_one only the first).
CC_VALUES = ("gcc", "clang")


def effective_cc(testee_id, cfg):
    """-> (compiler, config_extra_or_None) for one testee.

    ABSENT `cc` -> ($CC or gcc, None): today's behaviour byte for byte, and
    `None` is what keeps an existing config's `build_flags` and derived
    `testee_id` unchanged. PRESENT `cc` -> (it, "cc-<it>"): an IDENTITY
    claim, so a conflicting `$CC` is REFUSED rather than silently winning
    (which would put a compiler in the testee_id that never ran). `$CC` may
    be a path; only its basename is compared."""
    declared = cfg.get("cc")
    env = os.environ.get("CC") or ""
    if declared is None:
        return (env or "gcc"), None
    if declared not in CC_VALUES:
        raise _ad.AdapterError(
            "%s: cc = %r is not a compilee toolchain this adapter knows "
            "(%s; testees/pcrec/configs.toml). The value is part of the "
            "derived testee_id, so it is a closed set on purpose."
            % (testee_id, declared, ", ".join(CC_VALUES)))
    if env and os.path.basename(env) != declared:
        raise _ad.AdapterError(
            "%s declares cc = %r in testees/pcrec/configs.toml but $CC=%r "
            "is set. That key is an IDENTITY -- it names the compiler in "
            "the derived testee_id -- so it is not something $CC may "
            "override behind the record's back. Unset $CC (or set it to "
            "%s) and run again; $CC still decides the compiler for every "
            "config that declares none, and it always builds the timing "
            "driver." % (testee_id, declared, env, declared))
    return declared, "cc-" + declared


def cc_version_line(cc):
    """The compiler's `--version` FIRST LINE, verbatim -- the same string
    `environment.compiler_raw` carries for the box's toolchain
    (record_schema.md 6.7), computed by the same function, so the artifact's
    compiler and the driver's are comparable side by side."""
    from pcrecbench import env as _env
    return _env.compiler_raw(cc)


# --------------------------------------------------- the emitted-size caps
#
# [B31] (pcrec [ART-SIZE] / limits.md 8, inbox I-32 (vii)). pcrec refuses
# rather than emit past either of two caps -- 1,000,000 comment-excluded
# bytes TOTAL, 500,000 of them outside table initializers (CODE) -- and both
# are RAISE-ONLY per compile: `--max-emit-bytes=N` / `--max-emit-code-bytes=N`
# accept a larger artifact and can never manufacture a refusal that would not
# have happened anyway.
#
# On bench/altwide@0.1 those caps refuse 50 of 80 (pattern x form x mode)
# compiles at this pin, so the wide rungs are unmeasurable without the
# raise. The raise is therefore an AXIS of the testee, exactly like `cc`:
# a raised-cap record is not the same record with a gate removed, because
# raising `--max-emit-bytes` also moves the [ART-SIZE] size-term ladder's
# own abort bound (pcrec src/core/compile.c: `3 * cap`, saturating) and can
# change the K it selects. Two artifacts built under different caps are two
# artifacts, and the testee_id says which.
#
#   max_emit_bytes = N          OPTIONAL, per config, BYTES
#   max_emit_code_bytes = N     OPTIONAL, per config, BYTES
#
# ABSENT means today's behaviour byte for byte: no flag on the argv, no
# clause in `build_flags`, no `config_extra`, the same derived `testee_id`.
# PRESENT is an IDENTITY CLAIM, and the flag rides in `flags` so ONE list
# feeds the argv, `build_flags` and `runtime_options` alike.
#
#: (config key, pcrec flag, the archived limit that is its FLOOR, slug word).
#: The order is the order of the slug parts and of the build_flags clause.
CAP_KEYS = (
    ("max_emit_bytes", "--max-emit-bytes", "PCREC_MAX_EMIT_BYTES", "emitcap"),
    ("max_emit_code_bytes", "--max-emit-code-bytes",
     "PCREC_MAX_VM_EMIT_CODE_BYTES", "codecap"),
)


def limits_rows(path=LIST_LIMITS_TSV):
    """The committed `--list-limits` TSV as a list of dicts (`#name\\t...`
    is the header; every other `#` line -- pcrec's own comment block and
    the bench's source header above it -- is skipped)."""
    rows, cols = [], None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("#name\t"):
                cols = line[1:].split("\t")
                continue
            if not line or line.startswith("#"):
                continue
            if cols is None:
                raise _ad.AdapterError(
                    "%s: a data row before the `#name` header" % path)
            vals = line.split("\t")
            if len(vals) != len(cols):
                raise _ad.AdapterError(
                    "%s: row has %d columns, header %d: %r"
                    % (path, len(vals), len(cols), line))
            rows.append(dict(zip(cols, vals)))
    return rows


def archived_limit(name, path=LIST_LIMITS_TSV):
    """The pin's own value for one numeric limit, read from the archive.

    The archive is diffed against the pin's live `--list-limits` on every
    `make check-harness` (`check_list_limits_registry`), so a stale number
    here is a named failure there rather than a wrong refusal message."""
    for r in limits_rows(path):
        if r.get("name") == name:
            try:
                return int(r["value"])
            except (KeyError, ValueError):
                break
    raise _ad.AdapterError(
        "%s has no numeric row for %s -- the emitted-size cap axis reads "
        "pcrec's own defaults from the archived --list-limits table rather "
        "than keeping a second copy of them, so a renamed or reshaped limit "
        "must be seen here, not silently defaulted"
        % (os.path.basename(path), name))


def effective_caps(testee_id, cfg, flags):
    """-> (extra_flags, config_extra_or_None) for one testee's size caps.

    `flags` is the config's EFFECTIVE flag list -- which for `pcrec-local`
    already carries whatever `$PCREC_LOCAL_FLAGS` put there, so a locally
    raised cap is derived from the flags exactly as `engine_mode` and
    `captures` are and there is ONE code path.

    A declared key and a flag already in `flags` may AGREE (the flag is not
    added twice) but never DISAGREE: the value is part of the derived
    testee_id, and an id that names a cap the compile did not run under is
    worse than no record. A value BELOW pcrec's archived built-in default
    is refused HERE, by name, before anything is measured -- pcrec would
    refuse it too, but a caller who mistyped a bench config should be told
    so by the bench, in the bench's words, at the moment the config is
    read."""
    extra, parts = [], []
    for key, flag, limit_name, word in CAP_KEYS:
        declared = cfg.get(key)
        in_flags = None
        for f in flags:
            if f.startswith(flag + "="):
                try:
                    in_flags = int(f.split("=", 1)[1])
                except ValueError:
                    raise _ad.AdapterError(
                        "%s: %r is not an integer byte count -- pcrec's %s "
                        "takes bytes" % (testee_id, f, flag))
        if declared is not None and not isinstance(declared, int):
            raise _ad.AdapterError(
                "%s: %s = %r must be an integer -- BYTES of emitted C "
                "source (testees/pcrec/configs.toml)"
                % (testee_id, key, declared))
        if declared is not None and in_flags is not None and declared != in_flags:
            raise _ad.AdapterError(
                "%s declares %s = %d in testees/pcrec/configs.toml but its "
                "effective flags already carry %s=%d. That value is an "
                "IDENTITY -- it names the cap in the derived testee_id -- so "
                "the two may agree but never disagree; drop one of them."
                % (testee_id, key, declared, flag, in_flags))
        value = declared if declared is not None else in_flags
        if value is None:
            continue
        floor = archived_limit(limit_name)
        if value < floor:
            raise _ad.AdapterError(
                "%s: %s = %d is BELOW pcrec's built-in %s of %d. Both "
                "emitted-size caps are RAISE-ONLY (pcrec docs/spec/"
                "limits.md 8: an override exists to accept a larger "
                "artifact, never to make a build refuse one it would have "
                "accepted), and this bench will not write a record whose "
                "testee_id claims a cap pcrec cannot have been under. The "
                "default is the pin's own, read from the archived "
                "--list-limits table (testees/pcrec/list_limits.tsv)."
                % (testee_id, key, value, limit_name, floor))
        if value <= 0:
            raise _ad.AdapterError(
                "%s: %s must be a positive byte count, got %d"
                % (testee_id, key, value))
        if in_flags is None:
            extra.append("%s=%d" % (flag, value))
        parts.append("%s-%d" % (word, value))
    return extra, ("-".join(parts) if parts else None)


# ---------------------------------------------------------------------------
# THE GENERATION-AXIS DENY FLAGS -- `-fno-scan-edge` ([B32]; pcrec [OPT-5]
# STEP 1 / [OPT-EDGE], docs/spec/tuning.md 2.18, --list-axes bit 21) and
# `-fno-start-pinned` ([B34]; [OPT-5] STEP 2, tuning.md 2.19, bit 22).
#
# Both denials share one shape, which is why they share this table: each
# removes a CANDIDATE from a registry axis, so the artifact built under it
# is the SAME compiler's pre-optimisation machine rather than an older
# pin's, and the pair differs in the transform and in nothing else -- no
# abi, no shim, no other pin's fixes riding along. The scan-edge one is
# described first because it is the one a measured regression asked for.
#
# The full suite at pin 1989c62 found ONE regression family with an exact
# stamp: every bench/loglines pattern whose artifact stamps a non-`none`
# `RX_DFA_SCAN_EDGE` is slower than its pre-[OPT-5] self (`iso-ts` x1.06 /
# x1.09, `http-5xx`, `ipv6` x1.03-1.09) and every one that stamps `none` is
# flat. pcrec's I-33 gives the mechanism -- one compare per edge per
# scan-loop iteration -- and chartered [OPT-EDGE] on their side. A testee
# that DENIES the axis is that work's BEFORE, measured here rather than
# reconstructed from an older pin: `-fno-scan-edge` restores the
# pre-[OPT-5] machine (the run's interior states go back into the table)
# at the SAME commit, so the pair differs in the transform and in nothing
# else -- no abi, no shim, no other pin's fixes riding along.
#
# THERE IS NO NEW CONFIG KEY. The flag is spelled in the config's own
# `flags` list, which is already the ONE list that feeds pcrec's argv,
# `build_flags` and `runtime_options`; the axis is DERIVED from those
# effective flags, exactly as `engine_mode` and `captures` are for
# `pcrec-local`. So a `$PCREC_LOCAL_FLAGS="-fno-scan-edge"` reaches the
# derived testee_id down the same code path, with no second spelling of
# the flag anywhere in this repo.
#
#: (pcrec flag, slug word, what the build_flags clause says it MEANS).
DENY_FLAGS = (
    ("-fno-scan-edge", "noedge",
     "the [OPT-5] SCAN EDGE denied (--list-axes `scan-edge`, bit 21): the "
     "pass leaves every state where it was and the counted run's interior "
     "stays in the transition table, so this artifact is the pre-[OPT-5] "
     "machine built by the SAME compiler -- [OPT-EDGE]'s BEFORE, and the "
     "one denial on this axis that changes the MACHINE and not only "
     "emitted text"),
    # [B34] (pin 288d505, [OPT-5] STEP 2, --list-axes `search-start` bit 22).
    # The SECOND denial that changes what the artifact CONTAINS rather than
    # how it is written: denied, the start-pinned candidate is removed, the
    # artifact keeps its REVERSE MACHINE and recovers the match start by
    # scanning it backwards. So a `-fno-start-pinned` build at this pin is
    # the pre-STEP-2 artifact from the SAME compiler -- STEP 2's own BEFORE
    # on a search-band cell, and the CONTROL that keeps `dfa_start` from
    # being a constant this bench could not tell apart from a stamp that
    # never varies.
    ("-fno-start-pinned", "nopin",
     "the [OPT-5] STEP 2 START-PINNED SEARCH denied (--list-axes "
     "`search-start`, bit 22): the pinned candidate is removed, so this "
     "artifact carries its reverse machine and its tables and finds the "
     "match start by the backwards scan -- STEP 2's BEFORE, built by the "
     "SAME compiler, and ANSWER-IDENTICAL to its sibling by contract "
     "(match_api.md 6.3: the two forms differ in cost and in size only)"),
    # [B37] (pin 334fd10e, [ENG-ISL] STEP 1, --list-axes `alt-island` bit
    # 23). The THIRD denial that changes what the artifact CONTAINS, and
    # the first on the VM route: denied, every flat literal alternation is
    # lowered as vm_alt's serial resume CHAIN (one frame per untried
    # branch) instead of a TRIE, so the artifact is the pre-[ENG-ISL] VM
    # program from the SAME compiler -- and, because the chain PUSHES
    # where a prefix-free island does not, a denied artifact can also
    # read `vm_frameless 0` and `vm_entry_shape plain` where its sibling
    # reads 1 / `forward` (MEASURED on `foo|bar`): the frame discipline
    # and the entry chain move WITH the lowering, which is what the
    # pre-island machine was. [B37]'s AFTER is split by deny flag within
    # one pin (six abi steps landed together), and this flag isolates the
    # island's share: the altwide ORDER pair, the VM refusal wall and the
    # island/chain code-byte ratios.
    ("-fno-alt-island", "noisland",
     "the [ENG-ISL] ALTERNATION ISLAND denied (--list-axes `alt-island`, "
     "bit 23): every flat literal alternation is emitted as vm_alt's "
     "serial resume chain (one frame per untried branch) instead of a "
     "trie dispatch, so this artifact is the pre-[ENG-ISL] VM program "
     "built by the SAME compiler -- the island's BEFORE, answer-identical "
     "to its sibling modulo which budget binds (a budget-bound cell may "
     "differ in the island's favour only, pcrec I-43), and carrying the "
     "chain's frames and entry shape with it"),
    # [B39] (pin d34c9131, [FORM-CHAR] STEP 1, --list-axes `cls-fold` bit
    # 24). The FOURTH denial that
    # changes what the artifact CONTAINS and the second on the VM route:
    # denied, `vm_cls_shape` re-classifies every ASCII fold pair to BITMAP,
    # so every `(?i)` letter position reads its 32-byte
    # `<prefix>_class_bitmap<N>` again and the N tables RETURN -- the
    # artifact is the pre-[FORM-CHAR] VM program from the SAME compiler,
    # LARGER than its sibling by the tables and the test text. An artifact
    # with no fold pair is byte-identical under the flag (the flag is in
    # pcrec's strategy_denials mask: rx_info.flags identical too), which is
    # what makes the denied population a usable reference. Answer identity
    # is structural (tuning.md 2.22) and was swept 22,488/22,488 (I-49).
    # Chartering order puts the word AFTER `noisland`: [B39] came after
    # [B37], and an id in the store keeps its parts where they were.
    ("-fno-cls-fold", "noclsfold",
     "the [FORM-CHAR] ASCII-FOLD CLASS TEST denied (--list-axes `cls-fold`, "
     "bit 24): every two-member fold-pair class -- what `(?i)` makes of a "
     "letter -- reads its 32-byte bitmap again instead of `(byte | 0x20) == "
     "lower`, and the tables are emitted again, so this artifact is the "
     "pre-[FORM-CHAR] VM program built by the SAME compiler -- the fold's "
     "BEFORE, answer-identical to its sibling by construction (the fold "
     "compare and the bitmap read are the same predicate over the pair's "
     "two bytes), and byte-identical to it wherever no pool class is a "
     "fold pair"),
    # [B101] (pin 02902356, [OPT-REQBYTE], --list-axes `req-byte` bit 30;
    # inbox I-111's owed timing). The FIFTH content-changing denial and the
    # first on the pre-check rather than the machine: denied, no necessary
    # byte (and so no necessary run -- `-fno-req-byte` denies the run with
    # it) is analysed, so `req_byte`/`req_run`/`req_why` all read "none"
    # and no pre-check is emitted on either engine. [OPT-REQBYTE] landed in
    # pcrec's batch 1 (3aa13b6b, pin 8d716693), so every pin held since
    # carries it and no pin-vs-pin pair isolates it: this twin at ONE pin
    # is the only instrument. NOT a pure pre-check twin, MEASURED at
    # 02902356: where the default artifact's DFA prefilter is S1's
    # `run-pinned` form (built on the run), the denial also drops the
    # prefilter back to the pre-S1 form (github-pat run-pinned-bounded ->
    # offset-set-bounded, router-prefix-order run-pinned -> memchr) -- the
    # pair then measures the byte, the run AND S1's prefilter together.
    # AT 02902356 the bit was NOT in pcrec's strategy_denials mask
    # (`rx_info.flags` = 1073741824 under it, 0 without), so even an
    # artifact with no necessary byte differed from its sibling in that one
    # initializer constant (program_sha256 ignored it: the v2 normalization
    # drops the unread rx_info initializer). **[B104] (pin 751b9c6d, K68
    # FIXED)**: bit 30 now JOINS the mask (with bits 28/29), so
    # `rx_info.flags` reads IDENTICALLY (0) on `router-prefix-order` under
    # default and under `-fno-req-byte` -- MEASURED directly (`.flags = 0ULL`
    # both arms, both the `.c` grep and the field). The twin is now a pure
    # `.flags`-identical pair on every artifact with no necessary byte,
    # closing the one-constant residue this comment used to name.
    ("-fno-req-byte", "noreqbyte",
     "the [OPT-REQBYTE] NECESSARY-BYTE PRE-CHECK denied (--list-axes "
     "`req-byte`, bit 30): no byte every match must contain is analysed, "
     "so neither the one-memchr NOMATCH proof nor the necessary-RUN check "
     "built on it is emitted (req_byte/req_run/req_why all `none`), and "
     "where the default artifact's DFA prefilter is the run-pinned form "
     "that verifies the run, the prefilter falls back to the pre-S1 form "
     "as well -- the pre-check's BEFORE at the SAME pin, answer-identical "
     "to its sibling by contract (the pre-check only ever answers NOMATCH "
     "on a window no match can occupy)"),
    # [B108] (pin a32bc86e; --list-axes `req-run` bit 31; inbox I-113 §7.2's
    # L-sweep, which needs the PRE-CHECKS out of the way so a failing
    # subject reaches the VM's own P4 compare rather than being answered by
    # a memchr/memcmp pair before it). NARROWER than `-fno-req-byte`: the
    # necessary BYTE's own one-memchr proof still fires (req_byte can still
    # read a value); only the RUN's extra constant-length memcmp -- built
    # on the byte, [OPT-REQPOS] tier 2b -- is removed (req_run reads
    # `none`). Masked (PCREC_NO_REQ_RUN joins strategy_denials for the
    # mask's own reason, pcrec's own comment: "the run check answers
    # NOMATCH only where every attempt would have failed"), so an artifact
    # with no necessary run (81.4% of pcrec's own corpus, per their
    # comment) is `.flags`-identical to its sibling. The L-sweep's own
    # forced-VM configs combine this with `-fno-req-byte` (both denied
    # removes both pre-checks entirely, the sweep's own stated need) and,
    # on the second row, with `-fno-lit-run` as well.
    ("-fno-req-run", "noreqrun",
     "the [OPT-REQPOS] tier 2b NECESSARY-RUN check denied (--list-axes "
     "`req-run`, bit 31): the byte's own one-memchr proof still fires "
     "where a necessary byte exists, but the run's extra constant-length "
     "memcmp built on it is not emitted (req_run reads `none`) -- masked, "
     "so an artifact with no necessary run of two or more bytes is "
     "`.flags`-identical to its sibling; [B108]'s own reason to name it "
     "is the L-sweep (inbox I-113 §7.2), which denies this beside "
     "`-fno-req-byte` so a failing subject reaches the VM compare under "
     "test rather than a pre-check answering NOMATCH first"),
    # [B108] (pin a32bc86e; --list-axes `altcls-factor` bit 11; inbox
    # I-113 §7.1's 2x2). The axis has existed since [OPT-ALTCLS] (well
    # before this bench read any of its stamps, shim.c's own ALTCLS
    # paragraph); no pinned testee named it because nothing had asked for
    # its BEFORE until S2a's own factoring x lit-run interaction (a run's
    # length, and so whether P4 fires as one compare or several, depends
    # on whether stage 2 pulled a shared prefix OUT of the alternation
    # first). Denied, only stage 2 (the PREFIX-FACTORING pass, `RX_ALTCLS_
    # FACTORED` reads its own registry row 2, "denied") is skipped; stage
    # 1 (merging a maximal single-character run into one class,
    # `RX_ALTCLS_MERGES`) is unaffected -- the two stages are indepen-
    # dently denied by DESIGN (`-fno-altcls-merge` is a separate, unused-
    # here bit). Masked (bit 11 has been in strategy_denials since long
    # before this shim read either stamp), so a pattern with no factorable
    # run is `.flags`-identical to its sibling. Answer-identical by
    # construction: factoring only regroups an alternation's own branches
    # (docs/spec, pcrec I-39), so denying it changes which runs the VM
    # sees, never what a subject matches.
    ("-fno-altcls-factor", "noaltclsfactor",
     "the [OPT-ALTCLS] stage-2 PREFIX-FACTORING pass denied (--list-axes "
     "`altcls-factor`, bit 11): stage 1's single-character class merge is "
     "unaffected, but no shared-prefix run is pulled out of an "
     "alternation's branches first (RX_ALTCLS_FACTORED reads `denied`), "
     "so this artifact is the pre-factoring alternation lowering at the "
     "SAME pin -- [B108]'s reason to name it is reading factoring's "
     "interaction with S2a's literal-run compare (inbox I-113 §7.1's "
     "2x2), never a claim that factoring itself is new here; masked, "
     "answer-identical to its sibling by construction (factoring only "
     "regroups branches, pcrec I-39)"),
    # [B108] (pin a32bc86e, abi 41; [OPT-LITSCAN] S2a; --list-axes
    # `lit-run` bit 33; inbox I-113). THE SIXTH content-changing denial and
    # the third on the VM route: denied, a run of two or more consecutive
    # one-byte literals (and an alternation island's single-child trie
    # chain) is emitted as the PRE-abi-41 per-byte compare chain instead of
    # P4's one bounds check plus one constant-length memcmp
    # (`RX_VM_LIT_RUNS` reads 0, where the default sibling reads the
    # run's own count), so this artifact is the pre-S2a VM program built
    # by the SAME compiler -- S2a's BEFORE, and pcrec's own s2a_report.md
    # states the denied program is main's (pre-abi-41) byte for byte past
    # the one new stamp line, verified there by diff on three witnesses.
    # Masked (`PCREC_NO_LIT_RUN` joins strategy_denials at its own
    # introduction, pcrec's comment: "no answer moves ... masked so an
    # artifact with no run is byte-identical under the flag"), so a
    # pattern with no VM literal run of two-plus bytes is `.flags`-
    # identical to its sibling -- MEASURED here: this census's OLD-pin
    # column (`docs/dev/measurements/probe_b108_census.py`) is exactly
    # this denied program's v2 identity on every row.
    ("-fno-lit-run", "nolitrun",
     "the [OPT-LITSCAN] S2a VM LITERAL-RUN compare denied (--list-axes "
     "`lit-run`, bit 33): a run of two or more consecutive one-byte "
     "literals (and an island's single-child trie chain) is emitted as "
     "the pre-abi-41 per-byte compare chain instead of P4's one bounds "
     "check plus one constant-length memcmp (RX_VM_LIT_RUNS reads 0), so "
     "this artifact is the pre-S2a VM program built by the SAME compiler "
     "-- S2a's BEFORE, byte-identical to the same pattern's pre-abi-41 "
     "program past the one new stamp line (pcrec's own s2a_report.md), "
     "and masked so a run-free pattern is `.flags`-identical to its "
     "sibling"),
    # [B118] (pcrec fc719ca4, abi 45-46, [UCP] U2; --list-axes `ctx-node`
    # bit 35). Denied, a capture-free assertion-free single-character
    # lookaround is lowered as vm_alt's ordinary A_LOOK VM sub-match
    # instead of being folded into the DFA's context machinery, so the
    # EXISTING `RX_ENGINE` stamp moves (MEASURED: `(?<=a)x+` reads `dfa` by
    # default, `vm` denied) -- no stamp of its own. Masked
    # (`PCREC_NO_CTX_NODE` is in strategy_denials from its own
    # introduction, ucp_design.md §2.2: "the mask's own reason"), so a
    # pattern with no context-fold candidate is `.flags`-identical to its
    # sibling. Answer-identical by construction (ucp_design.md §2.3: the
    # same subjects accepted either way).
    ("-fno-ctx-node", "noctxnode",
     "the [UCP] U2 CONTEXT-NODE fold denied (--list-axes `ctx-node`, bit "
     "35): a capture-free, assertion-free single-character lookaround "
     "keeps its ordinary VM sub-match instead of folding into the DFA's "
     "context machinery, which MOVES THE EXISTING `RX_ENGINE` stamp "
     "(MEASURED `(?<=a)x+`: dfa -> vm) rather than a stamp of its own -- "
     "masked, answer-identical to its sibling by construction"),
    # [B118] (pcrec fc719ca4, abi 47, [CLS-TREE] S4; --list-axes `cls-kit`
    # bit 36). Denied, every wide-class matcher on the VM route reads its
    # byte alternation again instead of decoding one character and testing
    # it with the kit's function (`RX_VM_CLS_KIT` reads 0). ALSO denies
    # `cls-pack` below (one flag, two `--list-axes` rows -- pcrec's own
    # ruling, tuning.md 2.33/2.34). Masked (tuning.md: "masked from its
    # own introduction"), so a byte-mode or narrow-class pattern is
    # `.flags`-identical to its sibling; MEASURED on `\\p{L}+` (`-e utf8
    # --engine=vm`): kit 1 -> 0 and the artifact's emitted code crosses
    # the 500,000-byte cap (846,556 B, refused) -- the K55/K53-family
    # refusal retirement this axis itself reverses.
    ("-fno-cls-kit", "noclskit",
     "the [CLS-TREE] S4 WIDE-CLASS KIT denied (--list-axes `cls-kit`, "
     "bit 36; also denies `cls-pack`): every wide-class VM matcher reads "
     "its byte alternation again instead of the kit's decode-and-test "
     "form (RX_VM_CLS_KIT reads 0), so this artifact is the pre-S4 VM "
     "program built by the SAME compiler -- MEASURED on `\\p{L}+` (-e "
     "utf8 --engine=vm): the denied artifact's emitted code crosses the "
     "500,000-byte cap and REFUSES (846,556 B) where the default 38,915-"
     "byte one compiles -- masked, answer-identical to its sibling"),
    # [B118] (pcrec fc719ca4, abi 47, [OPT-CLSPACK], the SAME merge as
    # `-fno-cls-kit`; --list-axes `cls-pack` bit 38). Denied ALONE, only
    # the shared atom-table sharing (>=11 table-read classes, <=64 atoms)
    # is skipped -- each such class reads its own 32-byte bitmap again
    # (`RX_VM_CLS_ATOMS` reads 0), while a wide class still takes the kit
    # form if `-fno-cls-kit` is not ALSO given. Masked, answer-identical
    # by construction; MEASURED 12 -> 0 on an 11-bracket-class byte-mode
    # witness forced VM.
    ("-fno-cls-pack", "noclspack",
     "the [OPT-CLSPACK] shared ATOM-TABLE denied (--list-axes `cls-pack`, "
     "bit 38): a byte-class pool of 11 or more table-read classes reads "
     "its own 32-byte bitmap per class again instead of one shared "
     "256-byte table (RX_VM_CLS_ATOMS reads 0) -- masked, "
     "answer-identical to its sibling, MEASURED 12 -> 0 on a hand-built "
     "11-bracket-class witness"),
    # [B118] (pcrec fc719ca4, abi 48, [OPT-HYB-RESEED]; --list-axes
    # `hyb-reseed` bit 37 -- deliberately numbered BETWEEN the two
    # `cls-*` bits above, pcrec's own bit allocation). Denied, every VM
    # HYBRID's retry after a failed prefilter candidate reverts to the
    # pre-abi-48 fixed byte-for-byte behaviour (`RX_VM_RESEED` reads
    # `fixed`, the deny's own landing row, never a sixth mechanism).
    # Masked, answer-identical by construction (the row governs cost,
    # never which candidate is accepted); MEASURED on `(?<=a|\\xc3\\xa9)x`
    # under `-e utf8`'s default hybrid selection: `adaptive` -> `fixed`,
    # −530 B (the step/re-seed dispatch itself).
    ("-fno-hyb-reseed", "nohybreseed",
     "the [OPT-HYB-RESEED] ADAPTIVE RETRY denied (--list-axes "
     "`hyb-reseed`, bit 37): every VM hybrid's post-candidate-failure "
     "retry reverts to the pre-abi-48 fixed behaviour (RX_VM_RESEED "
     "reads `fixed`, its own landing row) -- masked, answer-identical to "
     "its sibling by construction, MEASURED `adaptive` -> `fixed` on "
     "`(?<=a|\\xc3\\xa9)x` under `-e utf8`'s default selection"),
    # [B122] (pcrec c4c70f2c, abi 56->57, [OPT-VEDGE]; --list-axes
    # `view-edge` bit 42). The view-tolerant half of the [OPT-5] scan
    # edge: denied, a counted chain that touches a position view (an END
    # `\z` view on a forward/anchored machine, or a chain whose head is
    # another state's view target) is refused an edge again, as before
    # abi 57. No stamp of its own -- the EXISTING `RX_DFA_SCAN_EDGE` (and
    # the `scan_edges` covariate) is its observable consequence (the
    # registry row's own words). Masked; answer-identical by construction.
    # pcrec K81 files the regression it carries.
    ("-fno-view-edge", "noviewedge",
     "the [OPT-VEDGE] VIEW-TOLERANT SCAN EDGE denied (--list-axes "
     "`view-edge`, bit 42): a counted chain touching a position view (the "
     "`(?:[a-z]{0,n})\\z` whole-subject form's END view) is refused an "
     "edge again and walks its table once per byte, so this artifact is "
     "the pre-abi-57 DFA built by the SAME compiler -- moves the existing "
     "RX_DFA_SCAN_EDGE / scan_edges, no stamp of its own; masked, "
     "answer-identical to its sibling by construction"),
    # [B122] (pcrec c4c70f2c, abi 57->58, [OPT-LITSCAN] S4 C1;
    # --list-axes `run-overlap` bit 43). Denied, every exact literal-run
    # compare is the constant-length memcmp again (`RX_RUN_WORDS` reads
    # 0): pcrec's own landing note says the denied artifact is the abi-55
    # program "apart from those two" (the abi digits and the RUN_WORDS
    # line). Masked; answer-identical by construction.
    ("-fno-run-overlap", "norunoverlap",
     "the [OPT-LITSCAN] S4 C1 OVERLAPPING-WORD RUN COMPARE denied "
     "(--list-axes `run-overlap`, bit 43): an exact literal run of length "
     "3, 5-7 or 9-15 is compared by the constant-length memcmp again "
     "instead of two overlapping natural-width word loads (RX_RUN_WORDS "
     "reads 0), on both engines -- S4 C1's BEFORE at the SAME pin; "
     "masked, answer-identical to its sibling by construction"),
    # [B122] (pcrec c4c70f2c, abi 58->59, [OPT-LITSCAN] S4 C3;
    # --list-axes `req-run-fold` bit 44). A FACT-LEVEL deny: the necessary
    # run's walk takes single bytes only, as before abi 59, so no masked
    # (caseless) position joins a run and `RX_REQ_RUN` loses its `/mask`
    # suffix (or reads `none`) -- pcrec: "restores the abi-58 program apart
    # from those digits". Masked; answer-identical by construction (the
    # pre-check only answers NOMATCH where no match can be). pcrec K82
    # files the regressions it carries (the fix is in flight at abi 60).
    ("-fno-req-run-fold", "noreqrunfold",
     "the [OPT-LITSCAN] S4 C3 CASELESS NECESSARY RUN denied (--list-axes "
     "`req-run-fold`, bit 44): the necessary-run analysis admits single "
     "exact bytes only, so no two-member cube (a caseless letter) joins "
     "a run and RX_REQ_RUN carries no `/mask` suffix -- the abi-58 "
     "program at the SAME pin; masked, answer-identical to its sibling "
     "by construction"),
    # [B124] (pin 60366d747, abi 59 -> 65): three more, appended in abi
    # order so no existing id's parts move. `-fno-req-set-lead` (abi 60,
    # [K82] (A), --list-axes `req-admit` row `set-leads`, bit 45) moves NO
    # stamp -- a `set-leads` artifact reads `req_why "emitted"` either way
    # (match_api.md 6.3: "the stamp says whether, not in which shape"), so
    # its control is program identity, not a value. `-fno-req-handoff`
    # (abi 61, `req-use` row `handoff`, bit 46) moves RX_REQ_HANDOFF to
    # "none". `-fno-start-set` (abi 62/64, the `prefilter` axis's three
    # [START-SET] rows, bit 47) denies BOTH hats: RX_VM_START_SCAN
    # `first-class` -> "none" on a VM artifact, RX_DFA_PREFILTER
    # `first-*-bounded` -> the plain bounded skip on a seeded DFA. All
    # three masked out of rx_info.flags.
    ("-fno-req-set-lead", "noreqsetlead",
     "the [K82] (A) RARER-SET-BYTE LEAD denied (--list-axes `req-admit` "
     "row `set-leads`, bit 45): an emitted run pre-check is never led by "
     "the necessary set's rarer one-byte check, so this artifact is the "
     "abi-59 admission at the SAME pin -- no stamp moves (`req_why` reads "
     "`emitted` either way); masked, answer-identical by construction"),
    ("-fno-req-handoff", "noreqhandoff",
     "the [K82] (B) RUN-PRE-CHECK HANDOFF denied (--list-axes `req-use` "
     "row `handoff`, bit 46): the search body's scan starts at startpos "
     "again rather than K bytes before the pre-check's first window hit "
     "(RX_REQ_HANDOFF reads `none`) -- the abi-60 program at the SAME "
     "pin; masked, answer- and give-up-identical by construction"),
    ("-fno-start-set", "nostartset",
     "the [START-SET] HATS denied (--list-axes `prefilter` rows "
     "`first-class` / `first-memchr-bounded` / `first-class-bounded`, bit "
     "47): a VM attempt loop attempts at every position again "
     "(RX_VM_START_SCAN `none`) and a seeded DFA's bounded skip tests the "
     "start state's escape set again instead of the start set "
     "(RX_DFA_PREFILTER back to its pre-abi-64 value) -- the abi-61 "
     "program at the SAME pin; masked, answer-identical by construction "
     "(a give-up the skipped VM attempts would have hit may become the "
     "denied arm's answer, never the reverse: match_api.md 3.1)"),
    # [B126] (pin 255bcdd8, abi 66, [ART-POSS-ARMS]): two more, appended
    # in abi order. `-fno-poss-ctx-follow` (--list-axes `poss-ctx-follow`,
    # bit 50) denies arm A (a context gate in a quantifier's follow valued
    # by what it can admit next) and is ENGINE-SELECTING: a possessive
    # suffix the arm would discharge stays, so `(?:a\\.)++\\B` moves
    # `RX_ENGINE` dfa -> vm under `auto`. `-fno-poss-bref-first`
    # (`poss-bref-first`, bit 51) denies arm B (a backreference's first
    # character read from its groups). Both clear their `RX_VM_POSS_ARMS`
    # bit; both are masked-in `rx_info.flags` strategy denials like the
    # axes above (answer-identical; the denied compile is the abi-65
    # program's executed code, MEASURED by `.text` identity in
    # check_b126_stamps). NO pinned testee: see testees/pcrec/CLAUDE.md
    # "Re-pin at 255bcdd8".
    ("-fno-poss-ctx-follow", "nopossctxfollow",
     "the [ART-POSS-ARMS] CONTEXT-GATE ARM denied (--list-axes "
     "`poss-ctx-follow`, bit 50): a `\\b`/`\\B`/one-character lookaround in "
     "a quantifier's follow widens the follow to every byte again, so a "
     "loop the arm would possessify backtracks (RX_VM_POSS_ARMS loses "
     "0x1/0x2) and a possessive suffix it would discharge stays -- "
     "ENGINE-SELECTING, RX_ENGINE can move dfa -> vm; the abi-65 "
     "program's executed code at the SAME pin; answer-identical"),
    ("-fno-poss-bref-first", "nopossbreffirst",
     "the [ART-POSS-ARMS] BACKREFERENCE-FIRST ARM denied (--list-axes "
     "`poss-bref-first`, bit 51): a backreference's first character is "
     "every byte, nullable, again, so the loop in front of it backtracks "
     "(RX_VM_POSS_ARMS loses 0x4) -- the abi-65 program's executed code at "
     "the SAME pin; answer-identical"),
    # [B135] (pin 7388f1c0, abi 73, [OPT-REVEND] L2): the `locate` axis's
    # order-1 row, bit 52. ENGINE-ROUTE-NEUTRAL but it changes WHAT THE
    # ARTIFACT CONTAINS (the rev-end walk and its missing forward machine
    # vs the forward scan + reverse pass): denied, an end-pinned body reads
    # RX_DFA_SCAN `unanchored` again, so a `-fno-rev-end` build at abi 73 is
    # the abi-72 search path from the SAME compiler -- the AFTER's own
    # same-pin deny control. NO pinned testee (the window measures the two
    # PINS; see testees/pcrec/CLAUDE.md "Re-pin at 7388f1c0").
    ("-fno-rev-end", "norevend",
     "the [OPT-REVEND] REVERSE-FROM-END LOCATE denied (--list-axes "
     "`locate`, bit 52): an end-pinned body keeps the forward scan from "
     "search_from plus the reverse pass (RX_DFA_SCAN `unanchored`, its "
     "prefilter and forward machine back) instead of reading the tail from "
     "the end -- the abi-72 search path at the SAME pin; "
     "answer-identical"),
    # [B135] (d) (pin b8337c33, abi 74, [START-LANDING]): the two new
    # `search-start` rows' denials, bits 53/54. Each removes ITS row and the
    # RECOVER walk falls to the next (pinned, end-minus-width, landing,
    # reverse-pass); on an artifact where BOTH rows apply only the PRODUCT of
    # the two reaches `reverse-pass`, and from a `pinned` artifact with W = 0
    # all three (-fno-start-pinned too). Answer-identical; the reverse machine
    # these two rows drop is why a denied artifact is larger. NO pinned
    # testee (the window measures the PINS, 7388f1c0 being state 3's BEFORE).
    ("-fno-start-width", "nostartwidth",
     "the [START-LANDING] END-MINUS-WIDTH row denied (--list-axes "
     "`search-start`, bit 53): a match of one fixed byte width W no longer "
     "recovers its start as the verified end minus W; the walk falls to "
     "`landing`, else to the reverse pass (RX_DFA_START `reverse-pass` "
     "again, the reverse machine back); answer-identical"),
    ("-fno-start-landing", "nostartlanding",
     "the [START-LANDING] LANDING row denied (--list-axes `search-start`, "
     "bit 54): the start is no longer read off where the forward scan's "
     "candidate skip last landed; the walk falls to the reverse pass "
     "(RX_DFA_START `reverse-pass` again, the reverse machine back) unless "
     "`end-minus-width` still applies; answer-identical"),
    # [B142] (pin 9ae59f5d4, abi 78, [OPT-REVEND] B3): the `rev-end-form`
    # axis's deny, bit 56. It moves NO stamp (the form row is internal;
    # --emit-ir / --emit-facts list it): a denied end-pinned artifact keeps
    # the two-seed rev-end walk WITH its tie code where a match can end by
    # consuming the final newline -- the abi-77 program at the SAME pin
    # (v3 identity, check_b142_stamps). NO pinned testee: the abi-78 AFTER is
    # measured against 6b2dbd3e, and the same-pin twin is a candidate if the
    # window finds a tail-family mover.
    ("-fno-rev-end-onewalk", "norevendonewalk",
     "the [OPT-REVEND] B3 ONE-WALK END MARK denied (--list-axes "
     "`rev-end-form`, bit 56): a rev-end artifact keeps the two-seed walk "
     "(n, and n-1 before a final newline) with the tie code instead of the "
     "one-seed / tagged lowering -- the abi-77 search path at the SAME pin; "
     "answer-identical"),
    # [B152] (pin d6c5e71a5, abi 95, [LANDWALK] stage 1): the `locate` axis's
    # order-3 row's deny, bit 57. Denied, the artifact keeps NEXT's
    # forward-then-reverse search (`dfa_scan` reads `unanchored`) instead of
    # walking the reverse machine of P.L back from each landmark hit. NO
    # pinned testee (I-179 asks for none); a DENY_CONTROLS row in selfcheck.
    ("-fno-landmark-walk", "nolandmarkwalk",
     "the [LANDWALK] LANDMARK WALK denied (--list-axes `locate`, bit 57): "
     "the search steps the forward machine over every byte (`unanchored`) "
     "instead of finding each rare landmark L and walking the reverse "
     "machine of P.L back from it -- answer-identical"),
    # [B154] (pin 6a59f8296, U3 steps 1-2, pcrec checkers.md): the
    # `ctx-node` axis's order-2 row `product`, bit 58. [B159] (pin 9d90cb691,
    # U3 step 4): the lookaround DFA is the DEFAULT, and this is the PUBLIC
    # DENY that restores the pre-flip default program (a lookaround the
    # one-character context node does not take stays a VM sub-match). At
    # 6a59f8296/8ebbb8813 it was ONLY meaningful under the test lever
    # `--harness=product` (inert under default `pcrec`). Pinned testees:
    # `pcrec-auto-nolookdfa` / `-utf8` ([B159]).
    ("-fno-long-lookaround-dfa", "nolonglookarounddfa",
     "the [CHECKERS] U3 LOOKAROUND DFA denied (--list-axes `ctx-node` "
     "`product`, bit 58): a lookaround the one-character context node does "
     "not take stays a VM sub-match (the PRE-FLIP default, [B159]) instead "
     "of a checker product in the DFA (the default since U3 step 4) -- "
     "answer-identical"),
)


def effective_denies(flags):
    """-> (config_extra_or_None, [(flag, word)]) for the generation axes a
    config's EFFECTIVE flag list DENIES ([B32]).

    Read off `flags` rather than from a config key of its own: the flag is
    a bare pcrec option with no value, so spelling it in `flags` already
    puts it on the argv, in `build_flags` and in `runtime_options`, and a
    key beside it would be a second truth to keep in step. A denial is an
    IDENTITY claim all the same -- a denied artifact is a DIFFERENT machine
    from its sibling, not the same machine measured twice -- so the word
    joins `config_extra` and the derived testee_id says which."""
    parts = [(f, word) for f, word, _why in DENY_FLAGS if f in flags]
    return ("-".join(w for _f, w in parts) if parts else None), parts


# ---------------------------------------------------------------------------
# THE ENGINE-ENCODING AXIS -- `-e utf8` ([B77] U2; docs/design/
# utf8_set_v1.md 7.1/7.2, F-C1, a MUST per inbox I-94).
#
# pcrec's `-e ENCODING` / `--encoding=ENCODING` ("subject encoding for THIS
# pattern: byte (default) or utf8, both compile", the pin's own --help) is
# spelled in the config's own `flags` list -- the ONE list that feeds
# pcrec's argv, `build_flags` and `runtime_options` -- and NOT in a hidden
# protocol token (the `-fcomments` shape, deliberately invisible in the
# testee_id): two records differing only in encoding are TWO testees. But
# being in `flags` is necessary, not sufficient: the testee_id is derived
# from `config_extra` whole (record_schema.md 6.4, X5), and until this axis
# no part of `compose_config_extra` scanned `flags` for an encoding --
# `DENY_FLAGS` and `CAP_KEYS` are closed tuples that do not know `-e` --
# so `pcrec-auto-utf8` and `pcrec-auto` would have derived the SAME id and
# silently collided in the store. This function is that recognition, in
# the shape of `effective_denies`/`effective_caps`; its token is
# `compose_config_extra`'s FIFTH part (chartering order: after [B35]).
#
# ABSENT, or an explicit `byte` (pcrec's own default, the same artifact),
# is today's behaviour byte for byte: no token, the same derived id
# (`check_encoding_axis` arm 1, against a frozen table of every
# pre-existing config's id shape AND every committed record). `utf8` joins
# `config_extra` as `utf8`. Any other value, or two spellings that
# DISAGREE, is refused BY NAME at config-read time -- an id that names an
# encoding the compile did not run under is worse than no record.
#
#: pcrec's encodings (the pin's --help), -> the config_extra token.
ENCODING_TOKENS = {"byte": None, "utf8": "utf8"}


def effective_encoding(testee_id, flags):
    """-> (encoding, config_extra_or_None) for the encoding a config's
    EFFECTIVE flag list selects ([B77] U2). Recognises `-e X`,
    `--encoding=X` and `--encoding X`; ("byte", None) when none is present.
    `flags` is the effective list, so a `$PCREC_LOCAL_FLAGS="-e utf8"`
    reaches the derived id down the same path a config's own flag does."""
    seen = []
    i, n = 0, len(flags)
    while i < n:
        f = flags[i]
        if f in ("-e", "--encoding"):
            if i + 1 >= n:
                raise _ad.AdapterError(
                    "%s: %s is the last flag -- pcrec's %s takes an "
                    "encoding (%s)" % (testee_id, f, f,
                                       ", ".join(ENCODING_TOKENS)))
            seen.append((f, flags[i + 1]))
            i += 2
            continue
        if f.startswith("--encoding="):
            seen.append((f, f.split("=", 1)[1]))
        i += 1
    for spelled, value in seen:
        if value not in ENCODING_TOKENS:
            raise _ad.AdapterError(
                "%s: %s %r is not an encoding pcrec takes at this pin (%s; "
                "utf8_set_v1.md 7.2)" % (testee_id, spelled, value,
                                         ", ".join(ENCODING_TOKENS)))
    values = {v for _s, v in seen}
    if len(values) > 1:
        raise _ad.AdapterError(
            "%s: the effective flags select more than one encoding (%s). The "
            "encoding is an IDENTITY -- it names the artifact in the derived "
            "testee_id -- so the spellings may repeat but never disagree."
            % (testee_id, ", ".join("%s %s" % sv for sv in seen)))
    enc = values.pop() if values else "byte"
    return enc, ENCODING_TOKENS[enc]


# ---------------------------------------------------------------------------
# [B115] THE SPEED-VS-SIZE DIAL AND THE FINDINGS ANALYSIS -- `--tune=` /
# `--analysis` (pcrec docs/spec/tuning.md 5, docs/spec/findings.md 6-7;
# inbox I-118, outbox O-72 Q3). ORACLE-BEST sweeps `--tune=`; DECLARED and
# PROFILED both name `--analysis`. Neither had a config_extra token before
# this: `pcrec-local`'s derived id is built ONLY from the flags
# `effective_caps`/`effective_denies`/`effective_encoding` already know
# about, so a `$PCREC_LOCAL_FLAGS="--tune=1"` sweep arm and a
# `--tune=-1` one would derive the SAME testee_id and collide in the
# scratch store -- exactly the gap O-72 Q3 named. Both axes are read off
# the EFFECTIVE flags, the same shape as `effective_encoding`, so they
# reach every testee (`pcrec-local` included) down one code path; no
# pinned `configs.toml` row declares either today, so ABSENT is every
# existing testee_id byte for byte.
#
# `--tune` is recognised in `--tune=X` form ONLY: pcrec refuses the space
# form outright at this pin ("--tune takes its value with '='", checked
# live against build/pcrec-f7f5a143), so a space-form spelling is left for
# pcrec's own refusal rather than silently accepted here and then refused
# one process later with a confusing testee_id already computed. `X` is
# either a signed digit (`-2`..`2`) or one of the five aliases pcrec's own
# --help documents (`min-size`/`size`/`balanced`/`speed`/`max-speed`);
# both spellings of one position normalise to the SAME slug so they can
# never collide.
TUNE_ALIASES = {
    "-2": -2, "-1": -1, "0": 0, "1": 1, "2": 2,
    "min-size": -2, "size": -1, "balanced": 0, "speed": 1, "max-speed": 2,
}
#: signed int -> the token's BODY (a leading `-` is not a legal slug byte,
#: $defs/slug is `[a-z0-9-]`, so a negative position spells `m<n>`).
TUNE_SLUG = {-2: "m2", -1: "m1", 0: "0", 1: "1", 2: "2"}


def effective_tune(testee_id, flags):
    """-> config_extra_or_None for the --tune= dial an EFFECTIVE flag list
    selects ([B115]). ABSENT -> None (today's behaviour byte for byte).
    PRESENT -> "tune-<m2|m1|0|1|2>", an IDENTITY claim exactly like
    `effective_encoding`'s token: a config or a `$PCREC_LOCAL_FLAGS` naming
    an unrecognised position, or two that disagree, is refused BY NAME
    before anything is measured."""
    seen = [f.split("=", 1)[1] for f in flags if f.startswith("--tune=")]
    if not seen:
        return None
    for v in seen:
        if v not in TUNE_ALIASES:
            raise _ad.AdapterError(
                "%s: --tune=%r is not a dial position this adapter knows "
                "(%s; docs/spec/tuning.md 5). The value is part of the "
                "derived testee_id, so it is a closed set on purpose."
                % (testee_id, v, ", ".join(sorted(TUNE_ALIASES))))
    values = {TUNE_ALIASES[v] for v in seen}
    if len(values) > 1:
        raise _ad.AdapterError(
            "%s: the effective flags select more than one --tune position "
            "(%s). The dial is an IDENTITY -- it names the artifact in the "
            "derived testee_id -- so repeated spellings may agree but "
            "never disagree." % (testee_id, ", ".join(seen)))
    return "tune-" + TUNE_SLUG[values.pop()]


#: pcrec's OWN analysis-name grammar allows `_` (docs/spec/findings.md 7:
#: "Names are lowercase ([a-z][a-z0-9_-]*)"), but this project's testee_id
#: SLUG charset is `[a-z0-9-]` (record_schema.md 6.4 `$defs/slug`, no `_`
#: anywhere) -- an underscore bundle name would be a LEGAL pcrec analysis
#: that gives an ILLEGAL derived testee_id, refused far from here (at
#: `derive_testee_id`, or worse, only by the schema validator on write,
#: long after the compile already ran). So this regex is DELIBERATELY
#: NARROWER than pcrec's own grammar -- the intersection of the two --
#: and the refusal below names the slug charset as the reason, not
#: pcrec's grammar (which this name WOULD satisfy).
ANALYSIS_NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")


def effective_analysis(testee_id, flags):
    """-> config_extra_or_None for the --analysis NAME an EFFECTIVE flag
    list names ([B115]). Recognises both `--analysis NAME` and
    `--analysis=NAME` (both accepted at this pin -- pcrec's `--analysis` is
    not `--tune`'s exception). The NAME is checked against pcrec's own
    grammar only, never against a fixed list: a caller-authored bundle
    reached through `-I DIR` (itself NOT part of the id -- it names a
    directory, not an identity, docs/spec/findings.md 6) can carry any
    legal name, so there is no closed set to check against the way
    TUNE_ALIASES's five positions have. ABSENT -> None."""
    seen, i, n = [], 0, len(flags)
    while i < n:
        f = flags[i]
        if f == "--analysis":
            if i + 1 >= n:
                raise _ad.AdapterError(
                    "%s: --analysis is the last flag -- pcrec's --analysis "
                    "takes a bundle NAME" % testee_id)
            seen.append(flags[i + 1])
            i += 2
            continue
        if f.startswith("--analysis="):
            seen.append(f.split("=", 1)[1])
        i += 1
    if not seen:
        return None
    for v in seen:
        if not ANALYSIS_NAME_RE.match(v):
            reason = ("the testee_id slug charset [a-z0-9-] admits no "
                     "underscore (record_schema.md 6.4 $defs/slug), though "
                     "pcrec's own analysis-name grammar would accept it "
                     "(docs/spec/findings.md 7)"
                     if re.match(r"^[a-z][a-z0-9_-]*$", v) else
                     "not a legal analysis name ([a-z][a-z0-9-]*, the "
                     "intersection of pcrec's own grammar and the slug "
                     "charset, docs/spec/findings.md 7)")
            raise _ad.AdapterError(
                "%s: --analysis %r is not usable here: %s. The value is "
                "part of the derived testee_id, so it must be a legal name "
                "before anything is measured." % (testee_id, v, reason))
    values = set(seen)
    if len(values) > 1:
        raise _ad.AdapterError(
            "%s: the effective flags name more than one --analysis bundle "
            "(%s). The bundle is an IDENTITY -- it names the artifact in "
            "the derived testee_id -- so repeated spellings may agree but "
            "never disagree." % (testee_id, ", ".join(seen)))
    return "an-" + values.pop()


# ---------------------------------------------------------------------------
# [B160] THE COMMITTED ANALYSIS-TABLE AXIS -- a per-config `analysis = "NAME"`
# (inbox I-192, [UTF8-RATE]; pcrec docs/dev/lanes/u8bench_report.md).
#
# pcrec's `--analysis NAME` ([B115]) already enters the testee_id as
# `an-NAME` (`effective_analysis`) when a config spells the flag. What it
# cannot do is NAME WHERE THE BUNDLE LIVES: `-I DIR` is not an identity
# (findings.md 6), and a path in `cfg["flags"]` would leak this checkout's
# location into `build_flags`. So the axis is a config KEY:
#
#   analysis = "u8g2s30"     OPTIONAL, `-e utf8` configs ONLY.
#
# PRESENT: `--analysis NAME` is appended to the effective flags (so the id's
# `an-NAME` token, `build_flags` and the stamp all follow the ONE existing
# path) and `-I <testees/pcrec/analyses>` rides as a FIXED PROTOCOL TOKEN on
# the phase-1 exec (the `-fcomments` shape: never in `cfg["flags"]`). The
# tables are read from the COMMITTED COPY in testees/pcrec/analyses/
# (MANIFEST.tsv: sha256 of each file, the stamp digest, the pcrec source path
# and commit), verified byte-exact before every use -- never from ~/pcrec.
# ABSENT: today's behaviour byte for byte. On a `-e byte` config the key is
# REFUSED BY NAME (pcrec itself would read the default there, so a record
# would carry a table name that did nothing).
ANALYSES_DIR = os.path.join(HERE, "analyses")


def analyses_manifest(path=None):
    """-> {name: {sha256, bytes, stamp_digest, source, source_commit}}."""
    path = path or os.path.join(ANALYSES_DIR, "MANIFEST.tsv")
    rows = {}
    with open(path, "r", encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            if line.strip():
                r = dict(zip(head, line.rstrip("\n").split("\t")))
                rows[r["name"]] = r
    return rows


def verify_analysis(testee_id, name, directory=None):
    """The committed table `name` is in the manifest and its file's sha256
    and size match it; -> the manifest row. Refuses BY NAME otherwise."""
    import hashlib
    directory = directory or ANALYSES_DIR
    man = analyses_manifest(os.path.join(directory, "MANIFEST.tsv"))
    row = man.get(name)
    if row is None:
        raise _ad.AdapterError(
            "%s: analysis %r is not a committed table (testees/pcrec/"
            "analyses/MANIFEST.tsv names: %s)"
            % (testee_id, name, ", ".join(sorted(man))))
    p = os.path.join(directory, name + ".rxt")
    try:
        with open(p, "rb") as f:
            data = f.read()
    except OSError as e:
        raise _ad.AdapterError("%s: committed table %s unreadable: %s"
                               % (testee_id, p, e))
    if hashlib.sha256(data).hexdigest() != row["sha256"] \
            or len(data) != int(row["bytes"]):
        raise _ad.AdapterError(
            "%s: committed table %s does not match MANIFEST.tsv's sha256 "
            "(the copy was edited; re-copy from pcrec %s)"
            % (testee_id, p, row["source_commit"]))
    return row


def analysis_dir_args(cfg):
    """The fixed protocol token `-I <committed dir>` for a config that
    declares `analysis` ([B160]); [] otherwise (argv byte for byte)."""
    return ["-I", ANALYSES_DIR] if cfg.get("analysis_table") else []


def config_analysis(testee_id, cfg, flags):
    """-> (flags_with_analysis, name_or_None) for a config's `analysis` key
    ([B160]). Refused BY NAME: a non-utf8 config, a config that ALSO spells
    `--analysis`/`-I` itself, a name outside the committed manifest."""
    name = cfg.get("analysis")
    if not name:
        return flags, None
    if not isinstance(name, str) or not ANALYSIS_NAME_RE.match(name):
        raise _ad.AdapterError("%s: analysis = %r is not a legal bundle name"
                               % (testee_id, name))
    if effective_encoding(testee_id, flags)[0] != "utf8":
        raise _ad.AdapterError(
            "%s: analysis = %r on a `-e byte` config -- REFUSED: pcrec reads "
            "its default table for a byte compile of any bundle name, so "
            "the record would name a table that did nothing ([B160], "
            "inbox I-192)" % (testee_id, name))
    for f in flags:
        if f in ("--analysis", "-I", "--lib-path") or \
                f.startswith(("--analysis=", "--lib-path=")):
            raise _ad.AdapterError(
                "%s: analysis = %r AND a flag %r -- one spelling only"
                % (testee_id, name, f))
    verify_analysis(testee_id, name)
    return list(flags) + ["--analysis", name], name


# ---------------------------------------------------------------------------
# THE COMPILER-BINARY AXIS -- `compiler` ([B154], inbox I-181; pcrec
# docs/design/checkers.md "U3: the default flip", "The bench: the mover
# cells, the twin, the verdict rule").
#
#   compiler = "pcrec-harness"    OPTIONAL, per config.
#
# pcrec's `make all` builds, beside `pcrec`, a TEST binary `pcrec-harness`
# that accepts every `pcrec` option plus internal `--harness=WORD` levers
# (U3's `--harness=product`: a lookaround the context node does not take
# goes to the DFA as a checker product -- the default flip's MOVED arm, a
# test lever until U3 step 4, RETIRED at 9d90cb691 -- see
# HARNESS_LEVER_PINS). The key names WHICH binary of the pin build
# compiles the pattern; ABSENT is `pcrec`, byte for byte as before (no
# token, no build_flags clause, the same derived testee_id -- the frozen-id
# arms prove it). PRESENT is an identity claim: the token joins the
# derived testee_id LAST (append-only, `compose_config_extra`'s chartering
# order), spelled `harness-<WORD>` from the config's ONE `--harness=WORD`
# flag. The two halves are tied: a `--harness=` flag without the key, or
# the key without exactly one `--harness=` flag, is refused BY NAME before
# anything is measured -- `pcrec` itself refuses an unknown option, and a
# harness binary with no lever is the default compiler under a misleading
# name.
COMPILER_BINARIES = ("pcrec", "pcrec-harness")

#: [B159] the pins whose build has the `--harness=product` lever. U3 step 4
#: (9d90cb691) RETIRED it: `pcrec`/`pcrec-harness` both refuse
#: `--harness=product` there as an unknown option (measured 2026-12-14). A
#: config naming `compiler = "pcrec-harness"` is refused BY NAME, before any
#: compile, at a pin outside its `lever_pins` (default: this set).
HARNESS_LEVER_PINS = ("6a59f8296", "8ebbb8813")


def effective_compiler(testee_id, cfg, flags):
    """-> (binary_name, config_extra_or_None) for a config ([B154])."""
    name = cfg.get("compiler") or "pcrec"
    if name not in COMPILER_BINARIES:
        raise _ad.AdapterError(
            "%s: compiler = %r is not one of %s" % (testee_id, name,
                                                     ", ".join(COMPILER_BINARIES)))
    levers = [f.split("=", 1)[1] for f in flags if f.startswith("--harness=")]
    if any(f == "--harness" for f in flags):
        raise _ad.AdapterError(
            "%s: spell the lever `--harness=WORD` (one token): the word is "
            "part of the derived testee_id" % testee_id)
    if name == "pcrec":
        if levers:
            raise _ad.AdapterError(
                "%s: flags carry %s but the config names no `compiler = "
                "\"pcrec-harness\"`: the `--harness=` levers exist only in "
                "the pin build's pcrec-harness binary"
                % (testee_id, ", ".join("--harness=" + l for l in levers)))
        return name, None
    if len(levers) != 1 or not ANALYSIS_NAME_RE.match(levers[0]):
        raise _ad.AdapterError(
            "%s: compiler = \"pcrec-harness\" needs exactly ONE `--harness=WORD` "
            "flag with WORD in [a-z][a-z0-9-]* (it is the testee_id token); "
            "got %r" % (testee_id, levers))
    return name, "harness-" + levers[0]


def cap_values(cfg):
    """-> [(flag, limit_name, value)] for the caps an EFFECTIVE config
    raises, in CAP_KEYS order; empty where it raises neither. Read back off
    the effective `flags`, which is where `config()` put them, so a
    declared key and a `$PCREC_LOCAL_FLAGS` raise read the same."""
    out = []
    for _key, flag, limit_name, _word in CAP_KEYS:
        for f in cfg.get("flags", []):
            if f.startswith(flag + "="):
                out.append((flag, limit_name, int(f.split("=", 1)[1])))
                break
    return out


# ---------------------------------------------------------------------------
# THE COMPILEE-FLAGS AXIS -- `cflags` ([B35]; pcrec inbox I-39 (v)).
#
# I-39 (v)'s layout probe for the disputed `floor` / match / `auto` cell:
# gcc read 503.3 ns on THIS bench and 307 ns in pcrec's own hand harness on
# BYTE-IDENTICAL artifacts; clang matched to within 1.4 %. A 48-instruction
# loop straddling a 64-byte cache line can cost exactly that ratio, and
# `-falign-functions=64` is the probe: it moves nothing pcrec emits, only
# where the COMPILER lands the function.
#
#   cflags = ["-falign-functions=64", ...]   OPTIONAL, per config, a LIST
#
# These are OUR OWN phase-2 flags -- the `$CC -O2 -fPIC -shared shim.c`
# compile that turns the artifact + shim into a `.so` (`_compile_one`) --
# appended AFTER the fixed `-O2 -fPIC -shared` set and BEFORE `-o`. They
# are NEVER passed to pcrec: pcrec's own `flags` (its argv, `--features
# all` and friends -- what `cc`, the emitted-size caps and the [B32] deny
# axis all ride on) is a different list entirely, and a config may carry
# this axis and any of those independently. THE DRIVER DOES NOT MOVE:
# `build_driver()` still builds `driver.c` from `$CC` alone with no extra
# flags, so a `cflags` testee differs from its plain sibling in exactly
# ONE variable -- the artifact+shim compile -- the same one-variable shape
# `cc` ([B24]) already has for the compiler choice itself.
#
# ABSENT means today's behaviour byte for byte: no extra token on the REAL
# argv, no clause in `build_flags`, no `config_extra`, the same derived
# `testee_id` (frozen-renderer proof, `check_cflags_axis` arm 1, against a
# COMMITTED production record). PRESENT is an IDENTITY CLAIM: the flags
# join `build_flags` verbatim (named, not just appended -- a reader must
# not have to diff two build_flags strings to see WHAT changed) and a
# deterministic slug token joins `config_extra` LAST -- after `cc`, the
# emitted-size caps and the [B32] denials, `compose_config_extra`'s own
# chartering-order rule -- so a `cflags` testee can never collide in the
# store with its plain sibling.
#
# THE TOKEN RULE (`cflags_token`, one flag's slug BODY): strip leading
# dashes, then a leading bare `f` immediately followed by a letter (GCC/
# clang's `-f<name>` convention -- the same family the [B32] deny words
# already strip: `-fno-scan-edge` -> `noedge`), replace every run of
# characters outside `[a-z0-9]` with `-`, and trim. `-falign-functions=64`
# -> `align-functions-64`. `effective_cflags` prefixes the JOINED bodies
# with `cf-` once -- a COMPILEE-FLAGS token, distinct from `cc-` ([B24]'s
# compiler choice) and the bare [B32] deny words -- so several flags in
# one config still slug to one legal `$defs/slug` token
# (`[a-z0-9]([a-z0-9-]*[a-z0-9])?`).
#
# `pcrec-local` derives this axis from a CONFIG KEY ONLY, never from an
# environment variable: `$PCREC_LOCAL_FLAGS` is pcrec's OWN argv (what
# `engine_mode`/`captures`/the caps/the denials all read), not the
# compilee toolchain's, so there is no local equivalent to widen. A
# provided binary compiles under whatever `cflags` its OWN config entry
# (if any) declares, exactly like every other testee -- `pcrec-local`'s
# entry in configs.toml declares none, so it is unaffected by this axis
# by construction, the same way it is unaffected by `cc`.
def cflags_token(flag):
    """One flag's slug BODY (no `cf-` prefix): see the axis comment above.
    Raises if the flag has no alphanumeric content left to slug (e.g. a
    bare `-`), which would otherwise silently collapse two different
    flags to the same empty body."""
    s = flag.lstrip("-")
    if len(s) > 1 and s[0] == "f" and s[1].isalpha():
        s = s[1:]
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    if not s:
        raise _ad.AdapterError(
            "%r has no alphanumeric content to slug into config_extra "
            "(testees/pcrec/configs.toml `cflags`)" % flag)
    return s


def effective_cflags(testee_id, cfg):
    """-> (flags_list, config_extra_or_None) for one testee's COMPILEE
    FLAGS axis ([B35]).

    ABSENT/empty `cflags` -> ([], None): today's behaviour byte for byte.
    PRESENT -> (the list VERBATIM -- these ride on OUR phase-2 argv
    unchanged, never pcrec's -- its slug token), after checking every
    entry is a non-empty flag string starting with `-`: a bare positional
    argument on this argv would be silently taken by gcc/clang as another
    SOURCE FILE, which is worse than a refusal at config-read time."""
    declared = cfg.get("cflags")
    if not declared:
        return [], None
    if not isinstance(declared, list) or not all(
            isinstance(f, str) and f.startswith("-") for f in declared):
        raise _ad.AdapterError(
            "%s: cflags = %r must be a list of non-empty flag strings "
            "starting with '-' (testees/pcrec/configs.toml) -- these are "
            "OUR OWN phase-2 $CC flags, appended after -O2 -fPIC -shared, "
            "and are never passed to pcrec's own argv" % (testee_id, declared))
    return list(declared), "cf-" + "-".join(cflags_token(f) for f in declared)


#: [B117] THE COMPILEE OPTIMIZATION-LEVEL AXIS's own recognizer: which of a
#: config's `cflags` (if any) is an `-O` flag, so `build_flags` can name the
#: EFFECTIVE level explicitly rather than leaving "gcc/clang take the LAST
#: -O flag" to a reader's memory of the toolchain's own precedence rule.
#: `-Og`/`-Ofast`/`-Oz` are recognised too (gcc/clang's fuller `-O` family)
#: though this pin's roster only uses 0/1/2(implicit)/3/s.
_OLEVEL_RE = re.compile(r"^-O(0|1|2|3|s|g|fast|z)?$")


def effective_olevel(cflags):
    """-> the LAST `-O...` flag in `cflags`, or `None` when none is present.
    Mirrors the ACTUAL precedence rule ([B35]'s own comment: "the LAST `-O`
    wins on gcc and clang") rather than assuming the caller only ever
    appends one -- a `cflags` list carrying two `-O` flags (never emitted
    by this project's own configs.toml, but a `pcrec-local` caller's
    `$PCREC_LOCAL_FLAGS` has no such guarantee) is exactly the case a
    reader would get wrong by eye."""
    last = None
    for f in cflags or []:
        if _OLEVEL_RE.match(f):
            last = f
    return last


def compose_config_extra(*parts):
    """`testee.config_extra` from the axis tokens a config carries, in a
    FIXED order: the axes in the order they were chartered ([B24] `cc`,
    then [B31] the emitted-size caps, then [B32] the denied generation
    axes, then [B35] the compilee flags, then [B77] U2 the engine
    encoding, then [B115] the tune dial and the findings analysis),
    joined by `-`.

    Chartering order is the rule because it makes the slug APPEND-ONLY: a
    testee that already had a token keeps it where it was when a later axis
    joins, so an id in the store never has a part inserted ahead of the one
    a reader knows it by. The separator is `-` because `_` is what
    record_schema.md 6.4 splits the whole id on and the slug charset
    (`$defs/slug`) is `[a-z0-9-]`; the schema never learns the PARTS -- X5
    derives the id from `config_extra` whole, so composition is entirely
    this adapter's business."""
    return "-".join(p for p in parts if p) or None


def buffer_capacities(cfg):
    """-> (frames, trail) from a config's `buffer_frames` / `buffer_trail`,
    or None when the config has neither. Both or neither: a non-NULL
    descriptor requires BOTH regions (match_api.md 10.2), and the trail is
    the array that binds first, so a frames-only knob would be inert."""
    f, t = cfg.get("buffer_frames"), cfg.get("buffer_trail")
    if f is None and t is None:
        return None
    if f is None or t is None:
        raise _ad.AdapterError(
            "buffer_frames and buffer_trail go together (match_api.md 10.2: "
            "both regions are required); got frames=%r trail=%r" % (f, t))
    if not (isinstance(f, int) and isinstance(t, int)) or f < 1 or t < 1:
        raise _ad.AdapterError(
            "buffer_frames / buffer_trail must be positive integers -- "
            "CAPACITIES in frames and entries, never bytes; got %r / %r"
            % (f, t))
    return f, t


def runtime_options(flags):
    """`testee.runtime_options` (record_schema.md 4.3): the engine's OWN
    option names, as {name, value} pairs.

    KB-1 (docs/dev/known_issues.md), FIXED: a BARE flag (no `=`) is paired
    with the FOLLOWING token when that token is itself not a flag --
    `["--features", "all"]` -> {"name": "--features", "value": "all"}. The
    previous rule split on `=` only, so a bare flag's value -- the very
    next argv token -- was never looked at and the pair recorded
    `{"value": true}` instead, losing `all` to `runtime_options` (it
    stayed readable in `build_flags` as text, which is why this was not
    urgent). `--engine=vm` is unchanged: an `=` flag's value is what
    follows the `=`, consumed alone. A trailing bare flag, or one
    immediately followed by another flag, has no following value and is
    `true`, same as before.

    [B32]: a flag is a token starting with `-`, not with `--`. pcrec's
    generation-axis denials are single-dash (`-fno-scan-edge`), and under
    the old test they were skipped as if they were somebody's VALUE -- so
    a denied testee's `runtime_options` would not have said what it
    denied. Nothing measured before [B32] moves: no config that predates
    it carries a single-dash flag, which `check_noedge_axis` arm 1 proves
    against the frozen renderer and against every committed record."""
    out = []
    i, n = 0, len(flags)
    while i < n:
        f = flags[i]
        if not f.startswith("-"):
            i += 1
            continue
        if "=" in f:
            name, _, value = f.partition("=")
            out.append({"name": name, "value": value})
            i += 1
            continue
        if i + 1 < n and not flags[i + 1].startswith("-"):
            out.append({"name": f, "value": flags[i + 1]})
            i += 2
            continue
        out.append({"name": f, "value": True})
        i += 1
    return out


def buffer_args(cfg):
    """The driver's `--buffer-frames N --buffer-trail M`, or []. [B148] L4:
    a `deep` config's `buffer_bytes = B` -> `--buffer-bytes B` (the driver
    splits it from the artifact's stamped sizes; driver.c's header)."""
    if cfg.get("buffer_bytes"):
        if buffer_capacities(cfg) is not None:
            raise _ad.AdapterError(
                "buffer_bytes and buffer_frames/buffer_trail are two "
                "spellings of one buffer; a config gives one")
        return ["--buffer-bytes", str(int(cfg["buffer_bytes"]))]
    caps = buffer_capacities(cfg)
    if caps is None:
        return []
    return ["--buffer-frames", str(caps[0]), "--buffer-trail", str(caps[1])]


def _mask_names(name, value):
    out = [bit for bit, mask in MASK_BITS[name] if value & mask]
    unknown = value & ~sum(m for _b, m in MASK_BITS[name])
    if unknown:
        raise _ad.AdapterError(
            "%s carries bit(s) 0x%x this adapter has no name for. pcrec grew "
            "a stamp bit; add it to MASK_BITS and to METADATA_DECL together, "
            "or the record would claim a mask it cannot spell." % (name, unknown))
    return out


def registry_main_lines(text):
    """The MAIN table of a `--list-axes` dump: every line before the first
    `#section ` line ([B124], pcrec inbox I-128/I-129, table_contract.md
    consumer rule 5). From pcrec 5328a87d on, the dump appends a
    `#section memfn` block (pcrec-memory-functions' own option rows, a
    DIFFERENT column set -- `#name kind budget layer spelling doc`) after
    pcrec's axes table; those rows are NOT pcrec axes, so every bench
    reader of the dump (`registry_rows`, the row/axis counts in
    `make check-harness`) selects the main table through this one
    function. A dump with no `#section` line is returned whole."""
    out = []
    for line in text.splitlines(True):
        if line.startswith("#section "):
            break
        out.append(line)
    return out


def registry_sections(text):
    """`{name: [row dicts]}` for every `#section <name>` block of a
    `--list-axes` dump ([B124], I-128): each block's own `#`-prefixed
    header line (the first `#` line whose fields are tab-separated)
    names its columns, comment lines are skipped, and a block with ZERO
    data rows -- `#section memfn` at pcrec R4a..R4c -- parses to `[]`.
    Nothing the adapter declares reads these rows; `make check-harness`
    parses them only to prove a 0-row (and any later) section is
    well-formed and stays out of the main table."""
    sections, name, cols = {}, None, None
    for raw in text.splitlines():
        if raw.startswith("#section "):
            name, cols = raw[len("#section "):].strip(), None
            sections[name] = []
            continue
        if name is None:
            continue
        if raw.startswith("#"):
            if cols is None and "\t" in raw:
                cols = raw[1:].split("\t")
            continue
        if not raw:
            continue
        if cols is None:
            raise _ad.AdapterError(
                "--list-axes: a #section %s row before its header" % name)
        vals = raw.split("\t")
        if len(vals) != len(cols):
            raise _ad.AdapterError(
                "--list-axes: a #section %s row has %d fields, its header %d"
                % (name, len(vals), len(cols)))
        sections[name].append(dict(zip(cols, vals)))
    return sections


def registry_rows(path=LIST_AXES_TSV):
    """The committed `--list-axes` TSV's MAIN table as a list of dicts (the
    `#axis ...` line is the header; every other `#` line is pcrec's own
    comment and is kept verbatim in the file but skipped here). The bench's
    own source header at the top of the file is `#`-prefixed too and is
    skipped the same way. ([B124], I-128) Reading STOPS at the first
    `#section` line: what follows is another registry's table
    (`registry_main_lines`)."""
    rows, cols = [], None
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    for line in registry_main_lines(text):
        line = line.rstrip("\n")
        if line.startswith("#axis\t"):
            cols = line[1:].split("\t")
            continue
        if not line or line.startswith("#"):
            continue
        if cols is None:
            raise _ad.AdapterError(
                "%s: a data row before the `#axis` header" % path)
        vals = line.split("\t")
        if len(vals) != len(cols):
            raise _ad.AdapterError(
                "%s: row has %d columns, header %d: %r"
                % (path, len(vals), len(cols), line))
        rows.append(dict(zip(cols, vals)))
    return rows


def registry_check(rows=None):
    """The declared stamp VALUE SETS against the registry ([B18], I-15 (5)):
    every `stamp_value` the registry lists for a macro in
    REGISTRY_STAMP_PAIRS must be a declared value of that pair, and every
    declared value of a pair whose axis is `kind = list` (the emitter's
    own candidate arrays, read live by the dump) must appear in the
    registry or in REGISTRY_OUTCOME_VALUES -- a value this adapter declares
    that pcrec no longer has is as much a drift as one it lacks.
    `predicate` axes are hand-stated prose on pcrec's side and get the
    one-way check only. Returns a list of problem strings; empty means the
    map agrees with the registry."""
    rows = registry_rows() if rows is None else rows
    problems = []
    seen = {}
    kinds = {}
    for r in rows:
        macro, val = r.get("stamp_macro", ""), r.get("stamp_value", "")
        if macro in REGISTRY_STAMP_PAIRS and val:
            seen.setdefault(macro, set()).add(val)
            kinds.setdefault(macro, set()).add(r.get("kind", ""))
    for macro, pair in REGISTRY_STAMP_PAIRS.items():
        declared = set(METADATA_DECL[pair].get("values") or [])
        reg = seen.get(macro, set())
        if not reg:
            problems.append("%s: the registry lists no stamp_value for it "
                            "(pair %s)" % (macro, pair))
            continue
        for v in sorted(reg - declared):
            problems.append("%s stamps %r in the registry; pair %s does not "
                            "declare it -- add it to METADATA_DECL"
                            % (macro, v, pair))
        # [B22]: an axis may mix `list` candidate rows with `predicate`
        # OUTCOME rows (the `table` axis since 263b013); the reverse check
        # applies wherever a candidate list exists at all.
        if "list" in kinds.get(macro, set()):
            extra = declared - reg - REGISTRY_OUTCOME_VALUES.get(pair, set())
            for v in sorted(extra):
                problems.append("pair %s declares %r; the registry's `list` "
                                "axis for %s does not have it and it is not "
                                "a documented outcome value "
                                "(REGISTRY_OUTCOME_VALUES)" % (pair, v, macro))
    return problems


def check_compound_iff(meta):
    """[B142] follow-up (b142fix) THE COMPOUND IFF. A route-family stamp
    reads the token `compound` (a count: -1) IFF `<PREFIX>_COMPOUND` names a
    compound row (anything but `none` / `forced-off`), and on a compound
    EVERY such stamp that is present reads it (match_api.md 6.3.12;
    src/gen/stamp_kinds.c). A `compound` on a plain artifact, or a machine
    value on a compound, is a compiler/catalogue bug, not a measurement.
    Raises AdapterError by name; returns None."""
    cmp_ = meta.get("compound")
    is_cmp = cmp_ not in (None, "none", "forced-off")
    for f in COMPOUND_MACHINE_ENUMS + COMPOUND_MACHINE_STRINGS:
        v = meta.get(f)
        if v is not None and is_cmp != (v == "compound"):
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_COMPOUND %r but %s %r -- a "
                "route-family stamp reads `compound` IFF the artifact is a "
                "compound (match_api.md 6.3.12)." % (cmp_, f, v))
    for f in COMPOUND_MACHINE_COUNTS:
        v = meta.get(f)
        if v is not None and is_cmp != (v == -1):
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_COMPOUND %r but %s %r -- a "
                "machine-level count reads -1 IFF the artifact is a "
                "compound (match_api.md 6.3.12)." % (cmp_, f, v))


def _find_repo_beside(start):
    """The repository a binary sits in, or None: walk UP from `start` to a
    directory holding `.git` (a FILE in a worktree, a directory in a main
    tree). Two stops, both deliberate: a directory holding `PIN.tsv` is a
    `git archive` snapshot pin.sh made, which has no repository by design
    (the walk must not climb out of it into whatever tree holds build/);
    and this bench's own checkout is never "the repository beside a pcrec
    binary", however the binary got under it."""
    bench_tops = set()
    for d in (BENCH_ROOT,):
        try:
            proc = subprocess.run(["git", "-C", d, "rev-parse", "--show-toplevel",
                                   "--git-common-dir"], capture_output=True,
                                  text=True, env=C_ENV, timeout=30)
            for line in (proc.stdout or "").splitlines():
                line = line.strip()
                if line:
                    if not os.path.isabs(line):
                        line = os.path.join(d, line)
                    bench_tops.add(os.path.realpath(
                        line[:-5] if line.endswith("/.git") else line))
        except (OSError, subprocess.SubprocessError):
            pass
        bench_tops.add(os.path.realpath(d))
    d = os.path.realpath(start)
    while True:
        if os.path.exists(os.path.join(d, "PIN.tsv")):
            return None
        if os.path.realpath(d) in bench_tops:
            return None
        if os.path.exists(os.path.join(d, ".git")):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            return None
        d = parent


def _git_at(repo, *args):
    """A READ-ONLY git query against the repository beside a local binary
    (BD2: pcrec's tree is never written from here; `describe` and
    `rev-parse` read)."""
    try:
        proc = subprocess.run(["git", "-C", repo] + list(args),
                              capture_output=True, text=True, env=C_ENV,
                              timeout=60)
    except (OSError, subprocess.SubprocessError):
        return ""
    return proc.stdout.strip() if proc.returncode == 0 else ""


def local_provenance(binary):
    """-> (engine_version, engine_commit, describe_raw, repo) for a provided
    binary (record_schema.md 6.2, the `local:` shape)."""
    sha = _ad.sha256_file(binary)
    version = "local:" + sha[:12]
    repo = _find_repo_beside(os.path.dirname(os.path.realpath(binary)))
    commit = None
    desc = ""
    if repo:
        desc = _git_at(repo, "describe", "--always", "--dirty", "--tags")
        if desc:
            dirty = desc.endswith("-dirty")
            slug = re.sub(r"[^a-z0-9._+-]", "-", desc.lower()).strip("-")
            version = (version + "+" + slug)[:64].rstrip("+-.")
            if not dirty:
                head = _git_at(repo, "rev-parse", "HEAD")
                commit = head if re.fullmatch(r"[0-9a-f]{40}", head) else None
    return version, commit, desc, repo


class Adapter(_ad.Adapter):
    name = "pcrec"

    # ------------------------------------------------------- local vs pinned

    calls_mode = True                                    # [B148] L4

    def mem_method(self, handle):
        """[B148] L4, 6.4 `canary`: needs a caller buffer to fill; the
        stack-resident default arm has none (its frame-count fallback is not
        on the shim's surface)."""
        return "canary" if handle.get("buffer_args") else None

    def unusual_metadata_decl(self, testee_id):
        """[B148] L4: `lim_storage_bytes` + `stream_anchor` + the 6.4 pair.
        Every other pcrec limit (step_budget, work_budget, frame_capacity,
        resume_frames/trail_frames, buffer_frames/buffer_trail) is already a
        declared pair READ BACK from the artifact on every set."""
        decl = dict(_ad.Adapter.unusual_metadata_decl(self, testee_id))
        decl["lim_storage_bytes"] = {
            "type": "integer", "scope": "pattern",
            "source": "driver.c --limits: buffer_frames x RESUME_FRAME_SIZE + "
                      "buffer_trail x TRAIL_FRAME_SIZE (a caller buffer), else "
                      "the stamped RESUME_FRAMES / TRAIL_FRAMES x their sizes",
            "description": "bytes of matcher frame storage the call runs in "
                           "(0 on a DFA artifact, which takes none)"}
        decl.update(_ad.DEEP_MEM_DECL)
        decl.update({k: v for k, v in _co.CALLOUT_DECL.items()
                     if k != "callout_respell"})       # [B148] L5
        # [B148] inline arm part 2: the identity of what an inline row
        # compiled. callees_sha256 is NOT set on an inline row (the callee
        # object is linked only for the member set's loader), so these two
        # are the callee identity there.
        decl["inline_entry_sha256"] = {
            "type": "sha256", "scope": "pattern",
            "source": "adapter.inline_argv_tail(): sha256 of the .rxt ENTRY "
                      "file passed to pcrec (bench/unusual/inline/<arm>.rxt)",
            "description": "identity of the inline arm's entry file (its one "
                           "`include ... sha256 <fragment>` line is the pin "
                           "pcrec verified); ABSENT on every non-inline row"}
        decl["inline_fragment_sha256"] = {
            "type": "sha256", "scope": "pattern",
            "source": "adapter.inline_argv_tail(): sha256 of the fragment "
                      "file whose block was compiled (callees/ub_<callee>.rxt), "
                      "recomputed at compile time and equal to blocks.tsv's",
            "description": "identity of the callee source INSIDE the pattern "
                           "(the fragment holds the callee body byte for byte); "
                           "ABSENT on every non-inline row. An inline row has "
                           "no callees_sha256 and no callout_fires"}
        return decl

    native_callouts = True                             # [B148] L5

    def fire_handle(self, handle):
        """[B148] L5: the handle the untimed fire pass runs -- the same
        artifact linked against the COUNTING callee object -- or None."""
        if not handle.get("count_lib"):
            return None
        return dict(handle, lib=handle["count_lib"])

    def is_local(self, testee_id):
        return bool(_ad.Adapter.config(self, testee_id).get("local"))

    def config(self, testee_id):
        """The EFFECTIVE config. For a local testee the flags are the base
        list plus `$<extra_flags>` split on whitespace, and `engine_mode` /
        `captures` are DERIVED from them, so every consumer of `flags`,
        `engine_mode` and `captures` -- describe(), the compile phases, the
        buffer plumbing -- sees one truth and the derived testee_id says
        what actually ran.

        [B24]: `cc` is RESOLVED here too, for every config -- the compiler
        that will build the artifact, and the `config_extra` slug that puts
        it in the testee_id (None where the config declares no `cc`, which
        is every config that existed before the axis and is why their ids
        and build_flags are unchanged).

        [B31]: so are the two EMITTED-SIZE CAPS, and by the SAME rule the
        local flags already follow -- `effective_caps` is handed the
        effective flag list, so a config's declared `max_emit_bytes` and a
        `$PCREC_LOCAL_FLAGS` that carries `--max-emit-bytes=` reach the
        derived id down one path. The raise flags are APPENDED TO `flags`
        rather than kept beside them, because `flags` is the single list
        `_compile_one`'s argv, `build_flags` and `runtime_options` are all
        built from: adding them anywhere else would need three edits and
        would eventually drift into two."""
        cfg = dict(_ad.Adapter.config(self, testee_id))
        flags = list(cfg.get("flags", []))
        if cfg.get("local"):
            extra_var = cfg.get("extra_flags")
            if extra_var:
                flags += os.environ.get(extra_var, "").split()
            mode = cfg.get("engine_mode", "auto")
            for f in flags:
                if f.startswith("--engine="):
                    mode = f.split("=", 1)[1].strip().lower()
            if mode not in ENGINE_MODES:
                raise _ad.AdapterError(
                    "%s: --engine=%s is not a pcrec engine mode this adapter "
                    "knows (%s; record_schema.md 6.3)"
                    % (testee_id, mode, ", ".join(ENGINE_MODES)))
            cfg["engine_mode"] = mode
            cfg["captures"] = "off" if "--no-captures" in flags else "on"
        # [B160]: the committed analysis-table key -> `--analysis NAME` in
        # the effective flags (the -I dir is a fixed protocol token).
        flags, cfg["analysis_table"] = config_analysis(testee_id, cfg, flags)
        cap_flags, cfg["cap_extra"] = effective_caps(testee_id, cfg, flags)
        cfg["flags"] = flags + cap_flags
        cfg["cc"], cfg["cc_extra"] = effective_cc(testee_id, cfg)
        # [B32]: the DENIED generation axes, derived from the effective
        # flags (which by here carry the local extras and the cap raises),
        # so `-fno-scan-edge` reaches the testee_id whether a config
        # spelled it or `$PCREC_LOCAL_FLAGS` did.
        cfg["deny_extra"], cfg["deny_flags"] = effective_denies(cfg["flags"])
        # [B35]: the COMPILEE-FLAGS axis. Read from the config's OWN
        # `cflags` key only -- never from an environment variable, and
        # never folded into `flags` (pcrec's own argv): these are OUR
        # phase-2 $CC flags, a wholly separate list `_compile_one` appends
        # after `-O2 -fPIC -shared`. `pcrec-local` therefore gets this axis
        # exactly like every other testee, from its own configs.toml
        # entry, with no `$PCREC_LOCAL_FLAGS` equivalent.
        cfg["cflags"], cfg["cflags_extra"] = effective_cflags(testee_id, cfg)
        # [B77] U2: the ENGINE ENCODING, derived from the effective flags
        # (so `$PCREC_LOCAL_FLAGS="-e utf8"` reaches the id too) -- the
        # FIFTH `compose_config_extra` part (F-C1).
        cfg["encoding"], cfg["encoding_extra"] = effective_encoding(
            testee_id, cfg["flags"])
        # [B115]: the SPEED-VS-SIZE DIAL and the FINDINGS ANALYSIS, derived
        # from the effective flags the same way -- the SIXTH and SEVENTH
        # `compose_config_extra` parts.
        cfg["tune_extra"] = effective_tune(testee_id, cfg["flags"])
        cfg["analysis_extra"] = effective_analysis(testee_id, cfg["flags"])
        # [B154]: the COMPILER BINARY of the pin build (`pcrec` or the test
        # binary `pcrec-harness` with its `--harness=WORD` lever), composed
        # LAST into config_extra.
        cfg["compiler"], cfg["compiler_extra"] = effective_compiler(
            testee_id, cfg, cfg["flags"])
        return cfg

    def local_binary(self, testee_id):
        """`$PCREC_BIN` (the variable is named by the config), checked."""
        cfg = _ad.Adapter.config(self, testee_id)
        var = cfg.get("binary") or "PCREC_BIN"
        path = os.environ.get(var, "")
        if not path:
            raise _ad.AdapterError(
                "%s needs $%s: the path of the pcrec binary to bench "
                "(e.g. %s=/home/you/pcrec/worktrees/x/build/pcrec). It is "
                "not set." % (testee_id, var, var))
        if not os.path.isfile(path) or not os.access(path, os.X_OK):
            raise _ad.AdapterError(
                "%s: $%s=%r is not an executable file" % (testee_id, var, path))
        return os.path.abspath(path)

    def binary_for(self, testee_id):
        """THE ONE PLACE the pcrec binary is chosen: the provided one for a
        local testee, the pin's for every other. Everything downstream
        (emit-c, gcc, load, the driver) is one code path."""
        if self.is_local(testee_id):
            return self.local_binary(testee_id)
        name = self.config(testee_id)["compiler"]
        if name == "pcrec":
            return self.pin_binary()
        # [B154] a sibling of the pin build's `pcrec` (pcrec's `make all`);
        # never built here on demand -- pin.sh's build is the only builder.
        lever_pins = self.config(testee_id).get("lever_pins") \
            or list(HARNESS_LEVER_PINS)
        if self.pin() not in lever_pins:
            raise _ad.AdapterError(
                "%s: the `--harness=` lever exists only at pin(s) %s; %s "
                "retired it ([B159], U3 step 4: the lookaround DFA is the "
                "default, `-fno-long-lookaround-dfa` the deny -- use "
                "`pcrec-auto-nolookdfa`, or select the old pin with "
                "$%s=6a59f8296 / `testee@6a59f8296`)"
                % (testee_id, ", ".join(lever_pins), self.pin(),
                   PIN_OVERRIDE_ENV))
        path = os.path.join(os.path.dirname(self.pin_binary()), name)
        if not (os.path.isfile(path) and os.access(path, os.X_OK)):
            raise _ad.AdapterError(
                "%s: compiler = %r but the pin build has no executable %s "
                "(re-run pin.sh %s; pcrec's `make all` builds it)"
                % (testee_id, name, path, self.pin()))
        return path

    def tier(self, testee_id):
        return "scratch" if self.is_local(testee_id) else "pinned"

    # ------------------------------------------------------------- the pin

    def pin(self):
        """The pcrec commit this process measures. `configs.toml`'s `pin` is
        the CANONICAL one; `$PCRECBENCH_PCREC_PIN` ([B135]) selects another
        of the `also_pins` that file declares, for ONE process -- so a
        single window can measure two pcrec revisions through ONE driver
        build (`driver.c` and `timed.c` are not pin-dependent; the pin
        enters only through the compiler binary and the artifact). The
        override is validated against the declared list, never free-form,
        and the pin reaches `testee_id` through the derived engine_version
        (git describe of the pin), so the two pins' records can never
        collide in the store. Unset or equal to `pin`: byte-identical to
        before this knob existed."""
        p = self.cfg.get("pin")
        if not p:
            raise _ad.AdapterError("testees/pcrec/configs.toml declares no pin")
        o = os.environ.get(PIN_OVERRIDE_ENV, "").strip()
        if o and o != p:
            allowed = list(self.cfg.get("also_pins", []))
            if o not in allowed:
                raise _ad.AdapterError(
                    "$%s=%r is not a declared pin: configs.toml `pin` is %r "
                    "and `also_pins` is %r" % (PIN_OVERRIDE_ENV, o, p, allowed))
            return o
        return p

    def pin_binary(self, build=True):
        """-> the path of the pinned `pcrec`. Delegates to pin.sh, which
        reuses an existing build and never writes inside pcrec's tree."""
        argv = [PIN_SH] + ([] if build else ["--path"]) + [self.pin()]
        proc = subprocess.run(argv, capture_output=True, text=True,
                              env=C_ENV, timeout=1200)
        if proc.returncode != 0:
            raise _ad.AdapterError("pin.sh %s failed:\n%s"
                                   % (self.pin(), proc.stderr))
        return proc.stdout.strip()

    def pin_provenance(self):
        """(full_commit, describe). From the pin tree's PIN.tsv when pin.sh
        wrote one; otherwise from a READ-ONLY git query against pcrec -- the
        commit is a fact about pcrec's history, not something to type."""
        tree = os.path.dirname(os.path.dirname(self.pin_binary(build=False)))
        tsv = os.path.join(tree, "PIN.tsv")
        if os.path.exists(tsv):
            d = {}
            with open(tsv, "r", encoding="utf-8") as f:
                for line in f:
                    k, _, v = line.rstrip("\n").partition("\t")
                    d[k] = v
            if d.get("commit"):
                return d["commit"], d.get("describe") or self.pin()
        full = self._git("rev-parse", "%s^{commit}" % self.pin())
        desc = self._git("describe", "--always", full) or self.pin()
        return full, desc

    def _git(self, *args):
        try:
            proc = subprocess.run(["git", "-C", PCREC_SRC] + list(args),
                                  capture_output=True, text=True, env=C_ENV,
                                  timeout=60)
        except (OSError, subprocess.SubprocessError):
            return ""
        return proc.stdout.strip() if proc.returncode == 0 else ""

    def binary_identity(self, testee_id, workdir=None):
        """`testee.binary` (schema v1.2, X29): the `pcrec` this testee runs
        -- the pin script's build, or the provided one -- and its sha256."""
        path = self.binary_for(testee_id)
        return {"path": os.path.realpath(path), "sha256": _ad.sha256_file(path)}

    # ------------------------------------------------------------- describe

    def describe(self, testee_id, workdir=None):
        cfg = self.config(testee_id)
        local = self.is_local(testee_id)
        if local:
            binary = self.local_binary(testee_id)
            version, full, desc_raw, repo = local_provenance(binary)
            desc = ("%s (%s, %s)" % (desc_raw, "DIRTY" if desc_raw.endswith("-dirty")
                                     else "clean", repo)
                    if desc_raw else "no repository beside the binary")
        else:
            full, desc = self.pin_provenance()
        caps = buffer_capacities(cfg)
        # [B24] the compilee toolchain. A config that declares no `cc` gets
        # the literal `$CC` this file has always written and NO cc clause,
        # so its build_flags string is byte-identical to the pre-[B24] one;
        # a config that declares one names it, states its `--version` first
        # line, and says in the same breath that the DRIVER did not move
        # (run.driver_compiler is the other half of the pair).
        cc_text, cc_extra = "$CC", cfg.get("cc_extra")
        cc_note = ""
        if cc_extra:
            cc_text = cfg["cc"]
            cc_note = ("; COMPILEE TOOLCHAIN pinned by configs.toml to `%s` "
                       "-- %s -- while the timing driver stays on $CC "
                       "(run.driver_compiler), so this testee differs from "
                       "its gcc sibling in exactly one variable ([B24], "
                       "pcrec [CC-CLANG])"
                       % (cfg["cc"], cc_version_line(cfg["cc"])))
        # [B31] the emitted-size caps. Same shape as the cc note and for
        # the same reason: absent -> the empty string, so a config that
        # declares neither key renders the pre-[B31] build_flags byte for
        # byte. The VALUES are already visible in `pcrec flags` above (the
        # raise rides in `flags`); this clause states what they MEAN, so a
        # reader of a record does not have to know limits.md 8 to see that
        # this artifact was allowed to be larger than pcrec ships for.
        cap_note = ""
        if cfg.get("cap_extra"):
            named = ", ".join(
                "%s raised to %d B (pcrec default %d)"
                % (flag, value, archived_limit(limit_name))
                for flag, limit_name, value in cap_values(cfg))
            cap_note = ("; EMITTED-SIZE CAPS raised per compile ([B31], pcrec "
                        "limits.md 8, raise-only): %s -- an artifact this "
                        "testee accepts may be one its plain sibling REFUSES, "
                        "and the raise also moves the [ART-SIZE] size-term "
                        "ladder's own abort bound, so the two are different "
                        "artifacts and not one artifact with a gate removed"
                        % named)
        # [B32] the denied generation axes. Same shape as the two notes
        # above and for the same reason: absent -> the empty string, so a
        # config that denies nothing renders the pre-[B32] build_flags byte
        # for byte. The flag is already visible in `pcrec flags`; this
        # clause states what denying it MEANS, because a reader comparing
        # two rows needs to know that the denied one is a different MACHINE
        # and not the same one with an accelerator turned off.
        deny_note = ""
        if cfg.get("deny_flags"):
            deny_note = ("; GENERATION AXES DENIED ([B32]): "
                         + "; ".join(
                             "%s -- %s" % (flag, why)
                             for flag, word, why in DENY_FLAGS
                             if word in [w for _f, w in cfg["deny_flags"]]))
        # [B35] the COMPILEE FLAGS. Same shape as the three notes above and
        # for the same reason: absent -> the empty string, so a config that
        # carries none renders the pre-[B35] build_flags byte for byte.
        # NAMED, not just appended -- a reader must not have to diff two
        # build_flags strings to see WHICH flags moved -- and explicit that
        # these never reach pcrec's own argv (pcrec [flags] is the clause
        # right before "artifact built with", a separate list entirely).
        cflags_note = ""
        if cfg.get("cflags"):
            cflags_note = ("; COMPILEE FLAGS ([B35], pcrec I-39 (v)): the "
                           "artifact+shim compile also carries %s -- OUR OWN "
                           "phase-2 flags, appended after -O2 -fPIC -shared, "
                           "never passed to pcrec; the timing driver is "
                           "unaffected (run.driver_compiler names the "
                           "driver's own compiler, which never moves)"
                           % " ".join(cfg["cflags"]))
            # [B117] THE EFFECTIVE OPTIMIZATION LEVEL, named explicitly: the
            # clause above already shows the fixed -O2 followed by whatever
            # `cflags` carries, but "the artifact was actually compiled at
            # -O3" is a fact about gcc/clang's OWN last-flag-wins precedence
            # that a reader should not have to reconstruct by eye from two
            # `-O` tokens in one string.
            _olevel = effective_olevel(cfg["cflags"])
            if _olevel:
                cflags_note += ("; EFFECTIVE OPTIMIZATION LEVEL ([B117], "
                                "Frank 2026-09-29's compilee "
                                "optimization-level sweep): gcc and clang "
                                "both take the LAST -O flag on the command "
                                "line, so the fixed -O2 above is OVERRIDDEN "
                                "-- this artifact is actually compiled at "
                                "%s" % _olevel)
        # [B154] the COMPILER BINARY. Absent (`pcrec`) -> the empty string,
        # so every pre-[B154] config renders its build_flags byte for byte.
        if cfg.get("compiler_extra"):
            cflags_note += ("; COMPILER BINARY ([B154], pcrec checkers.md U3): "
                            "the pin build's TEST binary `%s` emitted this "
                            "artifact (pcrec's `make all`; every `pcrec` option "
                            "plus the internal lever %s, which is NOT a public "
                            "pcrec option) -- a different MACHINE from the "
                            "default `pcrec`'s on the patterns the lever moves, "
                            "the same bytes elsewhere"
                            % (cfg["compiler"], " ".join(
                                f for f in cfg["flags"]
                                if f.startswith("--harness="))))
        buffer_note = ""
        runtime = runtime_options(cfg.get("flags", []))
        if caps:
            buffer_note = ("; caller-provided frame buffer (match_api.md 10): "
                           "%d resume frames, %d trail entries -- CAPACITIES, "
                           "sized per artifact from its stamped frame sizes; "
                           "the _in entries used in every regime"
                           % caps)
            runtime += [{"name": "buffer_frames", "value": caps[0]},
                        {"name": "buffer_trail", "value": caps[1]}]
        if cfg.get("buffer_bytes"):
            # [B148] L4: the deep arm's caller buffer, in BYTES (6.2)
            buffer_note = ("; LIMITS ARM deep (lim-ceil1g, [B148] L4, "
                           "unusual_set_v1.md 6.2): the _in entries with a "
                           "caller buffer of %d B in total, split frames : "
                           "trail = 1 : 4 from the artifact's stamped sizes, "
                           "allocated once and NOT pre-touched; step and work "
                           "budgets at INT64_MAX via pcrec's --step-budget/"
                           "--work-budget (counters unbounded, storage "
                           "capped, P10)" % int(cfg["buffer_bytes"]))
            runtime += [{"name": "buffer_bytes",
                         "value": int(cfg["buffer_bytes"])}]
        if cfg.get("limits"):
            runtime += [{"name": "limits", "value": cfg["limits"]},
                        dict(_ad.STORAGE_PRIME_OPTION)]      # [B148] b148w1fix
        # record_schema.md 6.2: where a testee is pinned to a VCS revision
        # rather than a release -- "which is pcrec ALWAYS" -- engine_commit
        # carries the 40-hex and engine_version a git-describe-shaped string,
        # and the binding rule is that the version be REPRODUCIBLE from the
        # commit. `git describe --always` is exactly that function of it.
        # A LOCAL binary has no such commit: its version is the `local:`
        # shape (the binary's own digest), computed above.
        if not local:
            version = re.sub(r"[^A-Za-z0-9._+-]", "-", desc)
        provenance = ("local binary $%s=%s (sha256 %s); %s"
                      % (_ad.Adapter.config(self, testee_id).get("binary", "PCREC_BIN"),
                         binary, _ad.sha256_file(binary)[:16], desc)
                      if local else "pin %s (%s)" % (self.pin(), desc))
        block = {
            "engine_name": "pcrec",
            "engine_version": version,
            "engine_commit": full or None,
            "execution_model": "compiled-aot",
            # pcrec ships both a DFA engine and a backtracking VM and chooses
            # per pattern (`--engine=auto`), so the TESTEE's class is hybrid
            # even where one artifact turns out to be pure DFA. Which engine
            # a given artifact used is the per-pattern `engine` metadata pair.
            "automaton_class": "hybrid",
            "openness": "open-source",
            "license_id": "MIT",
            "conventions": ["perl-leftmost-first"],
            "captures": cfg.get("captures", "on"),
            "engine_mode": cfg["engine_mode"],
            "simd": "n-a",
            "build_flags": "%s; pcrec flags %s; artifact built with "
                           "%s -O2 -fPIC -shared%s%s%s%s%s"
                           % (provenance, " ".join(cfg.get("flags", [])),
                              cc_text, cc_note, buffer_note, cap_note,
                              deny_note, cflags_note),
            "runtime_options": runtime,
            "compile_cost_definition": (
                "AOT (requirements 3): every phase from pattern text to a "
                "loadable object, each timed -- `emit-c` (the pcrec CLI), "
                "`gcc` (the artifact + shim into a .so -- the phase's NAME, "
                "fixed so a clang testee's phase compares against its gcc "
                "sibling's; which compiler ran it is in `build_flags` and "
                "in the testee_id, [B24]), `load` (dlopen). Each "
                "trial builds its own .so, because the dynamic loader caches "
                "by path and a repeated dlopen of one path measures the cache. "
                "Median of N with spread is the REPORTER's reduction; the "
                "record keeps the raw trials. A REFUSAL's cost (KB-4, "
                "docs/dev/known_issues.md; pcrec I-20: it prints no timing "
                "on any path) is the bench's own clock around the pcrec "
                "exec -- `emit-c` only, since a refused compile never "
                "reaches `gcc`/`load`."),
            "compile_phases": ["emit-c", "gcc", "load"],
            "warmup_trials": 0,
            "engine_metadata_declaration": dict(METADATA_DECL),
        }
        # record_schema.md 6.4's `config_extra`: "the escape hatch for two
        # testees that differ ONLY in build_flags (which is never
        # filtered)". BOTH added axes are exactly that case -- same engine,
        # same version, same mode, same captures, same simd -- so without
        # this a clang sibling and its gcc one, or a bigcap sibling and its
        # plain one, would DERIVE THE SAME testee_id and land on top of
        # each other in the store. `compose_config_extra` is the ONE place
        # the parts are ordered ([B31]); the schema only ever sees the
        # whole slug.
        extra = compose_config_extra(cc_extra, cfg.get("cap_extra"),
                                     cfg.get("deny_extra"),
                                     cfg.get("cflags_extra"),
                                     cfg.get("encoding_extra"),
                                     cfg.get("tune_extra"),
                                     cfg.get("analysis_extra"),
                                     # [B140] the size-first arm is a
                                     # DIFFERENT CALL SHAPE (two replace-all
                                     # calls) and so a different testee,
                                     # chartered LAST (append-only).
                                     "sizefirst" if cfg.get("subst_sizing")
                                     == "first" else None,
                                     # [B148] L4 the `deep` limits arm
                                     # (unusual_set_v1.md 6.1), LAST.
                                     "lim-" + cfg["limits"] if cfg.get("limits")
                                     else None,
                                     # [B148] inline arm part 2: the callout
                                     # SPELLING is part of the identity (an
                                     # inline record can never be taken for
                                     # the separate-TU arm), chartered LAST.
                                     "inline" if cfg.get("callout_spelling")
                                     == "inline" else None,
                                     # [B154] the COMPILER BINARY (pcrec-
                                     # harness + its lever), chartered LAST.
                                     cfg.get("compiler_extra"))
        if extra:
            block["config_extra"] = extra
        if local:
            # SCRATCH BY CONSTRUCTION (record_schema.md 6.8, X28/X29): the
            # harness lifts `tier` to the setup layer; `binary` stays here.
            block["tier"] = "scratch"
            block["binary"] = self.binary_identity(testee_id, workdir)
        return block

    # -------------------------------------------------------------- prepare

    def prepare(self, testee_id, workdir):
        self.config(testee_id)
        os.makedirs(workdir, exist_ok=True)
        self.binary_for(testee_id)
        build_driver(os.path.join(HERE, "driver.c"),
                     os.path.join(workdir, "pcrec_driver"), extra=["-ldl"],
                     extra_sources=["timed_subst.c",   # [B140]
                                    "timed_calls.c",    # [B148] L4
                                    "timed_calls_vars.c"])  # [B148] L7

    # -------------------------------------------------------------- compile

    def compile(self, testee_id, pattern_id, pattern, options, trials,
                workdir, requires_free_spacing=False):
        r"""TWO artifacts per pattern: `plain` and `whole-subject`.

        pcrec has no end-anchored generation axis (a ratified but unbuilt
        option, pcrec [OS-4]), so "does the WHOLE subject match" cannot be
        answered by the plain artifact: its anchored entry returns the
        leftmost-first match at position 0, and testing `== n` is sufficient
        but NOT necessary. MEASURED: `a|ab` over `ab` returns length 1, so
        `== n` says NO where PCRE2 under ANCHORED|ENDANCHORED says YES.

        So the match/compliance regime gets its own artifact compiled from
        `(?:<pattern>)\z` (or `(?:<pattern>\n)\z` when `requires_free_spacing`
        -- [B70], `record.whole_subject_text`'s own docstring), and BOTH are
        timed and given their own compile rows -- they are different
        compiles of different text, and folding their costs together would
        report a compile cost for an artifact the record does not witness
        (rule X27).

        [B140] A SUBSTITUTION cell (`options["substitution"]`, set by the
        harness) builds ONE form, `plain`, and a different artifact KIND: the
        rx artifact PLUS the subst artifact for the case's template
        (`pcrec -p sub --subst-file`, contract subst_api.md 5) and a private
        copy of the support unit -- see `_compile_one`'s `subst`."""
        if options and options.get("substitution"):
            sub = self._subst_inputs(testee_id, pattern_id, workdir)
            return _ad.CompiledPattern({_ad.FORM_PLAIN: self._compile_one(
                testee_id, pattern_id, _ad.FORM_PLAIN, pattern, trials,
                workdir, subst=sub)})
        limits = bool(options and options.get("limits"))   # [B148] L4
        forms = {}
        for form, text in ((_ad.FORM_PLAIN, pattern),
                           (_ad.FORM_WHOLE_SUBJECT,
                            _rec.whole_subject_text(pattern, requires_free_spacing))):
            forms[form] = self._compile_one(testee_id, pattern_id, form, text,
                                            trials, workdir, limits=limits,
                                            co=(options or {}).get("callouts"))
        return _ad.CompiledPattern(forms)

    def _subst_inputs(self, testee_id, pattern_id, workdir):
        """-> {"template": path, "extended": bool} for a substitution cell:
        the file `substrun.write_template` put the rendered template in
        (raw bytes) and the `template.flags` it wrote beside it. The
        template is an input of the COMPILE here (the artifact bakes it in,
        subst_api.md 1), where libpcre2's and the other engines' take it per
        call."""
        self.subst_support(testee_id)       # the roster check, by name
        base = os.path.join(workdir, "p-" + pattern_id)
        tpl = os.path.join(base, "template")
        flags = os.path.join(base, "template.flags")
        if not os.path.isfile(tpl) or not os.path.isfile(flags):
            raise _ad.AdapterError(
                "%s: a substitution compile needs the harness's rendered "
                "template (%s and %s); the harness writes both before "
                "compiling" % (testee_id, tpl, flags))
        with open(flags, "r", encoding="ascii") as f:
            ext = f.read().strip()
        if ext not in ("extended", "none"):
            raise _ad.AdapterError("%s: %s says %r, not extended|none"
                                   % (testee_id, flags, ext))
        return {"template": tpl, "extended": ext == "extended"}

    def _compile_one(self, testee_id, pattern_id, form, pattern, trials,
                     workdir, subst=None, limits=False, co=None):
        import time
        cfg = self.config(testee_id)
        pcrec = self.binary_for(testee_id)
        drv = build_driver(os.path.join(HERE, "driver.c"),
                           os.path.join(workdir, "pcrec_driver"), extra=["-ldl"],
                           extra_sources=["timed_subst.c",   # [B140]
                                    "timed_calls.c",    # [B148] L4
                                    "timed_calls_vars.c"])  # [B148] L7
        # [B24]: the config decides the COMPILEE toolchain, falling back to
        # `$CC` and then gcc for a config that declares none (`config()`
        # resolves it; `effective_cc` is the one rule). The shim is compiled
        # by the same command -- it #includes the artifact, they are one
        # translation unit -- so the pair can never drift apart.
        cc = cfg["cc"]
        bufargs = buffer_args(cfg)

        phase_seconds = []
        libs = []
        meta = {}
        engine_why = None
        artifact_bytes = None
        count_lib = co_sha = None                       # [B148] L5

        for t in range(1, trials + 1):
            # per-PATTERN, per-FORM, per-TRIAL scratch: see Adapter.compile's
            # docstring for the bug the per-pattern part exists to prevent,
            # and this method's for why the form must not share either.
            cdir = os.path.join(workdir, "p-" + pattern_id, form, "t%d" % t)
            os.makedirs(cdir, exist_ok=True)
            art_c = os.path.join(cdir, "artifact.c")

            # phase 1: emit-c ------------------------------------------------
            # The pattern element stays BYTES (inbox I-72, 2026-09-17): on
            # POSIX, subprocess passes a bytes argv element through
            # untouched, while a str element is re-encoded via os.fsencode
            # (UTF-8) -- so the old `pattern.decode("latin-1")` delivered
            # every byte >= 0x80 to pcrec's argv as a TWO-BYTE UTF-8
            # sequence (captured in pcrec's /proc/self/cmdline: C2 93 for
            # 0x93). pcrec then correctly matched the corrupted pattern,
            # which read as a wrong answer on the bench's raw-high-byte
            # witnesses (the capability first sample's F4, O-31).
            # [B148] inline arm part 2: an inline testee's callout member
            # compiles the fragment's block (`--include-block FRAG:LINE
            # ENTRY`, the grant `--allow-code=c` riding in the config's own
            # flags) instead of `--pattern`; twins and non-callout patterns
            # keep `--pattern`.
            inl = inline_route(cfg, pattern_id, form, co)
            inl_facts = None
            if inl:
                tail, inl_facts = inline_argv_tail(inl)
                if not any(f.startswith("--allow-code") for f in cfg["flags"]):  # INLINE_GRANT_OK
                    raise _ad.AdapterError(
                        "%s: callout_spelling = \"inline\" needs the code "
                        "grant in the config's flags" % testee_id)
                argv = ([pcrec, "-p", "rx", EMIT_COMMENTS_FLAG, WARN_PROBE_FLAG]
                        + analysis_dir_args(cfg)
                        + list(cfg.get("flags", [])) + ["-o", art_c] + tail)
            else:
                argv = ([pcrec, "-p", "rx", EMIT_COMMENTS_FLAG, WARN_PROBE_FLAG]
                        + analysis_dir_args(cfg)
                        + list(cfg.get("flags", []))
                        + ["-o", art_c, "--pattern"] + [bytes(pattern)])
            t0 = time.monotonic()
            proc = subprocess.run(argv, capture_output=True, env=C_ENV,
                                  timeout=600)
            t1 = time.monotonic()
            # KB-4 (docs/dev/known_issues.md, adapter half; I-20's ruling):
            # the pcrec exec is timed regardless of exit code -- `t1 - t0`
            # is computed above whether or not `proc` refused -- so a
            # REFUSAL carries that number forward as its `phase_seconds`,
            # in the same one-dict-per-trial shape a `compiled` result uses
            # (record.compile_row reads phase_seconds[t-1] the same way
            # either way; harness.py already forces trial count to 1 for a
            # non-`compiled` outcome). `emit-c` is the ONLY phase that ran
            # before this refusal, so it is the only key: never invent a
            # `gcc`/`load` number for a phase pcrec never reached.
            if proc.returncode != 0:
                diag = (proc.stderr or b"").decode("utf-8", "replace").strip()
                return _ad.CompileResult("did-not-compile",
                                         phase_seconds=[{"emit-c": t1 - t0}],
                                         diagnostic=diag or "pcrec exit %d"
                                         % proc.returncode)
            sub_c = support_h = None
            if subst:
                # [B140] the two extra emits of a substitution artifact: the
                # template compiler (`--subst-file`, byte for byte; every
                # other pcrec option is REFUSED with --subst, subst_api.md
                # 5 para 1, so none of the config's flags ride here) and the
                # support unit (`--emit-support`, 10 para 2). Their cost is
                # part of the `emit-c` phase: all three are pcrec exec's.
                sub_c = os.path.join(cdir, "sub.c")
                support_h = os.path.join(cdir, "support.h")
                s0 = time.monotonic()
                sproc = subprocess.run(
                    [pcrec, "-p", "sub"]
                    + (["--features", "subst-extended"]
                       if subst["extended"] else [])
                    + ["-o", sub_c, "--subst-file", subst["template"]],
                    capture_output=True, env=C_ENV, timeout=600)
                uproc = subprocess.run(
                    [pcrec, "--emit-support", "-o", support_h],
                    capture_output=True, env=C_ENV, timeout=600)
                t1 += time.monotonic() - s0
                for what, pr in (("--subst-file", sproc),
                                 ("--emit-support", uproc)):
                    if pr.returncode != 0:
                        diag = (pr.stderr or b"").decode("utf-8",
                                                         "replace").strip()
                        return _ad.CompileResult(
                            "did-not-compile",
                            phase_seconds=[{"emit-c": t1 - t0}],
                            diagnostic="pcrec %s refused: %s"
                            % (what, diag or "exit %d" % pr.returncode))
            if t == 1:
                first_art_c = art_c
                # [B19] the two source-bytes facts and the advisory warning,
                # measured on the files THIS trial's emit produced (every
                # trial emits the same bytes; the first is read). The .h is
                # emitted beside the .c and pcrec sums both before it caps
                # or warns, so both are summed here.
                emit_files = [art_c]
                art_h = art_c[:-2] + ".h"
                if os.path.exists(art_h):
                    emit_files.append(art_h)
                emit_meta = self._emit_facts(
                    emit_files,
                    (proc.stderr or b"").decode("utf-8", "replace"))

            # phase 2: gcc ---------------------------------------------------
            so = os.path.join(cdir, "artifact-%d.so" % t)
            # ONE translation unit: shim.c #includes the artifact's .c, so
            # the D46 stamps (which pcrec emits into the .c only) are
            # preprocessor-visible. See shim.c's header comment.
            # [B35]: the COMPILEE-FLAGS axis's extra $CC flags (e.g.
            # `-falign-functions=64`), appended after the fixed -O2 -fPIC
            # -shared set and before -o -- ABSENT they are [], so this argv
            # is byte-identical to before the axis existed.
            gargv = ([cc, "-O2", "-std=gnu11", "-fPIC", "-shared"]
                    + cfg.get("cflags", [])
                    + ["-o", so, os.path.join(HERE, "shim.c"),
                       "-DPB_ARTIFACT=\"%s\"" % art_c, "-I", cdir])
            if subst:
                # [B140] the second translation unit of the same .so
                # (subst_shim.c's header): the support unit private to it,
                # the rx header for `extern rx_info`, the subst artifact.
                gargv[gargv.index("-I"):gargv.index("-I")] = [
                    os.path.join(HERE, "subst_shim.c"),
                    "-DPB_SUBST_ARTIFACT=\"%s\"" % sub_c,
                    "-DPB_SUPPORT=\"%s\"" % support_h,
                    "-DPB_RX_HEADER=\"%s\"" % (art_c[:-2] + ".h")]
            # [B147] a callout-bearing artifact (abi 89) declares its
            # bindings `extern`: define them in a SEPARATE translation unit
            # of the same .so, or the link fails. A pattern without
            # callouts carries no stamp and gets NO binding unit.
            art_h = art_c[:-2] + ".h"
            bind_syms = text_stamps(
                [art_c] + ([art_h] if os.path.exists(art_h) else [])
            ).get("callout_bindings")
            count_gargv = None
            if inl:
                # [B148] inline arm part 2: the callee is SOURCE in the
                # artifact, so no `extern` binding symbol may remain and NO
                # binding unit is linked. Only the member arm needs one TU:
                # the data symbol its segment reads, plus callees.o for
                # ub_member_new (callees_sha256 is deliberately not recorded).
                if bind_syms:
                    raise _ad.AdapterError(
                        "%s: the inline artifact for %s/%s still declares "
                        "binding symbols (%s): the callee did not inline"
                        % (testee_id, pattern_id, form, bind_syms))
                if inl["member_arg"] != "-":
                    user_c = os.path.join(cdir, "inline_user.c")
                    with open(user_c, "w") as uf:
                        uf.write(inline_user_source(inl["member_arg"]))
                    obj, _sha = _co.ensure()
                    gargv[gargv.index("-I"):gargv.index("-I")] = [user_c, obj]
            elif bind_syms and co:
                # [B148] L5: the unusual set's callout arms bind REAL
                # callees (the pass arm's stub, the real arm's) through the
                # bench's wrapper, with the binding parser and the ONE
                # callees.o in the same .so; the fire pass gets a second .so
                # linked against the counting object instead.
                if not co["spec"]:
                    raise _ad.AdapterError("pcrec has no pass-nofn arm (a "
                                           "callout binding is a link-time symbol)")
                bind_c = os.path.join(cdir, "callout_binding.c")
                with open(bind_c, "w") as bf:
                    bf.write(callee_binding_source(
                        bind_syms, os.path.basename(art_h), co["spec"]))
                inputs, _obj, co_sha = _co.link_inputs()
                cinputs, _cobj, _csha = _co.link_inputs(count=True)
                at = gargv.index("-I")
                count_gargv = list(gargv)
                gargv[at:at] = [bind_c] + inputs
                count_gargv[at:at] = [bind_c] + cinputs
                count_gargv[count_gargv.index("-o") + 1] = os.path.join(
                    cdir, "artifact-count.so")
            elif bind_syms:
                bind_c = os.path.join(cdir, "callout_binding.c")
                with open(bind_c, "w") as bf:
                    bf.write(callout_binding_source(
                        bind_syms, os.path.basename(art_h)))
                gargv[gargv.index("-I"):gargv.index("-I")] = [bind_c]
            g0 = time.monotonic()
            gproc = subprocess.run(gargv, capture_output=True, text=True,
                                   env=C_ENV, timeout=900)
            g1 = time.monotonic()
            if gproc.returncode != 0:
                # KB-4 again: the pcrec exec DID succeed on this path (only
                # gcc/clang refused), so its emit-c timing is a real number
                # too -- carried the same way as the emit-c refusal above.
                return _ad.CompileResult(
                    "did-not-compile",
                    phase_seconds=[{"emit-c": t1 - t0}],
                    diagnostic="the artifact did not build:\n%s\n%s"
                               % (" ".join(gargv), gproc.stderr))

            # phase 3: load, timed by the driver -----------------------------
            # The buffer options ride along so the load-only run's `info`
            # block -- which is where the compile row's engine_metadata comes
            # from -- says what the measuring runs will actually use.
            out = run_driver([drv, "--lib", so, "--trial", str(t)] + bufargs
                             + (["--limits"] if limits else []),   # [B148] L4
                             timeout=120, cwd=cdir)
            if out.returncode != 0:
                # THE ABI FLOOR is a REFUSAL, not a crashed measurement.
                # driver.c compares rx_info.abi against shim.c's own
                # PB_SHIM_MIN_ABI before it reads anything else and says so by
                # name; carrying pcrec's two numbers straight through means
                # this file keeps no second copy of the floor to fall out of
                # step with (the check-design failure this project has paid
                # for). Anything else from the driver stays `crashed`.
                diag = out.diagnostic() or ""
                if ABI_FLOOR_TOKEN in diag:
                    raise _ad.AdapterError(
                        "pcrec artifact refused by testees/pcrec/shim.c: %s"
                        % diag.strip())
                return _ad.CompileResult("crashed",
                                         diagnostic=diag
                                         or "the driver could not load %s" % so)
            load_s = 0.0
            for _trial, phase, secs in out.compile_lines:
                if phase == "load":
                    load_s = secs
            phase_seconds.append({"emit-c": t1 - t0, "gcc": g1 - g0,
                                  "load": load_s})
            libs.append(so)
            if t == 1:
                # `--engine=auto` names the default route, so pcrec stamps
                # `selected`, not `forced` ([B115]: the sweep's auto arms
                # spell it out and were refused here).
                forced = any(f.startswith("--engine=") and f != "--engine=auto"
                             for f in cfg.get("flags", []))
                meta, engine_why = self._metadata(out.info, forced=forced)
                if limits and "lim_storage_bytes" in out.info:     # [B148] L4
                    meta["lim_storage_bytes"] = int(out.info["lim_storage_bytes"])
                pairs, warn_line = emit_meta
                meta.update(pairs)
                if inl:
                    # [B148] inline arm part 2: RX_CODE_LANGS is the witness
                    # that pcrec compiled the block's C (never stamped
                    # without a grant); no binding stamp, no binding unit.
                    if meta.get("code_langs") != "c" or meta.get("callout_bindings"):
                        raise _ad.AdapterError(
                            "%s: inline artifact for %s/%s: expected "
                            "RX_CODE_LANGS \"c\" and no callout bindings, got "
                            "code_langs=%r callout_bindings=%r"
                            % (testee_id, pattern_id, form,
                               meta.get("code_langs"),
                               meta.get("callout_bindings")))
                    meta["callout_binding"] = INLINE_BINDING_SHAPE
                    meta.update(inl_facts)
                elif meta.get("callout_bindings"):
                    meta["callout_binding"] = (CALLEE_BINDING_SHAPE if co
                                               else CALLOUT_BINDING_SHAPE)   # [B147]
                if co:                                     # [B148] L5
                    meta.update(_co.compile_metadata(
                        co, co_sha if count_gargv else None))
                    if count_gargv:
                        cproc = subprocess.run(count_gargv, capture_output=True,
                                               text=True, env=C_ENV, timeout=900)
                        if cproc.returncode != 0:
                            raise _ad.AdapterError(
                                "the counting artifact did not build:\n%s\n%s"
                                % (" ".join(count_gargv), cproc.stderr))
                        count_lib = count_gargv[count_gargv.index("-o") + 1]
                check_compound_iff(meta)    # needs the text stamps (13.)
                if warn_line:
                    engine_why = ((engine_why + "\n") if engine_why else "") \
                        + "pcrec stderr: " + warn_line
                self._giveup_bounds = (int(out.info.get("err_floor", -5)),
                                       int(out.info.get("err_giveup_top", -2)))
                artifact_bytes = os.path.getsize(so)

        # [B34]: the EMITTED SOURCE of the first trial's artifact rides
        # along in the handle. Nothing in a measurement reads it -- every
        # fact a record carries comes from a stamp or a field -- but
        # tools/selfcheck.py needs the text itself to prove that
        # `RX_VM_FRAMELESS` agrees with the comment [B32] used to GREP for
        # ("NO RESUME FRAME AT ALL"), which is the whole claim that the
        # stamp REPLACES the grep. A path, not the bytes: the file lives in
        # the caller's own workdir for as long as the handle does.
        handle = {"driver": drv, "lib": libs[0],
                  "count_lib": count_lib,                          # [B148] L5
                  "artifact_c": first_art_c,
                  "giveup_range": getattr(self, "_giveup_bounds", (-5, -2)),
                  "buffer_args": bufargs,
                  "deep": bool(cfg.get("limits")),                 # [B148] b148w1fix
                  "stream_anchor": cfg.get("stream_anchor", "native")}  # [B148] L4
        if subst:
            # [B140] which sizing arm measure_subst drives; the compile
            # row's diagnostic says what the artifact is made of.
            handle["sizing"] = cfg.get("subst_sizing", "bound")
            note = ("substitution artifact: rx artifact + subst artifact "
                    "(template %d B, module subst%s) + a private support "
                    "unit in one .so; `emit-c` = the rx emit + the "
                    "--subst-file emit + --emit-support"
                    % (os.path.getsize(subst["template"]),
                       ",subst-extended" if subst["extended"] else ""))
            engine_why = (engine_why + "\n" if engine_why else "") + note
        return _ad.CompileResult("compiled", phase_seconds=phase_seconds,
                                 engine_metadata=meta, handle=handle,
                                 artifact_bytes=artifact_bytes,
                                 diagnostic=engine_why)

    @staticmethod
    def _emit_facts(emit_files, stderr_text):
        """-> ({emit_bytes, emit_code_bytes[, warned_emit_bytes]}, warn_line)
        for one emit-c run ([B19]). The port is CONTROLLED here on every
        compile whose warning fired: pcrec's two numbers must equal the
        port's, or the record would carry a size computed by a definition
        that is not the one the caps enforce -- an AdapterError, never a
        number."""
        tot, code = emit_size(emit_files)
        # [B142] pcrec's own numbers, from the size probe (WARN_PROBE_FLAG).
        probe = parse_warn_line(stderr_text, last=True)
        abi = artifact_abi(emit_files)
        if probe is not None and abi is not None and abi >= SCAFFOLD_ABI:
            tot, code = probe[0], probe[1]
        scaffold_blind = abi is not None and abi >= SCAFFOLD_ABI
        if scaffold_blind and probe is None:
            raise _ad.AdapterError(
                "pcrec printed no --warn-emit-bytes line under the size "
                "probe (%s) for an abi-%d artifact, whose size definition "
                "the emitted text cannot reproduce (the iterator scaffold "
                "is uncounted at its emission site): %s"
                % (WARN_PROBE_FLAG, abi, ", ".join(emit_files)))
        # [B32] the scan-edge covariate, on EVERY compile row that reached
        # emission: 0 is a real value (a forced-VM artifact, a
        # `-fno-scan-edge` build, a scan with no collapsible run), which is
        # what lets a reader regress time on the count instead of merely
        # splitting rows on `dfa_scan_edge`.
        edges, edges_match = scan_edge_counts(emit_files)
        pairs = {"emit_bytes": tot, "emit_code_bytes": code,
                 "scan_edges": edges, "scan_edges_match": edges_match}
        # [B88] the normalized PROGRAM hash (BD13): the null band's identity
        # fact, read off the same emitted files the size port reads.
        pairs["program_sha256"] = _pid.program_sha256_of_files(
            emit_files[0], emit_files[1] if len(emit_files) > 1 else None)
        # [B145] the v3 hash beside it (schema 1.10): both always, so the
        # chooser can use v3 whenever both rows of a pair carry it.
        pairs["program_sha256_v3"] = _pid.program_sha256_v3_of_files(
            emit_files[0], emit_files[1] if len(emit_files) > 1 else None)
        # [B115] the FINDINGS stamp (pcrec [FINDINGS] B1, abi 40): the bundle
        # name + digest that answered this compile. None only on an
        # artifact too old to carry it; every artifact at this pin's floor
        # (16) and above stamps it, since abi 40 < 44.
        fnd = findings_stamp(emit_files)
        if fnd is not None:
            pairs["findings"] = fnd
        # [B142] the abi 77/83/82 stamps, text-read (absent on an older
        # artifact -- a pcrec-local binary below the pin).
        pairs.update(text_stamps(emit_files))
        warn = probe
        if warn is None:
            return pairs, None
        w_tot, w_code, _thr, line = warn
        if not scaffold_blind and (w_tot, w_code) != (tot, code):
            raise _ad.AdapterError(
                "pcrec's --warn-emit-bytes line says the artifact is %d "
                "bytes (%d of code) but this adapter's port of pcrec's "
                "emit_size_measure counts %d (%d of code) over %s. The two "
                "must agree byte for byte (the same definition, src/core/"
                "compile.c); re-derive emit_size() against the pin."
                % (w_tot, w_code, tot, code, ", ".join(emit_files)))
        if w_tot <= WARN_EMIT_DEFAULT:
            return pairs, None            # the default would not have fired
        line = line.replace("--warn-emit-bytes=%d." % _thr,
                            "--warn-emit-bytes=%d." % WARN_EMIT_DEFAULT)
        pairs["warned_emit_bytes"] = w_tot
        return pairs, line

    def _metadata(self, info, forced=False):
        """The driver's `info` pairs -> declared engine_metadata, plus the
        prose `engine_why` which is returned SEPARATELY: requirements 4.2 is
        explicit that it is kept only as an unindexed diagnostic string.
        `forced` is whether the CONFIG named `--engine=` -- the control on
        `engine_sel` ([B19]), which has no rx_info mirror.

        Every pair recorded here is DECLARED in METADATA_DECL (rule X15
        rejects an undeclared one), comes from a STRUCTURED field or a
        preprocessor stamp, and is recorded ONCE. Where pcrec publishes a
        fact in two places the second is spent on `_check_agreement` instead
        of on a second column."""
        meta = {}
        for name in INT_PAIRS:
            if name in info:
                meta[name] = int(info[name])
        for name in STR_PAIRS:
            if name in info:
                meta[name] = info[name]
        for name in MASK_BITS:
            if name in info:
                meta[name] = _mask_names(name, int(info[name], 0))
        self._check_agreement(info, meta, forced=forced)
        why = info.get("engine_why")
        return meta, ("RX_ENGINE_WHY: %s" % why) if why else None

    @staticmethod
    def _check_agreement(info, meta, forced=False):
        """pcrec publishes three facts TWICE -- once as a preprocessor stamp
        and once as an `rx_info` field -- and asserts on its own side, over
        its whole corpus and on both engines, that the two agree
        (`tests/codegen/run_dfa_stamps.sh`; match_api.md 6's "ONE DERIVATION,
        TWO SPELLINGS"). This bench reads BOTH and checks them here, because
        a disagreement is a compiler or shim bug rather than a measurement,
        and a record that quietly kept one of the two would carry the bug
        forward as a number.

        The four claims checked, each an AdapterError naming both values:

        1. `<PREFIX>_ENGINE` == the string form of `rx_info.engine`.
        2. `rx_info.prefilter` is NEVER NULL (match_api.md 6, consequence 1).
        3. `<PREFIX>_DFA_SCAN` is present IFF `rx_info.scan` is non-NULL, and
           equal to it when both are there. This is the iff 6.3 (a) states,
           and it is the reason "not a hybrid" can be read from a VALUE.
        4. `rx_info.prefilter` == `<PREFIX>_DFA_PREFILTER` where the artifact
           contains a DFA scan, and == `<PREFIX>_VM_PREFILTER` (which is
           `"none"` there) where it does not. The field reports the mechanism
           that ACTUALLY RUNS and never the coarse `"hybrid"`, so on a hybrid
           it is the DFA's vocabulary that must match -- consequence 3.

        [B18] added three more, in the same spirit:

        5. `<PREFIX>_DFA_MATCH` is present IFF `rx_info.match_form` is
           non-NULL, and equal to it ([ENG-ABS]; the field is NULL on every
           VM artifact, hybrids included, and that NULL is read as a value).
        6. `dfa_prefilter_offsets` is `"none"` IFF `dfa_prefilter` is not an
           offset-set value ([OPT-K], 6.3's iff from both sides), and names
           a scanned offset (`*`) when it is one.
        7. THE SCOPE TABLE (`STAMP_SCOPE`): at the artifact's own abi, every
           stamp pcrec emits unconditionally is present inside its scope
           and absent outside an exclusive one. This is how "never infer
           from absence" and "the shim reads macros through #ifdef" coexist:
           the #ifdef keeps an older artifact linking, and this rule makes
           a missing unconditional stamp an error instead of a blank.

        [B19] added two for the abi-12 stamps, which have no rx_info mirror:

        8. `engine_sel` is `forced` IFF the config named `--engine=` (the
           registry's `engine-route` order-1 row: "the caller named the
           engine, so auto selected nothing").
        9. `engine_sel` implies its neighbours (match_api.md 6.3's table):
           `collapsed-prefilter` / `size-cap-retry` ([B22]) -> engine vm,
           prefilter hybrid, language `count-collapsed`; `overflowed-dfa` /
           `overflowed-prefilter` / `declined-nullable` ([B22]) /
           `declined-nullable-default` ([B26], [OPT-4.2]) ->
           engine vm, prefilter `none` (no prefilter survived, or the
           offered rescue was declined as nullable, or -- the eighth value
           -- the ORDINARY hybrid's own exact language was). Both DECLINE
           values additionally imply NO language pair, asserted directly
           here as well as by the scope table's `vm-hybrid` row.

        [B26] added one more, for the abi-15 FIELDS, which have no macro
        mirror at all:

        10. `rx_info.name` is never NULL ([DD-13b.W1.2] makes that a
            contract, not an observation) and `nentries >= nnames` (the
            named rows are a PREFIX of the array). Their EQUALITY, true on
            every artifact this pin emits, is checked by value in
            tools/selfcheck.py rather than asserted here.

        [B34] added two for abi 16's mirrored stamp, numbered 5b and 5c
        because they are claim 5's shape on a DIFFERENT population:

        5b. `<PREFIX>_DFA_START` is present IFF `rx_info.search_form` is
            non-NULL, and equal to it ([OPT-5] STEP 2).
        5c. `rx_info.search_form` is non-NULL IFF the artifact CONTAINS a
            DFA scan -- `search_form`'s guard is `scan`'s and NOT
            `match_form`'s, which is why 5 and 5b cannot be folded: on one
            VM HYBRID `match_form` is NULL and `search_form` is a value,
            and an adapter that read either as the other's proxy would be
            wrong on exactly that artifact. The scan direction of this
            claim is asserted only from abi 16, since below it the field
            does not exist.

        `RX_VM_FRAMELESS` (abi 16, [OPT-VMFL]) adds no claim here: it has
        no mirror and no neighbour to imply, so its only check is the scope
        table's `vm` row (present on every VM artifact, hybrids included;
        absent on every DFA one) and, in tools/selfcheck.py, its agreement
        with `resume_frames` by value.

        [B37] (pin 334fd10e, abi 17-22) added one more, for the abi-22
        PAIR, which has no mirror but does have a neighbour to imply:

        11. `vm_entry_shape` and `vm_program_bytes` are present TOGETHER or
            not at all (one emitter call lands both, match_api.md 6.3), and
            a FRAMED artifact -- `vm_frameless` 0 -- stamps `plain`
            (tuning.md 2.21: gcc refuses `always_inline` on a function
            containing a computed goto, and the storage is live, so a
            framed artifact takes `plain` whatever is asked). The AUTO size
            rule (`forward`/`inline` at or below VM_INLINE_CHAIN_MAX_BYTES,
            `shared`/`plain` above) is deliberately NOT asserted here --
            `pcrec-local` may pass `--vm-entry-shape=N` and override it --
            and lives in tools/selfcheck.py by value over the pinned
            configs, none of which passes the option. `dfa_uniform_folds`
            (abi 17) and `vm_alt_islands` (abi 18) add no claim: counts
            with no mirror and no neighbour, checked by scope here and by
            value there. So does `vm_cls_folds` (abi 23, [B39]): a count
            with no mirror and no neighbour to imply, checked by scope
            here (`vm` since 23) and by value there.

        [B142] follow-up (b142fix) adds 13: the compound iff -- a route-family
        stamp reads `compound` (counts -1) IFF `<PREFIX>_COMPOUND` is a
        compound row (check_compound_iff).

        [B84] (pin 6ef76820, abi 31, [OPT-PRECHECK-ADMIT]) added one more:

        12. `req_why` is `"none"` IFF `req_byte` itself reads `"none"` --
            pcrec's own cross-check between the pair (tuning.md 2.29):
            "found nothing" (no byte necessary on any path) and "never
            ran" (the analysis skipped, e.g. under -fno-req-byte) are one
            state here, so a stamp that told them apart would be a second,
            undeclared claim. `one-attempt` and `dominated` carry no
            further neighbour to imply -- they are readable only against
            req_byte/req_run's own value, which this rule already covers,
            and by name in tools/selfcheck.py's by-value witnesses.
            [B122] (abi 59, [OPT-LITSCAN] S4 C3): the iff WIDENS to
            "none iff req_byte AND req_run are both none" -- a caseless
            necessary run (`/mask`) can ship with req_byte "none" and
            req_why "emitted" (MEASURED on `(?i)abc`); below abi 59 the
            byte alone decides, as before.

        [B108] (pin a32bc86e, abi 41, [OPT-LITSCAN] S2a) adds no numbered
        claim, on `vm_cls_folds`'s own precedent: `vm_lit_runs` is a count
        with no mirror and no neighbour to imply, checked by scope here
        (`vm` since 41) and by value in tools/selfcheck.py. abi 40
        ([FINDINGS] B1) adds no claim of any kind: `rx_info.findings` has
        no macro pair this adapter reads at all (D77's reason again --
        no consumer needs the analysis-provenance string), so there is
        nothing here for it to agree or disagree with.

        A pcrec too old to stamp a given macro is not a disagreement: an
        absent macro is checked only against the field's own absence, never
        against a value, and the scope table applies from each stamp's own
        abi. That is rule 1 of the module docstring, applied to the control
        rather than to the datum."""
        engine = meta.get("engine")
        stamp = info.get("engine_stamp")
        if stamp is not None and engine is not None and stamp != engine:
            raise _ad.AdapterError(
                "pcrec artifact disagrees with itself about its ENGINE: "
                "<PREFIX>_ENGINE is %r but rx_info.engine reads %r. One "
                "emitter writes both (match_api.md 6.3 (a)), so this is a "
                "compiler or shim bug, not a measurement." % (stamp, engine))

        if info.get("rxinfo_prefilter_present") == "0":
            raise _ad.AdapterError(
                "pcrec artifact has rx_info.prefilter == NULL. match_api.md "
                "6 consequence 1 states it is NEVER NULL -- every artifact "
                "has an answer to 'what candidate-start mechanism do you "
                "carry', including \"none\".")

        field_scan = info.get("rxinfo_scan")           # None when NULL
        macro_scan = meta.get("dfa_scan")              # None when unstamped
        has_field = info.get("rxinfo_scan_present") == "1"
        if macro_scan is not None and not has_field:
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_DFA_SCAN %r but rx_info.scan "
                "is NULL. match_api.md 6.3 (a) states the relation as an "
                "IFF; on this artifact it does not hold." % (macro_scan,))
        if macro_scan is not None and field_scan != macro_scan:
            raise _ad.AdapterError(
                "pcrec artifact disagrees with itself about its DFA SCAN: "
                "<PREFIX>_DFA_SCAN is %r, rx_info.scan reads %r."
                % (macro_scan, field_scan))

        field_pf = info.get("rxinfo_prefilter")
        macro_dfa_pf = meta.get("dfa_prefilter")
        macro_vm_pf = meta.get("prefilter")
        if macro_dfa_pf is not None:
            if field_pf != macro_dfa_pf:
                raise _ad.AdapterError(
                    "pcrec artifact disagrees with itself about its "
                    "CANDIDATE-START mechanism: <PREFIX>_DFA_PREFILTER is "
                    "%r, rx_info.prefilter reads %r. The field reports the "
                    "mechanism that actually runs and must equal the DFA "
                    "scan's own stamp, hybrid included (match_api.md 6, "
                    "consequence 3)." % (macro_dfa_pf, field_pf))
        elif macro_vm_pf is not None and field_pf is not None:
            if field_pf != macro_vm_pf:
                raise _ad.AdapterError(
                    "pcrec artifact has no DFA scan, so rx_info.prefilter "
                    "should be <PREFIX>_VM_PREFILTER's value %r; it reads "
                    "%r." % (macro_vm_pf, field_pf))

        # 5. ([B18], [ENG-ABS]) `<PREFIX>_DFA_MATCH` is present IFF
        #    `rx_info.match_form` is non-NULL, and equal to it. The field is
        #    printed on every artifact, so a VM artifact's NULL is a value.
        field_mf = info.get("rxinfo_match_form")
        has_mf = info.get("rxinfo_match_form_present") == "1"
        macro_mf = meta.get("dfa_match")
        if macro_mf is not None and not has_mf:
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_DFA_MATCH %r but "
                "rx_info.match_form is NULL (match_api.md 6.3: the field "
                "mirrors the macro)." % (macro_mf,))
        if macro_mf is None and has_mf:
            raise _ad.AdapterError(
                "pcrec artifact has rx_info.match_form %r but no "
                "<PREFIX>_DFA_MATCH stamp." % (field_mf,))
        if macro_mf is not None and field_mf != macro_mf:
            raise _ad.AdapterError(
                "pcrec artifact disagrees with itself about its _match "
                "FORM: <PREFIX>_DFA_MATCH is %r, rx_info.match_form reads "
                "%r." % (macro_mf, field_mf))

        # 5b. ([B34], [OPT-5] STEP 2) `<PREFIX>_DFA_START` is present IFF
        #     `rx_info.search_form` is non-NULL, and equal to it. The SAME
        #     SHAPE as 5 and a DIFFERENT population: search_form's NULL
        #     rule is `scan`'s, not `match_form`'s, so on a VM hybrid the
        #     two fields disagree by design -- match_form NULL, search_form
        #     a value. Checking them separately is what makes that visible
        #     instead of letting one stand in for the other.
        field_sf = info.get("rxinfo_search_form")
        has_sf = info.get("rxinfo_search_form_present") == "1"
        macro_sf = meta.get("dfa_start")
        if macro_sf is not None and not has_sf:
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_DFA_START %r but "
                "rx_info.search_form is NULL (match_api.md 6.3: the field "
                "mirrors the macro)." % (macro_sf,))
        if macro_sf is None and has_sf:
            raise _ad.AdapterError(
                "pcrec artifact has rx_info.search_form %r but no "
                "<PREFIX>_DFA_START stamp." % (field_sf,))
        if macro_sf is not None and field_sf != macro_sf:
            raise _ad.AdapterError(
                "pcrec artifact disagrees with itself about its SEARCH "
                "START form: <PREFIX>_DFA_START is %r, rx_info.search_form "
                "reads %r." % (macro_sf, field_sf))
        # 5c. ([B34]) search_form's own iff against the DFA SCAN, the
        #     direction that distinguishes it from match_form: an artifact
        #     that CONTAINS a DFA scan has a search form, and one that does
        #     not has none. `has_field` above is rx_info.scan's presence.
        if has_sf and not has_field:
            raise _ad.AdapterError(
                "pcrec artifact has rx_info.search_form %r but rx_info.scan "
                "is NULL -- a search-start form on an artifact that "
                "contains no DFA scan (match_api.md 6.3: search_form's "
                "guard is scan's)." % (field_sf,))
        if has_field and not has_sf and int(info.get("abi", "0")) >= 16:
            raise _ad.AdapterError(
                "pcrec artifact contains a DFA scan (rx_info.scan %r) but "
                "rx_info.search_form is NULL at abi %s, where the field is "
                "non-NULL on every artifact that contains one."
                % (field_scan, info.get("abi")))

        # 11. ([B37], abi 22, [CC-DIFF] STEP 2) the entry-shape PAIR
        #     travels together, and a FRAMED artifact is `plain` by
        #     construction. The pair's presence on a VM artifact at all is
        #     the scope table's job (claim 7, `vm` since 22).
        shape = meta.get("vm_entry_shape")
        pbytes = meta.get("vm_program_bytes")
        if (shape is None) != (pbytes is None):
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_VM_ENTRY_SHAPE %r but "
                "<PREFIX>_VM_PROGRAM_BYTES %r -- match_api.md 6.3 lands the "
                "two together on every VM artifact, so one without the "
                "other is a shim or compiler bug." % (shape, pbytes))
        fl = meta.get("vm_frameless")
        if shape is not None and fl == 0 and shape != "plain":
            raise _ad.AdapterError(
                "pcrec artifact stamps <PREFIX>_VM_FRAMELESS 0 (a framed "
                "program) but <PREFIX>_VM_ENTRY_SHAPE %r -- tuning.md 2.21: "
                "a framed artifact takes `plain` whatever is asked (gcc "
                "refuses always_inline on a function containing a computed "
                "goto)." % (shape,))

        # 13. ([B142] follow-up, b142fix) THE COMPOUND IFF is NOT run here:
        #     `compound` is a TEXT-read stamp (text_stamps) merged into meta
        #     only after _metadata returns, so _compile_one runs
        #     check_compound_iff after `meta.update(pairs)` (found by the
        #     merged make check, 2026-10-25: here it read compound=None).

        # 6. ([B18], [OPT-K]) `dfa_prefilter_offsets` is "none" IFF
        #    `dfa_prefilter` is not an offset-set value (6.3's iff, both
        #    sides), whenever both are recorded.
        ofs = meta.get("dfa_prefilter_offsets")
        if macro_dfa_pf == "compound" or ofs == "compound":
            # [B142] (abi 77, [COMPOUND] B4): on a COMPOUND the route
            # family's machine-level stamps read the token `compound`
            # (match_api.md 6.3: the parts' own values live in the `<p>__f_`
            # / `<p>__q_` stamp families) -- the iff holds as "both
            # compound or neither".
            if (macro_dfa_pf == "compound") != (ofs == "compound"):
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_DFA_PREFILTER %r but "
                    "<PREFIX>_DFA_PREFILTER_OFFSETS %r -- on a compound "
                    "both read `compound` (match_api.md 6.3)."
                    % (macro_dfa_pf, ofs))
        elif ofs is not None and macro_dfa_pf is not None:
            is_set = macro_dfa_pf in OFFSET_SET_VALUES
            if is_set and ofs == "none":
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_DFA_PREFILTER %r but "
                    "<PREFIX>_DFA_PREFILTER_OFFSETS \"none\" -- an offset-set "
                    "filter with no offsets (match_api.md 6.3's iff)."
                    % (macro_dfa_pf,))
            if not is_set and ofs != "none":
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_DFA_PREFILTER %r (not an "
                    "offset-set value) but <PREFIX>_DFA_PREFILTER_OFFSETS %r "
                    "-- the offsets stamp must read \"none\" there."
                    % (macro_dfa_pf, ofs))
            if is_set and "*" not in ofs:
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_DFA_PREFILTER_OFFSETS %r "
                    "with no `*` -- no offset is marked as the scanned one."
                    % (ofs,))

        # 8. ([B19], [OPT-4]) `engine_sel` "forced" IFF the config named
        #    --engine= -- the stamp has no field mirror, so the CONFIG is
        #    its control.
        sel = meta.get("engine_sel")
        if sel is not None:
            if forced and sel != "forced":
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_ENGINE_SEL %r but this "
                    "testee named --engine= on the command line; the "
                    "registry's engine-route axis says a named engine "
                    "stamps \"forced\" (auto selected nothing)." % (sel,))
            if not forced and sel == "forced":
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_ENGINE_SEL \"forced\" "
                    "but this testee named no --engine= -- nothing forced "
                    "it; a compiler or shim bug, or a flag this adapter did "
                    "not pass on purpose.")
            # 9. the implications of the non-ordinary tokens ([B22]: the
            #    263b013 pair joins them -- `size-cap-retry` is a surviving
            #    collapsed prefilter like `collapsed-prefilter`, and
            #    `declined-nullable` leaves no prefilter like the two
            #    `overflowed-*` values; the language pair's absence on a
            #    declined artifact is the scope table's vm-hybrid row).
            #    [B26]: `declined-nullable-default` ([OPT-4.2], abi 14) is
            #    the SAME implication as `declined-nullable` -- match_api.md
            #    6.3 says the ordinary hybrid's own EXACT language was the
            #    thing declined, so no prefilter survives -- and the check
            #    asserts BOTH directions of that iff: vm / prefilter `none`
            #    here, and NO language pair via the scope table's vm-hybrid
            #    row (a `none` prefilter is not `hybrid`, so the pair must
            #    be absent). The two decline values differ only in whether
            #    a RUNG was involved, which is exactly why pcrec kept them
            #    apart, and nothing in this check collapses them.
            lang = meta.get("vm_prefilter_lang")
            if sel == "collapsed-prefilter" and not (
                    engine == "vm" and macro_vm_pf == "hybrid"
                    and lang == "count-collapsed"):
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_ENGINE_SEL %r (the retry "
                    "KEPT a prefilter rebuilt from the collapsed language) "
                    "but reads engine "
                    "%r, <PREFIX>_VM_PREFILTER %r, <PREFIX>_VM_PREFILTER_LANG "
                    "%r -- match_api.md 6.3's table says vm / hybrid / "
                    "count-collapsed." % (sel, engine, macro_vm_pf, lang))
            # ([B42] restart step (4)/b42repin, pin cd371441: [K53-SELRETRY],
            #    2026-09-10, ABSORBED a spec change between d34c9131 and
            #    cd371441) -- `size-cap-retry` USED to imply the same vm/
            #    hybrid/count-collapsed triple as `collapsed-prefilter`
            #    (the [B22] comment above, and this check, before this
            #    edit). match_api.md 6.3 NOW reads (verbatim, cd371441):
            #    "TWO rungs reach it, and they are mutually exclusive by
            #    ENGINE, so the artifact's own axis stamps say which: on a
            #    VM hybrid it is [LIM-1]/[OPT-4]'s rung and the
            #    count-collapsed prefilter survived (legible as
            #    <PREFIX>_DFA_PREFILTER with <PREFIX>_PREFILTER_LANG_WHY
            #    "count-collapsed"); on a DFA artifact it is
            #    [K53-SELRETRY]'s optional-contributor drop and the
            #    anchored match-here machine was dropped (legible as
            #    <PREFIX>_DFA_MATCH "search-filter")." So the iff is now a
            #    two-armed OR, exclusive by engine: a VM hybrid must still
            #    carry the count-collapsed language pair (the [LIM-1]/
            #    [OPT-4] rung, unchanged), and a DFA artifact must stamp
            #    NO VM prefilter at all and <PREFIX>_DFA_MATCH
            #    "search-filter" (limits.md 8's "optional-contributor
            #    drop" -- the anchored machine pcrec would otherwise emit
            #    was dropped to fit the size cap). Confirmed at this pin's
            #    own build: a cd371441 artifact of the DFA rung reads
            #    engine "dfa", <PREFIX>_VM_PREFILTER absent (None),
            #    <PREFIX>_VM_PREFILTER_LANG absent (None) -- exactly what
            #    the updated table says, and exactly what the OLD,
            #    single-armed check refused.
            macro_mf = meta.get("dfa_match")
            # [B118] (D135, [PF-DROP], pcrec fc719ca4's ancestor
            # 4ee4a90a73): match_api.md 6.3's table NOW reads (verbatim,
            # fc719ca4) "on a VM hybrid it is [LIM-1]/[OPT-4]'s rung and
            # the count-collapsed prefilter survived, OR -- [PF-DROP],
            # D135 -- the ladder's LAST rung and the prefilter was
            # DROPPED (legible as <PREFIX>_VM_PREFILTER "none" with
            # <PREFIX>_VM_PREFILTER_WHY "size cap retry, hybrid N >
            # CAP", the only "none" that stamp is written beside); on a
            # DFA artifact it is [K53-SELRETRY]'s optional-contributor
            # drop ... or [K59-PREMUL]'s premultiplied-table drop
            # (<PREFIX>_DFA_TABLE off "premultiplied")." So the VM arm
            # is now a two-armed OR of its own (collapsed-prefilter
            # SURVIVED, or dropped entirely with its own WHY line), and
            # the DFA arm gains a second disjunct this project has not
            # yet witnessed on a real artifact (noted, never asserted,
            # `overflowed-prefilter`'s own precedent). MEASURED at the
            # build: `(\p{Xwd})` under `-e utf8`, default settings,
            # reads engine vm / prefilter none / lang None / why "size
            # cap retry, hybrid 1027978 > 1000000" -- exactly the new
            # disjunct, which is what broke the OLD two-armed check the
            # first time this witness compiled through it.
            pwhy = meta.get("vm_prefilter_why")
            vm_arm_survived = (engine == "vm" and macro_vm_pf == "hybrid"
                               and lang == "count-collapsed")
            vm_arm_dropped = (engine == "vm" and macro_vm_pf == "none"
                              and lang is None
                              and pwhy is not None
                              and pwhy.startswith("size cap retry"))
            # [B154] (pin 6a59f8296; pcrec K177, 37f47e4aa, NOT an abi
            # event): under --engine=auto a DFA still over the
            # emitted-size cap after the drop ladder DECLINES to the VM
            # (fit_rungs row `decline-dfa-size`, limits 8.4 rung 4b) where
            # d6c5e71a5 refused the pattern. The artifact reads engine vm /
            # prefilter none / no language / no _VM_PREFILTER_WHY, with
            # RX_ENGINE_WHY "dfa over the emitted-size cap: N bytes (limit
            # CAP) ..." -- MEASURED on altwide w-1024 plain (pcrec-auto)
            # and utf8 prp-l-anchored (the -utf8 auto/nocaps configs), the
            # census's nine refusal movers.
            # engine_why is the driver `info` pair (kept OUT of meta: an
            # unindexed diagnostic, requirements 4.2), so read it there.
            ewhy = info.get("engine_why") or ""
            vm_arm_k177 = (engine == "vm" and macro_vm_pf == "none"
                           and lang is None and pwhy is None
                           and ewhy.startswith("dfa over the emitted-size cap"))
            vm_arm_ok = vm_arm_survived or vm_arm_dropped or vm_arm_k177
            dfa_table_val = meta.get("dfa_table")
            dfa_arm_ok = (engine == "dfa" and macro_vm_pf is None
                          and lang is None
                          and (macro_mf == "search-filter"
                               or dfa_table_val != "premultiplied"))
            if sel == "size-cap-retry" and not (vm_arm_ok or dfa_arm_ok):
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_ENGINE_SEL 'size-cap-retry' "
                    "but reads engine %r, <PREFIX>_VM_PREFILTER %r, "
                    "<PREFIX>_VM_PREFILTER_LANG %r, <PREFIX>_DFA_MATCH %r -- "
                    "match_api.md 6.3's table (fc719ca4, [PF-DROP]/D135) says "
                    "EITHER vm / hybrid / count-collapsed (the [LIM-1]/[OPT-4] "
                    "rung) OR dfa / no prefilter / no language / "
                    "search-filter (the [K53-SELRETRY] optional-contributor "
                    "drop)." % (engine, macro_vm_pf, lang, macro_mf))
            if sel in ("overflowed-dfa", "overflowed-prefilter",
                       "declined-nullable",
                       "declined-nullable-default") and not (
                    engine == "vm" and macro_vm_pf == "none"):
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_ENGINE_SEL %r (no "
                    "prefilter survived the fallback, or the offered rescue "
                    "was declined as nullable) but reads engine %r, "
                    "<PREFIX>_VM_PREFILTER %r -- match_api.md 6.3's table "
                    "says vm / none." % (sel, engine, macro_vm_pf))
            if sel in ("declined-nullable",
                       "declined-nullable-default") and lang is not None:
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_ENGINE_SEL %r (the "
                    "prefilter was DECLINED, so none survives) but also "
                    "carries <PREFIX>_VM_PREFILTER_LANG %r -- match_api.md "
                    "6.3's iff runs both ways: no prefilter, no language "
                    "pair." % (sel, lang))

        # 12. ([B84], abi 31, [OPT-PRECHECK-ADMIT]) `req_why` "none" IFF
        #     `req_byte` itself reads "none" -- the pair's own cross-check
        #     (pcrec's own doc comment: "none" holds iff REQ_BYTE is
        #     "none", which is the pair's cross-check"; "found nothing"
        #     and "never ran" are one state under -fno-req-byte).
        #     [B122] (pcrec abi 59, [OPT-LITSCAN] S4 C3): the iff WIDENS
        #     -- "none" holds iff REQ_BYTE AND REQ_RUN are both "none"
        #     (match_api.md 6.3: "since abi 59; before it the byte alone
        #     decided, every run byte being a set member"), and REQ_WHY
        #     "may read emitted with REQ_BYTE none" where a masked run's
        #     scan member is a pair whose necessary set is empty. So at
        #     abi >= 59 the `rb_val` this rule reads is the pair's JOINT
        #     "nothing derived" state; below 59 it is the byte alone.
        rw = meta.get("req_why")
        rb_val = meta.get("req_byte")
        _abi = meta.get("abi")
        if (rb_val is not None and isinstance(_abi, int) and _abi >= 59
                and meta.get("req_run") not in (None, "none")):
            rb_val = "<run %s>" % meta.get("req_run")
        if rw == "compound":
            rw = None     # [B142] a COMPOUND's pre-check lives in its parts
        if rw is not None and rb_val is not None:
            if rw == "none" and rb_val != "none":
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_REQ_WHY \"none\" but "
                    "<PREFIX>_REQ_BYTE %r -- pcrec's own contract says "
                    "\"none\" holds iff REQ_BYTE reads \"none\"."
                    % (rb_val,))
            if rw != "none" and rb_val == "none":
                raise _ad.AdapterError(
                    "pcrec artifact stamps <PREFIX>_REQ_BYTE \"none\" "
                    "(and, at abi >= 59, <PREFIX>_REQ_RUN \"none\") but "
                    "<PREFIX>_REQ_WHY %r (not \"none\") -- pcrec's own "
                    "contract says the two must agree." % (rw,))

        # 10. ([B26], abi 15 / [DD-13b.W1.2]) the two new FIELDS carry
        #     their own contracts instead of a macro control, and both
        #     are asserted rather than assumed: `rx_info.name` is NEVER
        #     NULL (a compile that names nothing stamps its own
        #     `<prefix>`), and `groups[0 .. nnames)` is a PREFIX of the
        #     whole array, so `nentries >= nnames`. Equality is the TODAY
        #     fact and is asserted by value in tools/selfcheck.py, not
        #     here: `.rxt` composition ([DD-13b.W1.3]) will separate the
        #     two without breaking this invariant, and an adapter that
        #     asserted equality would refuse the first such artifact as a
        #     bug.
        if info.get("rxinfo_name_present") == "0":
            raise _ad.AdapterError(
                "pcrec artifact has rx_info.name == NULL. match_api.md 6 "
                "([DD-13b.W1.2]) makes it a CONTRACT that the field is "
                "never NULL -- a compile that supplies no name stamps its "
                "own <prefix> -- so this is a pcrec or shim bug, not an "
                "unnamed artifact.")
        n_entries, n_names = meta.get("nentries"), meta.get("nnames")
        if n_entries is not None and n_names is not None \
                and n_entries < n_names:
            raise _ad.AdapterError(
                "pcrec artifact has rx_info.nentries %d < rx_info.nnames "
                "%d. match_api.md 6 says groups[0 .. nnames) is a PREFIX "
                "of the whole array, so the whole can never be shorter "
                "than its prefix." % (n_entries, n_names))

        # 7. ([B18]) THE SCOPE TABLE: every unconditional stamp is present
        #    within its scope at the artifact's own abi, and the exclusive
        #    scopes are empty outside it. An absence here is a contract
        #    violation (pcrec's D81), never "not stamped".
        abi = meta.get("abi")
        if abi is None:
            return
        in_scope = {
            "every": True,
            "dfa-scan": has_field,
            "dfa": engine == "dfa",
            "vm": engine == "vm",
            "vm-hybrid": engine == "vm" and macro_vm_pf == "hybrid",
        }
        scope_name = {"every": "every artifact",
                      "dfa-scan": "every artifact containing a DFA scan",
                      "dfa": "every DFA artifact",
                      "vm": "every VM artifact",
                      "vm-hybrid": "every VM HYBRID (RX_VM_PREFILTER "
                                   "\"hybrid\")"}
        for pair, (scope, since) in STAMP_SCOPE.items():
            if abi < since:
                continue
            present = pair in meta
            if in_scope[scope] and not present:
                raise _ad.AdapterError(
                    "pcrec artifact at abi %d is missing the `%s` pair, "
                    "which pcrec stamps UNCONDITIONALLY on %s since abi %d "
                    "(D81). An unconditional stamp that went silent is a "
                    "compiler or shim bug, not a blank."
                    % (abi, pair, scope_name[scope], since))
            if scope in EXCLUSIVE_SCOPES and present and not in_scope[scope]:
                raise _ad.AdapterError(
                    "pcrec artifact (engine %r, RX_VM_PREFILTER %r) carries "
                    "the `%s` pair, which is scoped to %s only (match_api.md "
                    "6.3)." % (engine, macro_vm_pf, pair, scope_name[scope]))

    # -------------------------------------------------------------- measure

    # ------------------------------------------------- substitution ([B140])

    #: the config keys whose `*_extra` slug part marks an axis the
    #: substitution roster does not cross (one variable at a time, BD3).
    _SUBST_AXES = (("cc_extra", "the compilee-toolchain (cc) axis"),
                   ("cap_extra", "the emitted-size cap axis"),
                   ("deny_extra", "a generation-axis denial"),
                   ("cflags_extra", "the compilee-flags axis"),
                   ("encoding_extra", "the utf8 engine encoding (a "
                    "character-mode template and the support unit's UTF-8 "
                    "case map are a different set)"),
                   ("tune_extra", "the --tune dial"),
                   ("analysis_extra", "the --analysis bundle"))

    def subst_support(self, testee_id):
        """pcrec's substitution tier: the contract is subst_api.md at the pin;
        the template is read in PCRE2's own dialect (`${N}`, `\\U${N}\\E`,
        `${N:+yes:no}` -- subst_api.md 2 is libpcre2 10.46's, D26), the
        divergence table names the testee `pcrec`, and the sizing arm is the
        config's (`subst_sizing`). The roster is NARROW on purpose: the four
        configs `pcrec-auto`, `pcrec-vm` and their `-sizefirst` arms. Every
        other config is REFUSED BY NAME, with the reason:

          pcrec-local        a provided binary, scratch tier by construction
          captures off       the check refuses `rx->ncaps == 0` (3 para 10)
                             and cases 4, 6, 7 read groups
          buffers (`-in`)    replace-all drives `rx_info.next_n`, which takes
                             no caller buffer
          engine dfa         a forced DFA refuses every capturing pattern
          an axis slug       cc / caps / deny / cflags / encoding / tune /
                             analysis: crossing a matching-tier axis with the
                             substitution tier makes cells no comparison can
                             attribute (BD3's one-variable rule); chartered
                             when a question needs one."""
        cfg = self.config(testee_id)
        why = None
        if self.is_local(testee_id):
            why = "it is a provided-binary (scratch-tier) testee"
        elif cfg.get("captures", "on") == "off":
            why = ("captures are off: pcrec_subst_check refuses an rx with "
                   "ncaps == 0 (subst_api.md 3 para 10) and cases 4, 6 and 7 "
                   "read groups")
        elif buffer_capacities(cfg):
            why = ("it passes a caller-provided frame buffer, and "
                   "pcrec_subst_replace_all drives rx_info.next_n, which "
                   "takes none (subst_api.md 10 para 6a)")
        elif cfg.get("engine_mode") not in ("auto", "vm"):
            why = ("a forced %s engine refuses every capturing-group pattern "
                   "(and the roster is auto and vm)" % cfg.get("engine_mode"))
        else:
            for key, name in self._SUBST_AXES:
                if cfg.get(key):
                    why = ("it crosses %s (config_extra part %r) with the "
                           "substitution tier" % (name, cfg.get(key)))
                    break
        if why:
            raise _ad.AdapterError(
                "%s is not on the substitution roster: %s. The roster is "
                "pcrec-auto, pcrec-vm and their -sizefirst arms "
                "(testees/pcrec/CLAUDE.md, [B140])" % (testee_id, why))
        return {"dialect": "pcre2", "competitor": "pcrec",
                "sizing": cfg.get("subst_sizing", "bound")}

    def measure_subst(self, handle, subjects, bounds, out_dir, timeout=None):
        """One `--mode subst` trial (driver.c's header, adapters.py's
        protocol). The artifact was built from the template at compile time;
        `handle["subst"]` is only passed along for the driver's argv, which is
        the same for every engine."""
        sub = handle["subst"]
        argv = [handle["driver"], "--lib", handle["lib"], "--mode", "subst",
                "--template", sub["template_file"],
                "--subst-flags", sub["flags"],
                "--sizing", handle.get("sizing", "bound")]
        for sid, cap in sorted(bounds.items()):
            argv += ["--bound", "%s=%d" % (sid, cap)]
        if out_dir:
            argv += ["--out-dir", out_dir]
        return one_trial(argv, subjects, timeout=timeout,
                         pin=handle.get("pin"),
                         subject_timeout=handle.get("subject_timeout"))

    def measure(self, handle, regime, subjects, iters, trials, timeout=None):
        from pcrecbench.subbench import REGIME_MODE
        argv = [handle["driver"], "--lib", handle["lib"],
                "--mode", REGIME_MODE[regime], "--iters", str(iters)]
        if regime == "throughput":
            argv.append("--find-all")
        if regime == "call-stream" and handle.get("stream_anchor") == "explicit":
            argv.append("--anchor-explicit")          # [B148] L4
        if handle.get("mem_pass"):
            argv.append("--mem-pass")                 # [B148] L4, 6.4
        if handle.get("utf8_advance"):
            # [B77] U1: the character-boundary find-all advance (the
            # driver protocol, pcrecbench/adapters.py), set by the harness
            # from the SAME fact as the oracle word's PCRE2_UTF.
            argv.append("--utf8")
        if handle.get("prime"):
            # [B129] --prime: one untimed call per subject before each timed
            # loop (driver protocol, pcrecbench/adapters.py); scratch tier only.
            argv.append("--prime")
        argv += _ad.deep_prime_argv(handle, regime)   # [B148] b148w1fix
        argv += list(handle.get("buffer_args") or [])
        return per_trial(argv, subjects, trials, timeout=timeout,
                         pin=handle.get("pin"),
                         subject_timeout=handle.get("subject_timeout"))
