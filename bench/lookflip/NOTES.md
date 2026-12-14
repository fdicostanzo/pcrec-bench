# bench/lookflip -- NOTES (lookflip@0.2)

ENGINE-NEUTRAL (R-BENCH-4). Every pattern is ordinary PCRE; nothing here
names an engine's mechanism, and no expectation depends on one. The set asks
one question of any engine: what does look-around cost when its answer
depends on bytes far from the candidate start (the end of the subject, or
R / 300 / 36 bytes back), and does a mechanism that wins on one shape lose
on the one that just misses?

## Patterns (20: 15 from 0.1 + 5 from 0.2; ids stable, texts in `patterns/`)

| id | pattern | why the row exists |
|---|---|---|
| `end-lb-c-z` | `(?<=ab)c*\z` | look-behind then a c run pinned to the true end |
| `end-nlb-c-z` | `(?<!ab)c*\z` | its negation (matches nearly everywhere: an empty-tail match at the end) |
| `end-nlb-nl-c-dollar` | `(?<!b\n)c*$` | negative look-behind containing a newline, with `$` (before-final-newline) |
| `end-ab-lb-dollar` | `[ab]+(?<=ab)$` | a class run whose acceptance is decided at the END by a look-behind; failing endings backtrack over the whole run |
| `end-ab-nlb-dollar` | `[ab]+(?<!ab)$` | the negation of the above |
| `end-alt-z-lb` | `c$\|\Z\w(?<=\nb)$` | an alternation whose second arm is end-anchored by `\Z` with a look-behind; as written the second arm cannot match (`\Z` leaves no byte for `\w`), so only `c$` ever answers -- kept verbatim as the shape under test |
| `end-empty-alt-dash` | `-?(?:(?=)\|)$` | empty alternation (an empty look-ahead arm and an empty arm) before `$` |
| `end-empty-alt-w` | `\w{1,2}(?:(?=)\|)$` | the same tail after a short counted word |
| `reach-dense` | `(?<=(?s).{R})x`, R = 64 | a look-behind of reach R at EVERY start under find-all, dense hits. R is `looktext.REACH_R` (one line) |
| `grow-nlb-x300` | `(?<!x{300})c+` | counted negative look-behind, 300 |
| `grow-lb-a300` | `(?<=a{300})c+` | counted look-behind, 300 |
| `grow-lb-alnum36` | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` | a 36-byte literal look-behind |
| `grow-lb-ab64` | `(?<=ab{64})b*` | a counted look-behind followed by a nullable repeat |
| `layered-k4` | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` | four assertions (two behind, two ahead) around a bounded body |
| `grow-la-y300` | `x(?=y{300})` | 0.2: the look-AHEAD grower, the mirror of the counted look-behinds (`y{300}` ahead of a one-byte start) |
| `zw-lb-foo` | `(?<=foo)` | 0.2: assertion-only, a zero-width find-all whose every match is an empty span at the byte after a `foo` |
| `zw-la-abc` | `(?=abc)` | 0.2: assertion-only look-ahead, an empty span at every `abc` start |
| `run-lb-ab-c` | `(?<=ab)c+` | 0.2: a short look-behind guarding a consuming run |
| `run-nlb-ab-cd4` | `(?<!ab)c+\d{4}` | 0.2: a negative look-behind guarding a run followed by a counted digit tail |
| `floor` | `#` | the set's floor: one literal byte |

## Subjects (the 0.1 counts below; 0.2's additions are in "What 0.2 added")

SHORT (48, regime `search_short`, 6-900 B, `short_search_max_bytes = 1024`):
`end-*` (19: 400 B of prose + one of 19 endings -- ab, abccc, abccx, xb, ba,
ccc, bccc, ab+nl, b+nl, b+nl+ccc, nl+b, c, c+nl, -, --, ok, space, ., nl),
`abrun-*` (5: [ab]-only runs 254-898 B ending ab / ba / ab+nl, and an
alternating 512 B), `reach-*` (5: x at offset R-1 [no match], R [first
match], an embedded newline inside the R bytes, a dense 512 B, an early-x
512 B of near-misses), `grow-*` (14: 299/300/301 x runs and a runs before
`ccc`, the 36-byte literal / one byte short / last two swapped before `!`,
b-runs of 63/64/65), `layered-*` (6), `floor-hash-line` (1). Each family
carries real matches AND near-misses; m/n per pattern is in
`pattern_facts.tsv` (derived, never typed here).

THROUGHPUT (9, regime `throughput` = find-all; expectation = first span +
non-overlapping match count): three 256 KiB prose files whose last bytes
differ (`ab`, `b\n`, `x-`: long lines whose ending decides the end-anchored
members), two 1.5 KiB [ab] runs ending ab / ba (the failing arm of
`[ab]+(?<=ab)$` is quadratic; 1,536 B keeps n^2/2 ~ 1.2 M steps under
libpcre2's 10 M match limit, so the oracle answers rather than gives up),
`tp-reach-dense-1m` (no x for R bytes, then x on ~1 of 4 bytes, 261,692
matches), `tp-reach-sparse-256k` (256 matches), `tp-grow-256k` (a grower
motif every ~2 KiB, satisfied and just missed), `tp-layered-256k`
(identifier-ish tokens). 2,624,512 B total. All 855 (pattern, subject,
regime) expectations come from the libpcre2 oracle; no oracle give-ups.

Every pattern is run over every subject (nothing is filtered by applicability):
most (pattern, subject) cells are near-miss/no-match by design, which is the
point of a failing-scan set.

## What 0.2 added ([B159], I-188): five patterns, twelve subjects

NOTHING ELSE. Every 0.1 pattern keeps its id and its `.rx` bytes; every 0.1
subject reproduces byte for byte (the new subjects are appended after every
0.1 draw and use seeds of their own: 0x43000+k, 0x44000, 0x65000+, 0x66000+,
0x67000); all 855 0.1 expectation rows appear byte-identical among 0.2's
1,380 (checked triple by triple against the 0.1 file). **0.1 and 0.2 records
never pool**: the pattern set and the subject set both changed, so a sum or
median over `lookflip@0.1` and one over `lookflip@0.2` are sums over
different cells; compare only cells whose pattern id and subject id exist in
both.

New SHORT subjects (7, now 55): `growla-y299-x` / `growla-y300-x` /
`growla-y301-x` (60 B prose, ` x`, then 299 / 300 / 301 y's, ` tail`),
`zw-edges` (`abcXfoo`: an `abc` at offset 0 and a `foo` ending at the last
byte), `zw-mixed-300` (prose around foo / abc / near-misses / doubled runs),
`runc-ab-mix`, `runc-digit-mix` (ab / c runs with near-misses; c runs before
4 / 3 / 5 digits).

New THROUGHPUT subjects (5, now 14; +3,670,016 B, 2,624,512 -> 6,294,528 B):
`tp-dense-foo-256k`, `tp-dense-foo-1m`, `tp-dense-abc-256k`,
`tp-dense-abc-1m` (the word, then 3 pseudo-random bytes drawn FRESH for every
unit, tiled to the size and cut there: one zero-width match every 6 bytes, and
NOT periodic), `tp-prose-digit-1m` (1 MiB of [a-z0-9] tokens, 2-9 long,
single spaces, last byte `z`).

### Purpose rows and predictions (stated here from the pattern semantics and
checked against the oracle; nothing was timed)

| pattern | purpose | prediction (the oracle's answer, derived independently) |
|---|---|---|
| `grow-la-y300` | a look-ahead whose count is a boundary: 299 misses, 300 and 301 both match (the look-ahead needs the count, not the run's end) | `growla-y299-x` nomatch; `growla-y300-x` 60-61; `growla-y301-x` 61-62; no throughput subject carries an x followed by 300 y's, so the 14 throughput cells are failing scans (0 matches) |
| `zw-lb-foo` | the assertion-only find-all: no consumed byte, the match IS the position | `zw-edges` first span 7-7 (the empty match at offset n, a look-behind at the subject's end); `tp-dense-foo-256k` 43,691 matches (first 3-3), `-1m` 174,763: one per unit incl. the final partial unit, which keeps its `foo` |
| `zw-la-abc` | the look-ahead twin | `zw-edges` 0-0; `tp-dense-abc-256k` 43,691 (first 0-0), `-1m` 174,763 |
| `run-lb-ab-c` | a short look-behind in front of a consuming run, dense on the ab/c-rich subjects | `zw-edges` 2-3 (`c` after `ab`); `tp-dense-abc-*` 2-3 and one match per unit |
| `run-nlb-ab-cd4` | a negative look-behind before a run plus a counted digit tail, over text where the tail rarely completes | `tp-prose-digit-1m` 45,118-45,123, 52 matches |

The empty-match find-all advance (the one semantic risk of the zero-width
pair): after an empty match at `s` the oracle's loop continues at `s + 1`
(`oracle_pcre2.find_all`, pcrec match_api.md 3.1), so a look-behind match at
offset n (past the last byte) counts and a position is never reported twice.
Re-derived with no engine in the loop: for every one of the 345 (pattern,
subject, regime) cells of the five new patterns, the count of positions `p`
with `subject[p-3:p] == b"foo"` / `subject[p:p+3] == b"abc"` (zero-width pair),
and `re.finditer` over the bytes (the other three), agrees with the committed
span and count, 0 mismatches.

Cell length (ESTIMATE; nothing timed): 0.1 had 855 triples over 2.62 MB of
throughput subjects, ~15 min per pcrec-auto cell (docs/dev/lanes/
b154set_report.md); 0.2 has 1,380 triples over 6.29 MB (x2.40), and every
pattern is run over every subject, so pattern-bytes scanned rise from 39.3 M
to 125.9 M (x3.2). The quadratic [ab] subjects and compile phases do not
scale with it, so an estimate of 30-45 min per cell; the first measured cell
replaces this. The five dense/prose subjects are 5.0 MB of it; dropping the
`-1m` dense pair would take the set to ~3.8 MB.

## Declared facts
- Oracle refusals: none. The oracle compiled all 20 and answered all 1,380 (855 at 0.1).
- Regimes: `search_short` + `throughput`; no `match` regime (a line is not a
  candidate to validate whole).
- `end-alt-z-lb` never matches on a throughput subject (see its row).
- Cell time (estimate, nothing timed here): see
  docs/dev/lanes/b154set_report.md.
