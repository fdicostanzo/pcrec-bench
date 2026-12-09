import pickle
out=pickle.load(open('/var/tmp/pcrecbench/b154read/partB.pkl','rb'))
def verdict(o):
    if o['old'] is None or o['new'] is None: return 'n/a'
    olo,ohi=o['old_rng']; nlo,nhi=o['new_rng']
    if nhi<olo: return 'better'
    if nlo>ohi: return 'worse'
    return 'same'
for basis in ('same','any'):
  print('=====',basis)
  for o in out:
    if o['basis']!=basis: continue
    r=o['new']/o['old'] if o['old'] and o['new'] else float('nan')
    lo=o['new_rng'][0]/o['old_rng'][1] if o['old'] and o['new'] else float('nan')
    hi=o['new_rng'][1]/o['old_rng'][0] if o['old'] and o['new'] else float('nan')
    print(f"{o['sb']}{o['tag']} {o['pattern']:34s} {o['regime'][:5]} {o['form'][:5]} {o['old_pin']}@{o['old_ver']}/{o['old_machine'][:5]} n{o['ncommon']}/{o['n_new']} x{r:.3f} [{lo:.3f},{hi:.3f}] {verdict(o)} scan {o['old_scan']}->{o['new_scan']} {o['new_engine']} {'same-prog' if o['old_prog']==o['new_prog'] else 'chg'}")
