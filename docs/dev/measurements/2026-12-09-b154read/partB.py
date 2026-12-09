"""Part B: every $ / \\z / \\Z cell on the default arm: earliest pin -> 6a59f8296."""
from common import *
import csv, pickle, os, sys, collections
IDX='/home/pcrec/projects/pcrec-bench/store/index.tsv'
FACTS='/var/tmp/pcrecbench/b154facts/partb_patterns.tsv'
rows=list(csv.DictReader(open(IDX),delimiter='\t'))
def pcrec_auto(sb, utf8=False):
    suf='_auto-caps-simdna'+('_utf8' if utf8 else '')
    out=[r for r in rows if r['subbench']==sb and r['status']=='measured' and r['testee_id'].startswith('pcrec_') and r['testee_id'].endswith(suf)]
    return sorted(out,key=lambda r:r['timestamp'])
targets=collections.defaultdict(list)   # sb -> [pattern]
for r in csv.DictReader(open(FACTS),delimiter='\t'):
    sb=r['set@version'].split('@')[0]; targets[sb].append(r['pattern'])
# litrun named whole forms
named_whole={'litrun':['alt-foo-tails','lit-l2','lit-l4','wild-secrets-aws-access-key-id']}
for sb,l in named_whole.items():
    targets[sb]+= [p for p in l if p not in targets[sb]]
SUBJ_SPECIAL={'capability':['t-trim-match-60k','t-trim-nearmiss-16k']}
cache={}
def load(path, want):
    key=(path,tuple(sorted(want)))
    if key in cache: return cache[key]
    setup,rws=R.read_record(path)
    shas={s['subject_id']:s['sha256'] for s in setup['subjects']}
    pats={p['pattern_id'] for p in setup['patterns']}
    cm={}
    for r in rws:
        if r.get('kind')!='match' or r.get('pattern_id') not in want: continue
        cm.setdefault((r['pattern_id'],r['regime'],r.get('form','plain')),{}).setdefault(r['subject_id'],[]).append(r)
    comp={}
    for r in rws:
        if r.get('kind')=='compile' and r.get('pattern_id') in want:
            comp.setdefault((r['pattern_id'],r.get('form','plain')),r.get('engine_metadata') or {})
    cache.clear(); cache[key]=(setup,shas,pats,cm,comp)
    return cache[key]
def red(subs, ids):
    if not ids: return None
    c=R.reduce_set_cell({s:subs[s] for s in ids})
    return c
def rng(c): return (min(c.sums),max(c.sums)) if c and c.sums else None
out=[]
newrecs={}
for sb,pats in targets.items():
    utf8=(sb=='utf8')
    recs=pcrec_auto(sb,utf8)
    new=[r for r in recs if '6a59f8296' in r['testee_id']]
    old=[r for r in recs if '6a59f8296' not in r['testee_id']]
    want=set(pats)
    for nr in new:
        npath='/home/pcrec/projects/pcrec-bench/store/'+nr['path']
        nsetup,nshas,npats,ncm,ncomp=load(npath,want)
        ntag='close' if (sb=='sentinel' and nr['timestamp']>'2026-12-09T10') else ('open' if sb=='sentinel' else '')
        # candidate old records for each pattern: earliest any, earliest on ryzen7700x
        choice={}
        for p in pats:
            cands=[o for o in old if True]
            choice[p]={}
        # figure which old records carry which patterns (load each old record once, patterns-only)
        carry={}
        for o in old:
            s0=open('/home/pcrec/projects/pcrec-bench/store/'+o['path']).readline()
            ps={x['pattern_id'] for x in json.loads(s0)['patterns']}
            carry[o['path']]=ps
        for p in pats:
            ca=[o for o in old if p in carry[o['path']]]
            e_any=ca[0] if ca else None
            e_same=next((o for o in ca if o['machine_id']==nr['machine_id']),None)
            choice[p]=dict(any=e_any,same=e_same)
        # group per old record to load once
        need=collections.defaultdict(set)
        for p in pats:
            for k in ('any','same'):
                o=choice[p][k]
                if o: need[o['path']].add(p)
        oldred={}
        for path,ps in need.items():
            osetup,oshas,opats,ocm,ocomp=load('/home/pcrec/projects/pcrec-bench/store/'+path,ps)
            for p in ps:
                for (pp,reg,form),subs in ocm.items():
                    if pp!=p: continue
                    nsubs=ncm.get((pp,reg,form))
                    if not nsubs: continue
                    common=[s for s in nsubs if s in subs and nshas.get(s)==oshas.get(s)]
                    oc=red(subs,common); nc=red(nsubs,common)
                    oldred[(path,p,reg,form)]=(oc,nc,len(common),len(nsubs),len(subs),ocomp.get((p,form)) or {},osetup)
        for p in pats:
            for (pp,reg,form),nsubs in sorted(ncm.items()):
                if pp!=p: continue
                full=red(nsubs,list(nsubs))
                ne=ncomp.get((p,form)) or {}
                for k in ('any','same'):
                    o=choice[p][k]
                    if not o: continue
                    t=oldred.get((o['path'],p,reg,form))
                    if not t: continue
                    oc,nc,ncommon,nn,no,oe,osetup=t
                    out.append(dict(sb=sb,tag=ntag,pattern=p,regime=reg,form=form,basis=k,old_pin=o['testee_id'].split('_')[1],old_ver=o['version'],old_machine=o['machine_id'],old_ts=o['timestamp'],old_rid=osetup['record_id'],
                        new_rid=nsetup['record_id'],new_ver=nr['version'],ncommon=ncommon,n_new=nn,n_old=no,
                        old=(oc.median_ns if oc else None),old_rng=rng(oc),old_iqr=(iqr(oc.sums) if oc and oc.sums else None),old_fail=(oc.failing_subjects if oc else None),
                        new=(nc.median_ns if nc else None),new_rng=rng(nc),new_iqr=(iqr(nc.sums) if nc and nc.sums else None),new_fail=(nc.failing_subjects if nc else None),
                        new_full=(full.median_ns if full else None),
                        new_scan=ne.get('dfa_scan'),new_start=ne.get('dfa_start'),new_engine=ne.get('engine'),new_prog=str(ne.get('program_sha256'))[:8],old_scan=oe.get('dfa_scan'),old_engine=oe.get('engine'),old_prog=str(oe.get('program_sha256'))[:8], old_prog3=str(oe.get('program_sha256_v3'))[:8], new_prog3=str(ne.get('program_sha256_v3'))[:8]))
    # subject-grain special cells
pickle.dump(out,open('/var/tmp/pcrecbench/b154read/partB.pkl','wb'))
print(len(out))
