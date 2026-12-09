import pickle
res=pickle.load(open('/var/tmp/pcrecbench/b154read/quick.pkl','rb'))
ROWN={('syntax','lka-neg'):1,('syntax','lka-pos'):2,('syntax','lka-nonatomic'):3,('syntax','lkb-neg'):4,('utf8','asr-lb-varwidth'):5,('utf8','asr-lb-neg'):6}
RG={'short-subject-search':'search_short','large-subject-throughput':'throughput','match-compliance':'match'}
L=['| row | pattern | regime | pass | LEVER median / IQR (status) | TWIN median / IQR (status) | lever/twin | verdict | lever -> twin engine/scan |','|---|---|---|---|---|---|---|---|---|']
tally={}
cellv={}
for k in sorted(res,key=lambda k:(ROWN[(k[0],k[1])],k[2])):
    L_=sorted([r for r in res[k] if r['lever']],key=lambda r:r['ts']); T_=sorted([r for r in res[k] if not r['lever']],key=lambda r:r['ts'])
    vs=[]
    for i,(l,t) in enumerate(zip(L_,T_),1):
        v='SLOWER' if l['med']>t['med']+t['iqr'] else ('FASTER' if l['med']<t['med']-t['iqr'] else 'NOT SLOWER')
        vs.append(v)
        L.append(f"| {ROWN[(k[0],k[1])]} | {k[0]} {k[1]} | {RG[k[2]]} | {i} | {l['med']:,.1f} / {l['iqr']:,.1f} ({l['status'].replace('inconclusive-load','inc-load')}) | {t['med']:,.1f} / {t['iqr']:,.1f} ({t['status'].replace('inconclusive-load','inc-load')}) | x{l['med']/t['med']:.3f} | **{v}** | {l['eng']}/{l['scan']} -> {t['eng']}/{t['scan']} |")
    cellv[(k[0],k[1],RG[k[2]])]=vs
    for v in vs: tally[v]=tally.get(v,0)+1
open('/home/pcrec/projects/pcrec-bench/worktrees/b154read/docs/dev/measurements/2026-12-09-b154read/partA_quick_table.md','w').write('\n'.join(L)+'\n')
print(tally); 
for k,v in cellv.items(): print(k,v)
