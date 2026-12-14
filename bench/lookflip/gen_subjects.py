#!/usr/bin/env python3
"""gen_subjects.py -- the lookflip sub-bench's SHORT subjects (<= 1024 B,
regime search_short): near-misses AND real matches in realistic shapes, per
family. Every byte is deterministic (looktext.Rng, fixed seeds, no clock).

  end-*     lines (400 B of prose, or a [ab] run) whose ENDING decides the
            eight end-anchored members: the last 1-5 bytes are the variable.
  abrun-*   [ab]-only runs (256-900 B) ending ab / ba / ab-newline, the
            shape the `[ab]+(?<=ab)$` pair backtracks over (kept short: the
            failing form is quadratic and libpcre2's match limit is 10 M).
  reach-*   the dense find-all's boundary (x at offset R-1 / R / far past R)
            and a dense run (x on 3 of 4 bytes after R).
  grow-*    the growers' counted look-behinds just satisfied and just
            missed (299/300/301 repeats, the 36-byte literal and one byte
            short, a b{64} run at 63/64/65).
  layered-* identifier text for the composed k=4 pattern.
  floor-*   one line carrying the floor byte.
  growla-*, zw-*, runc-*   (0.2) the look-ahead grower, the assertion-only
            find-all patterns, the ab/c run patterns.

    python3 bench/lookflip/gen_subjects.py
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import looktext  # noqa: E402
from looktext import Rng, prose, ident_text, ab_run  # noqa: E402

OUT = os.path.join(HERE, "subjects")
MANIFEST = os.path.join(HERE, "manifest.tsv")
R = looktext.REACH_R
N = looktext.GROW_COUNT
M = looktext.AB_COUNT

SUBJECTS = []   # (id, bytes, description)


def add(sid, body, desc):
    if isinstance(body, str):
        body = body.encode("ascii")
    assert len(body) <= 1024, (sid, len(body))
    SUBJECTS.append((sid, body, desc))


# ---- end-*: one prose body, many endings ---------------------------------
ENDINGS = [
    ("ab", b"ab", "ends ab"),
    ("abccc", b"abccc", "ends ab then a c run"),
    ("abccx", b"abccx", "ab then c run broken by a final x (near-miss)"),
    ("xb", b"xb", "ends xb (b not preceded by a)"),
    ("ba", b"ba", "ends ba (near-miss of ab)"),
    ("ccc", b"ccc", "ends in a c run not preceded by ab"),
    ("bccc", b"bccc", "ends b + c run"),
    ("ab-nl", b"ab\n", "ends ab + final newline"),
    ("b-nl", b"b\n", "ends b + final newline"),
    ("b-nl-ccc", b"b\nccc", "ends b, newline, c run"),
    ("nl-b", b"\nb", "ends newline + b"),
    ("c", b"c", "ends in one c"),
    ("c-nl", b"c\n", "ends c + final newline"),
    ("dash", b"-", "ends in one dash"),
    ("dashdash", b"--", "ends in two dashes"),
    ("word", b"ok", "ends in a two-byte word"),
    ("space", b" ", "ends in a space"),
    ("dot", b".", "ends in punctuation"),
    ("nl", b"\n", "ends in a bare final newline"),
]
for _i, (tag, end, d) in enumerate(ENDINGS):
    rng = Rng(0x10000 + _i)
    add("end-" + tag, prose(rng, 400) + end, "400 B prose line, " + d)

# ---- abrun-*: [ab]-only runs -----------------------------------------------
for tag, n, end, d in (
        ("ab-256", 254, b"ab", "ends ab (match for the lookbehind forms)"),
        ("ba-256", 254, b"ba", "ends ba (the quadratic failing form)"),
        ("ab-nl-256", 253, b"ab\n", "ends ab + newline"),
        ("ba-900", 898, b"ba", "900 B, ends ba")):
    rng = Rng(0x20000 + n + len(end))
    add("abrun-" + tag, ab_run(rng, n) + end, "[ab]-only run, " + d)
add("abrun-alt-512", b"ab" * 255 + b"a", "512 B strictly alternating abab..a, ends ba")

# ---- reach-*: the dense find-all ------------------------------------------
_f = Rng(0x30000)


def nox(n):
    return "".join(_f.pick(looktext.NOX) for _ in range(n)).encode("ascii")


add("reach-x-at-%d" % (R - 1), nox(R - 1) + b"x" + nox(16),
    "x at offset R-1: only R-1 bytes behind it, no match")
add("reach-x-at-%d" % R, nox(R) + b"x" + nox(16),
    "x at offset R: exactly R bytes behind it, the first match")
add("reach-nl-filler", nox(20) + b"\n" + nox(R - 21) + b"x" + nox(16),
    "an embedded newline inside the R bytes ((?s) lets . cross it)")
add("reach-dense-512", nox(R) + b"".join(
    (b"x" if _f.below(4) else nox(1)) for _ in range(512 - R)),
    "512 B, none for R bytes then x on ~3 of 4 bytes (dense find-all)")
add("reach-early-x-512", b"".join((b"x" if _f.below(4) == 0 else nox(1))
                                  for _ in range(R - 1)) + nox(512 - R + 1),
    "512 B, x only inside the first R-1 bytes (every one is a near-miss)")

# ---- grow-*: counted look-behinds just satisfied / just missed ---------------
for k in (N - 1, N, N + 1):
    rng = Rng(0x40000 + k)
    add("grow-x%d-c" % k, prose(rng, 60) + b" " + b"x" * k + b"ccc" + b" tail",
        "%d x's then ccc, for (?<!x{N}) c+" % k)
    rng = Rng(0x41000 + k)
    add("grow-a%d-c" % k, prose(rng, 60) + b" " + b"a" * k + b"ccc" + b" tail",
        "%d a's then ccc, for (?<=a{N}) c+" % k)
_al = looktext.ALNUM36.encode()
add("grow-alnum36-hit", b"id=" + _al + b"!" + b" done",
    "the 36-byte literal then !")
add("grow-alnum36-miss", b"id=" + _al[1:] + b"!" + b" done",
    "the literal one byte short at the front, then !")
add("grow-alnum36-swap", b"id=" + _al[:-2] + _al[-1:] + _al[-2:-1] + b"!",
    "the literal's last two bytes swapped, then !")
for k in (M - 1, M, M + 1):
    rng = Rng(0x42000 + k)
    add("grow-ab%d-b" % k, prose(rng, 40) + b" a" + b"b" * k + b"bbb z",
        "a then %d b's then bbb, for (?<=ab{M}) b*" % k)

# ---- layered-* --------------------------------------------------------------
for i, n in enumerate((120, 300, 600)):
    rng = Rng(0x50000 + i)
    add("layered-ident-%d" % n, ident_text(rng, n),
        "%d B of identifier-ish tokens" % n)
add("layered-vowels", b"xyz aeiouaeiou q1 bbb12345 aaaiiiuuu zz", "vowel runs: the (?![aeiou]{3}) arm")
add("layered-short", b"abc de", "tokens shorter than the 4-byte look-ahead")
add("layered-digit-lead", b"abx9 q1w2e3r4 zzx5yy abc", "x[0-9] look-behind arm")

# ---- floor -------------------------------------------------------------------
add("floor-hash-line", b"# a comment line, one floor byte", "carries the floor byte '#'")

# ---- 0.2 ([B159], I-188): appended AFTER every 0.1 subject, own seeds ---------
# growla-*: `x(?=y{300})` -- an x then 299 / 300 / 301 y's (299 misses; 300
# and 301 match: a look-ahead needs the count, not the end of the run).
for k in (N - 1, N, N + 1):
    rng = Rng(0x43000 + k)
    add("growla-y%d-x" % k, prose(rng, 60) + b" x" + b"y" * k + b" tail",
        "x then %d y's, for x(?=y{N})" % k)
# zw-*: the assertion-only find-all patterns `(?<=foo)` / `(?=abc)`.
add("zw-edges", b"abcXfoo", "abc at offset 0 and foo ending at the subject's last byte "
    "(the empty matches at offsets 0 and n)")
_z = Rng(0x44000)
add("zw-mixed-300", prose(_z, 120) + b" foo1 abc2 fo abx foofoo abcabc " + prose(_z, 120),
    "prose around foo / abc / near-misses / doubled runs")
# runc-*: `(?<=ab)c+` and `(?<!ab)c+\\d{4}` over ab/c runs.
add("runc-ab-mix", b"abccc xbcc aacc abc ab-c cc ccabcc abcccc.", "ab then c runs, with near-misses")
add("runc-digit-mix", b"xcc1234 abc1234 ab c123 cc12345 c999 abcc5678 cccc0000",
    "c runs then 4 / 3 / 5 digits, some right after ab")


def main():
    os.makedirs(OUT, exist_ok=True)
    seen = set()
    lines = ["id\tlen\tsha256\tdescription\tperiodic"]
    for sid, body, desc in SUBJECTS:
        if sid in seen:
            raise SystemExit("duplicate subject id %r" % sid)
        seen.add(sid)
        with open(os.path.join(OUT, sid + ".bin"), "wb") as f:
            f.write(body)
        lines.append("%s\t%d\t%s\t%s\t%s" % (sid, len(body), hashlib.sha256(body).hexdigest(),
                                           desc, looktext.periodic_field(body)))
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as mf:
        mf.write("\n".join(lines) + "\n")
    print("gen_subjects: %d subjects (%d..%d B) -> %s, manifest -> %s"
          % (len(SUBJECTS), min(len(b) for _s, b, _d in SUBJECTS),
             max(len(b) for _s, b, _d in SUBJECTS), OUT, MANIFEST))


if __name__ == "__main__":
    main()
