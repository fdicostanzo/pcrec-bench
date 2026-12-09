import pickle, statistics
res=pickle.load(open('/var/tmp/pcrecbench/b154read/xpin.pkl','rb'))
def disj(c):
    ol,oh=c['old_rng']; nl,nh=c['new_rng']
    return 'faster' if nh<ol else ('slower' if nl>oh else 'within')
BAND=0.05
allm=[]
for k,r in res.items():
    cs=[c for c in r['cells'] if c['old'] and c['new']]
    n_id=sum(1 for c in cs if c['ident']=='identical')
    mv=[];
    for c in cs:
        d=c['new']/c['old']-1; v=disj(c)
        c['d']=d; c['v']=v
        if v!='within' and abs(d)>BAND: mv.append(c)
    mvid=[c for c in mv if c['ident']=='identical']
    print('=====',k,'cells',len(cs),'identical',n_id,'non-identical',len(cs)-n_id,'beyond(disjoint & >5%)',len(mv),'of which identical-program',len(mvid))
    for c in sorted(mv,key=lambda c:c['d']):
        print(f"  {c['pattern']:36s} {c['regime'][:5]} {c['form'][:5]} x{c['new']/c['old']:.3f} [{c['new_rng'][0]/c['old_rng'][1]:.3f},{c['new_rng'][1]/c['old_rng'][0]:.3f}] n{c['ncommon']} {c['ident']} cen={c['cen']}:{c['cen_attr']} {c['stamps']}")
    nonid=[c for c in cs if c['ident']!='identical' and c not in mv]
    for c in nonid:
        print(f"  [non-id, not beyond] {c['pattern']:30s} {c['regime'][:5]} {c['form'][:5]} x{c['new']/c['old']:.3f} {c['v']} {c['ident']} cen={c['cen']}:{c['cen_attr']}")
    for c in cs:
        if c['cen']=='yes' and c['ident']=='identical': print('  [census changed, record identical]',c['pattern'],c['regime'][:5],c['form'][:5],c['cen_attr'])
