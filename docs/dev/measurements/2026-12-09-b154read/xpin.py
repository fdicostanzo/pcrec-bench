"""Part C: cross-pin cell comparison, same machine, common subjects only, joined to the b154prep census."""
from common import *
import csv, pickle, collections, sys, math
sys.path.insert(0,'/home/pcrec/projects/pcrec-bench')
from pcrecbench.identity import same_program
IDX=list(csv.DictReader(open('/home/pcrec/projects/pcrec-bench/store/index.tsv'),delimiter='\t'))
CEN='/home/pcrec/projects/pcrec-bench/docs/dev/measurements/2026-12-08-b154prep-census.tsv'
census={}
for r in csv.DictReader((l for l in open(CEN) if not l.startswith('#')),delimiter='\t'):
    census[(r['set'],r['pattern_id'],r['sig'],r['form'])]=r
def find(sb,tid_suffix,pin,machine='ryzen7700x',before=None,version=None):
    c=[r for r in IDX if r['subbench']==sb and r['machine_id']==machine and r['status']=='measured' and r['testee_id']=='pcrec_%s_%s'%(pin,tid_suffix) and (version is None or r['version']==version)]
    if before: c=[r for r in c if r['timestamp']<before]
    return sorted(c,key=lambda r:r['timestamp'])
def load_cells(path):
    setup,rws=R.read_record('/home/pcrec/projects/pcrec-bench/store/'+path)
    cm=R.cells_from_record(rws)
    comp={}
    for r in rws:
        if r.get('kind')=='compile': comp.setdefault((r['pattern_id'],r.get('form','plain')),r.get('engine_metadata') or {})
    shas={s['subject_id']:s['sha256'] for s in setup['subjects']}
    return setup,cm,comp,shas
def compare(sb,old_row,new_row,sig):
    osetup,ocm,ocomp,oshas=load_cells(old_row['path']); nsetup,ncm,ncomp,nshas=load_cells(new_row['path'])
    out=[]; new_only=[]
    for key,nsubs in ncm.items():
        p,reg,form=key
        if reg=='call-stream': continue
        osubs=ocm.get(key)
        if not osubs:
            nc0=R.reduce_set_cell(nsubs); ne0=ncomp.get((p,form)) or {}
            new_only.append(dict(sb=sb,pattern=p,regime=reg,form=form,new=nc0.median_ns,new_rng=(min(nc0.sums),max(nc0.sums)) if nc0.sums else None,eng=ne0.get('engine'),scan=ne0.get('dfa_scan'),sel=ne0.get('engine_sel'),emit=ne0.get('emit_bytes'),fail=nc0.failing_subjects))
            continue
        common=[s for s in nsubs if s in osubs and nshas.get(s)==oshas.get(s)]
        if not common: continue
        oc=R.reduce_set_cell({s:osubs[s] for s in common}); nc=R.reduce_set_cell({s:nsubs[s] for s in common})
        oe=ocomp.get((p,form)) or {}; ne=ncomp.get((p,form)) or {}
        ident=same_program(oe,ne) if oe and ne else ('unknown','none')
        cf='whole' if form.startswith('whole') else form
        cen=census.get((sb if sb!='email-specimen' else 'email',p,sig,cf))
        d=dict(sb=sb,pattern=p,regime=reg,form=form,ncommon=len(common),nnew=len(nsubs),nold=len(osubs),
               old=oc.median_ns,new=nc.median_ns,
               old_rng=(min(oc.sums),max(oc.sums)) if oc.sums else None,new_rng=(min(nc.sums),max(nc.sums)) if nc.sums else None,
               old_iqr=iqr(oc.sums) if oc.sums else None,new_iqr=iqr(nc.sums) if nc.sums else None,
               old_fail=oc.failing_subjects,new_fail=nc.failing_subjects,old_gave=oc.n_gave_up,new_gave=nc.n_gave_up,
               ident=ident[0],crit=ident[1],cen=(cen['changed'] if cen else None),cen_attr=(cen['attribution'] if cen else None),cen_v3=(cen['v3'] if cen else None),
               stamps={k:(oe.get(k),ne.get(k)) for k in ('engine','dfa_scan','dfa_start','dfa_match','engine_sel','emit_bytes','req_run','req_handoff','dfa_prefilter') if oe.get(k)!=ne.get(k)},
               new_eng=ne.get('engine'),new_scan=ne.get('dfa_scan'),new_sel=ne.get('engine_sel'),old_eng=oe.get('engine'),old_scan=oe.get('dfa_scan'),
               old_rid=osetup['record_id'],new_rid=nsetup['record_id'])
        out.append(d)
    # compile-only changes (refusals): cells not timed
    refus=[]
    for (p,form),ne in ncomp.items():
        pass
    return (out,new_only),osetup,nsetup
if __name__=='__main__':
    NEW='2026-12-09'
    jobs=[]
    def new_of(sb,suffix):
        r=[x for x in IDX if x['subbench']==sb and x['testee_id']=='pcrec_6a59f8296_'+suffix and x['status']=='measured']
        return sorted(r,key=lambda x:x['timestamp'])
    A='auto-caps-simdna'
    for sb,sig in [('capability','pcrec-auto'),('syntax','pcrec-auto'),('bounded','pcrec-auto'),('altwide','pcrec-auto'),('litrun','pcrec-auto'),('email-specimen','pcrec-auto'),('loglines','pcrec-auto')]:
        n=new_of(sb,A); o=find(sb,A,'d6c5e71a5')
        jobs.append((sb,sig,o[-1],n[-1],'d6c5e71a5'))
    # nocaps
    n=new_of('capability','auto-nocaps-simdna'); o=find('capability','auto-nocaps-simdna','cb32eda28') or find('capability','auto-nocaps-simdna','d6c5e71a5')
    jobs.append(('capability','pcrec-nocaps',o[-1],n[-1],'nocaps-latest'))
    # utf8
    n=new_of('utf8','auto-caps-simdna_utf8'); o=[x for x in IDX if x['subbench']=='utf8' and x['machine_id']=='ryzen7700x' and x['status']=='measured' and x['testee_id']=='pcrec_9ae59f5d4_auto-caps-simdna_utf8']
    jobs.append(('utf8','pcrec-auto-utf8',sorted(o,key=lambda x:x['timestamp'])[-1],n[-1],'utf8-latest'))
    # unusual
    n=new_of('unusual',A); o=[x for x in IDX if x['subbench']=='unusual' and x['machine_id']=='ryzen7700x' and x['testee_id']=='pcrec_cb32eda28_'+A]
    jobs.append(('unusual','pcrec-auto',sorted(o,key=lambda x:x['timestamp'])[-1],n[-1],'cb32eda28'))
    # sentinel open/close vs d6c5e71a5 open/close
    allres={}
    for sb,sig,o,n,tag in jobs:
        print('JOB',sb,sig,o['testee_id'],o['timestamp'],'->',n['testee_id'],n['timestamp'],flush=True)
        (out,no),os_,ns_=compare(sb,o,n,sig)
        allres[(sb,sig)]=dict(cells=out,new_only=no,old=os_['record_id'],new=ns_['record_id'],tag=tag,old_status=os_['status'],new_status=ns_['status'])
        print(len(out),flush=True)
    pickle.dump(allres,open('/var/tmp/pcrecbench/b154read/xpin.pkl','wb'))
