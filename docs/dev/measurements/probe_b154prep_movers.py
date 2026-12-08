"""docs/dev/measurements/probe_b154prep_movers.py -- [B154] (lane b154prep,
2026-12-08, inbox I-181): THE U3 MOVER TABLE at pin 6a59f8296. For each
pattern I-181 names, compile (plain form, the adapter's argv shape
`-p rx -fcomments --warn-emit-bytes=1 --features all [ENC] FLAGS -o a.c
--pattern P`) under four arms and read the stamps off the emitted text:

  default    build/pcrec-6a59f8296/build/pcrec               (the VM twin)
  lever      .../pcrec-harness --harness=product              (U3's moved arm)
  levnorev   .../pcrec-harness --harness=product -fno-rev-end
  levdeny    .../pcrec-harness --harness=product -fno-long-lookaround-dfa
             (I-181: == default byte for byte; compared here as raw text)

MOVES = the lever's RX_ENGINE is `dfa` where the default's is `vm`. A row the
lever DECLINES (RX_ENGINE stays `vm` under the lever) is a finding; its
RX_ENGINE_SEL / RX_ENGINE_WHY are printed. For `(?<=(?s).{R})x` the largest
R <= 64 the lever admits is found by bisection over R in 1..64.
Compile-only, no gcc, no timing.

    python3 docs/dev/measurements/probe_b154prep_movers.py
"""
import os, re, subprocess, sys, tempfile
sys.path.insert(0, os.getcwd())
from pcrecbench import subbench as _sb                  # noqa: E402

B = os.environ.get("B154_BUILD", "/home/pcrec/projects/pcrec-bench/build") + "/pcrec-6a59f8296/build/"
PCREC, HARN = B + "pcrec", B + "pcrec-harness"
STAMP = re.compile(r'^#define (RX_[A-Z0-9_]+) (.*)$', re.M)
WARN = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")
ARMS = (("default", PCREC, []), ("lever", HARN, ["--harness=product"]),
        ("levnorev", HARN, ["--harness=product", "-fno-rev-end"]),
        ("levdeny", HARN, ["--harness=product", "-fno-long-lookaround-dfa"]))


def bench(setname, pid):
    sb = _sb.find(setname)
    return bytes(sb.pattern_bytes(pid))


def emit(binary, flags, pat, d):
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, "a.c")
    r = subprocess.run([binary, "-p", "rx", "-fcomments", "--warn-emit-bytes=1", "--features", "all"]
                       + flags + ["-o", out, "--pattern", pat], capture_output=True, timeout=600)
    if r.returncode != 0:
        return None, r.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or ["?"], None
    t = open(out, encoding="utf-8", errors="surrogateescape").read()
    h = out[:-2] + ".h"
    if os.path.exists(h):
        t += "\n" + open(h, encoding="utf-8", errors="surrogateescape").read()
    ms = WARN.findall(r.stderr)
    return t, None, ("%s:%s" % (ms[-1][0].decode(), ms[-1][1].decode())) if ms else "-"


def row(label, pat, enc, tmp):
    res = {}
    for name, binary, fl in ARMS:
        t, err, sz = emit(binary, enc + fl, pat, os.path.join(tmp, name))
        res[name] = (t, err, sz, dict(STAMP.findall(t or "")))
    d, l = res["default"][3], res["lever"][3]
    if res["lever"][0] is None:
        verdict = "LEVER-REFUSED: %s" % res["lever"][1]
    elif d.get("RX_ENGINE") == '"vm"' and l.get("RX_ENGINE") == '"dfa"':
        verdict = "MOVES"
    elif l.get("RX_ENGINE") == '"vm"':
        verdict = "DECLINED"
    else:
        verdict = "default already %s" % d.get("RX_ENGINE")
    deny = "byte-identical" if res["levdeny"][0] is not None and res["levdeny"][0] == res["default"][0] \
        else "DIFFERS"
    nr = res["levnorev"][3]
    print("%-44s %-9s def=%s/%s lev=%s/%s/%s sel=%s norev=%s/%s bytes def=%s lev=%s deny==def:%s"
          % (label[:44], verdict.split(":")[0], d.get("RX_ENGINE", "-"), d.get("RX_DFA_SCAN", "-"),
             l.get("RX_ENGINE", "-"), l.get("RX_DFA_SCAN", "-"), l.get("RX_DFA_START", "-"),
             l.get("RX_ENGINE_SEL", "-"), nr.get("RX_ENGINE", "-"), nr.get("RX_DFA_SCAN", "-"),
             res["default"][2], res["lever"][2], deny))
    if verdict != "MOVES":
        print("    why: lever RX_ENGINE_WHY=%s  %s" % (l.get("RX_ENGINE_WHY", "-"), verdict))
    return verdict, res


def main():
    tmp = tempfile.mkdtemp(prefix="b154movers-", dir=os.environ.get("TMPDIR", "/var/tmp"))
    print("# pcrec %s / pcrec-harness %s (pin 6a59f8296); plain form; `--features all` as the adapter" % (PCREC, HARN))
    print("== bench lookaround patterns")
    for s, p, enc in (("syntax", "lka-neg", []), ("syntax", "lka-pos", []), ("syntax", "lka-nonatomic", []),
                      ("syntax", "lkb-neg", []), ("utf8", "asr-lb-varwidth", ["-e", "utf8"]),
                      ("utf8", "asr-lb-neg", ["-e", "utf8"])):
        pat = bench(s, p)
        row("%s %s %s" % (s, p, pat.decode("utf-8", "replace")), pat, enc, os.path.join(tmp, p))
    print("== the eight rev-end movers (byte)")
    for i, p in enumerate((r"(?<=ab)c*\z", r"(?<!ab)c*\z", "(?<!b\\n)c*$", r"[ab]+(?<=ab)$",
                           r"[ab]+(?<!ab)$", r"c$|\Z\w(?<=\nb)$", r"-?(?:(?=)|)$", r"\w{1,2}(?:(?=)|)$")):
        row(p, p.encode(), [], os.path.join(tmp, "re%d" % i))
    print("== (?<=(?s).{R})x")
    adm = {}
    for R in (16, 32, 64):
        v, _ = row("(?<=(?s).{%d})x" % R, ("(?<=(?s).{%d})x" % R).encode(), [], os.path.join(tmp, "R%d" % R))
        adm[R] = v == "MOVES"
    # bisection for the largest admitted R (assumes admission is monotone in R; checked at the edge)
    lo, hi = 1, 64
    if adm[64]:
        best = 64
    else:
        while lo < hi:
            mid = (lo + hi + 1) // 2
            t, _e, _s = emit(HARN, ["--harness=product"], ("(?<=(?s).{%d})x" % mid).encode(),
                             os.path.join(tmp, "bis%d" % mid))
            if t is not None and dict(STAMP.findall(t)).get("RX_ENGINE") == '"dfa"':
                lo = mid
            else:
                hi = mid - 1
        best = lo
    edge = []
    for R in (best, best + 1):
        if R <= 64:
            t, _e, _s = emit(HARN, ["--harness=product"], ("(?<=(?s).{%d})x" % R).encode(),
                             os.path.join(tmp, "edge%d" % R))
            edge.append("R=%d lever engine %s" % (R, dict(STAMP.findall(t or "")).get("RX_ENGINE", "refused")))
    print("largest R <= 64 the lever admits: %d   (%s)" % (best, "; ".join(edge)))
    print("== growers")
    for i, p in enumerate((r"(?<!x{300})c+", r"(?<=a{300})c+",
                           r"(?<=abcdefghijklmnopqrstuvwxyz0123456789)!", r"(?<=ab{64})b*")):
        row(p, p.encode(), [], os.path.join(tmp, "g%d" % i))
    print("== layered composed k=4")
    p = r"(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})"
    row(p, p.encode(), [], os.path.join(tmp, "k4"))
    print("== K178 never-match witnesses (default pcrec, abi 114)")
    for p in ("a$b", "^a$b", "$a", r"\Aa\zb", r"a\Zb", "(?m)a$b"):
        t, err, sz = emit(PCREC, [], p.encode(), os.path.join(tmp, "nm" + re.sub(r"\W", "_", p)))
        s = dict(STAMP.findall(t or ""))
        print("%-10s engine=%s dfa_scan=%s sel=%s bytes=%s" % (p, s.get("RX_ENGINE"), s.get("RX_DFA_SCAN"),
                                                              s.get("RX_ENGINE_SEL"), sz))


if __name__ == "__main__":
    main()
