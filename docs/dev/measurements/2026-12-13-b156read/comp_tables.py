import pickle, math, collections
out=pickle.load(open('/var/tmp/pcrecbench/b156read/comp.pkl','rb'))
ENG=['pcre2-jit','re2','rust','vs-som']
tsv=['pattern\tregime\tform\t'+'\t'.join(f'{e}_ratio\t{e}_lo\t{e}_hi\t{e}_status' for e in ENG)]
summ={e:collections.Counter() for e in ENG}; geo={e:[] for e in ENG}
loss=[]; 
for row in out:
    p,reg,form=row['key']; cells=[]
    for e in ENG:
        st,v=row[e]
        if st!='ok': cells+=['','','',st]; summ[e][st]+=1; continue
        r,lo,hi,nc,n,pn,en=v
        cls='LOSS' if lo>1 else ('win' if hi<1 else 'tie')
        summ[e][cls]+=1; geo[e].append(r)
        cells+=[f'{r:.4f}',f'{lo:.4f}',f'{hi:.4f}',cls]
        if cls=='LOSS': loss.append((e,p,reg[:5],form[:5],r,lo,hi,nc,n,pn,en))
    tsv.append('\t'.join([p,reg,form]+cells))
open('/home/pcrec/projects/pcrec-bench/worktrees/b156read/docs/dev/measurements/2026-12-13-b156read/comp_cells.tsv','w').write('\n'.join(tsv)+'\n')
print('ratio = pcrec/engine; LOSS = interval [min/max,max/min] entirely > 1; win = entirely < 1')
for e in ENG:
    g=math.exp(sum(map(math.log,geo[e]))/len(geo[e])) if geo[e] else float('nan')
    print(e,dict(summ[e]),'geomean ratio over ok cells x%.3f'%g, 'n_ok',len(geo[e]))
print()
for e in ENG:
    print('##',e)
    for l in sorted([x for x in loss if x[0]==e],key=lambda x:-x[4]):
        print(f"  {l[1]:42} {l[2]:5} {l[3]:5} x{l[4]:.3f} [{l[5]:.3f},{l[6]:.3f}] subj {l[7]}/{l[8]} pcrec {l[9]:,.1f} vs {l[10]:,.1f}")
