import pickle, collections
res=pickle.load(open('/var/tmp/pcrecbench/b154read/quick.pkl','rb'))
c=collections.Counter(); ta=collections.Counter(); lt=collections.Counter(); l1=[]
seen=set()
for k,v in res.items():
    for r in v:
        if r['rid'] in seen: continue
        seen.add(r['rid']); c[r['status']]+=1; ta[r['ta']]+=1; lt[r['ltv']]+=1; l1+= [r['l0'],r['l1']]
print(len(seen),c,ta,lt,min(l1),max(l1))
