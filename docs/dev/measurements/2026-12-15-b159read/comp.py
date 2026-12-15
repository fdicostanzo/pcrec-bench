"""b159read part 4: same-window competitors against the MOVED arm (plain default pcrec-auto @9d90cb691) and, beside it, the TWIN (visit 2 for lookflip) :
lookflip@0.2 x {pcre2-jit, pcre2-interp, re2, vectorscan block-som, rust}; syntax@0.2 x pcre2-jit; utf8@0.1 x pcre2-utf-jit.
Per (pattern, regime, form): subjects common by id AND sha256, identical pattern text, set-grain reduction (pcrecbench.reduce); ratio = pcrec/engine (>1: pcrec SLOWER);
LOSS = min(pcrec trial sums)/max(engine sums) > 1 (whole interval above 1), WIN = max/min < 1. Writes comp_cells.tsv."""
import sys, os, collections
sys.path.insert(0,'/home/pcrec/projects/pcrec-bench')
from pcrecbench import reduce as R
S='/home/pcrec/projects/pcrec-bench/store/records/'
P9='pcrec_9d90cb691_auto-caps-simdna'
def load(sv,d,ts):
    import glob
    f=glob.glob(f'{S}{sv}/{d}/*{ts}.jsonl'); assert len(f)==1,(sv,d,ts,f); setup,rows=R.read_record(f[0])
    sha={s['subject_id']:s['sha256'] for s in setup['subjects']}
    txt={p['pattern_id']:(p.get('canonical_text') or p.get('text') or p.get('pattern')) for p in setup['patterns']}
    cm=collections.defaultdict(dict)
    for r in R.set_grain_rows(rows):
        if r.get('kind')=='match': cm[(r['pattern_id'],r['regime'],r.get('form','plain'))].setdefault(r['subject_id'],[]).append(r)
    return setup,sha,txt,cm
JOBS=[('lookflip@0.2',{'moved':(P9,'20261215T030234Z'),'twin':(P9+'_nolonglookarounddfa','20261215T023927Z')},
        {'pcre2-jit':('libpcre2_10.46_jit-caps-simdna','20261215T055714Z'),'pcre2-interp':('libpcre2_10.46_interp-caps-simdna','20261215T060643Z'),
         're2':('re2_11.0.0_default-caps-simdna','20261215T062147Z'),'vs-som':('vectorscan_5.4.11_block-som-nocaps-simd','20261215T062411Z'),'rust':('rust_1.13.1_default-caps-simdna','20261215T062546Z')}),
      ('syntax@0.2',{'moved':(P9,'20261215T040137Z'),'twin':(P9+'_nolonglookarounddfa','20261215T031836Z')},{'pcre2-jit':('libpcre2_10.46_jit-caps-simdna','20261215T062758Z')}),
      ('utf8@0.1',{'moved':(P9+'_utf8','20261215T044512Z'),'twin':(P9+'_nolonglookarounddfa-utf8','20261215T052152Z')},{'pcre2-utf-jit':('libpcre2_10.46_jit-caps-simdna_utf8','20261215T070958Z')})]
hdr='set\tpattern\tregime\tform\tarm\tengine\tstatus\tratio\tlo\thi\tn_common\tn_pcrec\tpcrec_ns\tengine_ns'
out=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'comp_cells.tsv'),'w'); out.write(hdr+'\n')
RES=collections.defaultdict(list)
for sv,pc,eng in JOBS:
    P={a:load(sv,*v) for a,v in pc.items()}
    for e,v in eng.items():
        s,sha,txt,cm=load(sv,*v)
        print(sv,e,s['record_id'],s['status'],'captures',s['testee'].get('captures'),'grain',s['testee'].get('grain','full'),s['environment']['load']['verdict'],file=sys.stderr)
        for arm,(ps,psha,ptxt,pcm) in P.items():
            for key,psubs in sorted(pcm.items()):
                p,reg,form=key
                if key not in cm or txt.get(p)!=ptxt.get(p): st=('absent',None)
                else:
                    subs=cm[key]; common=[x for x in psubs if x in subs and sha.get(x)==psha.get(x)]
                    if len(common)<max(1,len(psubs)//2): st=('few-common',None)
                    else:
                        a=R.reduce_set_cell({x:psubs[x] for x in common}); b=R.reduce_set_cell({x:subs[x] for x in common})
                        if a.median_ns is None: st=('PCREC-FAIL',None)
                        elif b.median_ns is None: st=('wrong' if b.n_wrong else 'gave-up/failed',None)
                        else:
                            r=a.median_ns/b.median_ns; lo=min(a.sums)/max(b.sums); hi=max(a.sums)/min(b.sums)
                            st=('ok',(r,lo,hi,len(common),len(psubs),a.median_ns,b.median_ns))
                if st[1]:
                    r,lo,hi,nc,npp,an,bn=st[1]; res='LOSS' if lo>1 else ('WIN' if hi<1 else 'overlap')
                    out.write(f"{sv}\t{p}\t{reg}\t{form}\t{arm}\t{e}\tok:{res}\t{r:.3f}\t{lo:.3f}\t{hi:.3f}\t{nc}\t{npp}\t{an:.1f}\t{bn:.1f}\n"); RES[(sv,arm,e)].append((p,reg,form,res,r,lo,hi))
                else:
                    out.write(f"{sv}\t{p}\t{reg}\t{form}\t{arm}\t{e}\t{st[0]}\t\t\t\t\t\t\t\n"); RES[(sv,arm,e)].append((p,reg,form,st[0],None,None,None))
for (sv,arm,e),L in sorted(RES.items()):
    c=collections.Counter(x[3] for x in L)
    print(f"\n{sv} {arm} vs {e}: {dict(c)}")
    if arm=='moved':
        for x in sorted([x for x in L if x[3]=='LOSS'],key=lambda x:-x[4]): print(f"   LOSS {x[0]} {x[1][:5]} x{x[4]:.3f} [{x[5]:.3f},{x[6]:.3f}]")
