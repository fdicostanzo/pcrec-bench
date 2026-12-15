"""b159read part 2: the end-alt-z-lb interleave. Order A B C C B A, one round (chain.log CELL_START times): A = pcrec-auto-nolookdfa @9d90cb691, B = pcrec-auto-norevend @9d90cb691,
C = pcrec-auto-lookprod-norevend @6a59f8296 (the old pin's --harness=product lever + -fno-rev-end). Each arm = two whole-set lookflip@0.2 records (visit 1, visit 2).
Per arm/visit: set-grain median, IQR, min, max of the 5 trial sums; the per-arm visit drift (v2/v1); B/A and C/A per visit and palindrome-pooled (geomean of the two visits, which cancels a linear drift);
and the `floor` pattern (same program in every arm?) as the per-visit drift monitor."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P9='pcrec_9d90cb691_auto-caps-simdna'; P6='pcrec_6a59f8296_auto-caps-simdna'
ARMS={'A':(P9+'_nolonglookarounddfa',['20261215T011020Z','20261215T023927Z']),
      'B':(P9+'_norevend',['20261215T013309Z','20261215T022247Z']),
      'C':(P6+'_norevend-harness-product',['20261215T014939Z','20261215T020601Z'])}
D={}; META={}
for a,(t,tss) in ARMS.items():
    for i,ts in enumerate(tss,1):
        f=[x for x in rec('lookflip@0.2',t) if ts in x]; assert len(f)==1,(a,ts,f)
        s,c,comp=set_cells(f[0]); D[(a,i)]=(c,comp)
        e=s['environment']['load']
        META[(a,i)]=(s['record_id'],s['status'],s['trial_agreement']['verdict'],e['verdict'],e['before']['load1'],e['after']['load1'],e['before']['sampled_at'],e['after']['sampled_at'])
for k,v in META.items(): print(k,v)
def S(a,i,pat,reg): return stat(D[(a,i)][0][(pat,reg,'plain')])
def meta(a,i,pat,key): return D[(a,i)][1][(pat,'plain')]['engine_metadata'].get(key)
RG={'large':'large-subject-throughput','short':'short-subject-search'}
gm=lambda x,y: math.sqrt(x*y)
def show(pat):
    print(f'\n=== {pat}')
    for a in 'ABC':
        print(a,'program',[ (meta(a,i,pat,'engine'),meta(a,i,pat,'dfa_scan'),meta(a,i,pat,'dfa_start'),meta(a,i,pat,'dfa_prefilter'),meta(a,i,pat,'program_sha256_v3')[:8],meta(a,i,pat,'emit_bytes')) for i in (1,2)])
    out={}
    for reg in ('large','short'):
        print(f'-- {reg}: per arm/visit  median [IQR] (min..max)  ns per set')
        for a in 'ABC':
            for i in (1,2):
                m=S(a,i,pat,RG[reg]); out[(a,i,reg)]=m
                print(f'   {a}{i}  {m[0]:.2f} [{m[1]:.2f}] ({m[2]:.2f}..{m[3]:.2f})   trials {[round(x,2) for x in m[4]]}')
        for a in 'ABC':
            v1=out[(a,1,reg)]; v2=out[(a,2,reg)]
            print(f'   drift {a}: v2/v1 = x{v2[0]/v1[0]:.4f}   visits {"overlap" if not (v1[2]>v2[3] or v2[2]>v1[3]) else "DISJOINT"}  pooled(geomean) {gm(v1[0],v2[0]):.3f}')
        for (x,y) in (('B','A'),('C','A'),('B','C')):
            r1=out[(x,1,reg)][0]/out[(y,1,reg)][0]; r2=out[(x,2,reg)][0]/out[(y,2,reg)][0]
            rp=gm(out[(x,1,reg)][0],out[(x,2,reg)][0])/gm(out[(y,1,reg)][0],out[(y,2,reg)][0])
            print(f'   {x}/{y}: visit1 x{r1:.4f}  visit2 x{r2:.4f}  palindrome-pooled x{rp:.4f}')
    return out
for p in ('end-alt-z-lb','floor'): show(p)
print('\n=== all end-* (and floor): B/A and C/A pooled ratio by regime')
pats=sorted({k[0] for k in D[('A',1)][0] if k[0].startswith('end-')})
for p in pats+['floor']:
    row=[]
    for reg in ('large','short'):
        o={(a,i):S(a,i,p,RG[reg])[0] for a in 'ABC' for i in (1,2)}
        pool={a:gm(o[(a,1)],o[(a,2)]) for a in 'ABC'}
        row.append(f"{reg}: B/A x{pool['B']/pool['A']:.3f} (v1 x{o[('B',1)]/o[('A',1)]:.3f} v2 x{o[('B',2)]/o[('A',2)]:.3f})  C/A x{pool['C']/pool['A']:.3f}  B/C x{pool['B']/pool['C']:.3f}")
    print(p,' | '.join(row))
# drift monitor: every same-program pattern 'floor' across visits; plus geomean over ALL patterns of visit2/visit1 per arm (program unchanged between visits of one arm, so this is pure drift)
print('\n=== per-arm visit drift over ALL cells (v2/v1; same artifact both visits, so any departure from 1 is drift)')
for a in 'ABC':
    for reg in ('large','short'):
        rs=[]
        for k in D[(a,1)][0]:
            if k[1]!=RG[reg] or k not in D[(a,2)][0]: continue
            x=stat(D[(a,1)][0][k]); y=stat(D[(a,2)][0][k])
            if x and y and x[0]>0 and x[0]>=100: rs.append(y[0]/x[0])   # cells >= 100 ns only
        rs.sort(); g=math.exp(sum(map(math.log,rs))/len(rs))
        print(a,reg,'n',len(rs),f'geomean x{g:.4f} median x{rs[len(rs)//2]:.4f} p5 x{rs[int(.05*len(rs))]:.3f} p95 x{rs[int(.95*len(rs))]:.3f}')
