"""Post hoc source conflict check, NOT an adaptive correction to the predeclared table."""
from run import *
reg={'T2':(9,'OD CAE2','OD C8AE2'),'T3':(2,'OE T8G','OE TG')}
obs={}
for t,(i,printed,later) in reg.items():
 assert authors[t][i-1]==printed
 orig=eva(printed);other=eva(later)
 d={}
 for mn,v in out['transcriptions'].items():
  z={a:c for a,b,c in v[t]['mismatches']}.get(i,orig)
  d[mn]=[z,z==orig,z==other]
 obs[t]={'group':i,'example':printed,'dictionary_substitution':later,'EVA_surfaces':[orig,other],'raw_and_match_pair':d}
assert obs['T2']['raw_and_match_pair']['ZL']==['okedals',False,True]
assert obs['T3']['raw_and_match_pair']['ZL']==['olchdy',True,False]
print(json.dumps(obs,indent=1))
(H/'contrasts.json').write_text(json.dumps(obs,sort_keys=True,indent=1)+'\n')
