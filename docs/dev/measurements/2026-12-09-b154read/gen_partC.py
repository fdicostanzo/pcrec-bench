import pickle, statistics, collections
rows=pickle.load(open('/var/tmp/pcrecbench/b154read/partC_rows.pkl','rb'))
res=pickle.load(open('/var/tmp/pcrecbench/b154read/xpin.pkl','rb'))
def q(v,p):
    v=sorted(v); return v[min(len(v)-1,int(round(p*(len(v)-1))))]
RG={'short-subject-search':'short','large-subject-throughput':'large','match-compliance':'match'}
# 4.2 null table
L=['| group (new = 6a59f8296 record) | baseline record | cells compared | program-identical | per regime: identical n, median ratio, p95 \\|d\\|, max \\|d\\| | program-changed | beyond (disjoint and >5 %): faster / slower |','|---|---|---|---|---|---|---|']
for g,r in res.items():
    rs=[x for x in rows if x['grp']==g]
    idn=[x for x in rs if x['ident']=='identical']
    parts=[]
    for reg in ('short-subject-search','large-subject-throughput','match-compliance'):
        a=[x for x in idn if x['regime']==reg]
        if a:
            d=[abs(x['d']-1) for x in a]
            parts.append(f"{RG[reg]} n={len(a)} x{statistics.median([x['d'] for x in a]):.4f} p95 {100*q(d,0.95):.1f}% max {100*max(d):.1f}%")
    bf=sum(1 for x in rs if x['beyond'] and x['d']<1); bs=sum(1 for x in rs if x['beyond'] and x['d']>1)
    L.append(f"| {g[0]} x {g[1]} | `{r['old'].split('__')[1]}` {r['old'][-16:]} | {len(rs)} | {len(idn)} | {'; '.join(parts)} | {len(rs)-len(idn)} | {bf} / {bs} |")
open('/home/pcrec/projects/pcrec-bench/worktrees/b154read/docs/dev/measurements/2026-12-09-b154read/partC_null_table.md','w').write('\n'.join(L)+'\n')
print('\n'.join(L))
