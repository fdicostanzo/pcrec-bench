#!/usr/bin/env python3
"""gen_patterns.py -- `patterns/*.rx` for the lookflip sub-bench.

Twenty members (fifteen at 0.1, five added at 0.2), every text authored here (none copied): the eight END-
ANCHORED look-behind/empty-alternation shapes, the large-reach dense
find-all (R from looktext.REACH_R), the four GROWERS, the layered composed
look-around pattern, and the floor. NOTES.md says why each row exists;
this file only holds the bytes.

    python3 bench/lookflip/gen_patterns.py           # write
    python3 bench/lookflip/gen_patterns.py --check    # re-derive + diff
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import looktext  # noqa: E402

OUT = os.path.join(HERE, "patterns")
R = looktext.REACH_R
N = looktext.GROW_COUNT

# name -> (text, hazard_class, size_class, tags)
TABLE = {
    # ---- the eight end-anchored members --------------------------------
    "end-lb-c-z": (rb"(?<=ab)c*\z", "none", "tiny", ["end-anchored", "lookbehind"]),
    "end-nlb-c-z": (rb"(?<!ab)c*\z", "none", "tiny", ["end-anchored", "neg-lookbehind"]),
    "end-nlb-nl-c-dollar": (rb"(?<!b\n)c*$", "none", "tiny",
                            ["end-anchored", "neg-lookbehind", "dollar"]),
    "end-ab-lb-dollar": (rb"[ab]+(?<=ab)$", "none", "tiny",
                         ["end-anchored", "lookbehind", "class-run"]),
    "end-ab-nlb-dollar": (rb"[ab]+(?<!ab)$", "none", "tiny",
                          ["end-anchored", "neg-lookbehind", "class-run"]),
    "end-alt-z-lb": (rb"c$|\Z\w(?<=\nb)$", "none", "tiny",
                     ["end-anchored", "lookbehind", "alternation"]),
    "end-empty-alt-dash": (rb"-?(?:(?=)|)$", "none", "tiny",
                           ["end-anchored", "empty-alternation"]),
    "end-empty-alt-w": (rb"\w{1,2}(?:(?=)|)$", "none", "tiny",
                        ["end-anchored", "empty-alternation"]),
    # ---- the large-reach dense find-all --------------------------------
    "reach-dense": (b"(?<=(?s).{%d})x" % R, "none", "tiny",
                    ["reach", "lookbehind", "find-all"]),
    # ---- the growers ---------------------------------------------------
    "grow-nlb-x300": (b"(?<!x{%d})c+" % N, "large-count", "small",
                      ["grower", "neg-lookbehind"]),
    "grow-lb-a300": (b"(?<=a{%d})c+" % N, "large-count", "small",
                     ["grower", "lookbehind"]),
    "grow-lb-alnum36": (b"(?<=" + looktext.ALNUM36.encode() + b")!", "none",
                        "small", ["grower", "lookbehind", "literal-36"]),
    "grow-lb-ab64": (b"(?<=ab{%d})b*" % looktext.AB_COUNT, "large-count",
                     "small", ["grower", "lookbehind"]),
    # ---- the layered composed k=4 --------------------------------------
    "layered-k4": (rb"(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})",
                   "none", "small", ["layered", "k4", "lookbehind", "lookahead"]),
    # ---- 0.2 ([B159], I-188): the lookaround-flip additions -------------
    "grow-la-y300": (b"x(?=y{%d})" % N, "large-count", "small",
                     ["grower", "lookahead"]),
    "zw-lb-foo": (rb"(?<=foo)", "none", "tiny",
                  ["zero-width", "lookbehind", "find-all", "assertion-only"]),
    "zw-la-abc": (rb"(?=abc)", "none", "tiny",
                  ["zero-width", "lookahead", "find-all", "assertion-only"]),
    "run-lb-ab-c": (rb"(?<=ab)c+", "none", "tiny", ["run", "lookbehind"]),
    "run-nlb-ab-cd4": (rb"(?<!ab)c+\d{4}", "none", "tiny",
                       ["run", "neg-lookbehind", "digits"]),
    # ---- the floor -----------------------------------------------------
    "floor": (looktext.FLOOR_BYTE, "none", "tiny", ["floor", "control", "one-literal"]),
}
FLOOR_NAME = "floor"
for _n, (_t, *_r) in TABLE.items():
    if _n != "floor" and looktext.FLOOR_BYTE in _t:
        raise SystemExit("%s: contains the floor byte" % _n)

PATTERNS = {n: v[0] for n, v in TABLE.items()}
META = {n: v[1:] for n, v in TABLE.items()}


def check(patterns, out):
    bad = []
    for name, text in patterns.items():
        path = os.path.join(out, name + ".rx")
        if not os.path.exists(path):
            bad.append("%s: missing" % path)
            continue
        with open(path, "rb") as f:
            have = f.read()
        if have != text:
            bad.append("%s: committed %r != derived %r" % (path, have, text))
    have_names = ({os.path.splitext(f)[0] for f in os.listdir(out)
                   if f.endswith(".rx")} if os.path.isdir(out) else set())
    for name in sorted(have_names - set(patterns)):
        bad.append("%s.rx: committed but no longer derived" % name)
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if args.check:
        bad = check(PATTERNS, args.out)
        if bad:
            print("gen_patterns --check: %d problem(s):" % len(bad), file=sys.stderr)
            for b in bad:
                print("  " + b, file=sys.stderr)
            return 1
        print("gen_patterns --check: %d pattern(s) re-derive byte for byte"
              % len(PATTERNS))
        return 0
    os.makedirs(args.out, exist_ok=True)
    for name, text in PATTERNS.items():
        with open(os.path.join(args.out, name + ".rx"), "wb") as f:
            f.write(text)
    print("gen_patterns: %d pattern(s) -> %s" % (len(PATTERNS), args.out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
