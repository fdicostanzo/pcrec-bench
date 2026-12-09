import pickle, statistics, collections, math
res=pickle.load(open('/var/tmp/pcrecbench/b154read/xpin.pkl','rb'))
def disj(c):
    if c['old'] is None or c['new'] is None: return None
    ol,oh=c['old_rng']; nl,nh=c['new_rng']
    return 'faster' if nh<ol else ('slower' if nl>oh else 'within')
def q(v,p):
    v=sorted(v); 
    if not v: return None
    return v[min(len(v)-1,int(round(p*(len(v)-1))))]
for k,r in res.items():
    cs=r['cells']
    print('=====',k,r['old'][-30:],'->',r['new'][-30:],'ncells',len(cs))
    for grp in ('short-subject-search','large-subject-throughput','match-compliance'):
        ident=[c for c in cs if c['regime']==grp and c['ident']=='identical' and c['old'] and c['new']]
        chg=[c for c in cs if c['regime']==grp and c['ident']!='identical' and c['old'] and c['new']]
        if not (ident or chg): continue
        dl=[abs(c['new']/c['old']-1) for c in ident]; sg=[c['new']/c['old'] for c in ident]
        print(f" {grp[:6]}: identical n={len(ident)} median ratio {statistics.median(sg) if sg else None} p95|d| {q(dl,0.95)} max|d| {max(dl) if dl else None}; non-identical n={len(chg)} (unknown/changed)")
