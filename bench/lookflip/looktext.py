"""looktext.py -- the lookflip sub-bench's one shared module: the pattern
table's PARAMETERS (R, the growers' counts), the deterministic text
primitives both subject generators draw from, and `periodic_field`.

DETERMINISM. The only randomness primitive is `random.Random(seed)
.getrandbits(32)` (documented stable across CPython versions); `Rng` builds
every other draw on it. `random.choice/sample/randrange` are NOT used (their
internals have changed between releases and a committed manifest must
reproduce byte for byte). Same rule as bench/loglines/logtext.py.

R IS A PARAMETER. `REACH_R` is the look-behind reach of the dense find-all
member `reach-dense` (`(?<=(?s).{R})x`). It is provisional (64); changing it
is this ONE line, and `gen_patterns.py`, both subject generators and the
manifests all follow it (re-run the five generators; `make check-harness`
then re-derives every expectation). The grower counts are the same kind of
constant (GROW_COUNT, AB_COUNT).
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))

from pcrecbench.periodic import periodic_field  # noqa: F401,E402

REACH_R = 64          # the look-behind reach of `reach-dense` (one-line change)
GROW_COUNT = 300      # the counted look-behinds x{300} / a{300}
AB_COUNT = 64         # `(?<=ab{64})b*`
ALNUM36 = "abcdefghijklmnopqrstuvwxyz0123456789"

FLOOR_BYTE = b"#"


class Rng:
    def __init__(self, seed):
        self._r = random.Random(seed)

    def u32(self):
        return self._r.getrandbits(32)

    def below(self, n):
        return self.u32() % n

    def pick(self, seq):
        return seq[self.below(len(seq))]


WORDS = ("the of and to in is it that was for on are with as his they be at "
         "one have this from or had by hot but some what there we can out "
         "other were all your when up use word how said an each she which "
         "do their time if will way about many then them write would like "
         "so these her long make thing see him two has look more day could "
         "go come did number sound no most people my over know water than "
         "call first who may down side been now find any new work part take "
         "get place made live where after back little only round man year "
         "came show every good me give our under name very through just "
         "form sentence great think say help low line differ turn cause "
         "much mean before move right boy old too same tell does set three "
         "want air well also play small end put home read hand port large "
         "spell add even land here must big high such follow act why ask "
         "men change went light kind off need house picture try us again "
         "animal point mother world near build self earth father next exit "
         "box index max extra relax tax complex six").split()

# A filler alphabet WITHOUT 'x' (the dense find-all's `x` is the signal).
NOX = "abcdefghijklmnopqrstuvwyz"
IDENT = "abcdefghijklmnopqrstuvwxyz0123456789"
VOWELS = "aeiou"


def prose(rng, n):
    """Exactly n bytes of space-separated words, last byte a letter."""
    out = []
    size = 0
    while size < n:
        w = rng.pick(WORDS)
        out.append(w)
        size += len(w) + 1
    s = " ".join(out)[:n]
    if s.endswith(" "):
        s = s[:-1] + "e"
    return s.encode("ascii")


def prose_lines(rng, n, width=80):
    """Exactly n bytes of newline-wrapped prose lines (~width bytes each),
    last byte a letter."""
    lines = []
    size = 0
    while size < n:
        ln = prose(rng, width - 8 + rng.below(16))
        lines.append(ln)
        size += len(ln) + 1
    s = b"\n".join(lines)[:n]
    if s[-1:] in (b" ", b"\n"):
        s = s[:-1] + b"e"
    return s


def ident_text(rng, n):
    """n bytes of identifier-ish tokens ([a-z0-9], 3-12 long) separated by
    one of ' -_./', last byte alphanumeric."""
    parts = []
    size = 0
    while size < n:
        tok = "".join(rng.pick(IDENT) for _ in range(3 + rng.below(10)))
        parts.append(tok)
        parts.append(rng.pick(" -_./"))
        size += len(tok) + 1
    s = "".join(parts)[:n]
    if not s[-1].isalnum():
        s = s[:-1] + "k"
    return s.encode("ascii")


def ab_run(rng, n):
    return bytes(97 + rng.below(2) for _ in range(n))
