from common import *
import glob
for pin in ('9ae59f5d4','614d45eb3','cb32eda28','d6c5e71a5','6a59f8296'):
    for f in sorted(glob.glob(f'{STORE}/capability@0.4/pcrec_{pin}_auto-caps-simdna/*.jsonl')):
        setup,rws=R.read_record(f)
        v=sorted([(x['trial'],round(R.ns_per_call(x)/61440,4)) for x in rws if x.get('kind')=='match' and x['pattern_id']=='trim-nested-star' and x['subject_id']=='t-trim-match-60k'])
        e=[ (x['engine_metadata'].get('engine'),x['engine_metadata'].get('program_sha256','')[:8],x['engine_metadata'].get('dfa_scan')) for x in rws if x.get('kind')=='compile' and x['pattern_id']=='trim-nested-star'][:1]
        print(pin,setup['record_id'][-17:],setup['environment']['load']['verdict'],v,e)
