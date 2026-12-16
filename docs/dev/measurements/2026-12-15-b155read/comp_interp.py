"""b155read: capability@0.4 x pcre2-interp (b155int, 2026-12-15 20:03 EST) vs pcrec-auto @8ebbb8813 (b156win-r3, 2026-12-13 05:22 EST).
CROSS-WINDOW, two nights apart. Same method as 2026-12-13-b156read/comp.py: subjects common by id AND sha256, identical pattern text,
set-grain reduction, ratio = pcrec/interp (>1 = pcrec SLOWER), interval [min/max, max/min]; LOSS = whole interval >1, win = <1, overlap otherwise. Read-only; two records only."""
import sys, glob, collections, math
sys.path.insert(0, '/home/pcrec/projects/pcrec-bench')
from pcrecbench import reduce as R
ST = '/home/pcrec/projects/pcrec-bench/store/records/capability@0.4/'
D = {'pcrec': ('pcrec_8ebbb8813_auto-caps-simdna', '20261213T102225Z'), 'interp': ('libpcre2_10.46_interp-caps-simdna', '20261216T010322Z')}
def load(d, ts):
    f = glob.glob(f'{ST}{d}/*{ts}*.jsonl'); assert len(f) == 1
    setup, rows = R.read_record(f[0])
    sha = {s['subject_id']: s['sha256'] for s in setup['subjects']}
    txt = {p['pattern_id']: (p.get('canonical_text') or p.get('text') or p.get('pattern')) for p in setup['patterns']}
    cm = collections.defaultdict(dict)
    for r in R.set_grain_rows(rows):
        if r.get('kind') == 'match': cm[(r['pattern_id'], r['regime'], r.get('form', 'plain'))].setdefault(r['subject_id'], []).append(r)
    comp = {(r['pattern_id'], r.get('form', 'plain')): r for r in rows if r.get('kind') == 'compile'}
    return setup, sha, txt, cm, comp
L = {k: load(*v) for k, v in D.items()}
for k, (s, *_) in L.items():
    print(k, s['record_id'], s['status'], s['trial_agreement']['verdict'], s['environment']['load']['verdict'],
          'load1 %s -> %s' % (s['environment']['load']['before']['load1'], s['environment']['load']['after']['load1']),
          s['testee'].get('grain', 'full'), 'captures', s['testee'].get('captures'))
_, psha, ptxt, pcm, _ = L['pcrec']; _, isha, itxt, icm, icomp = L['interp']
REG = {'short-subject-search': 'short', 'large-subject-throughput': 'large', 'match-compliance': 'match'}
rows = []
for key, psubs in sorted(pcm.items()):
    p, reg, form = key
    if key not in icm or itxt.get(p) != ptxt.get(p):
        c = icomp.get((p, form)); rows.append((key, 'absent', None, str(c.get('outcome')) if c else 'no-compile-row')); continue
    subs = icm[key]; common = [x for x in psubs if x in subs and isha.get(x) == psha.get(x)]
    if len(common) < max(1, len(psubs)//2): rows.append((key, 'few-common', None, '')); continue
    a = R.reduce_set_cell({x: psubs[x] for x in common}); b = R.reduce_set_cell({x: subs[x] for x in common})
    if a.median_ns is None: rows.append((key, 'PCREC-NO-NUMBER', None, '')); continue
    if b.median_ns is None: rows.append((key, 'interp-wrong' if b.n_wrong else 'interp-gave-up/failed', None, f'n_wrong={b.n_wrong}')); continue
    r = a.median_ns/b.median_ns; lo = min(a.sums)/max(b.sums); hi = max(a.sums)/min(b.sums)
    cls = 'LOSS' if lo > 1 else ('win' if hi < 1 else 'overlap')
    rows.append((key, cls, (r, lo, hi, len(common), len(psubs), a.median_ns, b.median_ns), ''))
with open(sys.argv[1] + '/comp_interp_cells.tsv', 'w') as fh:
    fh.write('pattern\tregime\tform\tstatus\tratio\tlo\thi\tcommon\tpcrec_n\tpcrec_ns\tinterp_ns\tnote\n')
    for (p, reg, form), st, v, note in rows:
        fh.write('\t'.join([p, REG.get(reg, reg), form, st] + ([f'{v[0]:.4f}', f'{v[1]:.4f}', f'{v[2]:.4f}', str(v[3]), str(v[4]), f'{v[5]:.1f}', f'{v[6]:.1f}'] if v else ['']*7) + [note]) + '\n')
by = collections.defaultdict(collections.Counter)
geo = collections.defaultdict(list)
for (p, reg, form), st, v, note in rows:
    by[REG.get(reg, reg)][st] += 1; by['ALL'][st] += 1
    if v: geo[REG.get(reg, reg)].append(v[0]); geo['ALL'].append(v[0])
print('ratio = pcrec/interp; LOSS = interval entirely >1 (pcrec slower); win entirely <1')
for k in ['short', 'large', 'match', 'ALL']:
    if k in by:
        g = math.exp(sum(map(math.log, geo[k]))/len(geo[k])) if geo[k] else float('nan')
        print(k, dict(by[k]), 'cells', sum(by[k].values()), 'geomean x%.4f over %d' % (g, len(geo[k])))
print('\nLOSSES (largest first)')
for (p, reg, form), st, v, note in sorted([x for x in rows if x[1] == 'LOSS'], key=lambda x: -x[2][0]):
    print(f'  {p:44} {REG[reg]:5} {form:5} x{v[0]:.3f} [{v[1]:.3f},{v[2]:.3f}] subj {v[3]}/{v[4]} pcrec {v[5]:,.1f} vs interp {v[6]:,.1f}')
print('\nOVERLAP')
for (p, reg, form), st, v, note in sorted([x for x in rows if x[1] == 'overlap'], key=lambda x: -x[2][0]):
    print(f'  {p:44} {REG[reg]:5} {form:5} x{v[0]:.3f} [{v[1]:.3f},{v[2]:.3f}]')
print('\nNO VERIFIED interp NUMBER / other')
for (p, reg, form), st, v, note in rows:
    if v is None: print(f'  {p:44} {REG.get(reg, reg):5} {form:5} {st} {note}')
print('\nlargest wins')
for (p, reg, form), st, v, note in sorted([x for x in rows if x[1] == 'win'], key=lambda x: x[2][0])[:5]:
    print(f'  {p:44} {REG[reg]:5} x{v[0]:.4f}')
