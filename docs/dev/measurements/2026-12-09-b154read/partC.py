import pickle, csv, collections, statistics
M='/home/pcrec/projects/pcrec-bench/docs/dev/measurements/'
res=pickle.load(open('/var/tmp/pcrecbench/b154read/xpin.pkl','rb'))
def load(fn,cfgcol,keycols=('set','pattern_id',None,'form')):
    d={}
    for r in csv.DictReader((l for l in open(M+fn) if not l.startswith('#')),delimiter='\t'):
        d[(r['set'],r['pattern_id'],r[cfgcol],r['form'])]=r
    return d
C47=load('2026-10-27-b147prep-census.tsv','config'); C49=load('2026-10-30-b149prep-census.tsv','config'); C52=load('2026-11-23-b152prep-census.tsv','config')
chains={'b147 9ae->614d':C47,'b149 614d->cb32':C49,'b152 cb32->d6c5':C52}
def chain_attr(sb,p,cfg,form,which):
    out=[]
    for n,c in chains.items():
        if n not in which: continue
        r=c.get((sb if sb!='email-specimen' else 'email',p,cfg,form))
        if r and r['v3']!='identical': out.append(f"{n}:{r['v3']}:{r['attribution']}")
    return out
WHICH={('capability','pcrec-nocaps'):['b152 cb32->d6c5'],('utf8','pcrec-auto-utf8'):list(chains),('unusual','pcrec-auto'):['b152 cb32->d6c5']}
BAND=0.05
rows=[]
for k,r in res.items():
    sb,sig=k
    cfg='nocaps' if 'nocaps' in sig else 'caps'
    for c in r['cells']:
        if not (c['old'] and c['new']): continue
        ol,oh=c['old_rng']; nl,nh=c['new_rng']
        v='faster' if nh<ol else ('slower' if nl>oh else 'within')
        c['d']=c['new']/c['old']; c['v']=v
        c['lo']=nl/oh; c['hi']=nh/ol
        c['beyond']=(v!='within' and abs(c['d']-1)>BAND)
        cf='whole' if c['form'].startswith('whole') else c['form']
        c['chain']=chain_attr(sb,c['pattern'],cfg,cf,WHICH.get(k,[])) if c['ident']!='identical' else []
        c['grp']=k; rows.append(c)
pickle.dump(rows,open('/var/tmp/pcrecbench/b154read/partC_rows.pkl','wb'))
with open(D:='/home/pcrec/projects/pcrec-bench/worktrees/b154read/docs/dev/measurements/2026-12-09-b154read/partC_cells.tsv','w') as f:
    w=csv.writer(f,delimiter='\t')
    w.writerow('set sig pattern regime form ncommon old_ns new_ns ratio lo hi verdict beyond ident census_d6c5_to_6a59 census_attr chain_attr stamps old_rid new_rid'.split())
    for c in rows:
        w.writerow([c['sb'],c['grp'][1],c['pattern'],c['regime'],c['form'],c['ncommon'],round(c['old'],2),round(c['new'],2),round(c['d'],4),round(c['lo'],4),round(c['hi'],4),c['v'],c['beyond'],c['ident'],c['cen'],c['cen_attr'],';'.join(c['chain']),str(c['stamps']),c['old_rid'],c['new_rid']])
print(len(rows))
