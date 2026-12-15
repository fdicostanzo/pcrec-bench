"""b159read part 1: the FLIP verdict at 9d90cb691. moved = plain default `pcrec-auto`, twin = `pcrec-auto-nolookdfa` (-fno-long-lookaround-dfa), same window.
lookflip has two twin records (visits 1 and 2 of the A B C C B A interleave) and ONE moved record: primary twin = the visit NEAREST the moved record (visit 2), visit 1 beside it.
Verdict: common.verdict (checkers.md row 2, floor x1.044) + disjoint. Writes flip_cells.tsv. Reads records directly (no store load)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P='pcrec_9d90cb691_auto-caps-simdna'
SETS=[('lookflip@0.2',P,P+'_nolonglookarounddfa',['T0110','T0239']),
      ('syntax@0.2',P,P+'_nolonglookarounddfa',[None]),
      ('utf8@0.1',P+'_utf8',P+'_nolonglookarounddfa-utf8',[None])]
NAMED={('grow-nlb-x300','short'),('lka-pos','large'),('lka-verb','large'),('lka-nonatomic','match'),('grow-lb-alnum36','short'),('lkb-pos','large'),('lkb-pos','match'),('asr-lb-fixed','large')}
O127={('grow-nlb-x300','short'):2.528,('lka-pos','large'):1.177,('lka-nonatomic','match'):1.507,('grow-lb-alnum36','short'):1.130,
      ('lka-verb','large'):1.164,('lkb-pos','large'):1.151,('lkb-pos','match'):1.280,('asr-lb-fixed','large'):4.116,
      ('grow-lb-alnum36','large'):1.034,('lka-neg','match'):1.030}
META=('engine','engine_sel','dfa_scan','dfa_start','dfa_prefilter','program_sha256_v3','emit_bytes')
def pick(sv,t,tag):
    fs=rec(sv,t)
    if tag is None: assert len(fs)==1,(sv,t,fs); return fs[0]
    ts={'T0110':'20261215T011020Z','T0239':'20261215T023927Z'}[tag]
    return [f for f in fs if ts in f][0]
rows=[]; meta={}
for sv,mt,tt,tags in SETS:
    setM,cM,compM=set_cells(pick(sv,mt,None))
    meta[(sv,'moved')]=(setM['record_id'],setM['status'],setM['trial_agreement']['verdict'],setM['environment']['load']['verdict'],setM['environment']['load']['before']['load1'],setM['environment']['load']['after']['load1'],setM['environment']['load']['before']['sampled_at'])
    tw=[]
    for tag in tags:
        s,c,comp=set_cells(pick(sv,tt,tag)); tw.append((s,c,comp))
        meta[(sv,'twin'+str(len(tw)))]=(s['record_id'],s['status'],s['trial_agreement']['verdict'],s['environment']['load']['verdict'],s['environment']['load']['before']['load1'],s['environment']['load']['after']['load1'],s['environment']['load']['before']['sampled_at'])
    s2,cT,compT=tw[-1]
    for k in sorted(cM):
        pat,reg,form=k
        if k not in cT: continue
        M=stat(cM[k]); T=stat(cT[k])
        if M is None or T is None: continue
        T1=stat(tw[0][1].get(k)) if len(tw)>1 else None
        cm=lambda comp,key:comp.get((pat,form),{}).get('engine_metadata',{}).get(key)
        moved=cm(compM,'program_sha256_v3')!=cm(compT,'program_sha256_v3')
        r=M[0]/T[0]; v=verdict(M,T)
        r1=v1=None
        if T1: r1=M[0]/T1[0]; v1=verdict(M,T1)
        rg=REG[reg]
        rows.append(dict(set=sv.split('@')[0],pat=pat,reg=rg,form=form,moved=moved,M=M,T=T,r=r,v=v,disj=disjoint_slower(M,T),
            fast=(M[0]<T[0]-T[1] and M[3]<T[2]),r1=r1,v1=v1,named=(pat,rg) in NAMED,o127=O127.get((pat,rg)),
            Tst='/'.join(str(cm(compT,x)) for x in ('engine','dfa_scan','dfa_start','dfa_prefilter')),
            Mst='/'.join(str(cm(compM,x)) for x in ('engine','dfa_scan','dfa_start','dfa_prefilter')),
            eT=cm(compT,'emit_bytes'),eM=cm(compM,'emit_bytes')))
import pickle; pickle.dump((rows,meta),open('/var/tmp/pcrecbench/b159read/flip.pkl','wb'))
hdr='set\tpattern\tregime\tform\tprogram_moved\tmoved_med\tmoved_iqr\tmoved_min\tmoved_max\ttwin_med\ttwin_iqr\ttwin_min\ttwin_max\tratio\trow2_verdict\tdisjoint_slower\tfaster\tratio_vs_twin_visit1\tverdict_vs_visit1\tspec_named\tO127_ratio\ttwin_stamps(engine/scan/start/prefilter)\tmoved_stamps\temit_twin\temit_moved'
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'flip_cells.tsv'),'w') as f:
    print(hdr,file=f)
    for x in rows:
        f.write('\t'.join(str(y) for y in (x['set'],x['pat'],x['reg'],x['form'],int(x['moved']),f"{x['M'][0]:.1f}",f"{x['M'][1]:.2f}",f"{x['M'][2]:.1f}",f"{x['M'][3]:.1f}",f"{x['T'][0]:.1f}",f"{x['T'][1]:.2f}",f"{x['T'][2]:.1f}",f"{x['T'][3]:.1f}",f"{x['r']:.3f}",x['v'],int(x['disj']),int(x['fast']),'' if x['r1'] is None else f"{x['r1']:.3f}",x['v1'] or '',int(x['named']),'' if x['o127'] is None else x['o127'],x['Tst'],x['Mst'],x['eT'],x['eM']))+'\n')
for k,v in sorted(meta.items()): print(k,v)
mv=[x for x in rows if x['moved']]; nm=[x for x in rows if not x['moved']]
print('cells',len(rows),'program-moved',len(mv),'same-program',len(nm))
import collections
print('moved by set',collections.Counter(x['set'] for x in mv),'patterns',{s:len({x['pat'] for x in mv if x['set']==s}) for s in ('lookflip','syntax','utf8')})
print('moved verdicts',collections.Counter(x['v'] for x in mv),'faster',sum(x['fast'] for x in mv),'disjoint-slower',sum(x['disj'] for x in mv))
