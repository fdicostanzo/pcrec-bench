import pickle, collections, os
rows,recs=pickle.load(open('/var/tmp/pcrecbench/b156read/partA.pkl','rb'))
H=os.path.dirname(os.path.abspath(__file__))
f=lambda x:f'{x:,.1f}'
def cell(r): 
    M,T=r['M'],r['T']
    return (f"{f(T[0])} / {f(T[1])} [{f(T[2])}, {f(T[3])}]", f"{f(M[0])} / {f(M[1])} [{f(M[2])}, {f(M[3])}]")
# 12-09 quick passes (ledger 2026-12-09-b154-6a59f8296.md 2.2): larger and smaller pass ratios
Q={('lka-neg','match'):(1.064,1.067),('lka-pos','large'):(1.180,1.145),('lka-pos','match'):(1.231,1.362),('lka-nonatomic','match'):(1.565,1.527),
   ('lkb-neg','large'):(1.421,1.425),('asr-lb-varwidth','large'):(21.890,21.820),('asr-lb-neg','large'):(1.438,1.416),
   ('lka-neg','large'):(0.896,0.923),('lka-neg','short'):(0.691,0.674),('lka-pos','short'):(0.946,0.949),('lka-nonatomic','large'):(0.539,0.533),
   ('lka-nonatomic','short'):(0.677,0.678),('lkb-neg','match'):(0.736,0.759),('lkb-neg','short'):(0.734,0.733),
   ('asr-lb-varwidth','short'):(0.539,0.537),('asr-lb-neg','short'):(0.600,0.594)}
def old(r):
    if r['r_old'] is not None: return f"x{r['r_old']:.3f}"
    q=Q.get((r['pat'],r['reg']))
    return f"x{q[0]:.3f} / x{q[1]:.3f} (2 quick passes)" if q else '-'
def oldmax(r):
    if r['r_old'] is not None: return r['r_old']
    q=Q.get((r['pat'],r['reg'])); return max(q) if q else None
H1="| set | arm | pattern | regime | TWIN median / IQR [min, max] | MOVED median / IQR [min, max] | moved/twin | disjoint | verdict (row 2, floor x1.044) | 12-09 ratio | route twin -> moved |\n|---|---|---|---|---|---|---|---|---|---|---|"
def line(r):
    t,m=cell(r)
    return f"| {r['set'].split('@')[0]} | {r['arm']} | {r['pat']} | {r['reg']} | {t} | {m} | x{r['ratio']:.3f} | {'yes' if r['disj'] else 'no'} | **{r['verdict']}**{'' if r['moved'] else ' (same program: control)'} | {old(r)} | {r['route_tw']} -> {r['route_mv']} |"
out=[]
def sec(title,sel,key=lambda r:(r['pat'],r['reg'])):
    rs=sorted([r for r in rows if sel(r)],key=key)
    out.append(f"\n### {title}\n"); out.append(H1)
    for r in rs: out.append(line(r))
    c=collections.Counter(r['verdict'] for r in rs); d=sum(1 for r in rs if r['disj'])
    out.append(f"\ncount: {dict(c)} of {len(rs)}; disjoint-slower (I-185 reading): {d}")
    return rs
SIX=['lka-neg','lka-pos','lka-nonatomic','lkb-neg','asr-lb-neg','asr-lb-varwidth']
O123=[('lookflip','lever','reach-dense','short'),('lookflip','lever','reach-dense','large'),('lookflip','lever','grow-nlb-x300','short'),('lookflip','lever','grow-nlb-x300','large'),
 ('lookflip','lever','grow-lb-a300','short'),('lookflip','lever','grow-lb-alnum36','large'),('lookflip','lever','grow-lb-alnum36','short'),('lookflip','lever','grow-lb-ab64','large'),
 ('lookflip','norev','end-lb-c-z','large'),('syntax','lever','lka-neg','match'),('syntax','lever','lka-pos','large'),('syntax','lever','lka-pos','match'),('syntax','lever','lka-nonatomic','match'),
 ('syntax','lever','lkb-neg','large'),('utf8','lever','asr-lb-neg','large'),('utf8','lever','asr-lb-varwidth','large')]
by={(r['set'].split('@')[0],r['arm'],r['pat'],r['reg']):r for r in rows}
out.append("### (a) O-123's 16 SLOWER cells: 12-09 beside tonight\n")
out.append("| # | cell | 12-09 ratio | TONIGHT twin med/IQR [min,max] | TONIGHT moved med/IQR [min,max] | tonight ratio | ratio of ratios (tonight / 12-09; larger quick pass) | disjoint | verdict | 12-09 re-read under floor | outcome class |\n|---|---|---|---|---|---|---|---|---|---|---|")
for i,k in enumerate(O123,1):
    r=by[k]; t,m=cell(r); o=oldmax(r); rr=r['ratio']/o
    b154_slower = o>1.044   # reading (b): floor applied (IQR condition satisfied by every listed cell except alnum36 short which is x1.011)
    if r['verdict']=='SLOWER': oc='(i) NAMED' if b154_slower and rr<=1.044 else ('(ii)/(iii) REGRESSION' if not b154_slower or rr>1.044 else '?')
    elif r['verdict']=='slower<floor': oc='not SLOWER (<= floor)'
    else: oc='(v) not named' if b154_slower else 'not SLOWER'
    out.append(f"| {i} | {k[0]} {k[1]} {k[2]} {k[3]} | {old(r)} | {t} | {m} | x{r['ratio']:.3f} | x{rr:.3f} | {'yes' if r['disj'] else 'no'} | **{r['verdict']}** | {'SLOWER' if b154_slower else 'not slower (x%.3f)'%o} | {oc} |")
sec("(b) the six D195 mover patterns, every regime (syntax lka-neg/lka-pos/lka-nonatomic/lkb-neg x short/large/match; utf8 asr-lb-neg/asr-lb-varwidth x short/large)",lambda r:r['pat'] in SIX and r['arm']=='lever',key=lambda r:(SIX.index(r['pat']),r['reg']))
sec("(c) lookflip, lever vs default: rev-end movers (items 2), reach-dense R=64 (3), growers (4), layered k=4 (5), floor control",lambda r:r['set'].startswith('lookflip') and r['arm']=='lever')
sec("(c2) lookflip, lever + -fno-rev-end vs default (the eight end-* patterns)",lambda r:r['set'].startswith('lookflip') and r['arm']=='norev')
rest=[r for r in rows if r['set'][0] in 'su' and r['pat'] not in SIX]
mv=[r for r in rest if r['moved']]
out.append("\n### (d) every OTHER moved syntax/utf8 lever cell (program differs from the twin; outside the acceptance's six named patterns)\n"); out.append(H1)
for r in sorted(mv,key=lambda r:(r['set'],r['pat'],r['reg'])): out.append(line(r))
idn=[r for r in rest if not r['moved']]
import statistics
d=sorted(abs(r['ratio']-1) for r in idn)
out.append(f"\nSame-program syntax/utf8 lever-vs-default cells (the cross-RECORD null: lever and twin ran in different records, syntax lever `T073351Z` vs twin `T081747Z`): n={len(idn)}, median ratio x{statistics.median(r['ratio'] for r in idn):.4f}, p95 |d| {d[int(.95*(len(d)-1))]*100:.1f}%, max {d[-1]*100:.1f}%; cells over the floor x1.044: {[(r['set'][:3],r['pat'],r['reg'],round(r['ratio'],3)) for r in idn if r['ratio']>1.044]}")
open(os.path.join(H,'partA_tables.md'),'w').write('\n'.join(out)+'\n')
print('\n'.join(out))
