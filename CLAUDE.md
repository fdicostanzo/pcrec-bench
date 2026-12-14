# pcrec-bench — comparative regex-engine benchmark

Sibling project to ~/pcrec (the ahead-of-time PCRE→C regex compiler).
This repo measures regex engines against each other — pcrec among them,
as several pinned testees — on a harder and wider set than the usual
microbenchmarks, emits standardized per-testee artifacts, compares them
statically, and feeds the outliers back to pcrec as optimization work.

STATUS (2026-08-28): M1 COMPLETE — charter (APPROACH.md), requirements v3
([B1]), record schema v1.1 ([B2], `schema/`), the harness core, the
`bench/email/` specimen, the pcre2 and pcrec adapters ([B3]+[B4]), the
reporter ([B5], `pcrecbench/report.py`, `--grain set|subject`), and the
first production sample in `store/` + `reports/` ([B6], pcrec pin
8da6120). M2 is in progress. 2026-08-29: [B18] (e) re-pinned pcrec to
**36d5963** (abi 11) — one adapter change absorbing three pcrec pins
(inbox I-15/I-16/I-17): the shim reads `RX_DFA_PREFILTER`'s
`offset-set` values + `RX_DFA_PREFILTER_OFFSETS` (abi 9, [OPT-K]),
`RX_DFA_MATCH` + `rx_info.match_form` (abi 10, [ENG-ABS]; the shim's
abi FLOOR is now 10), `RX_UNROLL_K`/`_WHY` + the two `_MAX_EMIT_*` caps
(abi 11, [ART-SIZE]); every unconditional stamp is checked PRESENT in
its scope at the artifact's abi (`STAMP_SCOPE`), the three new deny
flags are `make check-harness` controls, `pcrec --list-axes` is
archived (`testees/pcrec/list_axes.tsv`) and diffed against the pin,
and loglines `level-context` under `pcrec-auto` now COMPILES as the
[SEL-1] VM fallback (100/100 harness checks). 2026-08-30: [B19] re-pinned
pcrec to **96e44c2** (abi 12; inbox I-18, [OPT-4] ruling B + [DD-11]) —
the shim reads `RX_ENGINE_SEL` on every artifact (the engine route as a
closed token; Frank's ask (b) buckets on `not in (selected, forced)`) and
`RX_VM_PREFILTER_LANG`/`_WHY` on every VM HYBRID (not every VM artifact —
the spec's iff, measured), `PB_SHIM_MIN_ABI` stays 10; every compile row
carries `emit_bytes` / `emit_code_bytes` (pcrec's own size definition,
ported and controlled byte-exactly against `--warn-emit-bytes`) and
`warned_emit_bytes` where the advisory line fired (never a failure);
`list_axes.tsv` re-archived (54/21), `list_definitions.tsv` archived; the
abi-12 stamps asserted BY VALUE (level-context = I-18's prediction to
the letter; the size-cap rescue stamps `sel=selected` — a finding), the
bits 19/20 controls, the reporter's `sel=`/`lang=` clauses and two
source-bytes columns, and the abi-11 `K=`/`caps=` clauses (141/141 harness checks, 54 reporter tests). The
windows at 96e44c2 RAN the same morning (07:12-10:45 EDT, 18/18 cells
measured on attempt 1 under BD7; store 68; reports at v8, the AFTER and
repin-form files; ledger docs/dev/ledgers/2026-08-30-abi12-after-96e44c2.md;
outbox O-10: [OPT-4] SPLITS — the ctx band 2.2-3.1× and level-context 4.6×
faster where structure survives the collapse, `[a-z]{0,32768}` 3.6× slower
where the collapsed language is nullable — one predicate for pcrec;
Frank's I-19: BD7 ratified, (2)-(4) the v1.4 spread rule → [B20],
IMPLEMENTED 2026-08-30 as record schema **v1.4**: the PRE-FLIGHT
(BD7's average + the TARGET core's own tri-state reading) decides
`inconclusive-load`, the AFTER samples are PROVENANCE, TRIAL AGREEMENT
(rule `v1.4-group`, k=1.5 d_min=2 share_c=3 N≥5 odd, constants measured
over the store's 68 records) decides `measured` vs the new
`inconclusive-spread` (exit code 4, re-measured once by the window
script) — X13 VERSIONED under record_schema.md §4's new rule-revision
clause, X31-X33, the `trial_agreement` block on every record, the
per-group `/proc/stat` timeline as provenance, KB-4's schema half,
reporter **v9**, ten new harness checks (docs/design/gate_shape_v14.md
→ IMPLEMENTED); bounded@0.2's knee rungs → [B21] with pcrec's
[OPT-5]). [B19] is
COMPLETE and archived. Before it, the same night: bench/bounded@0.1's FIRST SAMPLE at
36d5963 (6/6 measured, store 50, reports 2026-08-30-bounded-0.1-*; the
[OPT-4] BEFORE; ledger docs/dev/ledgers/, outbox O-9: 65535 refused by
the NFA cap while pcrec-vm builds it, the end-anchored search-filter DFA
×37 — I-20: the documented 4096-state [ENG-ABS] ceiling, the `\z`
spelling halving it — the counted DFA chosen where the VM is 6× faster,
the wasted DFA build ×315-×687, K moved once) after two harness fixes
the window found: the free_text note cap (3bda38b) and BD7 — the
occupancy sample is `mpstat -P ALL 1 5` judged on its Average (five one-
shot after-sample losses in two windows; the gate-shape test run
measured all three on attempt 1); Frank's wider gate ruling is the
schema v1.4 spec docs/design/gate_shape_v14.md ([B20], since IMPLEMENTED). Before it, the window (a)/(b) and
outbox O-8 were the manager's step after [B18]. Before it, [B16] re-pinned
pcrec to **35e1ab1** (abi 8) — one adapter change absorbing five
pcrec pins of new observability (pcrec inbox I-5/I-6/I-11/I-12/I-13):
the shim reads `RX_ENGINE`, `RX_DFA_SCAN`/`_PREFILTER`/`_TABLE`,
`RX_FAST_FRAMES`/`_TRAIL` and `rx_info.scan`/`.prefilter`, with an abi
FLOOR the driver refuses below by name and a macro-vs-field control on
every artifact, so a pcrec record can now be bucketed by its
candidate-start MECHANISM on both engines (the gap [B8] filed as pcrec
I-3, closed); the REPORTER is v5 with I-7 §3/§5's rulings ([B16]
R1-R8), which turned one committed `faster ×13.45` into `selection
changed (vm → dfa)`. Earlier in M2: [B8] re-pinned pcrec to **692c2e8** and added
the caller-provided frame-buffer testees (`pcrec-vm-in` measured,
`pcrec-auto-in` defined) and measured the six-cell re-pin sample — the
before/after is `reports/*-repin-692c2e8.*`; [B10] landed the EDIT-TEST
LOOP (schema **v1.2** record tiers `pinned`/`scratch`, `pcrecbench
quick`, the `pcrec-local` provided-binary testee); [B9]+[B14] the
REPORTER v3 (status per row, cross-pin Δ verdicts, mechanism stamps,
compile phases, legends); [B15] the FLOOR PATTERN in bench/email
(schema **v1.3** `patterns[].role`). 2026-08-28: [B17] added two
non-periodic 1 MB prose subjects and the `periodic` manifest column
(`email-specimen@0.2`); [B11.1] landed SUB-BENCH #2, `bench/loglines/`
(log-line search over mostly-failing text, 10 goal-authored patterns +
floor, 112 subjects + a 16 KB-1 MB sweep, `pattern_facts.tsv` from
pcre2_pattern_info). Both were MEASURED the same day
(six cells each, `reports/2026-08-28-*`; outbox O-7 carries the
findings to pcrec — the [OPT-5] precheck is parity, the offset-k skip
is the ask). 2026-08-29: [B11.4] landed SUB-BENCH #4, `bench/bounded/`
(bounded repeats on both axes: ten everyday shapes incl. a bounded lazy
gap before a `\b` alternation at three counts, a thirteen-rung count
ladder to PCRE2's own 65535 ceiling, 30 short subjects + four large
runs in a count-rung `throughput` regime, `pattern_facts.tsv` with the
count facts, `oracle_limits.tsv` with the oracle's own first refusal
per skeleton; the predicted first pcrec refusal is the abi-11 size cap
at the 32768 rung — a first-class `did-not-compile` outcome, to be
measured in a window next). [B18]'s WINDOW ran the same day: 12 cells
at 36d5963 on email-specimen@0.2 and loglines@0.1, every one `measured`
(store index 41); outbox O-8 (739ccdd) carries the ledger — [OPT-K] moved more than predicted on the search band, [ENG-ABS] three of four aggregates confirmed, level-context = the VM with a 0.5-0.7 s compile-time DFA attempt; the long-subject `_match` probe is archived under `docs/dev/measurements/`.
2026-08-31: [B22] re-pinned pcrec to **263b013** (abi 12 UNCHANGED — the
[OPT-4.1] + [LIM-1] pin; inbox I-21-correction/I-22/I-25): two new
`RX_ENGINE_SEL` VALUES read by the same shim — `declined-nullable` (the
count-collapsed rescue DECLINED where the collapsed language is nullable:
no prefilter, no language pair, the §6.3 iff both ways) and
`size-cap-retry` (the size rung's own token, closing the `sel=selected`
mislabel O-8/O-10 flagged) — the fallback bucket now reads the VALUE only
(five tokens; the [B19] `_LANG_WHY`-prefix rule retired, adapter +
reporter v10, every committed report regenerated); `_LANG_WHY` gains
`nullable collapsed language` (the `-fprefilter-collapse` POLICY,
a force control); the I-21-corrected DECLINE/KEEP sets asserted by value
(11/11 as pcrec predicted; the plain-vs-`\z` overflow routes distinct —
the state cap vs K7), `list_limits.tsv` archived as the THIRD registry
target (44 rows; `--list-axes` 54 → 63/21: engine-route 5 → 7, size-term
2 → 7 now WITH stamp_values, table + none/mixed — [B18]'s registry gaps
closed), the declined `{0,32768}` same-pin emit-byte re-comparison
(I-22 (ii)), and `year4`'s +4,096 B CLOSED by derivation (I-22 (iii):
ELF page alignment triggered by the [B19] shim's own +384 B; pcrec's
source +33 B; docs/dev/measurements/2026-08-31-year4-elf-page-alignment.txt).
The WINDOW at 263b013 RAN the same day
(10:43-14:08 EDT, 8/8 cells attempt-1 under BD7: bounded@0.2's first
sample × 6 testees + the loglines KEEP arms; the v1.4 spread rule's
first production firing re-measured clean per contract; store 67
measured, records at schema 1.4); reports at
`2026-08-31-*-263b013.*` (the loglines AFTER is the first CROSS-PIN
report — KB-5; the R8 Δ column's first firing); the ledger
docs/dev/ledgers/2026-08-31-opt41-after-263b013.md; outbox O-11:
[OPT-4.1] CLOSED 10/10, [OPT-5] NO KNEE at any of nine rungs (the fix
is candidate 1; bounded@0.2 is its 9-rung acceptance surface),
grp-upto-1024 ≡ cls-upto-1024, year4 was the bench's own shim bytes
(ELF page alignment), five asks; W1.2 unblocked. [B21]/[B22] archived.
THE SAME NIGHT, [B25]: pcrec shipped that rank-1 candidate within
hours (I-27, pin **a7e0bdf**, abi 13) and the whole cycle ran to
acceptance — re-pin a8a2d1f (`RX_DFA_SCAN_EDGE` by value with the
`-fno-scan-edge` deny control; registries 69/23 / 50 / 45; shim floor
stays 10, rx_info byte-identical), the 4/4 window, the cross-pin
acceptance report, and the ledger
(docs/dev/ledgers/2026-08-31-opt5-step1-acceptance-a7e0bdf.md):
**[OPT-5] STEP 1 ACCEPTED on both axes at all nine rungs** — letters
3.65-6.05 → 1.76-2.00 (64/128 better than predicted), digits held
(entry cost ×1.04-1.06, inside the stated 1.08), the "8192 inversion"
REFUTED as a cross-pin vs-best mis-reading (reader's caveat in
reports/CLAUDE.md), the search band a ×1.69-2.24 bonus, the
whole-form ladder NOT collapsed (edge=none — asks); outbox O-12
(4d7dc4f, five asks incl. the two-pass charter). [B25] archived;
KB-5/KB-6 queue the next reporter wave.
Next (I-28's cleared order): [B23] (spread-rule positive control),
[B24] (cc axis), [B11.2] wide alternations; [B13] the
interpreter is chartered. `make check`
is green (4/72/0, 187/187, 59 reporter tests — re-verified at [B25]'s
re-pin). 2026-09-01 (seventh session): inbox I-29 (Frank: build the full suite today,
run it tonight) BUILT in one afternoon — [B24] the cc axis (per-config `cc`,
three `-clang` configs), [B27] bounded@0.3 (the STEP 2 match instrument, the
low rungs, the short-run family, the ask-(v) census), [B11.2] bench/altwide@0.1
(wide alternations), [B28] KB-4/5/6 (reporter v11), [B29] the --source scoping
note, and the RE-PIN to **1989c62** (abi 15: `declined-nullable-default`,
rx_info name/nentries, shim floor 15, registries 70/23 · 50 · 45; NO bench
artifact stamps the new value — the [OPT-4.2] customer needs a VM-forcing
nullable shape; the size books split −402/+105/+202 B by frame count and DFA presence —
the re-pin census's 'flat' sentence was a summary error, O-14 §2). make check
4/72/0 · 227/227 · 62. THE FULL SUITE RAN 2026-09-01/02 ([B26] (b): 29/29
cells measured at attempt 1, store 111) and was READ ([B26] (c): six report
groups, the ledger docs/dev/ledgers/2026-09-02-full-suite-1989c62.md, O-14) —
O-13 confirmed in full (the STEP 2 BEFORE: ×1.985 matching, ×37.1 failing),
the forced-VM route ×9 on frames-1 artifacts (gcc-only; [CC-CLANG]'s
frameless-dispatch omission, I-31), the scan edge a spelling-not-count
decision with no measured win, the cc axis regime-shaped, altwide 12/20
refused at pcrec's two caps ([B31] rebuilds it). 2026-09-02 (eighth session):
Frank ruled [B30] (schema **v1.5**: `free_text` 8192 → 1 MiB, a hygiene
bound, the omission fallback kept, KB-7 closed) and cleared [B31] with NO
pcrec-oracled limits file in the set (engine-neutral sets, R-BENCH-4);
three lanes built and merged the same afternoon: bench/altwide@0.2, the
emitted-size cap axis (`max_emit_bytes`/`max_emit_code_bytes` per config,
`pcrec-auto-bigcap`/`pcrec-vm-bigcap` at 8 MiB from an 80-compile census —
at the defaults 50/80 refuse, an auto refusal 0.07-40 s, a VM one <0.1 s;
docs/dev/measurements/2026-09-02-altwide-raised-cap-sizes.txt) and schema
v1.5. MEASURED 2026-09-03 (the window 23:58-06:16, 11/11 cells at attempt
1; store 122): altwide@0.2 × six pinned + the bigcap pair, loglines ×
{auto, noedge}, bounded@0.3 × auto-clang — ledger
docs/dev/ledgers/2026-09-03-altwide-0.2-noedge-ccrerun-1989c62.md, O-15:
the refusal boundary 256 < w ≤ 384 on both routes, the flat auto line to
w-2048 under the raise (×627 the JIT), branch ORDER ×8.87 on the VM and
free on the DFA (srt-256), the scan edge ×1.09 as a counterfactual (the
scratch ×1.70 did not survive), the I-37 0.432 reproduced on the clang arm. THE SAME MORNING pcrec's
[OPT-5] STEP 2 pinned (I-38, **288d505, abi 16**) and [B34] RE-PINNED to it
(merged aca987f, by day): the shim reads `RX_DFA_START` (pinned /
reverse-pass), `rx_info.search_form` (the floor 15 → 16), `RX_VM_FRAMELESS`
(the [B32] (g) covariate; NOT the same as resume_frames == 1 on the
lookaround witnesses) and — a bench gap closed, I-39 — the ALTCLS pair,
which reads the ×8.87 order effect's mechanism: w-256 vs srt-256 FACTORED 11
vs 57 with the DFA artifact byte-identical; `-fno-start-pinned` as a deny
control; registries 72/24 · 50 · 45; reporter v13 (`start=`, `frameless=`);
make check 4/72/0 · 270/270 · 68+7. The bounded@0.3 STEP 2 AFTER RAN
2026-09-04/05 (12/12 at attempt 1, store 134) and was READ (ledger
docs/dev/ledgers/2026-09-05-opt5-step2-after-288d505.md, O-16): the
match-axis CUSTOMERS DID NOT MOVE (cls-upto-2048 ÷ 1024 1.986 → 1.987 vs
I-38's 0.90-1.10) — STEP 2's `pinned` population is the PLAIN form (15/15;
0/39 whole-subject, 0/7 hybrids); the plain ladder HALVED on letters
unpredicted (×0.506 at cls-upto-1024, auto ÷ vm → 0.99); the forced `vm`
arm's failing dispatch +0.6 ns with `vm-in` flat; the I-37 cell 0.470 both
arms in one window, `-falign-functions=64` ×0.941 (the layout hypothesis
refuted). [B34]/[B27] archived.
2026-09-05: [B37] RE-PINNED to **334fd10e (abi 22)** — SIX abi steps
(17-22) in one adapter change: the shim reads `RX_DFA_UNIFORM_FOLDS`
([CC-DIFF] STEP 1, the scan family's iff: 4 on a pinned unwrapped rung, 2
on the pinned search-filter 16384 rung, 6 under `-fno-start-pinned`; a
folds-4 artifact's -O2 object has NO .rodata), `RX_VM_ALT_ISLANDS`
([ENG-ISL] STEP 1: 1 on every altwide VM form, 2 on level-context's [SEL-1]
hybrid under auto) and the abi-22 pair `RX_VM_ENTRY_SHAPE` /
`RX_VM_PROGRAM_BYTES` (all four tokens witnessed; AUTO's 4,096 B term
asserted by value); abi 19/21 (the edge dispatch) and 20 (.rxt
composition) stamp nothing — iso-ts keeps 8/4 edges; NO rx_info field
across the six steps, the floor STAYS 16; `pcrec-auto-noisland`
(`-fno-alt-island`, bit 23) as the fourteenth pinned testee — the deny
control moves FOUR stamps on `foo|bar` (islands 1→0, frameless 1→0, shape
forward→plain); registries 72/24 → 74/25 (`alt-island`) · 50 · 45 → 55
(nine VM_ISL_*/VM_INLINE_CHAIN_MAX_BYTES + PCREC_MIN_SCAN_CHAIN); the
altwide ORDER PAIR w-256/srt-256 IDENTICAL on the VM route (292,043 B each;
288d505: 341,201 vs 302,047), I-43's island/chain ratios 0.856/0.812/0.764
reproduced to three decimals, the VM refusal wall moved to 384 < w ≤ 512
(w-384 compiles as an island; refused again under the denial) while the
DFA wall at w-384 is unmoved; reporter v14 (`folds=`, `islands=`,
`shape=<token> (prog: N B)`); make check 4/72/0 · 305/305 · 70+7. NOT YET MEASURED
at 334fd10e: the deny-flag-split AFTER (auto vs noisland on altwide, auto
vs noedge on loglines, the [B33] (3) fold cells, I-37's gcc arm for
O-15 (v)). A prep lane (`b39prep`, 2026-09-05 afternoon) drafted the
d34c9131 re-pin from pcrec's source before any build existed; every
prediction it made was confirmed at the build below.
2026-09-06 (eleventh session): [B39] RE-PINNED to **d34c9131 (abi 23)**
on Frank's ruling (inbox I-52; delta over the prep's 37f5ae02 = test/doc/
check repairs + one `--list-syntax` description, abi 23 unchanged), BUILT
(`pin.sh d34c9131`, build/pcrec-d34c9131), registries re-archived and
`make check` run: `--list-axes` 76/26 — one new axis `cls-fold` appended
after `alt-island` (order 1 `fold`: kind predicate, stamp
`RX_VM_CLS_FOLDS`, no stamp_value, deny `PCREC_NO_CLS_FOLD` bit 24
`-fno-cls-fold`; order 2 `denied`); `--list-definitions` 50 rows
BYTE-IDENTICAL (the sixth pin running); `--list-limits` 56
(`PCREC_MAX_AUTO_DFA_ELEMS` 30000000 inserted after
`PCREC_MAX_SUBSET_ELEMS`, pcrec [LIM-2] N1, the AUTO route's own
DFA-attempt work budget; three rows' override none → flag via the new
raise-only flags `--max-nfa-states`/`--max-dfa-states-goto`/
`--max-subset-elems`, values unchanged; `PCREC_MAX_DFA_STATES_TABLE`
desc "NOT RAISABLE") — every registry delta exactly as the prep
predicted. Shim floor STAYS 16 (abi 23 adds one macro, no rx_info
field): the abi-sabotage arms and every pre-existing stamp row passed
unchanged. `RX_VM_CLS_FOLDS` measured on 35 VM artifacts incl. hybrids
(values {0, 3, 26}), never on 26 DFA ones. Witness `(?i)abc` forced-VM:
folds 3, frameless 1, shape forward, program 634 B, emit 18,045 B,
three `(b | 0x20) == <lower>` test sites, 0 class_bitmap tables; under
`-fno-cls-fold`: folds 0, 0 or-mask sites, 3 bitmap tables, emit
18,196 B (+151); controls `x[ac]y`/`` x[@`]y `` forced-VM: folds 0,
emit 18,261 B each. Corpus witness altwide ci-256 forced-VM: folds 26,
islands 0, frameless 0, shape plain, program 351,053 B, emit 359,502 B
(from 451,050 at 334fd10e: −20.3%, the fold-pair lowering's own
shrink; pcrec reported __TEXT −31% on its own witness), 1,842 test
sites over 26 constants, 0 bitmap tables; under the denial folds 0
(size back up). Size books: every fold-free VM artifact +26 B exactly
(the stamp line; w-256 forced-VM 292,043 → 292,069 B, program bytes
305,686 unchanged), every DFA artifact unmoved against 334fd10e;
w-256/srt-256 still identical. The ONE finding the prep did not
predict: bounded cls-upto-32768's `(?:...)\z` whole-subject form under
auto now overflows on [LIM-2] N1's 30,000,000-element budget
(`RX_ENGINE_WHY` names it: "subset construction exceeds 30000000
elements (N1 auto budget)") where 334fd10e read a 48,000,000-element
K7 budget — 30M<48M so N1 fires first; same outcome
(declined-nullable, VM built), a different limits row by name,
artifact +4 B (18,485 → 18,489); the plain form's >32000 STATE-cap
route unmoved — an ask for pcrec (outbox O-18). The altwide size
census re-derived at d34c9131
(docs/dev/measurements/2026-09-06-altwide-size-census-d34c9131.txt):
VM route median −15.6% vs the 2026-09-02 table, refusal boundary
unchanged (DFA wall w-384, VM wall 384 < w ≤ 512, ci-512 refuses both
routes). Testee ids by the composition rule:
`pcrec_d34c9131_auto-caps-simdna-noclsfold` /
`pcrec_d34c9131_vm-caps-simdna-noclsfold` — sixteen pinned pcrec
configs now. Reporter v15 (`clsfolds=` clause; the `prog:` note
carries I-50 §1's reconcile), 71 reporter tests (unchanged by the
build); make check 4/72/0 · 324/324 (confirmed at the build
— 322 + the two re-aimed N1 rows) · 71+7. The AFTER window is scheduled for 2026-09-06
afternoon: bounded × {auto, vm, vm-in}, loglines × {auto,
auto-noclsfold}, email × {auto, auto-noclsfold}, altwide × {vm,
vm-noclsfold, auto}. Inbox I-34: `RX_VM_FRAMELESS` ships inside STEP 2's abi 16. THE SAME
EVENING [B32] landed as two lanes: `pcrec-auto-noedge` + the `scan_edges` /
`scan_edges_match` covariate pairs on every pcrec compile row (iso-ts 8/4 by
value) + `CELL_CAP` in the window scripts + the cell-length table (b32adp),
and reporter **v12** — the filtered record count in the header (KB-8), the
`(clang cc)` suffix (KB-9), the worst other-core header line, the `edges=`
clause, `quick --vs` on a refused arm (KB-10); 66 reports regenerated
(b32rep). make check 4/72/0 · 253/253 · 66+7. 2026-09-08/09 (seventeenth session, the first as FABLE per I-60): [B13] THE
INTERPRETER STARTED on Frank's go — inbox I-58 (pcrecdev1's cross-review,
APPROVED CONDITIONAL) acked; [B13.1] docs/design/interpreter_v1.md **v1.2**
(I-58's four edits + minors + the §6.5 honesty edit; the r4 cycle closed
with its step-2 pass recorded and a 56/56 by-id completeness check that
found a third dropped finding, charter F9, already applied); [B13.2]
reporter **v16** — P-1 `floor_pattern:` header key, P-2 `giveup_smallest`
rows, cwd-INDEPENDENT provenance paths, 82 reporter tests, every committed
report regenerated and diff-proved (KB-16: the whole-store load is ~750 s /
3.6 GB at 160 records and is memory-killed as a tracked task — detached
runs only); [B13.3] the interpreter's part 1 (Opus lane, ~35 min):
`catalogue/rules.toml` (31 rules), `pcrecbench/interpret.py` + `pcrecbench
interpret`, predictions (`docs/dev/predictions/`), 58 fixtures + goldens,
`make check-interpret` (132 checks, ~30 s, in `make check`; never loads the
store), §10's acceptance 25/25; [B13.4] the `/pcrec-bench-interpret` skill +
three committed `reports/*.interpretation.md` sidecars. **[B13] COMPLETE**
(follow-ups [B41]: regenerate the sidecars at every window's close — they
are stamped against the LIVE index). `make check` at a1960a9: 4/72/0 ·
344/344 · 75+7 · 132. 2026-09-12 (twentieth session): [B42] THE CAPABILITY SURVEY SET chartered by
Frank (wild-provenance patterns, edge cases, capability first-class across
the [B7] roster, compile/size/memory metrics, option-set models, built ON
`.rxt`), researched (docs/dev/research/), designed
(docs/design/capability_set_v1.md v0.2), paneled (R5, 26 findings, all
ratified) and PARKED the same day as a DRIVER of pcrec's `.rxt` format:
docs/design/rxt_needs_v1.md (50 needs, 12 productions, 41 acceptance
checks, six roadblocks; 20 archived parse probes found a NUL silently
truncating a pattern line) went to pcrecdev1 as outbox O-26; the restart
procedure is in plan.md's [B42] row. 2026-10-04: [B122] RE-PINNED to
**c4c70f2c (abi 59)**, pcrec's [OPTLOOP] round 1 (inbox I-127; see the
testees line below and testees/pcrec/CLAUDE.md). 2026-10-07: [B124] RE-PINNED
(lane b124prep) to **60366d747 (abi 65)**, inbox I-133's final pin (see the
testees line below). 2026-10-08: [B126] RE-PINNED (lane b126prep) to
**255bcdd8 (abi 68)**, inbox I-134/I-135 (see the testees line below), and
[B125] built **capability@0.2** (lane b125cap, inbox I-136): long matching /
16 KiB near-miss subjects for evil-alt-nested and trim-nested-star, I-136's
three additions (+7 patterns, +8 throughput subjects, 6,104 expectations), and
two SECOND EXPECTATION METHODS for oracle-give-up triples,
`structural-alphabet` (nomatch-only) and `libpcre2-dfa-fallback`, each with a
whole-set agreement control (docs/design/expectation_methods_v1.md).
2026-10-10: [B135] (lane b135prep, inbox I-140/I-142) RE-PINNED to
**7388f1c0 (abi 73)** AND made **a15fb77b (abi 72)** a second pin ONE window
can measure (`also_pins` + `$PCRECBENCH_PCREC_PIN` + `testee@pin` in
`scripts/run_window.sh`; one cached driver build serves both; see the
testees line below and testees/pcrec/CLAUDE.md "Re-pin at 7388f1c0").
2026-10-10: [B135] (d) (lane b135s3, inbox I-145) RE-PINNED to
**b8337c33 (abi 74, [START-LANDING])**, state 3: `also_pins` =
`a15fb77b`, `7388f1c0` (the cross-window control); `RX_DFA_START`'s closed
set is `{pinned, end-minus-width, landing, reverse-pass, attempt-start}` at
every reader; `-fno-start-width` (bit 53) / `-fno-start-landing` (bit 54) are
DENY_FLAGS + DENY_CONTROLS; I-145's 298-of-734 REPRODUCED EXACTLY (210
end-minus-width / 88 landing, plain form x {caps, nocaps}; the whole-subject
form moves nothing); docs/dev/lanes/b135s3_report.md carries the state-3
window plan (docs/dev/lanes/b135s3_chain.sh, not run).
2026-10-12: [B136] (lane b136prep, inbox I-147/I-148 §1) RE-PINNED to
**6b2dbd3e (abi 76)**, `also_pins` = `00c97769` (abi 75, [REQ-HANDOFF-L1]),
`b8337c33` (BASE): `RX_DFA_PREFILTER` gains `handoff`, `REQ_HANDOFF` carries
K for six one-byte landmarks, abi 76 = the seam helpers static inline; shim
floor STAYS 16; four new deny testees; window plan
docs/dev/lanes/b136_chain.sh (not run); testees/pcrec/CLAUDE.md "Re-pin at
6b2dbd3e".
2026-10-25: [B142] (lane b142prep, inbox I-159) RE-PINNED the WHOLE
roster to **9ae59f5d4 (abi 84)**, `also_pins` = `6b2dbd3e` (00c97769 and b8337c33 retired from the allowlist): EIGHT abi
steps 77-84 (compound, rev-end mark, knowledge-stamp union, part layout, anchor fold, [MEASURE-SET], K128/K129, find-all
iterators) in one adapter change — `struct rx_info` gained `measures`/`next`/`next_n` and the shim floor STAYS 16 (the shim
reads none); three TEXT-READ stamps (`compound`, `iter_retry`, `measures`); pcrec's emit-size definition now excludes the
iterator scaffold (no marker in the text) so the adapter reads pcrec's own numbers via a second fixed protocol token
`--warn-emit-bytes=1`; program identity **v3** (census-side; v2 reads every artifact changed); registries axes 171/50
(+`rev-end-form`, bit 56) · limits 78 · schema 81 · definitions 75 byte-identical; the census (docs/dev/measurements/
2026-10-25-b142prep-census.txt): 1,339 identical / 36 changed / 0 refusal movers, every mover attributed (18 rev-end mark,
4 compound, 2 K128, 12 [FLAG-SPELL] — a no-abi change pcrec did not list); [M4-SUBST] confirmed not an abi event;
catalogue 3.20; docs/dev/lanes/b142prep_report.md. NOT YET MEASURED at 9ae59f5d4: the first window (capability x pcrec-auto/
nocaps per I-154 is the proposal's first tier).
2026-10-27: [B147] (lane b147prep, inbox I-162/I-163/I-166/I-167) RE-PINNED the WHOLE roster to **614d45eb3 (abi 89)**,
`also_pins` = `9ae59f5d4` (6b2dbd3e retired from the allowlist): FIVE abi steps 85-89 (85 skipped by pcrec) — [EMIT-BIDI]
(every artifact byte ASCII; string literals respell `\011` as `\t`), [SCANEDGE-SET] (scan edges on byte-class SETS: 38 bench rows
move, `-fno-scan-edge` restores the old program), [INLINE-C] stage 0 (comment-only) and stage 1b (CALLOUTS COMPILE: syntax
`grp-callout` did-not-compile -> compiles, and the artifact does NOT LINK alone — the adapter now supplies a pass-through
binding in a SEPARATE translation unit per match_api.md 11.2-11.4, recorded as engine_metadata `callout_bindings` +
`callout_binding` = `separate-tu-pass`); `struct rx_info` UNCHANGED, shim floor STAYS 16; registries axes +1 row
(`prefilter-admit` `callout`) · schema +1 (`block callout`) · limits/definitions byte-identical; census
(docs/dev/measurements/2026-10-27-b147prep-census.txt): 1,363 identical / 44 changed / 0 unattributed, 4 refusal movers (the
callout rows); catalogue 3.21; docs/dev/lanes/b147prep_report.md. NOT YET MEASURED at 614d45eb3.
2026-10-30: [B149] (lane b149prep) RE-PINNED the WHOLE roster to **cb32eda28 (abi 93)**, `also_pins` = `614d45eb3`
(9ae59f5d4 retired): FOUR abi steps 90-93 ([INLINE-C] stage 2, [REQRUN-VM], [MEMFN] S3 `RX_DFA_SCAN` `cover`, [K134] trail
compaction); `struct rx_info` UNCHANGED, shim floor STAYS 16; the one adapter change is `cover` in the `dfa_scan` set;
census (docs/dev/measurements/2026-10-30-b149prep-census.txt): 1,186 identical / 325 changed / 0 unattributed / 0 refusal
movers; registries axes 176 (+4 rows) · definitions/limits byte-identical · schema +1; catalogue 3.22;
docs/dev/lanes/b149prep_report.md. NOT YET MEASURED at cb32eda28.
2026-12-08: [B154] (lane b154prep, inbox I-181) RE-PINNED the WHOLE roster to **6a59f8296 (abi 114)**, `also_pins` =
`d6c5e71a5` (cb32eda28 retired): abi 113 [K175] (.rxt only) + 114 K178 (never-match -> `empty`/`nomatch` DFA), plus three
NON-abi movers (K177 DFA-size decline to the VM, K179 NFA-cap decline, [REQ-LOOKAROUND] L2); NEW `compiler` axis (the pin
build's `pcrec-harness --harness=product`, [CHECKERS] U3's lever) and three `pcrec-auto-lookprod[-norevend|-utf8]` testees;
census docs/dev/measurements/2026-12-08-b154prep-census.txt: 19,352 identical / 114 changed / 89 refusal movers / 0
unattributed; lever + `-fno-long-lookaround-dfa` == default on 96/96 lookaround rows; catalogue 3.24;
docs/dev/lanes/b154prep_report.md, testees/pcrec/CLAUDE.md "Re-pin at 6a59f8296".
2026-12-12: [B156] (lane b156prep, inbox I-185) RE-PINNED the WHOLE roster to **8ebbb8813 (abi 115)**, `also_pins` =
`6a59f8296` (d6c5e71a5 retired): ONE abi step 115, [CHECKERS] U3 3d-C's "one twin rule" (`static <p>__<entry>` bodies,
exported forwarders) -- the scan-edge counter now classifies the twin bodies (without it every scan-edge artifact was
REFUSED); `RX_ENGINE_SEL` gains `declined-lookaround-dfa` (lever-only); programs move with NO abi step (D207: 3d-A/3d-B
on the lever, K182/K185 on 5 default capability rows); registries axes 185/50 · limits 83 · definitions/schema
byte-identical; run-list census docs/dev/measurements/2026-12-12-b156prep-census.tsv; catalogue 3.25;
docs/dev/lanes/b156prep_report.md, testees/pcrec/CLAUDE.md "Re-pin at 8ebbb8813".
2026-12-14: [B159] (lane b159repin, inbox I-189) RE-PINNED the WHOLE roster to **9d90cb691 (abi 116)**, `also_pins` =
`8ebbb8813`, `6a59f8296`: [CHECKERS] U3 step 4, the lookaround DFA is the DEFAULT, `-fno-long-lookaround-dfa` the public deny,
`--harness=product` RETIRED (both binaries refuse it); `lever_pins` refuse the three lookprod testees by name at the main pin
(arm C `pcrec-auto-lookprod-norevend@6a59f8296` keeps the compiler axis); new `pcrec-auto-nolookdfa[-utf8]`; shim floor
STAYS 16; the deny arm == the 8ebbb8813 default on 846/846 compiled rows (0 differ); both-arms census 96 differing rows =
29 patterns = the 24 + the 5 lookflip@0.2 patterns; registries axes +1 row (`span-vector-q16`), limits/definitions/schema
text-only or identical; catalogue 3.26; docs/dev/lanes/b159repin_report.md. NOT YET MEASURED at 9d90cb691.
Manager sessions start with the
`pcrec-bench-manager` skill (.claude/skills/).

## MANDATE: repository scope

Work in this project touches ONLY the two mandated repositories
(~/pcrec-bench and ~/pcrec). Session-temporary files go in the session
scratchpad, never committed. Subagents inherit this mandate; state it in
their task briefs.

**~/pcrec is READ-ONLY from here** (docs/dev/decisions.md BD2): read its
docs, harnesses and corpora freely; never write to its main, branches,
`worktrees/` or build trees. Changes pcrec-bench needs in pcrec go to the
pcrec manager session as a request. pcrec does not touch this repo
(pcrec D52: dependencies live here, never there).

## Two sessions, one box (2026-08-24)

A pcrec manager session (`pcrecdev1`) and this project's (`pcrecdev2`)
may run concurrently on the same 12-core box. Rules (BD3, all measured
lessons): ONE heavy suite on the box at a time — announce heavy runs to
the other session first; the box's CPU-bounded checks lie under load, so
bench on a quiet box and record load in the artifact; large scratch under
the session scratchpad or `/var/tmp`, never `/tmp` root (7.6 GB tmpfs,
per-user quota); NEVER `pkill -f` — kill by PID with the cwd verified;
report a pcrec test failure to the pcrec session before concluding
anything from it; `gnutimeout` on every command of uncertain length.

## What this repo is

Versioned test sets (feature spread, backrefs, hazard classes, big
subjects, real-world shapes), one thin adapter per open-source engine, a
standardized per-testee output artifact with compile and match time
separated and its environment recorded, and a static comparator over
artifacts whose scoreboard excludes wrong answers. Read APPROACH.md first
— the maintained high-level statement — then docs/design/requirements.md
for every ruling in detail.

What it is NOT: pcrec's regression gate (pcrec keeps its own absolute
floors in tests/bench/compare). Dependencies (engines, build systems,
bindings) live here, vendored or system, pinned either way.

## Where things are

- `APPROACH.md` — the MAINTAINED high-level statement (mission, how the
  bench works, architecture, focus); kept current with the requirements,
  details in the files it references (Frank, 2026-08-25).
- `pyproject.toml`, `requirements.txt` — the python project files (BD4).
- `docs/dev/` — plan.md (grep'able `[Bn] STATE:` rows), plan_completed.md,
  dev_journal.md (append-only), decisions.md (BDn), pcrec_references.md
  (the map of every pcrec document this project depends on), wake.md
  (gitignored hand-off brief), upstream_findings.md + upstream/
  (the upstream-findings pipeline, [B103]). See docs/dev/CLAUDE.md.
- `docs/design/` — living design notes (requirements, the record schema,
  set format position, adapter notes, measurement dirs). See its CLAUDE.md.
- `schema/` — the RECORD format at **v1.11** (v1.11 [B148] L1 the `call-stream` regime, `match_row.stream`, `testee.assist` + the `assist-v<NN>` identity token, rule `v1.11-group` (a `call-stream` trial timed at `iterations >= 1`, gate_shape_v14.md 3.8), X47-X53, docs/design/unusual_set_v1.md 7.4; v1.10 [B145] the second program hash `program_sha256_v3` beside `program_sha256` (which keeps meaning v2 FOREVER), rule X46; a program identity is compared ONLY through `pcrecbench/identity.py` `same_program` -- v3 when both rows carry it, else v2, never one against the other -- and every identity verdict states its criterion (BD13 amendment); v1.10 [B144] the trial-agreement rule `v1.10-group`: a `substitution` trial is timed at `iterations >= 1`, X32 versioned by the record's `schema_version`, gate_shape_v14.md 3.7; v1.9 [B140] the `substitution` regime, `testee.invocation` library/process, `match.subst`/`.process` incl. the `| wc -c` sink, X36-X45; v1.8 [B137] `environment.cpu_isa` + X35; `pcrecbench import` / `machines` land a foreign host's records, `pcrecbench/importer.py`; v1.6 [B44] `testee.grain`;
  v1.7 [B88] the `sha256` engine_metadata declaration type, pcrec's
  `program_sha256`): `record.schema.json` (JSON
  Schema draft 2020-12), `validate.py` (the validator the harness and the
  reporter share; rules X1..X33), `check_fields.py`, `check_rules.py`, and
  `examples/` + `examples/bad/` (records that must validate, and sabotaged
  ones that must not). Designed in `docs/design/record_schema.md`; the
  record TIERS (`pinned` / `scratch`) are its §6.8; free text fields
  (`note`, `patterns[].canonical_text`, …) are capped at 1,048,576
  characters, a hygiene bound ([B30], KB-7). See its CLAUDE.md.
- `pcrecbench/` — the HARNESS package: `harness.py` (run a cell; the
  v1.4 pre-flight, `derive_status`, the trial-agreement block),
  `subbench.py`, `adapters.py` (the interface + **the driver protocol, in
  full, at the top of the file**), `driverrun.py`, `record.py`, `store.py`
  (the two tiers, the `.canonical` marker), `reduce.py` (the set-grain
  reduction `quick` and the reporter share), `quiet.py`, `env.py`,
  `oracle_pcre2.py`, `report.py` (the reporter, [B5]), `interpret.py`
  (THE INTERPRETER, [B13] — the deterministic fact-finder over a report
  TSV + `store/index.tsv`), `__main__.py` (the CLI: `run`, `quick`,
  `index`, `quiet`, `testees`, `report`, `interpret`). Specified
  by `docs/design/harness_contract.md`. See its CLAUDE.md.
- `bench/<name>/` — the SUB-BENCHES: sidecar, patterns, deterministic
  generators + sha256 manifests, oracle-verified expectations, engine
  notes. `bench/email/` is the RFC 5322 specimen; `bench/loglines/` is the
  log-line search set ([B11.1]) -- mostly-FAILING log text, shaped around
  whether PCRE2's required-code-unit dismissal is available for a pattern,
  and the measurement pcrec's [OPT-5] is built or not on; `bench/bounded/`
  is the bounded-repeat set ([B11.4]) -- the compile axis as a count
  ladder with the refusal as a first-class outcome, the match axis as
  everyday shapes with near-misses that fail at the last repetition.
  `bench/altwide/` is the wide-alternation set ([B11.2], 2026-09-01; **@0.2** since [B31], 2026-09-02: 0.1 byte-identical + the dense w-96/128/192/384 ladder, the seven structure arms twinned at 256 (incl. `srt-256`, the ALTCLS order pair as two COMPILED artifacts), `s-256`/`s-512`, 33 patterns / 44 subjects / 2,772 expectations, P9-P18) --
  branch count as a ladder (8..4096) crossed with the first-byte / prefix /
  suffix structure that decides PCRE2's start optimization and pcrec's
  DFA/prefilter route; libpcre2's own compiled-size ceiling caps the ladder.
  `bench/syntax/` is the SYNTAX CENSUS ([B36], I-42; built 2026-09-05,
  MERGED 2026-09-06 on Frank's clear, I-52): 95 patterns in 18 mechanism
  families, one construct each in a plain body (incl. the five fold-pair
  witnesses for the abi-23 [FORM-CHAR] AFTER), enumerated from pcrec's
  `--list-syntax` registry seed — authored from the 334fd10e seed,
  RE-SEEDED at 9a1583ba (= the [B39] pin d34c9131 minus the seed file;
  one description row moved, no machine-read column) — (`coverage.tsv`
  derived from the table x the seed, every one of 138 rows accounted for
  by name), 42
  typed short subjects + a 64 KB-1 MB size sweep, the outlier rule R0-R7
  and P1-P13 stated in NOTES.md before any run, a utf sibling set left
  room for. `make check`'s generic gates enumerate `bench/*/` rather than naming a
  set. `bench/utf8/` is the UTF-8 ENCODING set ([B77], built U3-U5
  2026-09-25/26): 75 members + the floor in six encoding-dependence
  families over five generated script corpora, oracled under `PCRE2_UTF`
  (+ `PCRE2_UCP` per declared pattern), 7,350 expectations, `prp-ingreek`
  a declared oracle refusal, R0-R8 and P1-P11 in its NOTES.md.
  See their CLAUDE.mds.
- `testees/<name>/` — the ADAPTERS (since [B77] U2, 2026-09-25, every
  UTF-8-capable engine also carries a CHARACTER-mode sibling whose
  testee_id is its byte sibling's plus `_utf8`: `pcre2-utf-interp`/
  `-jit`/`-dfa`, `pcrec-{auto,nocaps,vm,vm-in}-utf8` (`-e utf8`, the FIFTH
  `compose_config_extra` part), `re2-utf8`, `onig-utf8`,
  `vectorscan-block-nosom-utf8` — twenty pinned pcrec configs; the
  declarations rest on docs/dev/measurements/2026-09-25-b77u2-utf8-witness-census.txt;
  since [B92], 2026-09-26, `vectorscan-block-som` (HS_FLAG_SOM_LEFTMOST
  always set) wires a REAL first-match span and a real non-overlapping
  NMATCHES at full grain — Frank's ruling on capability_set_v1.md 5.6,
  option (b) — beside `vectorscan-block-nosom`'s unchanged boolean-grain
  fast path; docs/dev/measurements/2026-09-26-vectorscan-som-vs-nosom-census.txt
  is the SOM-only compile-restriction census; since [B99], 2026-09-26,
  `vectorscan-block-som-utf8` (SOM + HS_FLAG_UTF8, never UCP) with its own
  witness census (2026-09-26-vectorscan-som-utf8-witness-census.txt: `(*UCP)\w+`
  over Cyrillic compiles under nosom-utf8 but SOM refuses it, "Pattern is too
  large"), and vectorscan-block-som on capability's `ext bench` roster — see
  testees/vectorscan/CLAUDE.md):
  `pcre2/` (interp, jit) and `pcrec/`
  (auto, nocaps, vm, the `-in` variants, the three `-clang` siblings and
  the two `-bigcap` siblings — both emitted-size caps raised to 8 MiB via
  pcrec's raise-only flags, an identity in the testee_id ([B31]) — and
  `pcrec-auto-noedge` (`-fno-scan-edge`, [B32]; every pcrec compile row
  also carries the `scan_edges` / `scan_edges_match` covariate pairs) —
  `pcrec-auto-align64` (`cflags = ["-falign-functions=64"]`, [B35]; pcrec
  I-39 (v)'s layout probe — OUR OWN phase-2 flags, never passed to pcrec) —
  and `pcrec-auto-noisland` (`-fno-alt-island`, [B37]: the [ENG-ISL]
  alternation island denied at the same pin, the island's BEFORE on
  altwide) — and `pcrec-auto-noclsfold` + `pcrec-vm-noclsfold`
  (`-fno-cls-fold`, [B39]: the [CC-DIFF]-adjacent case-fold lowering
  denied at the same pin, the fold's BEFORE) — and `pcrec-auto-noreqbyte`
  (`-fno-req-byte`, [B101]: [OPT-REQBYTE]'s pre-check denied at the same
  pin, inbox I-111's owed twin) — and `pcrec-{auto,vm}-nolitrun`
  (`-fno-lit-run`, [B108]: [OPT-LITSCAN] S2a's VM literal-run compare
  denied at the same pin, S2a's BEFORE), `pcrec-{auto,vm}-noaltclsfactor`
  (`-fno-altcls-factor`: the pre-existing [OPT-ALTCLS] stage-2 axis's
  first pinned testee, for I-113 §7.1's factoring x lit-run 2x2),
  `pcrec-{auto,vm}-noaltclsfactor-nolitrun` (the 2x2's fourth corner) and
  `pcrec-vm-noreqbyte-noreqrun[-nolitrun]` (I-113 §7.2's L-sweep rows,
  both whole-window pre-checks denied so a failing subject reaches the
  VM compare under test; thirty-nine pinned pcrec configs, incl. eight
  `pcrec-{auto,vm}-o{0,1,3,s}` ([B117], the compilee optimization-level
  axis, prep only), four `-utf8` pcrec siblings and the `align64loops`
  placement-twin pair ([B110]) since the count below was last stated —
  at a pinned commit — **614d45eb3, abi 89** ([B147], 2026-10-27, lane
  b147prep, inbox I-167; `also_pins` 9ae59f5d4; testees/pcrec/CLAUDE.md "Re-pin at
  614d45eb3"). Before it, **9ae59f5d4, abi 84** ([B142], 2026-10-25, lane
  b142prep, inbox I-159; `also_pins` 6b2dbd3e; testees/pcrec/CLAUDE.md "Re-pin at
  9ae59f5d4"). Before it, **6b2dbd3e, abi 76** ([B136], 2026-10-12, lane
  b136prep, inbox I-147/I-148; `also_pins` 00c97769 (abi 75) + b8337c33;
  testees/pcrec/CLAUDE.md "Re-pin at 6b2dbd3e"). Before it, **b8337c33, abi 74** ([B135] (d), 2026-10-10, lane
  b135s3, inbox I-145; pcrec main with [START-LANDING] SL1-SL4: the RECOVER
  slot gains `end-minus-width` and `landing` (no reverse machine), deny bits
  53/54; ONE abi step; `struct rx_info` unchanged, shim floor STAYS 16;
  registries axes main 161/49 -> 163/49, the rest byte-identical; census
  docs/dev/measurements/2026-10-10-b135s3-census.txt: 298 of 734 plain-form
  rows move, 0 of 734 whole-subject rows; docs/dev/lanes/b135s3_report.md;
  testees/pcrec/CLAUDE.md "Re-pin at b8337c33"). Before it, **7388f1c0,
  abi 73** ([B135], 2026-10-10, lane
  b135prep, inbox I-140/I-142; pcrec main with [OPT-REVEND] L1 + L2 with
  stage 2; docs/dev/lanes/b135prep_report.md; `a15fb77b`, abi 72, is the
  BEFORE and a declared `also_pins` entry. FIVE abi steps: 68->69
  [DEC-VAR-ATTRIB] + [DEC-COLLAPSE-WASTE] (two stamp VALUES), 69->70 [MEMFN]
  R4e'.0b (`<fn>__body` heads, +139..+323 B per artifact, no stamp), 70->71
  [MEMFN] RQ-3 (`RX_SIMD_GUARDED_BYTES`, every artifact, always 0, +52 B
  everywhere), 71->72 [MEMFN] R-12 VMLAZY (lazy rmin respell), 72->73
  [OPT-REVEND] (`RX_DFA_SCAN` `rev-end`, the generated absence rule:
  `RX_DFA_START` `attempt-start`, `RX_DFA_MATCH` `nomatch`; `-fno-rev-end`
  bit 52, the new `locate` axis, a DENY_FLAGS + DENY_CONTROLS row and NO
  pinned testee: the denial reproduces a15fb77b's `.text` and sizes byte for
  byte on every rev-end witness, and 291 of 291 compiled census rev-end rows
  reproduce its v2 identity). `struct rx_info` unchanged, shim floor STAYS
  16. Registries: axes 136/46 -> 161/49 (157/48 from [DEC-FALLBACK], I-140,
  not an abi event; +4 rows/+1 axis REVEND), limits 73, definitions 75,
  schema 79 byte-identical. Census (docs/dev/measurements/
  2026-10-10-b135prep-census.txt): 1,468 rows, 744 identical / 621 changed /
  97 refused-both / SIX refusal movers (altwide w-1024, w-2048, s-2048,
  s-4096, clsa-1024, clsd-1024 whole-subject forms compile now). Catalogue
  3.17. Before it, **255bcdd8, abi 68** ([B126], 2026-10-08, lane
  b126prep, inbox I-134/I-135; pcrec main with [NULLABLE-ANCH] 02db3811 +
  [MEMFN] R4h, compiler-identical to 02db3811; docs/dev/lanes/
  b126prep_report.md. THREE abi steps: 65->66 [ART-POSS-ARMS]
  (`RX_VM_POSS_ARMS`, a mask on every VM artifact -- 0x1 A0 / 0x2 A1 / 0x4
  B; `-fno-poss-ctx-follow` bit 50, ENGINE-SELECTING, and
  `-fno-poss-bref-first` bit 51 as DENY_FLAGS + DENY_CONTROLS, no pinned
  testee), 66->67 [MEMFN] R4h layout normalization (564 census rows change
  text, compiled `.text` identical 94/94 on a sample; sizes per row,
  `B126_R4H`; v2 program identity is blind across abi 67, so the
  cross-abi-67 identity arms compare compiled `.text`), 67->68
  [NULLABLE-ANCH] (`empty_admits`, an `--emit-facts` row nothing here
  reads; evil-alt-nested and trim-nested-star go `declined-nullable-default`
  -> `selected`, prefilter none -> hybrid). `struct rx_info` unchanged,
  shim floor STAYS 16. Registries: axes 131/44 -> 136/46 (the two poss
  axes + cf3ffaac's 18 `kind` cells predicate->list and one `applies`
  correction), limits 72 -> 73, definitions/schema/syntax byte-identical.
  Census (docs/dev/measurements/2026-10-08-b126prep-census.txt): 1,380
  rows, 691 identical / 586 changed / 103 refused-both / 0 refusal movers;
  step 66 moves six bench patterns, not pcrec's three. Catalogue 3.16).
  Before it, **60366d747, abi 65** ([B124], 2026-10-07, lane
  b124prep, inbox I-128..I-133 -- pcrec main with lane/k93tri merged:
  K93/K95 + [MEMFN] R4c′; prepared at the compiler-identical 5ff21faca
  (k93tri's tip) and re-diffed at the final pin: registries byte-identical,
  every census row program-identical; docs/dev/lanes/b124prep_report.md.
  SIX abi steps: 59→60 [K82] (A)+(C)
  (`req-admit` table, `-fno-req-set-lead` bit 45), 60→61 [K82] (B)
  (`RX_REQ_HANDOFF`, `-fno-req-handoff` bit 46), 61→62 [START-SET] stage 2
  (`RX_VM_START_SCAN`, the VM hat, `-fno-start-set` bit 47), 62→63 [MEMFN]
  R4a′ (`RX_MEMFN_FORMS`/`_LIBC`), 63→64 [START-SET] stage 3 (the DFA hat,
  `first-memchr-bounded`/`first-class-bounded`), 64→65 K92 (derived
  `.flags` mask); `struct rx_info` unchanged, shim floor STAYS 16. FIRST pin
  whose `--list-axes` carries a `#section` block (`#section memfn`, 0 rows):
  every reader selects the MAIN table. Registries axes 119/41 → 131/44
  (main), definitions/limits/schema byte-identical. New pinned pair
  `pcrec-{auto,vm}-nostartset`; `check_b124_stamps`; catalogue 3.15.
  Census (docs/dev/measurements/2026-10-07-b124prep-census.txt, at the
  prep pin 5ff21faca, program-identical to the final one): 1,380
  rows, 561 identical / 716 changed / 103 refused-both / 0 refusal movers /
  0 K93 movers; 712 restored by the three denials, 4 = [K82] (C)). Before
  it, **c4c70f2c, abi 59** (re-pinned from fc719ca4,
  2026-10-04, lane b122repin, inbox I-127 — pcrec's [OPTLOOP] round 1, NINE
  abi steps: 50→53 [CLS-TREE] S2 (VM byte classes through the kit's ROWS;
  scan-edge `kit`/`fold` bodies at --tune=-2/-1 only; the range test
  respelled, -4 B per site), 53→54 K79+K80 (canonical-prefix selection, a
  no-op at our `-p rx`; the abi-valued mixed-abi guard, dropped by
  program_identity v2), 54→55 K78 (DFA dead-group fill on success paths),
  55→56 [OPT-HYB-RESEED-FORM] A1 (`RX_VM_RESEED "anchored"`), 56→57
  [OPT-VEDGE] (`-fno-view-edge` bit 42; the `\z` whole form takes the scan
  edge), 57→58 [OPT-LITSCAN] S4 C1 (`-fno-run-overlap` bit 43; NEW stamp
  `RX_RUN_WORDS`, every artifact), 58→59 S4 C3 (`-fno-req-run-fold` bit 44;
  `RX_REQ_RUN`'s `/mask`, the adapter's req_why iff widened). `struct
  rx_info` byte-identical, shim floor STAYS 16. Registries axes 108/38 →
  119/41, limits 70 → 72, definitions/schema byte-identical. Size books:
  `B122_FLAT_TERM` 224 + `B122_RANGE_SITE` -4/site + per-witness C1/C3
  residuals, measured. `check_b122_round1_stamps` (each deny arm == the
  fc719ca4 program by v2 identity), three DENY_FLAGS/DENY_CONTROLS, no new
  testee; catalogue 3.14. Census (docs/dev/measurements/
  2026-10-04-b122-census.txt): 1,380 rows, 815 identical / 462 changed /
  103 refused-both / 0 refusal movers, every change attributed). Before
  it, **fc719ca4, abi 50** (re-pinned from a32bc86e,
  2026-09-30, lane b118repin, inbox I-122 — NINE abi steps in one merge,
  not the one step I-122's own text assumed (our prior pin was a32bc86e,
  not I-122's stated d6cb0bb4): 41→42 K69/[PATFACTS] 3.5 (an internal
  nullability refactor, answer-identical, no stamp/field), 42→43
  [OPT-LITSCAN] F5 (the VM literal-run floor 2→3), 43→44 [FIND-TIE] (the
  necessary run's tied-byte scan pick moves leftmost→rightmost — a real
  corpus mover, `wild-secrets-github-pat`'s `dfa_prefilter` `run-pinned-
  bounded`→`offset-set-bounded`, `req_why` `dominated`→`emitted`), 44→45
  [UCP] U0+U1 (the `ucp` module; `PCREC_UCP` a BIT inside the existing
  `rx_info.flags`, not a new field — reads 0 everywhere here), 45→46
  [UCP] U2 (`A_CTX` context nodes: a single-character capture/assertion-
  free lookaround now folds into the DFA, moving `RX_ENGINE`'s value on
  qualifying witnesses — `-fno-ctx-node` bit 35 restores it; a
  pre-existing corpus-shaped `STAMP_CASES` witness,
  `(?=x)(?:foo|bar|baz)`, is exactly this shape and is widened to
  `(?=foo)(?:foo|bar|baz)` to keep testing VM islands under `auto`),
  46→47 K73 (a) (default UTF-8 start skips leading continuation bytes;
  byte encoding provably unaffected), 47→48 [CLS-TREE] S4 + [OPT-CLSPACK]
  as ONE abi event (wide-class VM kit form + a shared packed atom table
  at ≥11 table-read classes — found and fixed a stale assumption in
  [B39]'s own cls-fold deny control: altwide ci-256's denied arm now
  packs into ONE atom table instead of 26 bitmaps), 48→49
  [OPT-HYB-RESEED] (the VM hybrid's adaptive per-call retry, five-token
  `RX_VM_RESEED`; MOVES REAL VM PROGRAM BYTES on witnesses whose row is
  genuinely adaptive, not just a stamp line — K41 witness 2 +139 B,
  `winpath-near-miss` +139 B, `tag-pair-match` +140 B, individually
  re-measured), 49→50 [UTF-VALID] (`<prefix>_valid_upto`, a FUNCTION not
  a field, on every artifact; `-futf-check`/`-fstartpos-guard=align`
  both default off; `RX_UTF_CHECK` the one stamp with a flat size term
  on every artifact — `B118_UTF_VALID_DFA_TERM`/`_VM_TERM`/
  `_VM_HYBRID_TERM`, 381/431/460 B). `struct rx_info` gains NO member
  across the whole span — the shim floor STAYS 16. Registries: the
  biggest `--list-axes` growth yet (93/33 → 108/38, five new axes —
  `ctx-node`/`cls-kit`/`cls-pack`/`hyb-reseed`/`utf-check`) and, for the
  first time since cd371441, `list_definitions.tsv` is NOT
  byte-identical (50 → 75 rows, all [UCP]'s own producers);
  `list_limits.tsv` 64 → 70, `list_schema.tsv` 78 → 79. D135
  (`4ee4a90a73`, size-cap ladder rework, no abi event, I-122's own
  named trigger) CONFIRMED: a new last rung drops the VM hybrid's
  prefilter instead of refusing (`RX_VM_PREFILTER_WHY`); I-122's own
  witness, `(\p{Xwd})` under `-e utf8`, flips 1,026,586 B refused →
  31,300 B compiled (not itself a bench pattern; the roster-wide flip
  census is `docs/dev/measurements/probe_b118_census.py` Part B). No new
  pinned testee (four new `DENY_FLAGS` entries only); catalogue 3.13.
  `check_mechanism_stamps` 129/129, `check_deny_flag_controls` 18/18. No
  store/reports write, no timing — [B117]'s own trigger, the manager's
  window. Before it, **a32bc86e, abi 41** (re-pinned from 751b9c6d,
  2026-09-27, lane b108repin, inbox I-113 — TWO abi steps: 39→40
  [FINDINGS] B1 (the byte-rate accessor + `default.rxt` data tier;
  `<PREFIX>_FINDINGS` + `rx_info.findings` APPENDED at the struct's end
  on every artifact, byte-mode programs unchanged, +385 code bytes each
  — MEASURED, matching pcrec's own number exactly), 40→41
  [OPT-LITSCAN] S2a (a VM literal run of two-plus one-byte literals, and
  an alternation island's single-child trie chain, becomes ONE bounds
  check plus one constant-length memcmp (P4) instead of a per-byte
  compare chain — new axis `lit-run` bit 33, `-fno-lit-run`, masked out
  of `rx_info.flags`; NULL on every DFA-routed cell; answer-identical by
  construction). `struct rx_info` gains only the one appended `findings`
  field (no `rx_info` mirror for `RX_VM_LIT_RUNS`, D77's own precedent),
  so the shim floor STAYS 16 (both abi-sabotage arms unchanged).
  Registries: axes 91/32 → 93/32 (the two `lit-run` rows), limits
  62 → 64 (`PCREC_MAX_FIND_COUNT` / `PCREC_FIND_FLOOR_PPM`), definitions
  and schema BYTE-IDENTICAL (50 / 78 rows). The acceptance mover
  `wild-datetime-datefinder-alternation` under `--engine=vm`, refused at
  751b9c6d (666,249 code bytes > the 500,000 cap under this project's
  `--features all` protocol), COMPILES at a32bc86e (482,765 code bytes,
  `vm_lit_runs 826`) — confirmed against BOTH binaries directly. The
  compile-only census over capability@0.1's four-config population
  reproduces I-113's own bench manifest EXACTLY (186 identical / 63
  changed / 5 refused-both / 2 refusal-mover;
  docs/dev/measurements/probe_b108_census.py, archived
  2026-09-27-b108-census.txt) — v2 program identity needs no change for
  [FINDINGS] B1 (its own rx_info-block-drop rule already hides it). Size
  books are NOT flat: two new constants (`B108_FINDINGS_STAMP_LINE` 385
  both engines, `B108_VM_LIT_RUNS_STAMP_LINE` 25 VM-only at any
  run-free/denied count) cover the non-collapsing population; every VM
  artifact stamping a literal run was RE-MEASURED individually (the
  altwide island witnesses shrink 34-56%, `wild-secrets-github-pat`'s
  hybrid VM body shrinks net -1150 B, `nested-comment-rec` nets a
  SHRINK). Two derived findings re-measured rather than patched: I-43's
  altwide island/chain code-byte ratio INVERTS (0.856/0.812/0.764 →
  1.3105/1.3206/1.3561 — the chain's per-branch runs now collapse more
  than the island's shared trie), and the altwide VM refusal wall moves
  a SECOND time, 384<w≤512 → 1024<w≤2048 on both the island and the
  `-fno-alt-island` chain routes (the DFA wall, untouched by a VM-only
  mechanism, stays 512<w≤1024). `check_mechanism_stamps` 129/129,
  `check_deny_flag_controls` 18/18. Catalogue 3.12. No store/reports
  write, no timing — the measurement window is the manager's. Before it,
  **751b9c6d, abi 39** (re-pinned from 02902356,
  2026-09-27, lane b104repin, inbox I-112 — TWO abi steps: 37→38
  [OPT-REQRUN-ENC] stage 2 (43039d4e: the necessary run's `!bytekey`
  decline — the fallback used under every encoding `req_byte`'s own
  byte-frequency prior is not keyed to, `-e utf8` today — moves from
  LEFTMOST to RIGHTMOST, matching `rb_pick`'s own `!bytekey` fallback
  exactly; byte encoding untouched by construction), 38→39 the K68 fix
  (d911def7: `rx_info.flags`'s `strategy_denials` mask gains bits
  28/29/30 — `-fno-vm-anchor-bound`/`-fno-end-window`/`-fno-req-byte`,
  which moved five bytes of `.flags` on every artifact including ones
  the flag cannot act on, our own I-111 fact 4/K68 finding, now FIXED — a
  reflection-surface fix, no answer or program move). No new stamp,
  `struct rx_info` byte-identical, the shim floor STAYS 16. Registries
  (axes 91/32, definitions 50, limits 62, schema 78) BYTE-IDENTICAL to
  02902356's. The seven `-e utf8` `pcrec-auto` lit-* stamps I-112
  predicted confirmed BY VALUE (é@→64/`c3a940@2`, @é→169/`40c3a9@2`,
  `user@例え.jp`→136/`7240e4be8be38188@7`, Москва→176/`d181d0bad0b2d0b0@7`,
  日本語→158/`97a5e69cace8aa9e@7`, café→169/`636166c3a9@4`,
  Straße→101/`53747261c39f65@6`) — `RX_DFA_PREFILTER` on the same seven
  still `memchr`/`offset-set` on the literal's UTF-8 LEAD byte
  ([OPT-LITSCAN] F3, filed 2026-09-27, NOT yet fixed — the DFA
  candidate-start scan is a separate mechanism the abi step did not
  touch). K68's `.flags = 0ULL` confirmed on default and all three
  denied arms (under `--features all`; pcrec's own fix commit quotes
  their own default flags reading `1073741826`/`536870914`/`268435458`
  in turn before the fix, baseline `2`). The
  compile-only census over I-111's own two populations (bench_pop 650 +
  capability@0.1 384 = 1,034) reads 964 identical / 70 refused-both / 0
  changed / 0 refusal-mover — CONFIRMING I-112's own "0 changes
  anywhere" on byte encoding. Catalogue 3.11.) Before it,
  **02902356, abi 37** (re-pinned from ce658cb7,
  2026-09-26, lane b101repin, inbox I-111 — FOUR abi steps: 33→35 K65/K66
  (27a63314: on a VM route with no DFA scan the pre-check tests the WHOLE
  necessary set / the whole run), 35→36 [OPT-LITSCAN] S1 steps 1-5
  (0bb87eda: G1 widened, `RX_REQ_WHY` emitted→dominated wherever the DFA's
  offset-skip prefilter verifies the run, and TWO new `RX_DFA_PREFILTER`
  values `run-pinned`/`run-pinned-bounded` with axis bit 32
  `-fno-run-prefilter` — the registry's first `|`-joined deny,
  `-fno-offset-skip|-fno-run-prefilter`), 36→37 S1 step 6 (42ee828f: the
  run pre-check a file-scope `rx_reqrun` block); no new stamp, `struct
  rx_info` byte-identical, the shim floor STAYS 16. Registries: axes
  89→91/32 (the two run-pinned rows), definitions 50 and limits 62
  byte-identical, schema 73→78 (pcrec's [FINDINGS] B0 `.rxt` rows, not an
  abi step). I-111's bench census reproduced DIGIT FOR DIGIT (650 = 403
  identical / 59 refused / 10 K65K66 / 6 K65K66+S1STEP6 / 110 S1BUILD /
  62 S1STEP6, zero refusal movers; docs/dev/measurements/
  2026-09-26-b101-census.txt); size books measured per witness at all
  five builds, no flat term. Catalogue 3.10.) Before it,
  **ce658cb7, abi 33** (re-pinned from 6ef76820, 2026-09-25, lane
  b90repin, inbox I-108 — TWO abi steps: 31→32 is pcrec's [VAR] module
  (`${name}` caller variables, D121; NOT in I-108's text): `rx_var` +
  two appended `rx_ctx` members + `PCREC_ERR_UNSET_VAR` + two appended
  `rx_info` members on EVERY artifact (+1001 B, `B90_VAR_ABI_BLOCK`),
  `--features all` now including `vars` (no bench pattern contains `${`,
  checked), and the backreference compare generalised
  (`rx_bref_match` → `rx_span_match`) so every BACKREFERENCE artifact's
  program changed; 32→33 is K64 fix A (G2's VM arm declines the
  pre-check only for an exact hybrid or a frameless program): the six
  forced-VM framed one-attempt capability artifacts read `RX_REQ_WHY
  "emitted"` (+1150 / +1578 B, measured), fix A's two arms as
  controls. The shim floor STAYS 16 (it reads neither new `rx_info`
  member; both `rx_ctx` builders now zero `vars`/`nvars`). Registries:
  axes 89/32 and definitions 50 byte-identical, limits 60→62 (the two
  VAR limits), schema 71→73 (`block var`/`var-unset`). Census
  (capability, 3 configs × 64 × 2 forms): 325 program-identical / 48
  changed / 11 refused — the 12 K64 rows and 36 backreference rows on
  ALL configs, so I-108's "auto program-identical" holds EXCEPT the six
  backreference patterns. [B88] rides it: `program_sha256` on every
  compile row, record schema v1.7. Catalogue 3.8. Before it,
  **6ef76820, abi 31** (re-pinned from b1885a83, 2026-09-23, lane
  b84repin, inbox I-102: the [OPT-PRECHECK-ADMIT] merge — one new
  stamp, `RX_REQ_WHY`, unconditional on every artifact of both engines,
  a closed four-token set (`none`/`emitted`/`one-attempt`/`dominated`)
  naming the EMISSION of the req_byte/req_run pre-check beside their own
  ANALYSIS; `struct rx_info` byte-identical, shim floor stays 16;
  deliberately NOT an axis (no flag, no bit — pcrec's own tuning.md
  §2.29), confirmed structurally: all four registry surfaces
  byte-identical. All four tokens confirmed by value on hand-chosen
  witnesses (incl. a new `\[` "dominated DFA (G1 identity)" kind — one
  `memchr(…, 91, …)`, not two) and on I-102's own four named
  acceptance-cell patterns from `bench/capability`
  (`wild-validator-email-owasp`/`winpath-near-miss`/`email-nested-plus`/
  `uuid-near-miss`/`ipv4-near-miss` = one-attempt,
  `wild-codegrammar-json-array-begin` = dominated,
  `nested-comment-rec`/`wild-secrets-github-pat`/`router-prefix-order`/
  `keyword-prefix-order` = emitted, unchanged — all exactly as
  predicted). The REQ_WHY census over `bench/capability`'s 62 compiling
  patterns across the three distinct compiled artifacts (auto-caps,
  auto-nocaps, vm-caps — vm-in-caps is compile-identical to vm-caps)
  reproduces the reading's own cited figures EXACTLY: `none` 79/27,
  `emitted` 67/27, `one-attempt` 27/9, `dominated` 14/7 (187
  artifact-configs, 5 refusals) — the fourth independent derivation.
  Registries: all four surfaces (`list_axes`/`list_definitions`/
  `list_limits`/`list_schema.tsv`) BYTE-IDENTICAL below their source
  headers — structural proof of "not an axis". Size books: a MIXED
  movement (the fix removes pre-checks on `one-attempt`/`dominated`
  artifacts; adds one stamp line everywhere), a new `B84_STAMP_LINE_*`
  constant family (NONE=26, EMITTED=29, DOMINATED=31, ONE_ATTEMPT=33
  bytes — the line's own length varies with the token), MEASURED
  per-witness rather than assumed flat (five STAMP_CASES + twelve
  LEDGER_STAMP_CASES + three DENY_CONTROLS rows moved, two of the
  ledger rows `emitted` rather than `none`). `check_mechanism_stamps`
  115/115, `check_deny_flag_controls` 15/15, `check_cc_axis` +
  `check_cap_axis` + `check_noedge_axis` 41/41, `check_emit_size_port` +
  `check_cflags_axis` + `check_opt42_preempts_collapse_policy` 19/19.
  Catalogue 3.6 (`[[pin_order]]` append). Sixteen pinned configs,
  unchanged — no new deny testee (the fix ships with no CLI flag and no
  axis bit at all, so no acceptance review is open on it the way
  [OPT-5]/[ENG-ISL]/[FORM-CHAR] each had one). Before it,
  **b1885a83, abi 30** (re-pinned from 8d716693, 2026-09-23, lane
  b80repin, inbox I-95: [OPTLOOP] cycle 2 batch 2 — [OPT-FREQPICK] (the
  emitted necessary byte is now pcrec's own byte-frequency-prior
  ARGMIN over the necessary set, byte encoding only, no new stamp) +
  [OPT-REQPOS] tier 2b (the necessary literal RUN, 2-8 bytes, one
  memchr + one constant-length memcmp; `RX_REQ_RUN`, deny
  `-fno-req-run` bit 31 — where a run ships, `RX_REQ_BYTE` reports the
  run's own scanned member); `struct rx_info` byte-identical, shim
  floor stays 16. [OPT-FREQPICK] moves `req_byte`'s VALUE wherever a
  2+-byte run exists — MEASURED on five pre-existing STAMP_CASES
  witnesses (`foo[0-9]+bar`/`^foo[0-9]+bar` 114→98, `^foo`/`\Gfoo`/
  `foo\z` 111→102) and one LEDGER witness (`altwide pfx3-256`
  forced-VM: 120→113, +423 B individually measured, `vm_program_bytes`
  unchanged); every other witness moves by the flat
  `B80_STAMP_LINE = 26` (`RX_REQ_RUN "none"`, both engines). Registries:
  `list_axes.tsv` 87/31→89/32 (`req-run`, one new axis, order 1 `run` /
  order 2 `none`); `list_limits.tsv` 58→60 (`PCREC_MAX_REQ_RUN_EMIT` 8,
  `PCREC_MAX_REQ_RUN_SCAN` 32); `list_definitions.tsv`/`list_schema.tsv`
  byte-identical. `check_mechanism_stamps` 114/114,
  `check_deny_flag_controls` 15/15 (two new rows: `-fno-req-byte` denies
  the run WITH the byte; `-fno-req-run` isolates the run alone).
  Corpus census over `bench/capability`'s 64 patterns (I-95's ask): 14/62
  compiled patterns stamp a run (length distribution 2×8, 3×3, 4×1,
  5×1, 8×1); 14/64 move `req_byte`; the union is 18 patterns. All three
  of I-95's named expectations confirmed by value:
  `wild-secrets-github-pat` stamps `RX_REQ_RUN "6875625f7061745f@3"`
  ("hub_pat_", scan index 3, `RX_REQ_BYTE "95"`); `logparse-atomic`
  stamps `RX_REQ_BYTE "58"` (`:`, plus an unasked-for 2-byte run ": ");
  `router-prefix-order` moves `RX_REQ_BYTE` 114→47 (`/`, a 5-byte
  "/user" run). Catalogue 3.4 (`[[pin_order]]` append). Sixteen pinned
  configs, unchanged — no new deny testee (no acceptance review is
  open on [OPT-REQPOS] the way [OPT-5]/[ENG-ISL]/[FORM-CHAR] had one).
  Before it,
  **8d716693, abi 29** (re-pinned from 25b1984f, 2026-09-22, lane
  b74repin, inbox I-87: [OPTLOOP.1] batch 1 -- two abi steps absorbed,
  not the one ask characterised: 27->28 was pcrec's own REL-1.4 version
  stamp, unannounced; 28->29 is OPT-ANCHOR-VM/OPT-ENDWIN/OPT-REQBYTE as
  three new axes, RX_VM_START/RX_END_WINDOW/RX_REQ_BYTE, none with an
  rx_info mirror -- struct rx_info byte-identical, shim floor stays 16.
  A MAJOR finding beyond I-87's own ask: pcrec's whole REL-1 release
  milestone (D115/D116/D118, v0.1.0-beta) landed in the same commit
  range, and D118 reshaped the CLI -- positional operands are now INPUT
  FILES, the literal pattern moves behind --pattern, --source FILE is
  retired -- which broke this adapter's phase-1 compile call and six
  direct pcrec invocations in tools/selfcheck.py (the old `-o FILE --
  'PATTERN'` shape is refused outright); fixed at every call site
  (--pattern takes the next argv token directly, no -- needed).
  Registries: list_axes.tsv 80/28->87/31 (the three new axes, seven
  rows, exactly I-87's own description), list_definitions.tsv/
  list_schema.tsv byte-identical (D118 changes CLI invocation, never
  the .rxt grammar), list_limits.tsv 58 rows unchanged (four reworded
  in `override` only -- a co-landing, unrelated LIM-OVR fix, not
  [OPTLOOP.1]'s own); a SEPARATE finding -- [OPT-REQBYTE]/[OPT-ENDWIN]
  emit REAL CODE (a memchr guard + #include, a search_from clamp) where
  they fire, so the size-book addition is NOT a flat per-artifact
  constant for the first time: B74_STAMP_LINES_DFA (56 B) / _VM (89 B)
  cover the non-firing population, twenty other emit_bytes/
  emit_code_bytes assertions individually re-measured; catalogue 3.3.
  Before it,
  **25b1984f, abi 27** (re-pinned from cf0962e3, 2026-09-20, lane
  b58repin, inbox I-77 (1): the [EMIT-VERB]/D112 pin — emitted comments
  OFF by default, `-fcomments`/`-fno-comments` two new ordinary
  `--list-axes` rows; `struct rx_info` byte-identical, shim floor stays
  16; registries `list_axes.tsv` 78/27→80/28 (the two comments rows),
  `list_limits.tsv` 57→58 (`PCREC_SIZE_TERM_BAR`, a [REVW.4] registry-
  surface move landing in the same pin range, not [EMIT-VERB]'s own —
  no value or behavior change), `list_definitions.tsv`/`list_schema.tsv`
  byte-identical; the emitted-size caps are defined on comment-excluded
  bytes, so `emit_bytes`/`emit_code_bytes` (already comment-excluded at
  every prior pin) and the compiled OBJECT are PROVEN unchanged (a
  `foo|bar` forced-VM witness's `.so` agrees on every section but one
  byte of the `abi` literal itself); two comment-text probes this
  project relied on (`SCAN_EDGE_MARKER`, the `NO RESUME FRAME AT ALL`
  grep) would otherwise have silently gone to zero, fixed by passing
  `-fcomments` as a fixed protocol token on every pcrec exec (never in
  `cfg["flags"]`, so it is invisible in `testee_id`/`build_flags`);
  catalogue 3.1. Before it,
  **cf0962e3, abi 26** (re-pinned from a770139e at the [B42]-tail runbook,
  2026-09-17, lane b45repin, inbox I-73: the dial+K59 checkpoint pin —
  [OPT-DIAL] `--tune` end-to-end + K59's premul drop-ladder rung, abi
  25→26; three registry surfaces BYTE-IDENTICAL to a770139e's archives
  (axes 78/27, definitions 50, limits 57), `list_schema.tsv` gains ONE
  row (70→71: the `config tune` `.rxt` directive, [OPT-DIAL]'s own
  grammar addition — explained, not a surprise), shim floor stays 16,
  catalogue 1.4; the size books move by one flat constant,
  `B45_RX_TUNE_STAMP_LINE = 27`, confirmed on four artifact kinds with
  zero residue. Before it, a770139e (re-pinned from cd371441 at [B42]
  runbook step 4, 2026-09-16 evening, inbox I-71: the O-29
  `--list-source` S0 close-frame parser fix + the K57 block-scalar
  dedent refusal; abi 25 UNCHANGED, all four registry surfaces
  BYTE-IDENTICAL to cd371441's archives, shim floor stays 16, catalogue
  1.3). Before it, cd371441:
  re-pinned from d34c9131/abi 23 at [B42] restart
  step (4)/b42repin, 2026-09-16: registries 78/27 · 50 · 57, plus the
  new `list_schema.tsv` archive — the SEVENTH registry surface,
  `--list-schema`, archived for the first time at this pin; struct
  rx_info unchanged, the shim floor STAYS 16; sixteen pinned pcrec
  configs, unchanged in count. Earlier, [B39], 2026-09-06: the pin
  ADVANCED from a prep lane's 37f5ae02 to d34c9131 on Frank's ruling
  (inbox I-52), one abi step (23) absorbed in one adapter change — the
  shim reads `RX_VM_CLS_FOLDS` (VM scope only, never on a DFA artifact;
  no rx_info field, the floor STAYS 16); registries 76/26 · 50 · 56 (the
  new `cls-fold` axis, `--list-definitions` byte-identical, the new
  `PCREC_MAX_AUTO_DFA_ELEMS` limit))
  — with `list_axes.tsv`,
  `list_definitions.tsv`, `list_limits.tsv` and `list_schema.tsv`, the
  pin's `--list-axes` / `--list-definitions` / `--list-limits` /
  `--list-schema` registry surfaces archived
  verbatim; and `pcrec-local`, a PROVIDED binary at no pin).
  See their CLAUDE.mds.
- `store/` — the CANONICAL record store (the `.canonical` marker):
  `records/<subbench>@<version>/<testee_id>/<record_id>.jsonl`,
  `index.tsv`, `machines.tsv`. Pinned records only; scratch records live
  in `build/scratch-store/` (or `$PCRECBENCH_SCRATCH_STORE`), never here.
  See its CLAUDE.md.
- `catalogue/` — the INTERPRETER's rule catalogue at **1.1** ([B13.3],
  2026-09-09; 1.1 on 2026-09-11, [B41]: R-ARM-1's optional `legend`
  field, a MINOR bump): `rules.toml` (31 rules in 7 classes, the
  `[[pin_order]]` table, every threshold citing the `report.py`/
  `reduce.py` symbol it reads), `check_interpret.py` (`make check-interpret`'s six sections),
  `acceptance_10.py` (interpreter_v1.md §10's acceptance test, 25/25),
  `refresh_golden.py`, `fixtures/` (58 fixtures: a real reporter slice
  plus at most one declared mutation, `gen.py --check`) and `golden/`
  (the FROZEN index snapshot + the pinned facts). At the root beside
  `schema/` deliberately: a format with a version, a validator and a
  fixture corpus. **Append the new pin to `[[pin_order]]` at every
  re-pin.** See its CLAUDE.md.
- `tools/` — `selfcheck.py`, the harness half of `make check`;
  `program_identity.py` ([B79]/[B88]: the program-identity census and
  the ONE normalization the records' `program_sha256` field uses, v2);
  `viewer_export.py` ([B66]), the results viewer's data exporter;
  `upstream.py` ([B103]), the upstream-findings pipeline's CLI
  (`check`/`list`/`repro`/`new`/`status`), self-tested by `tools/tests/`.
- `reports/trend/` — THE pcrec TREND REPORT ([B130], 2026-10-09; `tools/trend.py`, `make trend`): per-pin A-form TSVs (values, deltas vs the previous pin on byte-identical cells, summary, history, R12-R19 columns) and a self-contained HTML human form; regenerate DETACHED at every window close. See `reports/trend/CLAUDE.md`.
- `README.md`, `docs/methodology.md`, `docs/frontpage_why.tsv`, `docs/frontpage_provenance.tsv`, `docs/img/` — the PUBLIC FRONT PAGE ([B127]): hand-written prose plus regions generated by `tools/frontpage.py` (`make frontpage`) from the store; `.github/workflows/pages.yml` deploys `viewer/` to GitHub Pages.
- `viewer/` — THE RESULTS VIEWER ([B66], docs/design/results_viewer_v1.md):
  a single self-contained `viewer.html` (no server, no build step, works
  from `file://`) over `data/*.js` (generated, committed, `make
  viewer-data`) — a READING AID over the canonical store's set-grain
  results, never a canonical surface. See its CLAUDE.md.
- `.claude/skills/pcrec-bench-manager/` — the manager-session skill.
- Planned (not yet created): `pcrecbench/report.py` ([B5]).

## Build & test

Python 3 (>=3.11) is the project language for the harness, validator,
store and reporter (BD4): `pyproject.toml` (compatibility ranges),
`requirements.txt` (exact pins measured on the box — `python3 -m venv
.venv && .venv/bin/pip install -r requirements.txt`).

    make                # == make check-schema (the default target)
    make check          # EVERYTHING: check-schema + check-harness
                        #             + check-report + check-interpret
                        #             + check-upstream
    make check-schema   # the record schema: the design note's field tables
                        # against the JSON Schema, every schema/examples/
                        # record accepted, every schema/examples/bad/ record
                        # rejected FOR THE RULE ITS NAME CLAIMS (counts
                        # printed; ~3 s, python3 + jsonschema only)
    make check-harness  # 324 checks (confirmed 2026-09-06 at
                        # the d34c9131 build): for EVERY sub-bench under bench/ (by
                        # enumeration, [B11.1]) the generators reproduce their
                        # committed manifests byte for byte, every other
                        # gen_*.py re-derives under --check (loglines'
                        # pattern_facts; bounded's pattern_facts and
                        # oracle_limits), the expectations
                        # re-derive from the libpcre2 oracle and a driver
                        # answers the set's floor pattern by the oracle;
                        # both drivers smoke, the
                        # deliberately-wrong fixture yields the outcome it
                        # must, the two patterns are shown NOT to be one
                        # artifact, a hanging subject comes back `timed-out`
                        # BY NAME, 8 racing writers each land their own
                        # record, the whole-subject artifact is shown to
                        # answer a constructed case differently from the
                        # plain one, every v1.1 provenance field is shown
                        # populated, and a full `run` of one cell into a
                        # SCRATCH store is validator-accepted, and the
                        # caller-provided frame-buffer path (`_in` entries)
                        # agrees with the plain one, a tiny buffer gives
                        # up PCREC_ERR_FRAMES BY NAME where the configured
                        # one matches, and a DFA artifact takes no buffer;
                        # and ([B10]) the tier rules fire by name, the
                        # canonical store refuses a scratch record on write
                        # and on index (planted by hand), the shared
                        # reduction matches a hand-computed median, a `quick`
                        # cell's printed median is recomputed from its file,
                        # and pcrec-local describes, runs and is refused
                        # into a canonical store; and ([B16]) the pcrec abi
                        # 4-8 mechanism stamps are asserted BY VALUE on a
                        # real artifact of each KIND (pure DFA, VM hybrid,
                        # non-hybrid VM, provably-empty), both directions of
                        # the _DFA_* scope iff, `-fno-premul-table` reaching
                        # RX_DFA_TABLE's other value (the control that keeps
                        # a stamp distinguishable from a constant), and an
                        # artifact whose rx_info.abi is SABOTAGED below
                        # shim.c's floor refused BY NAME with the unmodified
                        # one loading in the same run; and ([B18]/[B19]) the
                        # abi 9-12 stamps by value on the bench's own
                        # patterns at the values pcrec predicted, every
                        # deny/force flag as a control (the size-cap rung
                        # denied = a refusal BY NAME), the archived
                        # --list-axes / --list-definitions diffed against
                        # the pin, and the emit-size port checked against
                        # pcrec's own --warn-emit-bytes numbers
                        # and ([B22], pin 263b013) the I-21-corrected
                        # DECLINE/KEEP sets by value (declined-nullable on
                        # cls-upto-32768 both forms + the two 16384 wholes,
                        # no prefilter, no language pair; the ctx rungs and
                        # nest wholes keep their collapsed-prefilter rescue;
                        # the plain-vs-\z overflow ROUTES asserted distinct
                        # -- state cap vs the K7 subset-elements budget),
                        # the size-cap rescue by its OWN token
                        # (size-cap-retry) with the ask-(b) bucket VALUE-only,
                        # the -fprefilter-collapse nullability POLICY
                        # ("nullable collapsed language" on (x){0,5}),
                        # list_limits.tsv (the third registry archive)
                        # diffed against the pin, and the declined {0,32768}
                        # same-pin emit-size re-comparison
                        # and ([B25], pin a7e0bdf, abi 13) dfa_scan_edge by
                        # value on every stamp/ledger case (range down to
                        # the one-state [0-9]+ form; bitmap on ipv6; none
                        # on attempt/empty and untaken runs; absent where
                        # no DFA scan -- four _DFA_* pairs both directions),
                        # the 16384 rung re-derived as the [OPT-5] collapse
                        # (724,699 warning -> 16,352 silent; warned pair
                        # asserted ABSENT), the -fno-scan-edge deny row
                        # (the warning returns -- the warn-capture positive
                        # witness), and the 65535 NFA-cap refusal asserted
                        # unchanged by name
                        # and ([B24], the COMPILEE TOOLCHAIN axis) the six
                        # pre-[B24] configs deriving an UNCHANGED testee_id
                        # and build_flags against a frozen renderer, the
                        # three `cc` precedence arms (a $CC that CONTRADICTS
                        # a config's declared cc refused BY NAME), the
                        # cc-clang token round-tripping into testee_id /
                        # config_extra / build_flags and into a written
                        # record, and every artifact KIND compiled by BOTH
                        # gcc and clang agreeing on answer + span + captures
                        # on every smoke row -- or, where clang refuses at
                        # this pin (the frameless VM artifact's `&&label`
                        # dispatch, pcrec [CC-CLANG], fixed at their abi
                        # 14), a NAMED expected refusal carrying clang's own
                        # diagnostic, any other refusal being a failure
                        # and ([B26], pin 1989c62, abi 15) the abi 14+15
                        # pair in one change: RX_ENGINE_SEL's EIGHTH value
                        # `declined-nullable-default` ([OPT-4.2]) asserted BY
                        # VALUE on a hand-chosen witness with its
                        # one-character control (`(?=abc)x*` vs `x+` --
                        # MEASURED: NO corpus pattern stamps it, 462 census
                        # cells byte-identical to a7e0bdf), both directions
                        # of the §6.3 iff (prefilter `none`, NO language
                        # pair), the four rung-scoped `declined-nullable`
                        # artifacts still distinguishable, the ask-(b)
                        # bucket widened to SIX values with the eighth
                        # rendered `prefilter declined, no cap hit` (pcrec
                        # keeps it out of its own five: nothing overflowed),
                        # abi 15's rx_info.name / .nentries read as
                        # PROVENANCE with their contracts asserted (name
                        # never NULL; nentries >= nnames in the adapter,
                        # == by value here) -- the FIELDS that raise the
                        # shim floor 10 -> 15, with an abi == floor-1
                        # sabotage arm added beside the abi-5 one -- the
                        # size books re-derived (+202 B flat from abi 15's
                        # two fields, NOT the predicted downward move; the
                        # decline is where o42 shrinks, -27.8% on the
                        # witness), and [B22]'s `nullable collapsed
                        # language` force control RETIRED as UNREACHABLE
                        # ([OPT-4.2] declines one step earlier -- measured
                        # over ten separating shapes; an ask for pcrec)
                        # and ([B11.2], bench/altwide) the generic gates on a
                        # fourth set by enumeration (and, [B36], on a fifth:
                        # bench/syntax's coverage table and sidecar block
                        # re-derive from the registry seed) + the schema's free_text
                        # cap on canonical_text checked both sides (a pattern
                        # above it OMITS the field, never truncates)
                        # and ([B20], schema v1.4) the gate's shape: the
                        # target-core pre-flight on synthetic captures
                        # (busy / idle / row ABSENT, each refusal BY NAME,
                        # inert unpinned), the quiet CLI agreeing with
                        # gate(), a failed AFTER sample leaving a record
                        # `measured` at 1.4 and REJECTED re-stamped 1.3,
                        # the hand-computed trial-agreement fixture pinned
                        # against validate.py's independent second
                        # implementation (boundary rows included), the
                        # status decision table + an inconclusive-spread
                        # record stamped through store.write (one slow
                        # trial per row stays measured), the status
                        # sentence never elided, the smoke block
                        # n/a-trials, quick carrying and printing the
                        # block, exit code 4 with the per-status index
                        # line, and the /proc/stat timeline (absent when
                        # unreadable)
                        # and (KB-4's adapter half, docs/dev/known_issues.md)
                        # the bounded 65535 refusal's CompileResult carries
                        # its timed emit-c phase, the record row built from
                        # it carries a positive cost.total_ns with NO
                        # cost.phases array and validates against the
                        # schema's own compile_row definition, and a
                        # compiled witness's cost is unchanged in shape
                        # and ([B31], 2026-09-02) the emitted-size cap axis:
                        # absent keys byte-identical (frozen renderer + a
                        # committed record), the raise in pcrec's REAL argv
                        # and the artifact's stamps, a below-default value
                        # refused BY NAME against the archived registry, the
                        # w-512 forced-VM refusal→compile CONTROL against the
                        # oracle, the cc×caps slug round-tripped through
                        # store.write; and ([B30], schema v1.5) the free_text
                        # guards grown to the LIVE cap, altwide's patterns
                        # CARRYING canonical_text, the omission arm on a
                        # synthetic cap+1 pattern
                        # and ([B37], pin 334fd10e, abi 22 -- six abi steps)
                        # the four abi 17-22 pairs BY VALUE on every kind:
                        # dfa_uniform_folds 0/2/4 (6 on the -fno-start-pinned
                        # row) with a folds-4 artifact's -O2 object carrying
                        # NO .rodata section against the folds-0 control's;
                        # vm_alt_islands 0/1/2 (the island on foo|bar, the
                        # prefix-bearing decline on fo|foo, TWO islands on
                        # level-context's [SEL-1] hybrid under auto) with
                        # -fno-alt-island as a FOUR-pair deny control
                        # (islands, frameless, shape, program bytes);
                        # vm_entry_shape at ALL FOUR tokens + vm_program_bytes
                        # with the AUTO rule asserted against the archived
                        # VM_INLINE_CHAIN_MAX_BYTES; the altwide ORDER PAIR
                        # IDENTICAL on the VM route (292,043 B each), I-43's
                        # island/chain ratios to three decimals against the
                        # same pin's denied arm, the refusal boundary BY ROUTE
                        # (DFA wall at w-384 unmoved; VM wall moved to
                        # 384<w<=512: w-384 compiles as an island, w-512 and
                        # the denied w-384 refuse), iso-ts 8/4 edges through
                        # the abi-19/21 dispatch, registries 74/25 · 50 · 55
                        # and ([B77] U1) the oracle option word + the UTF-8
                        # find-all advance in the oracle, every driver and
                        # the harness, each with its byte-stepping NEGATIVE
                        # (check_utf8_find_all_advance)
                        # and ([B77] U2) the engine-encoding axis: all 25
                        # pre-existing configs derive a FROZEN id shape +
                        # config_extra, the pre-U2 four-part compose frozen,
                        # every committed record re-derived, the ten -utf8
                        # configs' shape, and ^.$ over `é` per engine family
                        # (check_encoding_axis)
                        # and ([B77] U5) the oracle's VALIDATE-ONCE find-all
                        # (utf8_set_v1.md 8.2 amended): rows identical to the
                        # always-check path over bench/utf8's short + 64 KB
                        # subjects (~66 s), an ill-formed subject refused BY
                        # NAME, byte words pass no match option
                        # (check_utf8_validate_once); bench/utf8's own
                        # re-derivation is ~34 s of check_expectations
                        # (~20 min; needs libpcre2-8-0 and a C compiler)
    make check-unusual  # [B148] L8: bench/unusual's one entry point (tools/check_unusual.py): the assist
                        # ledger vs the 3.0 table + file tree, check_set.py, and the calls/vars/callouts/assist
                        # slices (moved out of check-harness); in `make check`; `--only SECTION`
    make check-interpret # 132 checks in six sections (~28 s; [B13.3]): the
                        # catalogue/code correspondence and every load-time
                        # check, the header known-key list DERIVED from
                        # report.py's own header block, determinism + the
                        # golden facts for interpreter_v1.md 10's acceptance
                        # reports against a FROZEN index snapshot (so a
                        # records-only commit can never fail it), sidecar
                        # freshness, the 58 fixtures (each rule fires on its
                        # sabotage and not on its control, exactly one
                        # DECLARED field apart; the synthetic CLEAN null
                        # control fires nothing), the no-prose check (a
                        # sidecar re-renders from its own facts TSV byte for
                        # byte), and the template-diff gate. Never loads the
                        # record store.
    make check-upstream # [B103] the upstream-findings pipeline's registry
                        # (docs/dev/upstream/findings.tsv against
                        # docs/dev/upstream_findings.md; [B106]
                        # docs/dev/upstream/threads.tsv against both): 23
                        # self-test fixture cases + the real registries
                        # validated, seconds, never runs an engine or
                        # calls `gh` (`tools/upstream.py repro`/`threads`
                        # do, and are not part of this target)
    make deps           # what the harness needs, and whether this box has it
    make cc-gate-census # [B33] (1): every bench pattern x 3 pcrec engine
                        # modes (auto/nocaps/vm) x 2 forms compiled under
                        # gcc AND clang, refusal sets diffed byte for
                        # byte, archived under docs/dev/measurements/.
                        # Compile-only (no match run, no timing, no quiet
                        # box); a re-pin-time sweep, NOT part of `make
                        # check`'s smoke budget. Exits 0 on refusal-set
                        # parity, 1 on a divergence.
    make viewer-data     # [B66] regenerate viewer/data/*.js from store/
                        # (tools/viewer_export.py; not part of `make
                        # check` -- the viewer is a reading aid, never a
                        # gate). `make viewer-data ARGS="--sets loglines"`
                        # for a development slice.
    make help           # list the targets

`make check` is a SMOKE SUITE, never a measurement: `--trials 1 --iters 1`,
one regime, `--force-unquiet`, every record it writes marked `synthetic`
and written under `build/`. Nothing it prints is a number.

Measuring one cell (the PINNED tier — a committed engine revision, the
quiet gate, the window handshake, into `store/`):

    python3 -m pcrecbench testees            # the config ids
    python3 -m pcrecbench quiet --samples 5  # is the box quiet? (OD-B8)
    python3 -m pcrecbench run --subbench email --testee pcre2-jit --trials 5
    python3 -m pcrecbench index

The EDIT-TEST LOOP (the SCRATCH tier — Frank's I-4, [B10]; seconds, not
minutes; no quiet gate but the box is still sampled and `status` is
honest; records go to `build/scratch-store/`, never to `store/`, never
into a ranking):

    # one pattern x one regime x the first k subjects, one or two testees,
    # the comparable printed inline (the reporter's own set-grain reduction)
    python3 -m pcrecbench quick --subbench email --pattern orig \
        --regime search --testee pcre2-jit --vs pcre2-interp --subjects 10
    # a PROVIDED pcrec binary, no pin: scratch tier by construction
    PCREC_BIN=~/pcrec/worktrees/x/build/pcrec PCREC_LOCAL_FLAGS="--engine=vm" \
        python3 -m pcrecbench quick --subbench email --pattern orig \
        --regime search --testee pcrec-local --vs pcre2-jit
    # a whole cell at the scratch tier (e.g. a pinned testee on a busy box)
    python3 -m pcrecbench run --subbench email --testee pcrec-auto --tier scratch
    python3 -m pcrecbench index --store build/scratch-store   # its own index

A `run` exits 0 (written), 3 (the pre-flight refused, nothing written)
or 4 (v1.4: written and indexed as `inconclusive-spread` — the box was
quiet, the five trials did not agree; `scripts/run_window.sh`
re-measures such a cell once). `run --tier scratch --store store` (or
`--testee pcrec-local --store
store`) is REFUSED before anything is measured: the canonical store's
`.canonical` marker is what `store.py` checks, on write and on index.

The subject trees are GENERATED and gitignored — run
`python3 bench/email/gen_subjects.py` and
`python3 bench/email/gen_throughput_subjects.py` before the first run
(`make check` does it for you).

Plain GNU make for what is ours (pcrec's D2 posture: a stranger's `make`
must work). Each testee adapter under testees/<name>/ may use whatever its
engine demands (C shims, cmake, cargo), pinned there.

## Conventions (inherited from pcrec where they apply)

- Every directory has a CLAUDE.md describing purpose and files; update it
  when files are added/removed or change roles.
- Update the STATE tag in docs/dev/plan.md when starting/finishing a step;
  expand a milestone into substeps only when work on it begins; append a
  dev_journal.md entry after every significant session and at every stage
  boundary of an autonomous run (journal defensively).
- Measurement discipline travels from pcrec (its docs/dev/learnings.md
  §1-3, D12/D14/D15/D17/D35): quiet-box runs, medians with spread, per-core
  occupancy checked before pinned runs, environment recorded, archived
  probes with source headers, controls that share no source with what
  they control.
- Subagents as needed, lower models where the work fits; writers in
  worktrees under `worktrees/`; critics read-only; every brief restates
  the mandate and the box rules; long runs asynchronous with a stall
  watchdog. Details in the skill.
