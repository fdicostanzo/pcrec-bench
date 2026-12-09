from common import *
import glob, pickle, collections, os
res=collections.defaultdict(list)
for f in sorted(glob.glob(SCR+'/*/*/*.jsonl')):
    setup,cells,comp=set_cells(f)
    tid=setup['testee']['testee_id']; sb=setup['subbench']['id']
    lever='harness-product' in tid
    e=setup['environment']['load']
    for (p,reg,form),c in cells.items():
        meng=(comp.get((p,form)) or {}).get('engine_metadata',{})
        res[(sb,p,reg,form)].append(dict(ts=setup['run']['timestamp'],lever=lever,tid=tid,rid=setup['record_id'],status=setup['status'],
          med=c.median_ns,iqr=iqr(c.sums) if c.sums else None,mn=c.min_ns,mx=c.max_ns,sums=c.sums,n=c.n_subjects,fail=c.failing_subjects,
          ltv=e['verdict'],l0=e['before']['load1'],l1=e['after']['load1'],ta=setup['trial_agreement']['verdict'],
          prog=meng.get('program_sha256','')[:8],eng=meng.get('engine'),scan=meng.get('dfa_scan'),sel=meng.get('engine_sel')))
pickle.dump(dict(res),open('/var/tmp/pcrecbench/b154read/quick.pkl','wb'))
for k in sorted(res):
    L=sorted([r for r in res[k] if r['lever']],key=lambda r:r['ts']); T=sorted([r for r in res[k] if not r['lever']],key=lambda r:r['ts'])
    print(k, len(L),len(T))
    for i,(l,t) in enumerate(zip(L,T),1):
        sl=l['med']; st=t['med']
        print(f"   pass{i}: lever {l['med']:.1f} iqr {l['iqr']:.1f} [{l['status'][:12]} L{l['l0']}/{l['l1']}] {l['eng']}/{l['scan']}/{l['prog']} | twin {t['med']:.1f} iqr {t['iqr']:.1f} [{t['status'][:12]}] {t['eng']}/{t['scan']}/{t['prog']} | ratio {l['med']/t['med']:.3f} verdict {'SLOWER' if l['med']>t['med']+t['iqr'] else 'not slower'}")
