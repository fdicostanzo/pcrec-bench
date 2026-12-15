"""b159read part 1b: lookflip@0.2 vs @0.1 subject mix. For the 15 original patterns, the 0.2 moved/twin ratio recomputed over ONLY the 0.1 subjects
(common by subject_id + sha256), beside the full-0.2 ratio and the b156 (8ebbb8813, lookflip@0.1) lever/twin ratio. Also v3 program identity vs 8ebbb8813's lever/twin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import glob
P9='pcrec_9d90cb691_auto-caps-simdna'; P8='pcrec_8ebbb8813_auto-caps-simdna'
def load(sv,t,ts):
    f=[x for x in rec(sv,t) if ts in x][0]
    setup,rows=R.read_record(f)
    cells=R.cells_from_record(rows)
    sha={s['subject_id']:s['sha256'] for s in setup['subjects']}
    comp={}
    for r in rows:
        if r.get('kind')=='compile': comp.setdefault((r['pattern_id'],r.get('form','plain')),r)
    return setup,cells,sha,comp
s8L,c8L,sh8,k8L=load('lookflip@0.1',P8+'_harness-product','20261213T071046Z')
s8T,c8T,_,k8T=load('lookflip@0.1',P8,'20261213T072030Z')
s9M,c9M,sh9,k9M=load('lookflip@0.2',P9,'20261215T030234Z')
s9T2,c9T2,_,k9T=load('lookflip@0.2',P9+'_nolonglookarounddfa','20261215T023927Z')
s9T1,c9T1,_,_=load('lookflip@0.2',P9+'_nolonglookarounddfa','20261215T011020Z')
common={s for s in sh8 if sh9.get(s)==sh8[s]}
print('0.1 subjects',len(sh8),'0.2 subjects',len(sh9),'common by id+sha',len(common))
def red(cells,k,subset=None):
    d=cells[k]
    if subset is not None: d={s:v for s,v in d.items() if s in subset}
    c=R.reduce_set_cell(d); return c
m=lambda comp,p,key: comp.get((p,'plain'),{}).get('engine_metadata',{}).get(key)
out=[]
print('pattern\treg\tr_0.2_full(vs T2)\tr_0.2_on_0.1_subjects\tr_b156_8ebbb\tprog: moved9==lever8?\ttwin9==twin8?')
for k in sorted(c9M):
    p,reg,form=k
    if k not in c8L: continue
    a=red(c9M,k); t2=red(c9T2,k); a1=red(c9M,k,common); t21=red(c9T2,k,common); t11=red(c9T1,k,common)
    l8=red(c8L,k); t8=red(c8T,k)
    if None in (a.median_ns,t2.median_ns,l8.median_ns,t8.median_ns): continue
    r_full=a.median_ns/t2.median_ns; r_on=a1.median_ns/t21.median_ns; r_on1=a1.median_ns/t11.median_ns; r8=l8.median_ns/t8.median_ns
    same_m=m(k9M,p,'program_sha256_v3')==m(k8L,p,'program_sha256_v3'); same_t=m(k9T,p,'program_sha256_v3')==m(k8T,p,'program_sha256_v3')
    out.append((p,REG[reg],r_full,r_on,r_on1,r8,same_m,same_t))
    print(f"{p}\t{REG[reg]}\t{r_full:.3f}\t{r_on:.3f}\t{r8:.3f}\t{same_m}\t{same_t}")

# ---- verdicts on the 0.1 subjects only (row 2 + disjoint), and per-subject attribution of the cells whose ratio moves with the subject mix
print('\n== row-2 verdict on the 0.1 subject subset (moved vs twin visit 2 / visit 1), moved cells with a verdict != faster on either basis')
def st(c): return (c.median_ns,iqr(c.sums),min(c.sums),max(c.sums))
for k in sorted(c9M):
    p,reg,form=k
    if k not in c8L or p=='floor' or p.startswith('end-'): continue
    a=st(red(c9M,k,common)); t=st(red(c9T2,k,common)); t1=st(red(c9T1,k,common)); af=st(red(c9M,k)); tf=st(red(c9T2,k))
    print(f"{p}\t{REG[reg]}\tfull: x{af[0]/tf[0]:.3f} {verdict(af,tf)}\t0.1-subjects: x{a[0]/t[0]:.3f} {verdict(a,t)} (disjoint={disjoint_slower(a,t)})\tvs visit1: x{a[0]/t1[0]:.3f} {verdict(a,t1)}")
def persub(k,top=6):
    ds=[]
    for s in c9M[k]:
        a=R.reduce_set_cell({s:c9M[k][s]}).median_ns; t=R.reduce_set_cell({s:c9T2[k][s]}).median_ns
        if a is None or t is None: continue
        ds.append((a-t,s,a,t,s in common))
    ds.sort(reverse=True); return ds[:top], ds[-3:]
for k in [('reach-dense','short-subject-search','plain'),('grow-lb-a300','large-subject-throughput','plain'),('grow-lb-alnum36','large-subject-throughput','plain'),('layered-k4','large-subject-throughput','plain'),('grow-lb-a300','short-subject-search','plain'),('grow-lb-alnum36','short-subject-search','plain'),('grow-nlb-x300','short-subject-search','plain')]:
    top,bot=persub(k)
    print('\nper-subject (moved-twin ns; moved, twin; in0.1?)',k[0],REG[k[1]])
    for d,s,a,t,c in top: print(f"  {s}\t{d:+.1f}\t{a:.1f}\t{t:.1f}\t{'0.1' if c else 'NEW'}")
    for d,s,a,t,c in bot: print(f"  (most-faster) {s}\t{d:+.1f}\t{a:.1f}\t{t:.1f}\t{'0.1' if c else 'NEW'}")
