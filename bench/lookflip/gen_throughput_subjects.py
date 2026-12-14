#!/usr/bin/env python3
"""gen_throughput_subjects.py -- the lookflip sub-bench's THROUGHPUT subjects
(regime throughput = find-all over a large subject; expectations record the
first span and the non-overlapping match COUNT).

  tp-prose-end-ab-256k   256 KiB newline-wrapped prose, ends `ab`
  tp-prose-end-bnl-256k  the same shape (other seed), ends `b\\n`
  tp-prose-end-dash-256k the same shape (other seed), ends `x-`
      -- long lines whose ENDING decides the end-anchored members; the
      body is prose, so the failing scan visits every start.
  tp-abrun-ab-1536 / tp-abrun-ba-1536  1.5 KiB [ab]-only runs ending ab /
      ba -- the `[ab]+(?<=ab)$` pair's quadratic arm, sized under
      libpcre2's 10 M match limit (n^2/2 ~ 1.2 M).
  tp-reach-dense-1m      1 MiB: no x in the first R bytes, then x on ~1 of
      4 bytes (~260 k matches of `(?<=(?s).{R})x`)
  tp-reach-sparse-256k   256 KiB: one x every 1021 bytes after R
  tp-grow-256k           256 KiB of prose with a motif planted every ~2 KiB
      cycling through the growers' satisfied / just-missed shapes
  tp-layered-256k        256 KiB of identifier-ish tokens, dense matches
      for the layered k=4 pattern
  tp-dense-{foo,abc}-{256k,1m}  (0.2) `foo`/`abc` + 3 pseudo-random bytes, tiled:
      the assertion-only find-all members' dense subjects
  tp-prose-digit-1m      (0.2) 1 MiB [a-z0-9] tokens + spaces, for `(?<!ab)c+\\d{4}`

    python3 bench/lookflip/gen_throughput_subjects.py
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import looktext  # noqa: E402
from looktext import Rng, prose, prose_lines, ident_text, ab_run  # noqa: E402

OUT = os.path.join(HERE, "throughput")
MANIFEST = os.path.join(HERE, "manifest_throughput.tsv")
R = looktext.REACH_R
N = looktext.GROW_COUNT
M = looktext.AB_COUNT
K256 = 256 * 1024
IDENT_ALNUM = looktext.IDENT

ROWS = []   # (id, bytes, desc)


def add(sid, body, desc):
    ROWS.append((sid, body, desc))


for tag, seed, end, d in (("ab", 1, b"ab", "ends ab"),
                          ("bnl", 2, b"b\n", "ends b + final newline"),
                          ("dash", 3, b"x-", "ends x-")):
    rng = Rng(0x60000 + seed)
    add("tp-prose-end-%s-256k" % tag, prose_lines(rng, K256 - len(end), 80) + end,
        "256 KiB wrapped prose (~80 B lines), %s" % d)

for tag, end in (("ab", b"ab"), ("ba", b"ba")):
    rng = Rng(0x61000 + len(tag) + end[0])
    add("tp-abrun-%s-1536" % tag, ab_run(rng, 1534) + end,
        "1.5 KiB [ab]-only run, ends %s (under libpcre2's match limit)" % tag)

# dense find-all
rng = Rng(0x62000)
nox = looktext.NOX
buf = bytearray()
for _ in range(R):
    buf.append(ord(nox[rng.below(len(nox))]))
while len(buf) < 1024 * 1024:
    buf.append(ord("x") if rng.below(4) == 0 else ord(nox[rng.below(len(nox))]))
add("tp-reach-dense-1m", bytes(buf),
    "1 MiB: R filler bytes with no x, then x on ~1 of 4 bytes")
buf = bytearray()
while len(buf) < K256:
    chunk = bytearray(ord(nox[rng.below(len(nox))]) for _ in range(1020))
    buf += chunk + b"x"
add("tp-reach-sparse-256k", bytes(buf[:K256]),
    "256 KiB: x once per 1021 bytes (R filler bytes first)")

# growers
_al = looktext.ALNUM36.encode()
MOTIFS = [
    b"x" * (N - 1) + b"ccc", b"x" * N + b"ccc", b"x" * (N + 1) + b"ccc",
    b"a" * (N - 1) + b"ccc", b"a" * N + b"ccc", b"a" * (N + 1) + b"ccc",
    _al + b"!", _al[1:] + b"!",
    b"a" + b"b" * (M - 1) + b"bbb", b"a" + b"b" * M + b"bbb", b"a" + b"b" * (M + 1) + b"bbb",
]
rng = Rng(0x63000)
parts = []
size = 0
i = 0
while size < K256:
    gap = prose(rng, 1200 + rng.below(800))
    m = MOTIFS[i % len(MOTIFS)]
    i += 1
    piece = gap + b" " + m + b" "
    parts.append(piece)
    size += len(piece)
add("tp-grow-256k", b"".join(parts)[:K256 - 1] + b"z",
    "256 KiB prose, a grower motif (299/300/301 x or a runs + ccc, the 36-byte "
    "literal + !, a b{63,64,65} run) every ~2 KiB")

rng = Rng(0x64000)
add("tp-layered-256k", ident_text(rng, K256), "256 KiB of identifier-ish tokens")


# ---- 0.2 ([B159], I-188): appended after every 0.1 draw, own seeds ----------
def dense(word, seed, n):
    """`word` + 3 fresh deterministic pseudo-random bytes, tiled to n bytes
    (every unit draws its own 3 bytes: NOT periodic)."""
    rng = Rng(seed)
    out = bytearray()
    while len(out) < n:
        out += word + bytes(rng.below(256) for _ in range(3))
    return bytes(out[:n])


for tag, word, seed in (("foo", b"foo", 0x65000), ("abc", b"abc", 0x66000)):
    for sz, szn in (("256k", K256), ("1m", 4 * K256)):
        add("tp-dense-%s-%s" % (tag, sz), dense(word, seed + szn // 1024, szn),
            "%s: `%s` + 3 pseudo-random bytes per unit, tiled (a zero-width match every 6 B)"
            % (sz, tag))

rng = Rng(0x67000)
_toks = []
_size = 0
while _size < 4 * K256:
    _t = "".join(rng.pick(IDENT_ALNUM) for _ in range(2 + rng.below(8)))
    _toks.append(_t)
    _size += len(_t) + 1
_body = " ".join(_toks).encode("ascii")[:4 * K256 - 1] + b"z"
add("tp-prose-digit-1m", _body,
    "1 MiB of [a-z0-9] tokens (2-9 long) separated by single spaces, last byte z")


def main():
    os.makedirs(OUT, exist_ok=True)
    lines = ["id\tlen\tsha256\tdescription\tperiodic"]
    seen = set()
    for sid, body, desc in ROWS:
        assert sid not in seen, sid
        seen.add(sid)
        assert len(body) > 1024, (sid, "must exceed the short-search cap")
        with open(os.path.join(OUT, sid + ".bin"), "wb") as f:
            f.write(body)
        lines.append("%s\t%d\t%s\t%s\t%s" % (sid, len(body), hashlib.sha256(body).hexdigest(),
                                           desc, looktext.periodic_field(body)))
    with open(MANIFEST, "w", encoding="utf-8", newline="\n") as mf:
        mf.write("\n".join(lines) + "\n")
    print("gen_throughput_subjects: %d subjects (%d B total) -> %s, manifest -> %s"
          % (len(ROWS), sum(len(b) for _s, b, _d in ROWS), OUT, MANIFEST))


if __name__ == "__main__":
    main()
