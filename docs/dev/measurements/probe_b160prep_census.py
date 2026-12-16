"""docs/dev/measurements/probe_b160prep_census.py -- [B160] (lane b160prep, 2026-12-16, inbox I-192):
the byte-rate TABLE-VARIETY compile census. Compile-only (no match run, no timing, no store/reports write).

Every pattern of every sub-bench under bench/, both forms (plain, whole-subject `(?:P)\\z`), compiled `-e utf8`
under three configs {auto (caps), nocaps (--no-captures), vm (--engine=vm)} and seven arms:
  none (no --analysis: byte-rate=none), u8t0, u8g2s2, u8g2s10, u8g2s30, u8g2s50, u8t1s10
(the tables are the COMMITTED copies in testees/pcrec/analyses/, passed `-I <that dir> --analysis NAME`).
One long TSV row per (set, pattern, form, config, arm): the compile outcome, pcrec's own size numbers, the route
stamps, the scan-choice stamps (REQ_BYTE, REQ_RUN, REQ_WHY, REQ_HANDOFF, DFA_PREFILTER(+_OFFSETS), VM_PREFILTER,
VM_START_SCAN), the memchr literals of the emitted C, the FINDINGS stamp, and three hashes:
  v3     program identity v3 of the text as emitted;
  resid  v3 of the text with the scan-choice stamp lines removed and every memchr literal masked (a difference in
         `resid` is a program change BEYOND the scan byte/literal);
  other  sha of every RX_ stamp EXCEPT the scan-choice set and FINDINGS (route/size/machine stamps).

    python3 docs/dev/measurements/probe_b160prep_census.py OUT.tsv [JOBS] [PIN] [CONFIGS=auto,nocaps,vm]
    run from the worktree root, under `nice -n 19 ionice -c3`; PIN default 9d90cb691 (build/pcrec-<PIN>/build in the
    MAIN checkout).
"""
import concurrent.futures as cf
import hashlib, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import program_identity as PI                          # noqa: E402
from pcrecbench import subbench as _sb                  # noqa: E402
from pcrecbench import record as _rec                   # noqa: E402
from pcrecbench import capability as _cap               # noqa: E402

OUT = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
PIN = sys.argv[3] if len(sys.argv) > 3 else "9d90cb691"
CONFIGS = (sys.argv[4] if len(sys.argv) > 4 else "auto,nocaps,vm").split(",")
MAIN_BUILD = os.environ.get("B160_BUILD", "/home/pcrec/projects/pcrec-bench/build")
ANDIR = os.path.join(os.getcwd(), "testees/pcrec/analyses")
TMPROOT = "/var/tmp/pcrecbench/b160prep/tmp"
BASE = ["--features", "all"]
CFG = {"auto": [], "nocaps": ["--no-captures"], "vm": ["--engine=vm"]}
ARMS = ["none", "u8t0", "u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10"]
SCAN = ("REQ_BYTE", "REQ_RUN", "REQ_WHY", "REQ_HANDOFF", "DFA_PREFILTER", "DFA_PREFILTER_OFFSETS",
        "VM_PREFILTER", "VM_START_SCAN")
WARN = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")
STAMP = re.compile(r'^#define (RX_[A-Z0-9_]+) (.*)$', re.M)
MEMCHR = re.compile(r'memchr\(([^;]*?),\s*(\d+)\s*,')
SCANLINE = re.compile(r'^#define RX_(?:%s) .*\n' % "|".join(SCAN), re.M)
SIZE_WARN = ["--warn-emit-bytes=1"]


def emit(arm, cfgname, pat, workdir):
    os.makedirs(workdir, exist_ok=True)
    out = os.path.join(workdir, "a.c")
    b = os.path.join(MAIN_BUILD, "pcrec-%s/build/pcrec" % PIN)
    an = [] if arm == "none" else ["-I", ANDIR, "--analysis", arm]
    argv = ["nice", "-n", "19", "taskset", "-c", "0-5", b, "-p", "rx", "-fcomments"] + SIZE_WARN + BASE + \
           CFG[cfgname] + ["-e", "utf8"] + an + ["-o", out, "--pattern", bytes(pat)]
    try:
        r = subprocess.run(argv, capture_output=True, env=PI.C_ENV, timeout=900)
    except subprocess.TimeoutExpired:
        return None, "-", "TIMEOUT"
    if r.returncode != 0:
        return None, "-", r.stderr.decode("utf-8", "replace").strip().split("\n")[-1][:140].replace("\t", " ")
    ms = WARN.findall(r.stderr)
    sz = "%s:%s" % (ms[-1][0].decode(), ms[-1][1].decode()) if ms else "-"
    parts = []
    for p in (out, out[:-2] + ".h"):
        if os.path.exists(p):
            with open(p, "rb") as fh:
                parts.append(fh.read().decode("utf-8", "surrogateescape"))
    return PI.SEP.join(parts), sz, None


def sha(s):
    return hashlib.sha256(s.encode("utf-8", "surrogateescape")).hexdigest()[:12]


def row(setid, pname, form, cfgname, arm, text, sz, err):
    if text is None:
        return [setid, pname, form, cfgname, arm, "refused", err or "", "-"] + ["-"] * 14
    st = dict(STAMP.findall(text))
    g = lambda k: st.get("RX_" + k, "-").strip('"')
    mc = ",".join(sorted(set(m[1] for m in MEMCHR.findall(text)), key=int))
    masked = MEMCHR.sub(lambda m: "memchr(%s, #," % m.group(1), SCANLINE.sub("", text))
    # a *_WHY value quotes the artifact's own byte count, which moves by the length of the FINDINGS stamp text
    # (e.g. +40 B for `u8g2s30:dfd200e9f5675d8f` over `none`): digits are masked in WHY values so that is not a mover
    other = sha("\n".join("%s=%s" % (k, re.sub(r"\d+", "#", v) if k.endswith("WHY") else v)
                          for k, v in sorted(st.items())
                          if k[3:] not in SCAN and k != "RX_FINDINGS"))
    return [setid, pname, form, cfgname, arm, "ok", "", sz, g("ENGINE") + "/" + g("ENGINE_SEL"), g("REQ_BYTE"),
            g("REQ_RUN"), g("REQ_WHY"), g("REQ_HANDOFF"), g("DFA_PREFILTER"), g("DFA_PREFILTER_OFFSETS"),
            g("VM_PREFILTER"), g("VM_START_SCAN"), mc, g("FINDINGS"), sha(PI.normalize_v3(text)),
            sha(PI.normalize_v3(masked)), other]


HEAD = ["set", "pattern", "form", "config", "arm", "outcome", "refusal", "emit:code", "engine/sel", "req_byte",
        "req_run", "req_why", "req_handoff", "dfa_prefilter", "dfa_prefilter_offsets", "vm_prefilter",
        "vm_start_scan", "memchr", "findings", "v3", "resid", "other"]


def one(job):
    setid, pname, form, cfgname, pat = job
    rows = []
    with tempfile.TemporaryDirectory(dir=TMPROOT) as tmp:
        for arm in ARMS:
            t, sz, err = emit(arm, cfgname, pat, os.path.join(tmp, arm))
            rows.append(row(setid, pname, form, cfgname, arm, t, sz, err))
    return rows


def main():
    os.makedirs(TMPROOT, exist_ok=True)
    jobs = []
    for n in sorted(os.listdir("bench")):
        if not os.path.exists("bench/%s/subbench.toml" % n):
            continue
        sb = _sb.find(n)
        for p in sb.patterns:
            text = sb.pattern_bytes(p.name)
            fs = "free-spacing" in _cap.pattern_requires(p)
            for form, t in (("plain", text), ("whole", _rec.whole_subject_text(text, fs))):
                for c in CONFIGS:
                    jobs.append((sb.id, p.name, form, c, t))
    print("jobs", len(jobs), "pin", PIN, "arms", len(ARMS), file=sys.stderr, flush=True)
    with open(OUT, "w") as fh:
        fh.write("#pin=%s tables=%s\n" % (PIN, ANDIR))
        fh.write("\t".join(HEAD) + "\n")
        with cf.ThreadPoolExecutor(JOBS) as ex:
            for i, rs in enumerate(ex.map(one, jobs)):
                for r in rs:
                    fh.write("\t".join(r) + "\n")
                fh.flush()
                if i % 25 == 0:
                    print(i, "/", len(jobs), file=sys.stderr, flush=True)
    print("B160 CENSUS DONE %d cells" % len(jobs), file=sys.stderr)


if __name__ == "__main__":
    main()
