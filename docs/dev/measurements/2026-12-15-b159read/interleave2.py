"""b159read part 2b: the eight end-* -fno-rev-end rows, arm B (norevend @9d90cb691) vs twin A (nolookdfa), both visits, row-2 verdict, on the FULL lookflip@0.2 sets and on the 0.1-common subjects,
beside b156's x (8ebbb8813 lookflip@0.1: lever+-fno-rev-end vs default twin) and the program identity (v3) of the b156 norevend arm vs B."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P9='pcrec_9d90cb691_auto-caps-simdna'; P8='pcrec_8ebbb8813_auto-caps-simdna'; P6='pcrec_6a59f8296_auto-caps-simdna'
def load(sv,t,ts):
    f=[x for x in rec(sv,t) if ts in x]; assert len(f)==1,(t,ts); setup,rows=R.read_record(f[0]); cells=R.cells_from_record(rows)
    sha={s['subject_id']:s['sha256'] for s in setup['subjects']}
    comp={}
    for r in rows:
        if r.get('kind')=='compile': comp.setdefault((r['pattern_id'],r.get('form','plain')),r)
    return cells,sha,comp
cB1,sh9,kB=load('lookflip@0.2',P9+'_norevend','20261215T013309Z'); cB2,_,_=load('lookflip@0.2',P9+'_norevend','20261215T022247Z')
cA1,_,kA=load('lookflip@0.2',P9+'_nolonglookarounddfa','20261215T011020Z'); cA2,_,_=load('lookflip@0.2',P9+'_nolonglookarounddfa','20261215T023927Z')
cC1,_,kC=load('lookflip@0.2',P6+'_norevend-harness-product','20261215T014939Z'); cC2,_,_=load('lookflip@0.2',P6+'_norevend-harness-product','20261215T020601Z')
c8N,sh8,k8N=load('lookflip@0.1',P8+'_norevend-harness-product','20261213T101112Z'); c8T,_,k8T=load('lookflip@0.1',P8,'20261213T072030Z')
c6N,_,k6N=load('lookflip@0.1',P6+'_norevend-harness-product','20261209T061802Z'); c6T,_,k6T=load('lookflip@0.1',P6,'20261209T062852Z')
common={s for s in sh8 if sh9.get(s)==sh8[s]}
def st(cells,k,sub=None):
    d=cells[k]
    if sub is not None: d={s:v for s,v in d.items() if s in sub}
    c=R.reduce_set_cell(d); return stat(c)
h=lambda comp,p: (comp[(p,'plain')]['engine_metadata'].get('program_sha256_v3') or '')[:8]
pats=sorted({k[0] for k in cB1 if k[0].startswith('end-')})
print('program identity (v3, first 8) per arm')
print('pattern\tA(9d90 nolookdfa)\tB(9d90 norevend)\tC(6a59 lever norevend)\tb156 norevend@8ebbb\tb156 twin@8ebbb\t12-09 norevend@6a59\t12-09 twin@6a59')
for p in pats: print(p,h(kA,p),h(kB,p),h(kC,p),h(k8N,p),h(k8T,p),h(k6N,p),h(k6T,p),sep='\t')
print('\nB vs A (norevend vs twin): ratio and row-2 verdict. full-0.2 [visit1 | visit2]; 0.1-subjects [visit2]; b156 (8ebbb, 0.1); 12-09 (6a59, 0.1)')
for p in pats:
    for reg in ('large-subject-throughput','short-subject-search'):
        k=(p,reg,'plain')
        b1=st(cB1,k);b2=st(cB2,k);a1=st(cA1,k);a2=st(cA2,k); b2s=st(cB2,k,common); a2s=st(cA2,k,common); b1s=st(cB1,k,common); a1s=st(cA1,k,common)
        n8=stat(R.reduce_set_cell(c8N[k])); t8=stat(R.reduce_set_cell(c8T[k])); n6=stat(R.reduce_set_cell(c6N[k])); t6=stat(R.reduce_set_cell(c6T[k]))
        f=lambda m,t: f"x{m[0]/t[0]:.3f} {verdict(m,t)}"
        print(f"{p}\t{REG[reg]}\tfull v1: {f(b1,a1)}\tfull v2: {f(b2,a2)}\t0.1-subj v1: {f(b1s,a1s)}\t0.1-subj v2: {f(b2s,a2s)}\tb156: {f(n8,t8)}\t12-09: {f(n6,t6)}\tabs twin(0.1,v2) {a2s[0]:.2f} B {b2s[0]:.2f}")
