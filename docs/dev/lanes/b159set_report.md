# b159set report -- bench/lookflip 0.1 -> 0.2 (lane b159set, plan [B159], inbox I-188 + pcrec-main r232 shapes)

Nothing timed, no store/ or reports/ write, no full `make check`. Branch lane/b159set, worktree
worktrees/b159set. Every process under nice 19 / gnutimeout.

## What changed (bench/lookflip only)
- Sidecar `version = "0.2"`, five new `[[patterns]]` blocks (before the floor), description updated.
- Patterns added (ids in the set's scheme): `grow-la-y300` `x(?=y{300})`; `zw-lb-foo` `(?<=foo)`;
  `zw-la-abc` `(?=abc)`; `run-lb-ab-c` `(?<=ab)c+`; `run-nlb-ab-cd4` `(?<!ab)c+\d{4}`.
  `(?<=a{300})c+` is the existing `grow-lb-a300`, not duplicated.
- Short subjects +7 (48 -> 55): `growla-y299-x`/`-y300-x`/`-y301-x`, `zw-edges`, `zw-mixed-300`,
  `runc-ab-mix`, `runc-digit-mix`.
- Throughput subjects +5 (9 -> 14): `tp-dense-{foo,abc}-{256k,1m}` (word + 3 FRESH pseudo-random bytes
  per unit, tiled and cut; not periodic), `tp-prose-digit-1m` (1 MiB [a-z0-9] tokens + spaces).
- Expectations 855 -> 1,380 (20 x 69), libpcre2 10.46, method libpcre2-differential, no refusals.
- Regenerated: manifest.tsv, manifest_throughput.tsv, pattern_facts.tsv, export/lookflip.rxt (20 rows).
- Docs: NOTES.md ("What 0.2 added": purpose rows, predictions, pooling rule, cell-length), set CLAUDE.md,
  bench/CLAUDE.md row.

## Byte-identity of 0.1
- patterns: the 15 `.rx` files unchanged (git shows only 5 new files).
- manifests: `git diff` is insertions only (7 and 5 lines, 0 deletions): every 0.1 subject sha256 identical;
  new subjects are appended after all 0.1 draws on fresh seeds (0x43000+k, 0x44000, 0x65000+, 0x66000+, 0x67000).
- expectations: all 855 0.1 rows are present byte-identical in the 1,380 (set difference old-minus-new = 0).

## The semantic risk: empty-match find-all advance
`oracle_pcre2.find_all` advances `pos = e if e > s else s + 1` after an empty match, so a look-behind
match at offset n counts once and no position repeats. Independent re-derivation, no engine: for all 345
(pattern, subject, regime) cells of the five new patterns, positions `p` with `s[p-3:p]==b"foo"` /
`s[p:p+3]==b"abc"` (zero-width pair) and `re.finditer` (other three) agree with the committed first span
and count: 0 mismatches. Dense counts: foo/abc 256k = 43,691, 1m = 174,763 (units incl. the final partial
one, exactly 1 match each: the random bytes never spawned a spurious word). `zw-edges`: `(?<=foo)` 7-7
(offset n), `(?=abc)` 0-0. `growla-y299-x` nomatch / y300 60-61 / y301 61-62.

## Checks run (lookflip only)
`gen_patterns --check` (20 re-derive), `gen_expectations --check` (1,380), `gen_pattern_facts --check` (20),
`gen_subjects.py` and `gen_throughput_subjects.py` re-run: working tree clean afterwards (manifests
reproduce byte for byte), `tools/export_rxt.py lookflip` regenerated. No set-enumerating capability/roster
tool references lookflip (grep of pcrecbench/, tools/, scripts/ finds only the adapter comment at
testees/pcrec/adapter.py:2904 about a 0.1 pattern, unaffected); the generic `check_manifests` /
`check_expectations` gates enumerate bench/*/ and re-run exactly the generators above.

## Cell-length impact (ESTIMATE, nothing timed)
| | 0.1 | 0.2 | ratio |
|---|---|---|---|
| short subjects | 48, 14,882 B | 55, 16,356 B | x1.10 |
| throughput subjects | 9, 2,624,512 B | 14, 6,294,528 B | x2.40 (+3,670,016 B) |
| (pattern,subject,regime) triples | 855 | 1,380 | x1.61 |
| pattern-bytes scanned (patterns x tput bytes) | 39.3 M | 125.9 M | x3.2 |

0.1 was ~15 min per pcrec-auto cell (b154set_report.md). The quadratic [ab] subjects and compile phases do
not scale, so the estimate is 30-45 min per cell. The 1 MiB dense pair is 2.1 MB of it; dropping it gives
~3.8 MB / ~25-35 min. The first measured cell replaces this. Note `grow-la-y300` has 0 hits on all 14
throughput subjects (pure failing scan) by construction.

## Charter-vs-committed checklist
| promise | where |
|---|---|
| 0.1 patterns/subjects/expectations byte-identical | verified above; commit 006c96eb |
| `x(?=y{300})`, y-runs 299/300/301 after an x | `grow-la-y300`; `growla-y299-x/-y300-x/-y301-x` |
| `(?<=foo)`, `(?=abc)` assertion-only dense find-all; foo/abc + 3 pseudo-random bytes tiled to usual large sizes | `zw-lb-foo`, `zw-la-abc`; `tp-dense-{foo,abc}-{256k,1m}` (256 KiB and 1 MiB) |
| `(?<=ab)c+` with an ab/c run subject | `run-lb-ab-c`; `runc-ab-mix` (short; also hits on `tp-dense-abc-*`) |
| `(?<!ab)c+\d{4}` with a 1 MB a-z/digit/space prose subject | `run-nlb-ab-cd4`; `tp-prose-digit-1m` |
| `(?<=a{300})c+` not duplicated | existing `grow-lb-a300` |
| deterministic generators, sha256 manifests re-derived | gen_*.py, manifest*.tsv |
| libpcre2-oracled expectations incl. empty-match advance | expectations.tsv; independent check above |
| sidecar, NOTES (predictions/purpose rows), set CLAUDE.md | committed (NOTES "What 0.2 added") |
| bench/CLAUDE.md row, export rxt, pattern_facts | committed |
| cell-length estimate | above |
| set-check tooling for lookflip | generator --checks above; full `make check-harness` OWED to the manager (> 4 min); `tools/export_rxt.py lookflip --verify` OWED (needs a pcrec build; not run) |
