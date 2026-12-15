"""Adversarial check: permit independent tables per Currier label or ZL $H hand.
Question-mark/unidentified classes left free and excluded from total lower bound.
"""
from budget_ipm import *
import sys
code=sys.argv[1] if len(sys.argv)>1 else 'IT'
headers={}
for row in Path('ZL3b-n.txt').read_text('latin-1').splitlines():
    m=re.match(r'^<(f[^>.]+)>\s+<!',row)
    if m:headers[m[1]]=dict(re.findall(r'\$(\w)=([^ >]+)',row))
rows=list(read(code));out={}
for kind,classes in [('L','AB'),('H','12345')]:
    valid=0;lower=0;sub={}
    for group in classes:
        sel=[r for r in rows if headers[r[0]].get(kind,'?')==group]
        if not sel:continue
        tag='multi_'+code+'_'+kind+'_'+group
        sub[group]=b=bound(sel,tag=tag,storedual=True)
        lower+=b['unrepresentable_at_least'];valid+=b['tokens']
        print(tag,b,flush=True)
    tot=sum(len(r[-1])for r in rows)
    out[kind]=dict(all_slots=tot,independently_constrained_tokens=valid,at_least=lower,
                    allow_unknowns_freely_min_deleted=lower/(tot+lower),by_group=sub)
    print(kind,lower,valid,lower/(tot+lower),flush=True)
    write('multi_'+code+'.json',out)

