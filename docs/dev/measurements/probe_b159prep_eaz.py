"""probe_b159prep_eaz.py (lane b159prep, 2026-12-14): the script that produced 2026-12-14-b159prep-eaz.txt. Run from the repo root under nice -n 19;
builds at build/pcrec-<pin>/build in the main checkout; scratch under /var/tmp/pcrecbench/b159prep/eaz."""
import os,subprocess,sys
sys.path.insert(0,os.getcwd()); sys.path.insert(0,"tools")
import program_identity as PI
P=b"c$|\\Z\\w(?<=\\nb)$"
res={}
def emit(name,pin,comp,flags):
    d="/var/tmp/pcrecbench/b159prep/eaz/"+name; os.makedirs(d,exist_ok=True)
    b=f"/home/pcrec/projects/pcrec-bench/build/pcrec-{pin}/build/{comp}"
    r=subprocess.run(["nice","-n","19",b,"-p","rx","-fcomments","--features","all"]+flags+["-o",d+"/a.c","--pattern",P],capture_output=True,env=PI.C_ENV)
    t=open(d+"/a.c").read()+PI.SEP+open(d+"/a.h").read()
    res[name]=PI.program_sha256_v3_of_text(t)[:12] if hasattr(PI,"program_sha256_v3_of_text") else ""
    import re
    st=dict(re.findall(r'^#define (RX_(?:ENGINE|DFA_START|DFA_SCAN|DFA_MATCH|DFA_PREFILTER|ENGINE_SEL)) (.*)$',t,re.M))
    print(name,res[name],st,flush=True)
for pin in ("8ebbb8813","6a59f8296"):
    emit(pin+"_twin",pin,"pcrec",[])
    emit(pin+"_twin_deny",pin,"pcrec",["-fno-long-lookaround-dfa"])
    emit(pin+"_twin_deny_norevend",pin,"pcrec",["-fno-long-lookaround-dfa","-fno-rev-end"])
    emit(pin+"_twin_norevend",pin,"pcrec",["-fno-rev-end"])
    emit(pin+"_lever",pin,"pcrec-harness",["--harness=product"])
    emit(pin+"_lever_norevend",pin,"pcrec-harness",["--harness=product","-fno-rev-end"])
    emit(pin+"_lever_deny_norevend",pin,"pcrec-harness",["--harness=product","-fno-long-lookaround-dfa","-fno-rev-end"])
