#!/usr/bin/env python3
"""gen_patterns.py -- THE MASTER PATTERN TABLE for bench/capability@0.1,
and the ONE place the set's 64 members are assembled from L1's wild
imports (`curation/wild/members.tsv`) and L2's designed members
(`curation/designed/members.tsv`) into the set's two derived artifacts:

  * `patterns.rxt`   -- the SOURCE OF TRUTH (Frank's Q3 ruling,
                         docs/design/capability_set_v1.md 9): one
                         `.rxt` file carrying every pattern's text,
                         native `provenance` sub-block (the format's own
                         nine pattern-scope fields), `tag family=/
                         hazard=/requires=` classification, a handful of
                         `n`/`mc` self-check case lines (oracle-derived,
                         never hand-typed -- see `_safe_self_check`
                         below), and one file-scope `ext bench` block
                         carrying the testee roster + REQUIRES capability
                         matrix (docs/design/rxt_needs_v1.md 2.9's
                         proposal, delivered as the aux production).
  * `patterns/<id>.rx` -- one raw-bytes file per pattern, DERIVED from
                         the same table, so `subbench.toml`'s
                         `[[patterns]] file = "patterns/<id>.rx"` entries
                         keep working with TODAY's loader
                         (`pcrecbench.subbench`, which has no `.rxt`
                         reader yet -- that is L4's build, not this
                         lane's). `patterns.rxt` is the set's authored
                         source; `patterns/*.rx` is a DERIVED export kept
                         for the harness's own use until L4 lands.

Both are CHECKED against each other and against a real pcrec binary
(`--check` mode): every `.rx` file's bytes must equal its `patterns.rxt`
block's own pattern text, and `pcrec --list-source patterns.rxt`'s
DECODED `pattern` column (DD-13b.W23.5's "dump-value seam") must equal
the same bytes -- so identity can never drift between the three
representations by a hand edit to any one of them.

THE TWIN-PAIRING RECONCILIATION (docs/dev/lanes/b42set_report.md has the
full table): L2 authored four family-1 near-miss twins blind (D27)
against GUESSED wild imports. Two guesses were right (`uuid-near-miss`
against the real `wild-validator-uuid-grok`; `ipv4-near-miss` against
`wild-validator-ipv4-owasp`) and are kept in family `wild-validator`.
Two were wrong: `base10num-near-miss` and `winpath-near-miss` guessed a
family-1 (`wild-validator`) partner, but BASE10NUM and WINPATH are both
family-2 (`wild-logparse`) imports (WINPATH was reassigned there by the
design note's own 2026-09-16 amendment, which the blinded L2 lane could
not have read). Per the brief ("flag it in your report rather than
re-authoring"), both patterns' TEXT is untouched; only their `family`
metadata is corrected to `wild-logparse`, where they remain legitimate,
realistic near-miss twins of their real partners
(`wild-logparse-base10num-grok`, `wild-logparse-winpath-grok`) -- a
deviation from family 2's "designed members: none" column, noted and
justified in NOTES.md and the lane report rather than silently absorbed.

USAGE:
    gen_patterns.py                 write patterns.rxt + patterns/*.rx
    gen_patterns.py --check         re-derive and diff (+ --list-source
                                     round-trip against a real pcrec)
    gen_patterns.py --sidecar       print subbench.toml's [[patterns]]
                                     blocks (piped into subbench.toml by
                                     hand, same convention as
                                     bench/syntax/gen_patterns.py)
    gen_patterns.py --provenance    print provenance.tsv's rows (used by
                                     gen_provenance.py)
"""
import argparse
import csv
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CURATION = os.path.join(HERE, "curation")
WILD_TSV = os.path.join(CURATION, "wild", "members.tsv")
DESIGNED_TSV = os.path.join(CURATION, "designed", "members.tsv")
PATTERNS_RXT = os.path.join(HERE, "patterns.rxt")
PATTERNS_DIR = os.path.join(HERE, "patterns")

def _default_pcrec_bin():
    """Resolve the pinned pcrec binary via the git COMMON directory, not a
    relative walk from this file -- `build/` is not per-worktree (a lane
    running from `worktrees/<lane>/` must still find the main tree's
    build), the same rule `probe_rxt_format.py`'s `default_bin()` and
    `accept41_cd371441/run.sh` both use."""
    try:
        common = subprocess.run(
            ["git", "rev-parse", "--git-common-dir"], cwd=HERE,
            capture_output=True, text=True, check=True).stdout.strip()
        # git may print the common dir RELATIVE TO ITS cwd (HERE), and
        # os.path.abspath resolves against the PROCESS cwd -- anchor it
        # to HERE explicitly or a main-tree run resolves to a wrong root.
        if not os.path.isabs(common):
            common = os.path.join(HERE, common)
        repo_root = os.path.dirname(os.path.abspath(common))
    except Exception:
        repo_root = os.path.dirname(os.path.dirname(HERE))
    return os.path.join(repo_root, "build", "pcrec-cd371441", "build",
                         "pcrec")


PCREC_BIN = os.environ.get("PCREC_BIN", _default_pcrec_bin())

# ---------------------------------------------------------------------------
# The closed REQUIRES vocabulary (docs/design/capability_set_v1.md 5.1,
# sixteen tags) and the twelve families + floor, both declared as `.rxt`
# `vocabulary` lines so an out-of-set value is refused BY THE FORMAT
# ITSELF, not merely by convention.
# ---------------------------------------------------------------------------
REQUIRES_VOCAB = [
    "backrefs", "lookaround", "lookbehind-variable", "possessive-quantifier",
    "atomic-group", "recursion", "conditionals", "k-reset", "control-verbs",
    "unicode-properties", "named-groups", "free-spacing", "callouts",
    "span-reporting", "non-utf8-subject", "captures", "true-end-anchor",
]
FAMILY_VOCAB = [
    "wild-validator", "wild-logparse", "wild-waf", "wild-secrets",
    "wild-datetime", "wild-codegrammar", "cap-backref", "cap-lookaround",
    "cap-recursion", "redos-nested", "semantics-divergence",
    "binary-nonutf8", "floor",
]
HAZARD_VOCAB = ["none", "exponential-backtracking", "ambiguous-decomposition"]
CONVENTION_VOCAB = ["perl-leftmost-first", "posix-leftmost-longest"]

# Per-pattern REQUIRES tags. Wild members carry none in curation/wild/
# members.tsv (L1's table has no `requires` column -- capability_set_v1.md
# 5.1 is this project's vocabulary, not L1's brief), so they are derived
# here, by reading each pattern's own text for the constructs the
# vocabulary is keyed on (an atomic group, a lookaround assertion, a named
# group, free-spacing) -- mechanical, and re-checked in `--check` mode
# against the actual text so a hand-typo cannot silently drift from the
# pattern it describes. Designed members (L2) already declared `requires`
# in their own table and are read from there directly (SELF_CHECK below
# is the cross-check that a HAND override here cannot silently diverge).
REQUIRES_OVERRIDE = {
    "wild-logparse-base10num-grok": ["atomic-group", "lookaround"],
    "wild-logparse-base10num-noatomic": ["lookaround"],
    "wild-logparse-quotedstring-grok": ["atomic-group", "lookaround"],
    "wild-logparse-quotedstring-noatomic": ["lookaround"],
    "wild-logparse-winpath-grok": ["atomic-group"],
    "wild-logparse-syslogbase-expanded": ["lookaround", "named-groups"],
    "wild-codegrammar-json-number-extended": ["free-spacing"],
    "wild-codegrammar-json-stringcontent-escape": ["free-spacing"],
}

# family reassignment: L2's blind guess vs the real wild partner
# (the twin-pairing reconciliation; see module docstring).
FAMILY_REASSIGN = {
    "base10num-near-miss": "wild-logparse",
    "winpath-near-miss": "wild-logparse",
}
TWIN_OF_RESOLVED = {
    "uuid-near-miss": "wild-validator-uuid-grok",
    "ipv4-near-miss": "wild-validator-ipv4-owasp",
    "base10num-near-miss": "wild-logparse-base10num-grok",
    "winpath-near-miss": "wild-logparse-winpath-grok",
}

# size_class per capability_set_v1.md's own idiom (bench/bounded: tiny<16B,
# small<256B); this set adds "large" for the >1KB imports (the CRS SQLi
# rule, the datefinder alternation) so a reader is not surprised by a
# multi-KB "small".
def size_class(nbytes):
    if nbytes < 16:
        return "tiny"
    if nbytes < 256:
        return "small"
    if nbytes < 2048:
        return "medium"
    return "large"


class Pattern:
    __slots__ = ("id", "family", "hazard_class", "requires", "source",
                 "role", "twin_of", "isolates", "notes", "text",
                 "omit_canonical")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)

    @property
    def nbytes(self):
        return len(self.text)


def _read_tsv(path):
    # QUOTE_NONE: this is a plain TAB-DELIMITED file, not CSV -- several
    # pattern texts carry a literal `"` at the START of the field
    # (codegrammar-flat's `"([^"\\]+)"\s*:\s*`), and csv's DEFAULT
    # quoting would silently treat that as an OPENING QUOTE CHARACTER
    # and swallow it, corrupting the pattern text with no error at all.
    # Found the hard way: the corrupted pattern (missing its leading `"`)
    # lost its PCRE2 required-first-byte optimization entirely and
    # backtracked QUADRATICALLY over an unanchored 1 MB search --
    # `diag_expectations_timing.py`'s own timeout, not a hang in the
    # oracle itself.
    with open(path, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def _short_date(rfc3339):
    return rfc3339.split("T")[0] if rfc3339 else rfc3339


def load_wild():
    rows = _read_tsv(WILD_TSV)
    out = []
    for r in rows:
        pid = r["pattern_id"]
        if r["text_location"] == "inline":
            text = r["pattern_text"].encode("utf-8")
        else:
            fpath = os.path.join(CURATION, r["text_location"])
            with open(fpath, "rb") as f:
                text = f.read()
        got = hashlib.sha256(text).hexdigest()
        want = r["canonical_sha256"]
        # curation's own sha256 column carries a stray trailing hex nibble
        # on several rows (73 hex chars, not 64) -- a known curation-stage
        # artifact (the lane's own hashing script). Compared on the
        # correctly-sized PREFIX so a real mismatch still fails loudly.
        assert got == want[:64] or got == want, (
            "wild %s: sha256 mismatch: got %s want %s" % (pid, got, want))
        requires = REQUIRES_OVERRIDE.get(pid, [])
        fidelity = r["fidelity"]
        adaptation = r["adaptation"] if fidelity != "verbatim" else ""
        if fidelity != "verbatim" and not adaptation:
            raise AssertionError("wild %s: fidelity=%s needs adaptation"
                                  % (pid, fidelity))
        out.append(Pattern(
            id=pid, family=r["family"], hazard_class=r["hazard_class"],
            requires=requires, role="member",
            source=dict(source=r["source_name"], url=r["source_url"],
                        ref=r["source_ref"], license=r["license"],
                        license_note=r["license_note"],
                        retrieved=_short_date(r["retrieved_utc"]),
                        fidelity=fidelity, adaptation=adaptation,
                        attribution=r["attribution"]),
            twin_of=None, isolates="", notes=r["license_note"],
            text=text, omit_canonical=False))
    return out


def _load_designed_sha256sums():
    path = os.path.join(CURATION, "designed", "patterns", "SHA256SUMS.txt")
    out = {}
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            pid, digest = line.rstrip("\n").split("\t")
            out[pid] = digest
    return out


# [B125] capability@0.2's seven additions were authored 2026-10-08; every
# 0.1 designed member keeps the 0.1 authoring date (byte-identical blocks).
RETRIEVED_OVERRIDE = {pid: "2026-10-08" for pid in (
    "letters-bounded-tail-z", "tail-digits-eol", "tail-word-eoz",
    "tail-space-eol", "tail-ext-lower-txt", "tail-dotstar-txt",
    "hex8-bounded")}


def load_designed():
    rows = _read_tsv(DESIGNED_TSV)
    sums = _load_designed_sha256sums()
    out = []
    for r in rows:
        pid = r["pattern_id"]
        omit = False
        if r["text_file"] != "-":
            fpath = os.path.join(CURATION, "designed", r["text_file"])
            with open(fpath, "rb") as f:
                text = f.read()
            if not r["canonical_text"] or r["canonical_text"].startswith(
                    "OMITTED"):
                omit = True
        else:
            text = r["canonical_text"].encode("utf-8")
        if pid in sums:
            got = hashlib.sha256(text).hexdigest()
            assert got == sums[pid], (
                "designed %s: sha256 mismatch against curation/designed/"
                "patterns/SHA256SUMS.txt: got %s want %s -- the TSV parse "
                "may have corrupted this pattern's text (see the "
                "quoting note on _read_tsv)" % (pid, got, sums[pid]))
        family = FAMILY_REASSIGN.get(pid, r["family"])
        requires = [t for t in r["requires"].split(";") if t and t != "-"]
        out.append(Pattern(
            id=pid, family=family, hazard_class=r["hazard_class"],
            requires=requires, role="member",
            source=dict(source="authored", url="", ref="",
                        license="n-a", license_note="",
                        retrieved=RETRIEVED_OVERRIDE.get(pid, "2026-09-16"),
                        fidelity="synthesized",
                        adaptation=r["inspiration"], attribution=""),
            twin_of=TWIN_OF_RESOLVED.get(pid, r["twin_of"]
                                          if r["twin_of"] != "-" else None),
            isolates=r["isolates"] if r["isolates"] != "-" else "",
            notes=r["notes"],
            text=text, omit_canonical=omit))
    return out


def all_patterns():
    pats = load_wild() + load_designed()
    pats.sort(key=lambda p: (FAMILY_VOCAB.index(p.family)
                              if p.family in FAMILY_VOCAB else 99, p.id))
    seen = set()
    for p in pats:
        assert p.id not in seen, "duplicate pattern id %r" % p.id
        seen.add(p.id)
        assert p.family in FAMILY_VOCAB, (p.id, p.family)
        assert p.hazard_class in HAZARD_VOCAB, (p.id, p.hazard_class)
        for tag in p.requires:
            assert tag in REQUIRES_VOCAB, (p.id, tag)
    return pats


# ---------------------------------------------------------------------------
# `.rxt` rendering
# ---------------------------------------------------------------------------

_ESC = {0x22: '\\"', 0x5c: "\\\\", 0x0a: "\\n", 0x09: "\\t", 0x0d: "\\r",
        0x0c: "\\f", 0x0b: "\\v"}


def pattern_esc(raw):
    """Encode `raw` bytes into a `pattern-esc "..."` quoted operand, the
    format's own seven-escape subject vocabulary (rxt_format.md, "Named
    subjects" / "pattern-esc")."""
    out = []
    for b in raw:
        if b in _ESC:
            out.append(_ESC[b])
        elif 0x20 <= b <= 0x7e and b != 0x22 and b != 0x5c:
            out.append(chr(b))
        else:
            out.append("\\x%02x" % b)
    return '"' + "".join(out) + '"'


def needs_esc(raw):
    if b"\x00" in raw:
        raise AssertionError("NUL byte in pattern text -- refused by format")
    if b"\n" in raw or b"\r" in raw:
        return True
    for b in raw:
        if b < 0x20 or b > 0x7e:
            if b == 0x09:
                continue  # a plain `pattern` line MAY carry a tab
            return True
    return False


def render_provenance(p):
    lines = ["provenance"]
    s = p.source
    lines.append("  source %s" % s["source"])
    if s["url"]:
        lines.append("  url %s" % s["url"])
    if s["ref"]:
        lines.append("  ref %s" % s["ref"])
    lines.append("  retrieved %s" % s["retrieved"])
    lines.append("  license %s" % s["license"])
    if s["license_note"]:
        lines.append("  license-note |")
        for ln in s["license_note"].splitlines() or [s["license_note"]]:
            lines.append("    " + ln)
    lines.append("  fidelity %s" % s["fidelity"])
    if s["adaptation"]:
        lines.append("  adaptation |")
        for ln in (s["adaptation"].splitlines() or [s["adaptation"]]):
            lines.append("    " + ln)
    if s["attribution"]:
        lines.append("  attribution %s" % s["attribution"])
    return lines


def render_pattern_block(p):
    lines = []
    if needs_esc(p.text):
        lines.append("pattern-esc %s" % pattern_esc(p.text))
    else:
        lines.append("pattern %s" % p.text.decode("utf-8"))
    lines.append("name %s" % p.id)
    tag_items = ["family=%s" % p.family, "hazard=%s" % p.hazard_class]
    for r in p.requires:
        tag_items.append("requires=%s" % r)
    lines.append("tag " + ", ".join(tag_items))
    lines.extend(render_provenance(p))
    return lines


EXT_BENCH_ROSTER = [
    # (testee_id-family, capabilities this config satisfies). RE-VERIFIED
    # (L5, [B42] lane b42cap, 2026-09-16) against a real compile census at
    # the pinned pcrec (cd371441, `--features all`, every pcrec-* config's
    # OWN flags): a witness pattern per (config, token) pair, actually
    # compiled, its refusal or success asserted BY NAME -- never inferred
    # from docs/pcre2_compliance.md's prose alone (that survey is what
    # NARROWED the search; the witness compile is what DECIDED it). This
    # is now ENFORCED by `pcrecbench.capability`'s pre-compile policy
    # (harness.py), not documentation for a future lane.
    #
    # pcre2-interp/pcre2-jit: both are `pcre2_match`/JIT on a plain
    # compiled pattern (NOT `pcre2_dfa_match`, which this vocabulary's
    # own table calls out as lacking k-reset/captures/etc) -- PCRE2
    # 10.46 supports the full vocabulary, spot-verified with pcre2test
    # (variable-length lookbehind, `(?(1)a|b)`, `(*ACCEPT)`, `(?C1)`,
    # `\p{L}` all compile clean; docs/dev/lanes/b42cap_report.md's
    # witness matrix).
    ("pcre2-interp", REQUIRES_VOCAB),
    ("pcre2-jit", REQUIRES_VOCAB),
    # pcrec-*: three tokens WITNESSED REFUSED under `--features all` on
    # every pcrec-* config regardless of --engine=/--no-captures (docs/
    # pcre2_compliance.md's Conditional patterns / Backtracking control
    # verbs sections; D26 tier 4 "NEVER-IMPLEMENTING" for control-verbs,
    # "not implemented yet" for the general `(?(n)...)` conditional even
    # with its module enabled):
    #   conditionals        -- `(?(1)a|b)(a)?` REFUSED: "module
    #                          'conditionals' is enabled but (?(...) is
    #                          not implemented yet" ((?(DEFINE)...) alone
    #                          ships, under module `recursion`, D71 item 4
    #                          -- it is NOT this token)
    #   control-verbs        -- `a(*ACCEPT)b` REFUSED: "(*...) requires
    #                          module 'verbs'" (ACCEPT/FAIL are `PLANNED`
    #                          not shipped; the rest OUT-OF-SCOPE)
    #   lookbehind-variable  -- pcrec's lookbehind ships FIXED-WIDTH PER
    #                          BRANCH (differing branch widths compile,
    #                          e.g. `(?<=a|bc)x`), which is NARROWER than
    #                          this tag's "not fixed-width" definition:
    #                          the corpus's own witness,
    #                          negation-scope-lookbehind-var
    #                          (`(?<!\bnot\s{1,3}(?:\w{1,12}\s{1,3}){0,3})
    #                          \bavailable\b`, a single-branch VARIABLE
    #                          body) is REFUSED: "variable-length
    #                          lookbehind is not implemented: every
    #                          alternative of a lookbehind must have a
    #                          fixed length"
    # `callouts` was already correctly absent (unchanged: PLANNED, not
    # shipped -- `a(?C1)b` REFUSED: "module 'callouts' is enabled but
    # (?C...) is not implemented yet"). Every other token spot-verified
    # COMPILING on every pcrec-* config (backrefs, lookaround,
    # possessive-quantifier, atomic-group, recursion, k-reset,
    # unicode-properties [both -e byte and -e utf8], named-groups,
    # free-spacing, true-end-anchor); span-reporting/non-utf8-subject/
    # captures are execution-model facts, not compile witnesses (see the
    # lane report).
    ("pcrec-auto", [t for t in REQUIRES_VOCAB
                    if t not in ("callouts", "conditionals",
                                 "control-verbs", "lookbehind-variable")]),
    ("pcrec-nocaps", [t for t in REQUIRES_VOCAB
                      if t not in ("callouts", "captures", "conditionals",
                                   "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm", [t for t in REQUIRES_VOCAB
                  if t not in ("callouts", "conditionals",
                               "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-in", [t for t in REQUIRES_VOCAB
                     if t not in ("callouts", "conditionals",
                                  "control-verbs", "lookbehind-variable")]),
    # [B101] (pin 02902356): the [OPT-REQBYTE] twin, pcrec-auto plus
    # `-fno-req-byte` -- an EMIT-side denial (no pre-check, no run), so it
    # satisfies exactly pcrec-auto's tokens. MEASURED, not inferred: over
    # this set's 64 patterns x both forms the two configs' refusal sets are
    # IDENTICAL (4 refused both, 0 movers; docs/dev/measurements/
    # 2026-09-26-b101-twin-stamps.txt).
    ("pcrec-auto-noreqbyte", [t for t in REQUIRES_VOCAB
                              if t not in ("callouts", "conditionals",
                                           "control-verbs", "lookbehind-variable")]),
    # [B108] (pin a32bc86e): the [OPT-LITSCAN] S2a twin, pcrec-auto plus
    # `-fno-lit-run` -- an EMIT-side denial (the VM's literal-run compare
    # back to the per-byte chain), so it satisfies exactly pcrec-auto's
    # SYNTAX tokens. Its one refusal-set difference is SIZE, not syntax:
    # wild-datetime-datefinder-alternation's whole-subject form compiles
    # under auto (482,896 code B) and is refused under the denial (666,790 >
    # the 500,000 cap) -- a measured did-not-compile, never a capability
    # (docs/dev/ledgers/2026-09-28-b108-a32bc86e.md). Omitting this row in
    # the [B108] window left 27/64 patterns unsupported-by-declaration on
    # the deny arm (O-64 (4)).
    ("pcrec-auto-nolitrun", [t for t in REQUIRES_VOCAB
                             if t not in ("callouts", "conditionals",
                                          "control-verbs", "lookbehind-variable")]),
    # [B111] (2026-09-28, plan row [B111], lane b111roster): EVERY OTHER
    # PINNED pcrec-* CONFIG whose testees/pcrec/configs.toml comment says
    # its own testee is `pcrec-auto` / `pcrec-nocaps` / `pcrec-vm` (or
    # `pcrec-auto-nolitrun`) PLUS ONE VARIABLE that is not a parser
    # choice: which COMPILER built the artifact+shim (`cc`), whether a
    # caller-provided frame buffer is used (`-in`), an emitted-size cap
    # raise (`-bigcap`), a COMPILEE-side alignment flag (`cflags`), or an
    # emit-side/selection-side DENY FLAG that changes what the codegen
    # BACKEND does with an already-parsed pattern (`-fno-scan-edge`,
    # `-fno-alt-island`, `-fno-cls-fold`, `-fno-lit-run`,
    # `-fno-altcls-factor`, `-fno-req-run` -- every one of these rides
    # alongside `-fno-req-byte`, already on the roster above, whose own
    # comment states the same reasoning: "an EMIT-side denial ... so it
    # satisfies exactly pcrec-auto's tokens"). The PARSE-time refusals
    # this vocabulary's four withheld tokens name (`callouts`,
    # `conditionals`, `control-verbs`, `lookbehind-variable`) are module/
    # construct gates pcrec's PARSER enforces before any engine, deny
    # flag, buffer, compiler or cap axis is even chosen -- already proven
    # invariant across `--engine=`/`--no-captures` by the `pcrec-auto`/
    # `pcrec-nocaps`/`pcrec-vm` rows' own shared exclusion set above, and
    # none of these axes touches the parser at all (every one of their
    # own configs.toml comments says so: "OUR OWN phase-2 command line",
    # "never passed to pcrec", "an EMIT-side denial", "never a refusal").
    # None of these rows has been separately witness-compiled (MEASURING
    # would re-run the SAME 64-pattern refusal census pcrec-auto-nolitrun
    # and pcrec-auto-noreqbyte's own comments already cite for this exact
    # reasoning); a lane that wants that measurement narrows this
    # comment, it does not need to widen it.
    ("pcrec-auto-clang", [t for t in REQUIRES_VOCAB
                          if t not in ("callouts", "conditionals",
                                       "control-verbs", "lookbehind-variable")]),
    ("pcrec-nocaps-clang", [t for t in REQUIRES_VOCAB
                            if t not in ("callouts", "captures", "conditionals",
                                         "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-clang", [t for t in REQUIRES_VOCAB
                        if t not in ("callouts", "conditionals",
                                     "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-in", [t for t in REQUIRES_VOCAB
                       if t not in ("callouts", "conditionals",
                                    "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-bigcap", [t for t in REQUIRES_VOCAB
                           if t not in ("callouts", "conditionals",
                                        "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-bigcap", [t for t in REQUIRES_VOCAB
                         if t not in ("callouts", "conditionals",
                                      "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-noedge", [t for t in REQUIRES_VOCAB
                           if t not in ("callouts", "conditionals",
                                        "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-align64", [t for t in REQUIRES_VOCAB
                            if t not in ("callouts", "conditionals",
                                         "control-verbs", "lookbehind-variable")]),
    # THE TWO [B110] PLACEMENT-TWIN TESTEES ([B111]'s own trigger, outbox
    # O-67 item 4): both compile through the SAME two-phase path as every
    # other row here -- `cflags` (`-falign-functions=64
    # -falign-loops=64`) rides on THIS PROJECT'S OWN phase-2 `$CC`
    # compile of the artifact+shim only (testees/pcrec/configs.toml's own
    # words: "THESE ARE NEVER PASSED TO PCREC"), so it is invisible to
    # the parser exactly as `-falign-functions=64` alone already is on
    # `pcrec-auto-align64` above. `pcrec-auto-align64loops` is
    # `pcrec-auto` plus that flag: pcrec-auto's tokens.
    # `pcrec-auto-nolitrun-align64loops` is `pcrec-auto-nolitrun` (already
    # on this roster) plus the SAME compilee-only flag: the roster row is
    # therefore `pcrec-auto-nolitrun`'s own token set, unchanged.
    ("pcrec-auto-align64loops", [t for t in REQUIRES_VOCAB
                                 if t not in ("callouts", "conditionals",
                                              "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-nolitrun-align64loops",
     [t for t in REQUIRES_VOCAB
      if t not in ("callouts", "conditionals",
                   "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-noisland", [t for t in REQUIRES_VOCAB
                             if t not in ("callouts", "conditionals",
                                          "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-noclsfold", [t for t in REQUIRES_VOCAB
                              if t not in ("callouts", "conditionals",
                                           "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-noclsfold", [t for t in REQUIRES_VOCAB
                            if t not in ("callouts", "conditionals",
                                         "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-nolitrun", [t for t in REQUIRES_VOCAB
                           if t not in ("callouts", "conditionals",
                                        "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-noaltclsfactor", [t for t in REQUIRES_VOCAB
                                   if t not in ("callouts", "conditionals",
                                                "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-noaltclsfactor", [t for t in REQUIRES_VOCAB
                                 if t not in ("callouts", "conditionals",
                                              "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-noaltclsfactor-nolitrun",
     [t for t in REQUIRES_VOCAB
      if t not in ("callouts", "conditionals",
                   "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-noaltclsfactor-nolitrun",
     [t for t in REQUIRES_VOCAB
      if t not in ("callouts", "conditionals",
                   "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-noreqbyte-noreqrun", [t for t in REQUIRES_VOCAB
                                     if t not in ("callouts", "conditionals",
                                                  "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-noreqbyte-noreqrun-nolitrun",
     [t for t in REQUIRES_VOCAB
      if t not in ("callouts", "conditionals",
                   "control-verbs", "lookbehind-variable")]),
    # THE EIGHT [B117] COMPILEE OPTIMIZATION-LEVEL TESTEES (2026-09-29,
    # plan row [B117], lane b117prep): `pcrec-auto` / `pcrec-vm` plus ONE
    # `cflags`-carried `-O<n>` flag apiece -- the SAME [B111] reasoning as
    # `pcrec-auto-align64` two rows above states verbatim: `cflags` rides
    # on THIS PROJECT'S OWN phase-2 `$CC` compile of the artifact+shim
    # only (testees/pcrec/configs.toml's own words, "THESE ARE NEVER
    # PASSED TO PCREC"), so which `-O` level that compile runs at is
    # invisible to pcrec's parser exactly as `-falign-functions=64` is.
    # Each row is therefore its `auto`/`vm` base's own token set, letter
    # for letter, unwitnessed by a separate compile census (the SAME
    # 64-pattern refusal set as the base row, by the base row's own
    # already-cited reasoning).
    ("pcrec-auto-o0", [t for t in REQUIRES_VOCAB
                       if t not in ("callouts", "conditionals",
                                    "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-o1", [t for t in REQUIRES_VOCAB
                       if t not in ("callouts", "conditionals",
                                    "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-o3", [t for t in REQUIRES_VOCAB
                       if t not in ("callouts", "conditionals",
                                    "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-os", [t for t in REQUIRES_VOCAB
                       if t not in ("callouts", "conditionals",
                                    "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-o0", [t for t in REQUIRES_VOCAB
                     if t not in ("callouts", "conditionals",
                                  "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-o1", [t for t in REQUIRES_VOCAB
                     if t not in ("callouts", "conditionals",
                                  "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-o3", [t for t in REQUIRES_VOCAB
                     if t not in ("callouts", "conditionals",
                                  "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-os", [t for t in REQUIRES_VOCAB
                     if t not in ("callouts", "conditionals",
                                  "control-verbs", "lookbehind-variable")]),
    # [B120] (pin fc719ca4, inbox I-124): the [OPT-HYB-RESEED] adaptive
    # retry twin, `pcrec-auto` plus `-fno-hyb-reseed` -- an EMIT-side
    # denial on the VM hybrid's post-candidate-failure retry (the row
    # governs RETRY COST, never which candidate is accepted), the SAME
    # [B101]/[B108] reasoning stated verbatim on `pcrec-auto-noreqbyte` /
    # `pcrec-auto-nolitrun` above: it satisfies exactly `pcrec-auto`'s own
    # tokens. `pcrec-auto-nohybreseed-utf8` and the two `-clang` siblings
    # ([B120]'s own item 1 arms) are `-utf8` configs and go to
    # `EXCLUDED_TESTEES` below, with every other engine-encoding sibling.
    ("pcrec-auto-nohybreseed", [t for t in REQUIRES_VOCAB
                                if t not in ("callouts", "conditionals",
                                             "control-verbs", "lookbehind-variable")]),
    # [B124] (pin 60366d747, abi 65): the [START-SET] hat twins,
    # `pcrec-auto` / `pcrec-vm` plus `-fno-start-set` -- an EMIT-side
    # denial (the VM attempt loop's start-set seek, the seeded DFA's
    # start-set skip), the SAME [B101]/[B108]/[B120] reasoning stated on
    # `pcrec-auto-noreqbyte` / `pcrec-auto-nolitrun` /
    # `pcrec-auto-nohybreseed` above: each satisfies exactly its base
    # row's own tokens. Refusal sets MEASURED identical to the base rows
    # over this set's 64 patterns x both forms (lane b124prep's census,
    # docs/dev/measurements/2026-10-07-b124prep-census.txt).
    ("pcrec-auto-nostartset", [t for t in REQUIRES_VOCAB
                               if t not in ("callouts", "conditionals",
                                            "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-nostartset", [t for t in REQUIRES_VOCAB
                             if t not in ("callouts", "conditionals",
                                          "control-verbs", "lookbehind-variable")]),
    # [B136] (pin 6b2dbd3e): `-fno-req-handoff` / `-fno-rev-end` are
    # EMIT-side denials (the handoff entry/re-entry, the reverse-from-end
    # locate), the SAME [B101]/[B108]/[B120]/[B124] reasoning as the rows
    # above: each satisfies exactly its base row's own tokens. Refusal sets
    # MEASURED identical to the base rows (lane b136prep's census,
    # docs/dev/measurements/2026-10-12-b136prep-census.txt: 0 refusal movers).
    ("pcrec-auto-noreqhandoff", [t for t in REQUIRES_VOCAB
                                 if t not in ("callouts", "conditionals",
                                              "control-verbs", "lookbehind-variable")]),
    ("pcrec-auto-norevend", [t for t in REQUIRES_VOCAB
                             if t not in ("callouts", "conditionals",
                                          "control-verbs", "lookbehind-variable")]),
    ("pcrec-nocaps-norevend", [t for t in REQUIRES_VOCAB
                               if t not in ("callouts", "captures", "conditionals",
                                            "control-verbs", "lookbehind-variable")]),
    # [B159] (pin 9d90cb691, U3 step 4): `-fno-long-lookaround-dfa` is an
    # engine-ROUTE denial (a lookaround stays a VM sub-match: the pre-flip
    # default), answer-identical, the same reasoning as the rows above: it
    # satisfies exactly the base row's own tokens (the refusal-set identity
    # is the b159repin census's job, MODE=flag).
    ("pcrec-auto-nolookdfa", [t for t in REQUIRES_VOCAB
                              if t not in ("callouts", "conditionals",
                                           "control-verbs", "lookbehind-variable")]),
    # THE FORCED-DFA + VM-NOCAPS TESTEES ([B121], pin fc719ca4, inbox
    # I-125 Q2/Q3; docs/dev/measurements/2026-10-01-b121-dfa-nocaps-
    # census.txt is the WITNESS CENSUS this row set rests on -- all four
    # candidates compiled against this corpus's own 64 patterns x 2
    # forms, never inferred).
    #
    # `pcrec-vm-nocaps`(-in): MEASURED (same archive, Part 1) to compile
    # the IDENTICAL population to `pcrec-auto`/`pcrec-vm` on this corpus
    # (124/128 cells, byte for byte) -- `--no-captures` never refuses
    # anything the forced VM route alone accepts, so this row is
    # `pcrec-vm`'s own token set, letter for letter, minus `captures`
    # (the SAME exclusion `pcrec-nocaps` already carries above for the
    # identical reason: the testee does not EMIT capture output, so it
    # cannot satisfy the token even where it compiles).
    ("pcrec-vm-nocaps", [t for t in REQUIRES_VOCAB
                         if t not in ("callouts", "captures", "conditionals",
                                      "control-verbs", "lookbehind-variable")]),
    ("pcrec-vm-nocaps-in", [t for t in REQUIRES_VOCAB
                            if t not in ("callouts", "captures", "conditionals",
                                         "control-verbs", "lookbehind-variable")]),
    # `pcrec-dfa`/`pcrec-dfa-nocaps`: the DFA FORCED, a diagnostic
    # request pcrec refuses rather than downgrades, each WITNESS-TESTED
    # per token directly (one isolated construct per token, both
    # captures settings -- the same discipline the base `pcrec-auto`/
    # `pcrec-nocaps` rows above cite, never inferred from the corpus
    # alone, which can confound two tokens on one pattern: e.g.
    # `bracket-array-define` tags BOTH `recursion` and `named-groups`
    # on one self-referencing `(?&brackets)` group, and attributing its
    # refusal to either tag alone without an isolated witness would
    # have been a guess). `backrefs`/`lookaround`/`lookbehind-variable`/
    # `k-reset` (`\K`) are VM-only REGARDLESS of `--no-captures`
    # (witnessed: `\K` alone answers "requires the VM engine, which
    # --engine=dfa excludes" under BOTH captures settings) -- excluded
    # from both rows. TRUE (self-referencing) `recursion` is likewise
    # VM-only under BOTH settings, witnessed on all three real corpus
    # recursion patterns (`(?R)`, `(?1)`, self-referencing `(?&name)`)
    # refusing identically caps-on/caps-off with the SAME "requires the
    # VM engine" diagnostic -- a non-self-referencing subroutine CALL
    # (`(?&g)(?<g>x)`, no recursion at all) compiles fine under
    # `--no-captures`, which is why the isolated witness must actually
    # recurse, not merely call a sibling group, or it answers the wrong
    # question. `named-groups` on its own (`(?<key>[^"]+)`, no
    # recursion, witnessed on the real corpus pattern
    # `codegrammar-xflag`) is a PLAIN CAPTURING GROUP: it refuses under
    # `pcrec-dfa` (captures on, "this pattern requires captures ...")
    # exactly like any other capturing-group pattern, but COMPILES
    # under `pcrec-dfa-nocaps` -- so, UNLIKE every other token here,
    # `pcrec-dfa`'s and `pcrec-dfa-nocaps`'s declared sets DIFFER by one
    # token, not merely by compiling population (the way `pcrec-auto`/
    # `pcrec-nocaps` differ only in `captures` itself). `callouts`/
    # `conditionals`/`control-verbs` are the same parser-level gates
    # excluded on every pcrec-* row above, unrelated to the engine
    # route. Compiling populations: 58/128 cells (`pcrec-dfa`), 93/128
    # (`pcrec-dfa-nocaps`) -- docs/dev/measurements/2026-10-01-b121-dfa-
    # nocaps-census.txt Part 1.
    ("pcrec-dfa", [t for t in REQUIRES_VOCAB
                  if t not in ("backrefs", "callouts", "captures",
                               "conditionals", "control-verbs", "k-reset",
                               "lookaround", "lookbehind-variable",
                               "named-groups", "recursion")]),
    ("pcrec-dfa-nocaps", [t for t in REQUIRES_VOCAB
                          if t not in ("backrefs", "callouts", "captures",
                                       "conditionals", "control-verbs",
                                       "k-reset", "lookaround",
                                       "lookbehind-variable", "recursion")]),
    # pcre2-dfa ([B42] L6a, testees/pcre2/adapter.py; the SAME library and
    # version as pcre2-interp/pcre2-jit above, via `pcre2_dfa_match`
    # instead): man `pcre2matching`'s own eight-item restricted-construct
    # list, quoted in full in testees/pcre2/CLAUDE.md's "pcre2-dfa"
    # section, read against THIS vocabulary token by token and each
    # exclusion reproduced LIVE with `pcre2test -dfa` (the transcript is
    # in that same CLAUDE.md section) -- not inferred from the man page's
    # prose alone, the same "spot-verified, not merely documented"
    # discipline the pcrec-* rows above already hold themselves to.
    #   backrefs       -- item 3(a); UITEM (-42) live on `(\1)(a)` and on
    #                     bench/syntax's own untagged bak-1 (`(\w+) \1`,
    #                     subject "the the")
    #   conditionals    -- item 3(b) (a backreference-condition or a
    #                     specific-group-recursion test only -- this
    #                     vocabulary has no finer token, so the whole tag
    #                     is excluded); UCOND (-40) live on `(?(1)a|b)(a)?`
    #   k-reset         -- item 4 (`\K`); UITEM (-42) live on `a\Kb`
    #   control-verbs   -- item 7: everything but `(*FAIL)`, which this
    #                     vocabulary also has no finer token for
    #   captures        -- item 2, this vocabulary's OWN worked example
    #                     of a capability line that is an execution-model
    #                     fact, not a construct (5.1's own note)
    # Every OTHER token compiles and matches structurally unchanged under
    # DFA (lookaround, possessive quantifiers and atomic groups are all
    # explicitly discussed as WORKING, just without capture reporting;
    # `\p{...}`/named groups/free-spacing/callouts are compile-time or
    # orthogonal to which matcher runs; span-reporting and
    # true-end-anchor are the driver's own PCRE2_ANCHORED/
    # PCRE2_ENDANCHORED runtime options, which `pcre2_dfa_match`'s own
    # synopsis lists as accepted options) -- kept, per 5.2's fail-closed
    # rule cutting the OTHER way: a token withheld without evidence is as
    # dishonest as one wrongly claimed.
    ("pcre2-dfa", [t for t in REQUIRES_VOCAB
                   if t not in ("backrefs", "conditionals", "k-reset",
                                "control-verbs", "captures")]),
    # re2-default / re2-longest ([B42] L6b, testees/re2/adapter.py,
    # 2026-09-17): a REAL COMPILE CENSUS over BOTH RE2 corpora
    # (docs/dev/measurements/2026-09-17-re2-capability-census.txt,
    # `probe_re2_capability_census.py`) -- one witness pattern per
    # REQUIRES_VOCAB token AND every one of this set's own 64 patterns
    # AND bench/syntax@0.1's 95, run through the REAL
    # `testees/re2/adapter.py` `compile()` path (never inferred from N2's
    # docs-only survey). The two configs are IDENTICAL here:
    # `set_longest_match(true)` changes which alternative wins at one
    # start point, never what RE2's PARSER accepts -- confirmed on the
    # census (both configs run against the witness set with the same
    # result).
    #   backrefs / lookaround / lookbehind-variable /
    #   possessive-quantifier / atomic-group / recursion / conditionals /
    #   k-reset / control-verbs / free-spacing / callouts -- ALL REFUSED,
    #   each on its own witness, RE2's OWN closed `ErrorCode` naming the
    #   mechanism (`ErrorBadPerlOp` for every `(?...)` extension RE2 does
    #   not have; `ErrorBadEscape` for `\1`/`\K`; `ErrorRepeatOp`/
    #   `ErrorRepeatArgument` for `++`/`(*FAIL)`) -- exactly N2 3's table,
    #   independently re-derived rather than trusted. `free-spacing`
    #   (`(?x)`) is the one N2 left as a documentation-only claim; this
    #   census CONFIRMS the refusal, live, on both the witness and three
    #   corpus patterns (`codegrammar-xflag`,
    #   `wild-codegrammar-json-number-extended`,
    #   `wild-codegrammar-json-stringcontent-escape`, `mod-x` in
    #   bench/syntax) -- `ErrorBadPerlOp: invalid perl operator: (?x`
    #   every time.
    #   unicode-properties / named-groups / span-reporting /
    #   non-utf8-subject / captures / true-end-anchor -- ALL COMPILE.
    #   `non-utf8-subject` is witnessed on the SAME raw-high-byte shape
    #   the pcrec-side I-72 guard uses (`\x93[...]*\x94`), which compiles
    #   ONLY because `testees/re2/driver.cc` builds every RE2 object with
    #   `EncodingLatin1` -- see that file's header for why. `true-end-
    #   anchor` (`\z`) is witnessed twice (the dedicated witness AND
    #   bench/syntax's own `anc-z-lc`); its sibling `\Z` (bench/syntax's
    #   `anc-z-uc`) REFUSES (`ErrorBadEscape`) -- RE2 has `\z`, not `\Z`,
    #   consistent with re2.h's documented anchor set.
    # Corpus totals (compile-only, no ranking claim): bench/capability
    # 39/64 compiled, 25 refused; bench/syntax 47/95 compiled, 48
    # refused -- every refusal's ErrorCode falls under one of the eleven
    # excluded tokens above, or is a PCRE-only escape/production this
    # vocabulary has no token for at all (`\Z`, `\G`, `\h`, `\N`, inline
    # comments `(?#...)`, branch-reset `(?|...)`), never an unexplained
    # refusal.
    ("re2-default", [t for t in REQUIRES_VOCAB
                     if t not in ("backrefs", "lookaround",
                                  "lookbehind-variable",
                                  "possessive-quantifier", "atomic-group",
                                  "recursion", "conditionals", "k-reset",
                                  "control-verbs", "free-spacing",
                                  "callouts")]),
    ("re2-longest", [t for t in REQUIRES_VOCAB
                     if t not in ("backrefs", "lookaround",
                                  "lookbehind-variable",
                                  "possessive-quantifier", "atomic-group",
                                  "recursion", "conditionals", "k-reset",
                                  "control-verbs", "free-spacing",
                                  "callouts")]),
    # onig-default ([B7]/L6b, lane l6bonig, 2026-09-17): Oniguruma 6.9.10,
    # ONIG_SYNTAX_PERL_NG / ONIG_ENCODING_ASCII (testees/onig/CLAUDE.md).
    # CB5 (atomic-group) and CB6 (k-reset) resolved by DIRECT SOURCE READ
    # of regparse.c/regexec.c BEFORE this declaration (both satisfied --
    # docs/dev/measurements/2026-09-17-onig-capability-witness-census-
    # 6.9.10.txt). The full witness census (17 tokens, one or more
    # isolated witnesses each, PLUS all 64 real corpus patterns through
    # the real adapter) is in that same file; four tokens withheld, each
    # for a DIFFERENT reason than pcrec's own four-token withhold list:
    #   lookbehind-variable -- REFUSED live ("invalid pattern in
    #                          look-behind"); a lookbehind's ALTERNATIVES
    #                          must share one fixed width. Confirmed on
    #                          the corpus's own witness,
    #                          negation-scope-lookbehind-var.
    #   control-verbs        -- `(*ACCEPT)` REFUSED ("undefined callout
    #                          name"); `(*FAIL)`/`(*SKIP)` compile only
    #                          because Oniguruma's OWN, semantically
    #                          DIFFERENT callout registry happens to
    #                          share those two names -- withheld
    #                          wholesale, same precedent as pcre2-dfa's
    #                          own `(*FAIL)`-only row above.
    #   unicode-properties    -- REFUSED for a REAL Unicode category
    #                          (`\p{L}`) under ASCII encoding, though a
    #                          POSIX-style name (`\p{Alpha}`) compiles --
    #                          a narrower, DIFFERENT vocabulary from
    #                          PCRE's, not a subset by coincidence of
    #                          spelling. The corpus tags zero patterns
    #                          with this token today, so the finding
    #                          moves no current ranking; withheld so a
    #                          future corpus is not silently mis-served.
    #   callouts              -- PCRE's `(?Cn)` spelling REFUSED outright
    #                          ("undefined group option").
    # `recursion` is SATISFIED despite one corpus pattern
    # (balanced-parens-rec, PCRE's `(?R)` shorthand) refusing: `(?1)`,
    # `(?&name)`, `(?0)` and `\g<n>`/`\g<name>` all compile, incl. on the
    # OTHER two corpus recursion patterns -- a documented SPELLING gap
    # (capability_set_v1.md 6.2's rewrite-table territory), not a
    # capability gap; the one corpus refusal is left to fail HONESTLY as
    # its own real `did-not-compile` (refusal_class: syntax) rather than
    # being hidden behind a wholesale withhold.
    ("onig-default", [t for t in REQUIRES_VOCAB
                      if t not in ("lookbehind-variable", "control-verbs",
                                   "unicode-properties", "callouts")]),
    # vectorscan-block-nosom ([B7]/L6b wave 2, lane l6bvs, 2026-09-17;
    # testees/vectorscan/adapter.py). BOOLEAN GRAIN (capability_set_v1.md
    # 5.6 option (B), Frank's Q3 ruling): the NARROWEST REQUIRES
    # satisfaction on the roster, and the only one where TWO tokens are
    # withheld for a reason that is not "the construct doesn't compile" --
    # `span-reporting` (this config never carries HS_FLAG_SOM_LEFTMOST,
    # so it cannot report a match START; the som config, documented not
    # built, would satisfy it) and `captures` (Hyperscan has NO capturing-
    # group mechanism at ALL, structurally -- it silently treats every
    # group, named or not, as non-capturing; confirmed live: `(?<name>a)`
    # and `(?P<name>a)` both COMPILE clean, which is what makes this an
    # execution-model fact and not a syntax refusal). Every remaining
    # exclusion is a REAL hs_compile refusal, witnessed live (docs/dev/
    # measurements/2026-09-17-vectorscan-capability-witness-census-
    # 5.4.11.txt), quoting Vectorscan's own diagnostic text:
    #   backrefs               -- "Back-references are unsupported."
    #   lookaround              -- "Zero-width assertions are not
    #                              supported." (subsumes lookbehind-
    #                              variable: no lookaround at all)
    #   lookbehind-variable    -- as above
    #   possessive-quantifier   -- "Possessive quantifiers are not
    #                              supported."
    #   atomic-group            -- "Atomic groups are unsupported."
    #   recursion               -- `(?R)`/`(?1)` both refused ("Unrecognised
    #                              character after (?" / "Subpattern
    #                              reference unsupported")
    #   conditionals            -- "Conditional references are not
    #                              supported."
    #   k-reset                 -- "\K at index N not supported."
    #   control-verbs           -- "Unknown control verb (*NAME)" (all
    #                              three of ACCEPT/FAIL/SKIP witnessed)
    #   callouts                -- "Callout at index N not supported."
    # KEPT, each witnessed compiling (`unicode-properties`: `\p{L}` (a
    # REAL Unicode General Category, unlike Oniguruma's own ASCII-encoding
    # narrowing to POSIX ctype names -- testees/onig/CLAUDE.md's own
    # "wrong first-cut" catch does NOT repeat here) compiles WITHOUT any
    # HS_FLAG_UCP/HS_FLAG_UTF8 flag at all, confirmed by direct A/B census
    # (this driver sets flags=0 unconditionally: setting HS_FLAG_UCP was
    # tried and REJECTED -- it broke `\b` compiling at all under UCP mode,
    # costing 5 real corpus patterns that carry NO unicode-properties
    # requirement whatsoever, for zero gain since `\p{L}` needs no flag;
    # testees/vectorscan/CLAUDE.md has the full A/B numbers); `named-
    # groups`: both `(?<name>a)` and `(?P<name>a)` spellings compile
    # clean (silently non-capturing, per `captures`'s own exclusion
    # above); `free-spacing`: `(?x) a b c` compiles clean -- two REAL
    # corpus patterns tagged `requires-free-spacing`
    # (`wild-codegrammar-json-number-extended`,
    # `wild-codegrammar-json-stringcontent-escape`) still REFUSE
    # ("Unterminated comment") because Hyperscan's own `(?x)` parser does
    # not accept a `#`-to-end-of-LINE comment the way PCRE's does across a
    # real multi-line pattern -- a genuine, corpus-witnessed divergence
    # kept in prose (testees/vectorscan/CLAUDE.md), not a second
    # vocabulary token, the SAME precedent testees/pcre2/CLAUDE.md's
    # "pcre2-dfa" family-11 divergence table and testees/onig/CLAUDE.md's
    # recursion-spelling gap both set: an isolated witness settles the
    # TOKEN, a real corpus failure under a satisfied token is a
    # documented, honest `did-not-compile`, never a re-litigation of the
    # declaration; `true-end-anchor`: `a\z` compiles clean (`\z` is
    # explicitly documented supported on both Intel's and VectorCamp's
    # own pages, docs/dev/research/2026-09-12-b42-engine-landscape.md's
    # own finding (6))). `non-utf8-subject` is an EXECUTION-MODEL fact
    # like `captures`/`span-reporting` above, but on the SATISFIED side:
    # HS_FLAG_UTF8 is never set, so this driver is byte-oriented by
    # construction (Vectorscan's own documented default), the same
    # convention every other testee on this roster keeps for its default
    # 8-bit mode. Corpus confirmation: 40 of 64 real bench/capability
    # patterns compile through the real adapter; every one of the 24
    # refusals cites a token this roster row withholds (one exception at
    # the time this row was authored: `tag-depth3-bound` carried NO
    # `requires-*` tag at all despite using backreferences -- a
    # pre-existing corpus tagging gap, not a capability-declaration
    # error; it refused honestly via the ordinary `did-not-compile` path
    # either way. FIXED lane `b46tags`, 2026-09-17: `tag-depth3-bound`
    # now carries `requires-backrefs` -- see `bench/capability/NOTES.md`'s
    # "REQUIRES-tag correction wave" -- so this exception no longer
    # exists; the compile row now reads `unsupported-by-declaration`
    # (the pre-compile policy) in place of this row's own real
    # `did-not-compile` refusal -- confirmed live via `pcrecbench quick`).
    ("vectorscan-block-nosom", [t for t in REQUIRES_VOCAB
                                if t not in (
                                    "backrefs", "lookaround",
                                    "lookbehind-variable",
                                    "possessive-quantifier", "atomic-group",
                                    "recursion", "conditionals", "k-reset",
                                    "control-verbs", "callouts",
                                    "span-reporting", "captures")]),
    # vectorscan-block-som ([B92]/[B99], 2026-09-26): `nosom`'s OWN row
    # above already named it -- "the som config, documented not built,
    # would satisfy [span-reporting]". [B92] built it (HS_FLAG_SOM_LEFTMOST
    # always set), so this row is `nosom`'s exact set PLUS `span-reporting`,
    # never re-witnessed from scratch: SOM changes nothing about which
    # SYNTAX Hyperscan accepts (the eleven refused tokens above refuse for
    # the identical reason on both configs -- `hs_compile` never even sees
    # HS_FLAG_SOM_LEFTMOST until parsing succeeds) or about `captures`
    # (Hyperscan has no capturing-group mechanism regardless of SOM). What
    # SOM changes is EXECUTION-MODEL, exactly the `span-reporting`/
    # `captures` distinction nosom's own row draws: `som` now carries a
    # real leftmost-then-longest first-match span (Hyperscan's own
    # all-ends architecture reduced by this driver's own callback, never a
    # claim of leftmost-first semantics -- testees/vectorscan/CLAUDE.md's
    # "THE DOCUMENTED DIVERGENCE" section), witnessed live and asserted BY
    # VALUE against the libpcre2 oracle on three unambiguous constructs
    # PLUS the divergence itself
    # (`tools/selfcheck.py:check_vectorscan_som` arms 3-4; `captures` stays
    # withheld -- unaffected by SOM).
    #   HS_FLAG_SOM_LEFTMOST's OWN additional compile-time restriction
    #   (its documented history-tracking budget -- distinct from every
    #   REQUIRES_VOCAB token, since it is not a SYNTAX gate but a
    #   pattern-SHAPE budget every engine on this roster could in
    #   principle hit) costs exactly two real corpus patterns beyond
    #   `nosom`'s own refusal set -- `evil-alt-nested` and
    #   `trim-nested-star`, NEITHER carrying a `requires-*` tag at all
    #   (both `family=redos-nested`), so this restriction touches none of
    #   the six declared tokens; full census:
    #   docs/dev/measurements/2026-09-26-vectorscan-som-vs-nosom-census.txt.
    ("vectorscan-block-som", [t for t in REQUIRES_VOCAB
                              if t not in (
                                  "backrefs", "lookaround",
                                  "lookbehind-variable",
                                  "possessive-quantifier", "atomic-group",
                                  "recursion", "conditionals", "k-reset",
                                  "control-verbs", "callouts",
                                  "captures")]),
    # tre-default ([B7]/L6b wave 2, lane l6btre, 2026-09-17): a POSIX
    # leftmost-longest engine (`testees/tre/`, `tre_regncompb`/
    # `tre_regnexecb`, REG_EXTENDED). WITNESSED before declaring (CS5's
    # own rule, docs/dev/measurements/2026-09-17-tre-capability-witness-
    # census.txt, `probe_tre_capability_census.py` beside it): a real
    # compile through the adapter for all 17 REQUIRES_VOCAB tokens PLUS
    # all 64 corpus patterns (41/64 compiled), plus MATCH-GRAIN
    # confirmations for four constructs that COMPILE but do NOT mean
    # what their spelling suggests (testees/tre/CLAUDE.md has the full
    # account -- these are SILENT MISPARSE hazards, not capabilities):
    #   k-reset          -- `a\Kb` compiles and MATCHES "aKb" literally
    #                       (backslash before a non-special letter drops
    #                       silently to the bare letter -- no keep-reset
    #                       ever happens; NOMATCH on "ab" proves it)
    #   control-verbs    -- `a(*FAIL)b`/`(*ACCEPT)`/`(*SKIP)` all
    #                       compile as an ORDINARY capturing group whose
    #                       leading `*` is silently DROPPED (`(*FAIL)`
    #                       parses as a group matching literal "FAIL") --
    #                       none of the three ever fires as a control verb
    #   recursion        -- `(a\g<1>?b)` (the one recursion spelling that
    #                       compiles) matches "ag<1>b" literally, i.e.
    #                       `\g` drops to bare "g" the same way `\K` drops
    #                       to bare "K" -- NO recursion ever happens
    #                       (NOMATCH on the genuinely-recursive "aabb")
    #   unicode-properties -- both `\p{L}` and `\p{Alpha}` REFUSE (code
    #                       10, "Invalid contents of {}") -- unlike
    #                       Oniguruma's ASCII-encoding narrowing
    #                       (testees/onig/CLAUDE.md item 3), TRE has NO
    #                       `\p{...}` construct at all, not even a POSIX
    #                       ctype-name variant
    # `named-groups`/`free-spacing` (CS5's own two named opens) BOTH
    # REFUSE outright (`(?<name>...)`/`(?P<name>...)`/`(?x)` all "Invalid
    # regexp") -- CONFIRMED UNSATISFIED, not merely undocumented.
    # `lookbehind-variable`/`lookaround`/`atomic-group`/`possessive-
    # quantifier`/`conditionals`/`callouts` all REFUSE cleanly (each its
    # own distinct diagnostic; possessive quantifiers alone give a
    # DIFFERENT code, 13 "Invalid use of repetition operators", not the
    # generic 2).
    # SATISFIED, all confirmed by witness at MATCH grain, not compile
    # alone: `backrefs` (`(a)\1`, tre_have_backrefs=1); `span-reporting`/
    # `captures` (tre_regnexecb always reports pmatch[0..re_nsub], the
    # SAME per-group span PCRE2/Oniguruma report); `non-utf8-subject`
    # (tre_regncompb/tre_regnexecb's "b"-suffixed BYTE-LITERAL variants
    # bypass locale/multibyte decoding entirely -- the I-72 literal-byte
    # witness matches [0,7) end to end, testees/tre/CLAUDE.md's own
    # note on why the SHARED cross-engine `\x93[\x20-\x7e]*\x94` witness
    # is NOT the right one for TRE, which has no `\xHH` escape at all);
    # `true-end-anchor` (this adapter's OWN `^(?:...)$` whole-subject
    # wrap, witnessed both directions plus the trailing-newline TRUE-
    # end-anchor control -- testees/tre/CLAUDE.md).
    ("tre-default", ["backrefs", "span-reporting", "non-utf8-subject",
                     "captures", "true-end-anchor"]),
    # rust-default ([B7]/L6b, lane l6brust/l6brustfin, 2026-09-19): the
    # `regex` crate 1.13.1, `regex::bytes::RegexBuilder` at its own
    # documented defaults (`testees/rust/`). WITNESSED before declaring
    # (CS5's own rule), docs/dev/measurements/2026-09-19-rust-capability-
    # census-r1131.txt, `probe_rust_capability_census.py` beside it): a
    # real compile through the real adapter for all 17 REQUIRES_VOCAB
    # tokens PLUS all 64 bench/capability@0.1 corpus patterns (42/64
    # compiled) and all 95 bench/syntax@0.1 patterns (50/95, informational
    # cross-check). Nine tokens REFUSED, every one `[syntax/Syntax]`,
    # matching N2's prediction exactly: `backrefs`, `lookaround`,
    # `lookbehind-variable`, `atomic-group`, `recursion`, `conditionals`,
    # `k-reset`, `control-verbs`, `callouts`.
    #   possessive-quantifier -- WITHHELD on a SEMANTIC finding, not a
    #                          refusal (N2's prediction did NOT hold
    #                          here): `a++` COMPILES clean, but a direct
    #                          match witness (`(?:a++)a` against "aaa",
    #                          run through the built driver) MATCHES at
    #                          [0,3) end to end -- true PCRE possessive
    #                          semantics would REFUSE this (a++ consumes
    #                          all three a's with no backtracking left
    #                          for the trailing `a`). The crate's
    #                          automaton-based engine has no backtracking
    #                          to forbid in the first place, so `a++`
    #                          behaves exactly like `a+` -- the syntax is
    #                          accepted for PCRE-pattern portability with
    #                          NO operational effect. Capability is about
    #                          SEMANTICS, not parse-acceptance (the same
    #                          standard TRE's own silent-misparse-hazard
    #                          tokens are held to, testees/tre/CLAUDE.md).
    # SATISFIED (8): `unicode-properties`, `named-groups`, `free-spacing`,
    # `span-reporting`, `captures`, `true-end-anchor` -- all witnessed
    # clean; and:
    #   non-utf8-subject -- SATISFIED at the STRUCTURAL/API level the
    #                       token's own definition names ("the subject
    #                       bytes are not valid UTF-8"): `regex::bytes`
    #                       never refuses or panics on a genuinely
    #                       invalid-UTF-8 haystack. A real MATCH-grain
    #                       discrimination witness
    #                       (`census_nonutf8_discrimination()`) found a
    #                       genuine SEMANTIC caveat, documented in
    #                       testees/rust/CLAUDE.md, not a second token:
    #                       under this config's default unicode(true)
    #                       mode, `[\x80-\xff]`-style classes match the
    #                       UTF-8 ENCODING of a codepoint, NOT a raw byte
    #                       (only `(?-u:...)`-wrapped classes do) -- so
    #                       `high-byte-run` compiles but any resulting
    #                       mismatch against the oracle's byte-oriented
    #                       expectation is left to surface HONESTLY as a
    #                       real wrong-answer/outlier, never hidden.
    # Corpus totals (compile-only, no ranking claim): bench/capability
    # 42/64 compiled, 22 refused -- every refusal ties to a withheld
    # token by name EXCEPT `mojibake-curly-quote`
    # (requires=non-utf8-subject alone), which refuses for the SEPARATE,
    # documented I-72 pattern-source-UTF-8 reason (the PATTERN source,
    # unlike the haystack, must itself be valid UTF-8 --
    # `regex::bytes::RegexBuilder::new` takes `&str`, never `&[u8]`, for
    # the pattern) under a token this row keeps SATISFIED -- the same
    # "documented, not a surprise" shape RE2/Oniguruma/TRE/Vectorscan's
    # own rows set for a real corpus refusal under a satisfied token.
    ("rust-default", [t for t in REQUIRES_VOCAB
                      if t not in ("backrefs", "lookaround",
                                   "lookbehind-variable",
                                   "possessive-quantifier",
                                   "atomic-group", "recursion",
                                   "conditionals", "k-reset",
                                   "control-verbs", "callouts")]),
]

# [B111] (2026-09-28, plan row [B111]): EVERY PINNED testee id NOT on
# `EXT_BENCH_ROSTER` above, by NAME, with why it is deliberately absent --
# the OTHER SIDE of the fail-closed rule `pcrecbench/capability.py`
# already states (5.2: a config the matrix never mentions satisfies
# NOTHING). `tools/selfcheck.py`'s `check_capability_roster_coverage`
# ([B111]) requires every testee id in every `testees/*/configs.toml` to
# appear in ONE of `EXT_BENCH_ROSTER` or `EXCLUDED_TESTEES` -- a new
# testee absent from BOTH fails that check BY NAME instead of silently
# reading `unsupported-by-declaration` on 27/64 patterns until someone
# happens to run this set against it (the [B108]/[B110] incidents this
# row exists to close, outbox O-64 -> O-65, O-67 item 4).
EXCLUDED_TESTEES = {
    # `pcrec-local` ([B10]): a PROVIDED binary at NO PIN
    # (testees/pcrec/configs.toml: "$PCREC_BIN ... SCRATCH TIER BY
    # CONSTRUCTION"). Its capabilities depend on whatever binary and
    # `$PCREC_LOCAL_FLAGS` the caller supplies at run time, so there is no
    # single commit's parser behaviour to declare here, and a scratch
    # record never enters `store/` or a ranking to begin with
    # (record_schema.md 6.8) -- nothing this roster's fail-closed rule
    # protects is at stake for it.
    "pcrec-local": (
        "no fixed pin ($PCREC_BIN / $PCREC_LOCAL_FLAGS chosen at run "
        "time, [B10]); scratch tier by construction, never entering the "
        "canonical store or a ranking -- no static capability declaration "
        "is possible"),
    # [B154] (pin 6a59f8296, inbox I-181): U3's MOVED arms, compiled by the
    # pin build's TEST binary `pcrec-harness` with the internal lever
    # `--harness=product`. A lever is not a product configuration: the
    # capability set's question (what does a CONFIG accept) is answered by
    # `pcrec-auto` at the same pin, and the lever is chartered for the
    # lookaround movers (syntax, utf8, the U3 mover cells) only.
    # [B159]: RETIRED at the main pin 9d90cb691 (the lever is gone, the
    # product is the default; `lever_pins` refuses them by name there). They
    # stay for the old pins' committed records; the twin is
    # `pcrec-auto-nolookdfa` (a roster row above).
    "pcrec-auto-lookprod": (
        "U3 test lever (pcrec-harness --harness=product), not a product "
        "config; chartered for the lookaround movers only ([B154])"),
    "pcrec-auto-lookprod-norevend": (
        "U3 test lever + -fno-rev-end, not a product config; chartered for "
        "the rev-end lookaround movers only ([B154])"),
    "pcrec-auto-lookprod-utf8": (
        "U3 test lever under -e utf8, not a product config; chartered for "
        "bench/utf8's lookbehind movers only ([B154])"),
}

# Every `-utf8` engine-encoding sibling ([B77] U2, 2026-09-25) is
# EXCLUDED for the SAME one reason, already the established convention
# stated verbatim in testees/vectorscan/CLAUDE.md's own
# `vectorscan-block-som-utf8` row: "no `EXT_BENCH_ROSTER` row, same
# convention as every other `-utf8` config". `bench/capability` declares
# NO `[expectations] encoding = "utf8"` (its `subbench.toml` is silent on
# the key, which defaults to `byte`, `pcrecbench.subbench.SET_ENCODINGS`)
# and none of its 64 patterns carries a `requires-utf8-encoding` /
# `-ascii-class-scope` / `-unicode-class-scope` tag -- this set is
# chartered byte-mode-only (`bench/utf8` is where those three tokens and
# every `-utf8` config's own declaration already live,
# docs/design/utf8_set_v1.md 7.5/7.6). Compiling `bench/capability`
# against an engine-encoding sibling was never asked for and is not
# expected to happen; this dict records the choice by name rather than
# leaving it to be inferred from the roster's silence.
_UTF8_SIBLING_REASON = (
    "engine-ENCODING sibling ([B77] U2); bench/capability is a "
    "byte-mode-only set (no `[expectations] encoding = \"utf8\"`, no "
    "pattern tagged requires-utf8-encoding/-ascii-class-scope/"
    "-unicode-class-scope) -- the established convention for every "
    "`-utf8` testee is no roster row here at all "
    "(testees/vectorscan/CLAUDE.md's own words); bench/utf8 is where "
    "these configs are declared and run")
for _utf8_id in (
    "pcrec-auto-utf8", "pcrec-nocaps-utf8", "pcrec-vm-utf8",
    "pcrec-vm-in-utf8", "pcre2-utf-interp", "pcre2-utf-jit",
    "pcre2-utf-dfa", "onig-utf8", "re2-utf8",
    "vectorscan-block-nosom-utf8", "vectorscan-block-som-utf8",
    # [B120]: pcrec-auto-nohybreseed's own -utf8 sibling, plus the two
    # new clang+utf8 configs (pcrec-auto-clang-utf8 is a clang SIBLING
    # of pcrec-auto-utf8, crossing [B24]'s cc axis with [B77] U2's
    # engine-encoding axis for the first time on this roster -- still a
    # `-utf8` config by the SAME one reason as every row in this loop).
    "pcrec-auto-nohybreseed-utf8", "pcrec-auto-clang-utf8",
    "pcrec-auto-clang-nohybreseed-utf8",
    # [B136]: pcrec-auto-noreqhandoff's -utf8 sibling (I-147's utf8 movers).
    "pcrec-auto-utf8-noreqhandoff",
    # [B159]: the deny twin's -utf8 sibling (bench/utf8's lookbehind movers).
    "pcrec-auto-nolookdfa-utf8",
    # [B160]: the 18 analysis-table utf8 siblings (inbox I-192).
    "pcrec-auto-utf8-u8g2s2",
    "pcrec-auto-utf8-u8g2s10",
    "pcrec-auto-utf8-u8g2s30",
    "pcrec-auto-utf8-u8g2s50",
    "pcrec-auto-utf8-u8t1s10",
    "pcrec-auto-utf8-u8t0",
    "pcrec-nocaps-utf8-u8g2s2",
    "pcrec-nocaps-utf8-u8g2s10",
    "pcrec-nocaps-utf8-u8g2s30",
    "pcrec-nocaps-utf8-u8g2s50",
    "pcrec-nocaps-utf8-u8t1s10",
    "pcrec-nocaps-utf8-u8t0",
    "pcrec-vm-utf8-u8g2s2",
    "pcrec-vm-utf8-u8g2s10",
    "pcrec-vm-utf8-u8g2s30",
    "pcrec-vm-utf8-u8g2s50",
    "pcrec-vm-utf8-u8t1s10",
    "pcrec-vm-utf8-u8t0",
):
    EXCLUDED_TESTEES[_utf8_id] = _UTF8_SIBLING_REASON
del _utf8_id

# [B140] (lane b140drv, 2026-10-25): the pcre2 SIZE-FIRST substitution arms.
# Substitution-only testees (testees/pcre2/configs.toml `subst_only`): the
# harness refuses them on any set that is not a substitution set, so they
# can never be compiled against this one. They are the same engine calls as
# `pcre2-interp` / `pcre2-jit` with a different `pcre2_substitute` call shape.
for _sf_id in ("pcre2-interp-sizefirst", "pcre2-jit-sizefirst",
               "pcrec-auto-sizefirst", "pcrec-vm-sizefirst"):
    EXCLUDED_TESTEES[_sf_id] = (
        "substitution-only arm ([B140], `subst_only`): the harness refuses it "
        "on any set that does not declare the `substitution` regime; its "
        "engine capabilities are its sibling's")
del _sf_id

# [B140] step 4 (lane b140tools, 2026-10-25): the TOOLS-tier testees
# (testees/tools/tools.toml). Command-line tools launched per trial
# (`invocation = "process"`), reachable only through the substitution set's
# `measure_subst`; none can run a capability pattern set.
for _tool_id in ("sed-ere", "perl-p", "python-resub", "sd-stdin",
                 "rg-passthru"):
    EXCLUDED_TESTEES[_tool_id] = (
        "TOOLS-tier testee ([B140] step 4, `invocation = \"process\"`): a "
        "command-line tool, measured only by the substitution set; it has "
        "no matcher driver and no capability declaration")
del _tool_id


# [B148] L4 (lane b148l4, docs/design/unusual_set_v1.md 6.1-6.2): the `deep`
# limits arms. `unusual_only` testees -- the harness refuses them BY NAME on any
# set that is not an unusual set, so they can never run this one; their
# capabilities are their default sibling's (bench/unusual/gen_patterns.py's
# DEEP_ARMS copies the sibling's block).
for _deep_id in ("pcre2-interp-deep", "pcre2-jit-deep", "pcrec-auto-deep",
                 "pcrec-vm-deep", "onig-default-deep"):
    EXCLUDED_TESTEES[_deep_id] = (
        "unusual-set-only `deep` limits arm ([B148] L4, `unusual_only`): the "
        "harness refuses it on any set without `unusual_set = true`; its "
        "engine capabilities are its default sibling's")
del _deep_id

# [B148] inline arm part 2: the INLINE callout testees (`unusual_only`, the
# callee bodies inside the pattern); bench/unusual's gen_patterns.py INLINE_ARMS
# copies the sibling's block.
for _inline_id in ("pcrec-auto-inline", "pcrec-vm-inline"):
    EXCLUDED_TESTEES[_inline_id] = (
        "unusual-set-only INLINE callout arm ([B148] inline arm part 2, "
        "`unusual_only`): pcrec compiled with the callee C bodies inside the "
        "pattern (--allow-code=c --include-block); its engine capabilities are "
        "its default sibling's")
del _inline_id

# [B148] lane b148aw (unusual_set_v1.md 5.5): the ASSISTED configs
# (testees/assist/), `unusual_only` like the deep arms; bench/unusual's
# gen_patterns.py ASSIST_ARMS copies each base's block.
for _assist_id in ("pcre2-jit-assist-v01", "onig-default-assist-v01",
                   "re2-default-assist-v01", "rust-default-assist-v01",
                   "vectorscan-block-som-assist-v01"):
    EXCLUDED_TESTEES[_assist_id] = (
        "unusual-set-only ASSISTED config ([B148] b148aw, `unusual_only`): its "
        "base config plus host-code assists for the members its engine lacks")
del _assist_id


def render_ext_bench():
    lines = ["ext bench"]
    lines.append("  roster " + " ".join(t for t, _ in EXT_BENCH_ROSTER))
    for testee, caps in EXT_BENCH_ROSTER:
        lines.append("  capabilities %s" % testee)
        for c in caps:
            lines.append("    %s" % c)
    return lines


def render_rxt(pats):
    out = []
    out.append("description |")
    out.append("  bench/capability@0.2 -- the capability survey set")
    out.append("  ([B42], [B125]). Seventy-one patterns in twelve capability/")
    out.append("  provenance families plus the floor, BUILT ON this")
    out.append("  format as its pattern source of truth. See")
    out.append("  docs/design/capability_set_v1.md and")
    out.append("  bench/capability/NOTES.md.")
    out.append("")
    out.append("oracle pcre2")
    out.append("vocabulary family " + " ".join(FAMILY_VOCAB))
    out.append("vocabulary hazard " + " ".join(HAZARD_VOCAB))
    out.append("vocabulary requires " + " ".join(REQUIRES_VOCAB))
    out.append("vocabulary convention " + " ".join(CONVENTION_VOCAB))
    out.append("tag set=capability, version=0.2")
    out.append(render_ext_bench_head())
    out.append("")
    for p in pats:
        out.extend(render_pattern_block(p))
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def render_ext_bench_head():
    return "\n".join(render_ext_bench())


# ---------------------------------------------------------------------------
# Derived-file writers
# ---------------------------------------------------------------------------

def write_rx_files(pats, check=False):
    problems = []
    for p in pats:
        path = os.path.join(PATTERNS_DIR, p.id + ".rx")
        if check:
            if not os.path.exists(path):
                problems.append("missing patterns/%s.rx" % p.id)
                continue
            with open(path, "rb") as f:
                have = f.read()
            if have != p.text:
                problems.append("patterns/%s.rx does not match the table"
                                 % p.id)
        else:
            with open(path, "wb") as f:
                f.write(p.text)
    have_ids = {fn[:-3] for fn in os.listdir(PATTERNS_DIR)
                if fn.endswith(".rx")}
    want_ids = {p.id for p in pats}
    if check:
        stale = have_ids - want_ids
        if stale:
            problems.append("stale patterns/*.rx not in the table: %s"
                             % sorted(stale))
    return problems


def check_list_source(pats):
    """Round-trip patterns.rxt through a real pcrec binary: every block's
    decoded `pattern` column must equal the table's own bytes (the
    DD-13b.W23.5 dump-value seam this module's docstring names)."""
    if not os.path.exists(PCREC_BIN):
        return ["pcrec binary not found at %s -- skipped --list-source "
                "round-trip (structural check only)" % PCREC_BIN]
    r = subprocess.run([PCREC_BIN, "--list-source", PATTERNS_RXT],
                        capture_output=True)
    stdout = r.stdout.decode("utf-8", "surrogateescape")
    stderr = r.stderr.decode("utf-8", "surrogateescape")
    if r.returncode != 0:
        return ["pcrec --list-source patterns.rxt FAILED (rc=%d):\n%s"
                % (r.returncode, stderr)]
    lines = stdout.splitlines()
    header = None
    rows = {}
    for ln in lines:
        if ln.startswith("#kind"):
            header = ln[1:].split("\t")
            continue
        if ln.startswith("#") or not ln.strip():
            continue
        cols = ln.split("\t")
        if header is None or len(cols) != len(header):
            continue
        row = dict(zip(header, cols))
        if row.get("kind") in ("pattern", "pattern-esc"):
            rows[row["name"]] = row["pattern"]
    problems = []
    by_id = {p.id: p for p in pats}
    if set(rows) != set(by_id):
        missing = set(by_id) - set(rows)
        extra = set(rows) - set(by_id)
        if missing:
            problems.append("--list-source missing blocks: %s"
                             % sorted(missing))
        if extra:
            problems.append("--list-source has extra blocks: %s"
                             % sorted(extra))
    for name, decoded in rows.items():
        p = by_id.get(name)
        if p is None:
            continue
        want = p.text.decode("utf-8", "surrogateescape")
        # --list-source escapes columns in the same \t\n\r\\\xNN vocabulary
        # this module's own pattern_esc() writes; decode it the same way a
        # THIRD reader would (deliberately not sharing the encoder above --
        # see rxt_format.md's dump-value-seam note on why a reader who
        # calls --list-source sees escaped text, never raw bytes).
        got = _decode_list_source_field(decoded)
        if got != p.text:
            problems.append("pattern %s: --list-source decode mismatch"
                             % name)
    return problems


def _decode_list_source_field(s):
    out = bytearray()
    i = 0
    b = s.encode("utf-8", "surrogateescape")
    while i < len(b):
        c = b[i]
        if c == 0x5c and i + 1 < len(b):
            nxt = chr(b[i + 1])
            if nxt == "n":
                out.append(0x0a); i += 2; continue
            if nxt == "t":
                out.append(0x09); i += 2; continue
            if nxt == "r":
                out.append(0x0d); i += 2; continue
            if nxt == "\\":
                out.append(0x5c); i += 2; continue
            if nxt == "x" and i + 3 < len(b):
                out.append(int(b[i + 2:i + 4], 16)); i += 4; continue
        out.append(c)
        i += 1
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--sidecar", action="store_true")
    ap.add_argument("--provenance", action="store_true")
    ap.add_argument("--no-list-source", action="store_true",
                     help="skip the pcrec round-trip (structural-only)")
    args = ap.parse_args()

    pats = all_patterns()

    if args.sidecar:
        print(render_sidecar(pats))
        return 0
    if args.provenance:
        print(render_provenance_tsv(pats))
        return 0

    rxt_text = render_rxt(pats)
    problems = []
    if args.check:
        if not os.path.exists(PATTERNS_RXT):
            problems.append("patterns.rxt does not exist")
        else:
            with open(PATTERNS_RXT, "r", encoding="utf-8") as f:
                have = f.read()
            if have != rxt_text:
                problems.append("patterns.rxt does not re-derive from the "
                                 "table (gen_patterns.py)")
        problems.extend(write_rx_files(pats, check=True))
        if not args.no_list_source:
            problems.extend(check_list_source(pats))
    else:
        os.makedirs(PATTERNS_DIR, exist_ok=True)
        with open(PATTERNS_RXT, "w", encoding="utf-8", newline="\n") as f:
            f.write(rxt_text)
        write_rx_files(pats, check=False)

    if problems:
        for p in problems:
            print("gen_patterns --check: %s" % p, file=sys.stderr)
        return 1
    n = len(pats)
    by_fam = {}
    for p in pats:
        by_fam.setdefault(p.family, 0)
        by_fam[p.family] += 1
    print("gen_patterns: %d pattern(s) across %d families -> %s, "
          "patterns/*.rx" % (n, len(by_fam), PATTERNS_RXT))
    return 0


def render_sidecar(pats):
    out = []
    for p in pats:
        tags = ["family-%s" % p.family, "hazard-%s" % p.hazard_class,
                "provenance-%s" % p.source["source"],
                "fidelity-%s" % p.source["fidelity"]]
        for r in p.requires:
            tags.append("requires-%s" % r)
        out.append("[[patterns]]")
        out.append('name = "%s"' % p.id)
        out.append('file = "patterns/%s.rx"' % p.id)
        out.append('feature_tier = "base"')
        out.append('hazard_class = "%s"' % p.hazard_class)
        out.append('size_class = "%s"' % size_class(p.nbytes))
        out.append('convention = "perl-leftmost-first"')
        out.append("tags = [" + ", ".join('"%s"' % t for t in tags) + "]")
        out.append('role = "%s"' % ("floor" if p.family == "floor"
                                     else "member"))
        out.append("")
    return "\n".join(out)


def render_provenance_tsv(pats):
    cols = ["pattern_id", "family", "provenance_source", "source_url",
            "source_ref", "license", "license_note", "retrieved",
            "fidelity", "adaptation", "attribution", "twin_of", "isolates"]
    rows = ["\t".join(cols)]
    for p in pats:
        s = p.source
        rows.append("\t".join([
            p.id, p.family, s["source"], s["url"], s["ref"], s["license"],
            s["license_note"].replace("\t", " ").replace("\n", " "),
            s["retrieved"], s["fidelity"],
            s["adaptation"].replace("\t", " ").replace("\n", " "),
            s["attribution"], p.twin_of or "", p.isolates]))
    return "\n".join(rows)


if __name__ == "__main__":
    sys.exit(main())
