import pickle,collections,statistics
rows,_=pickle.load(open('/var/tmp/pcrecbench/b156read/partA.pkl','rb'))
for sv in ('lookflip','syntax','utf8'):
    for arm in ('lever','norev'):
        rs=[r for r in rows if r['set'].startswith(sv) and r['arm']==arm]
        if not rs: continue
        idn=[r for r in rs if not r['moved']]; mv=[r for r in rs if r['moved']]
        d=sorted(abs(r['ratio']-1) for r in idn)
        print(sv,arm,'cells',len(rs),'same-program',len(idn),'moved',len(mv),
          'null median ratio %.4f p95|d| %.4f max %.4f'%(statistics.median(r['ratio'] for r in idn),d[int(.95*(len(d)-1))],d[-1]) if idn else '',
          'moved verdicts',dict(collections.Counter(r['verdict'] for r in mv)),'identical-program RED',sum(1 for r in idn if r['verdict']=='RED'))
