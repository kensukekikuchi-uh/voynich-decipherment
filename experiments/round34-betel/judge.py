"""Grades 2 anonymized visual observations against pre-logged criteria."""
from pathlib import Path
import json
d=json.loads(Path('photos.json').read_text())
obs=Path('raw.txt').read_text().split()
assert obs[0]=='A' and obs[19]=='B' and len(obs)==38
res={}
for r,rows in (('A',obs[1:19]),('B',obs[20:])):
    scores={}
    for k,j in d.items():
        f=j['n'];s=rows[f-1]
        assert len(s)==6 and set(s)<={'0','1','?'}
        scores[k]=dict(R=f,rating=s,min=s.count('1'),max=6-s.count('0'))
    low=min(scores[k]['min'] for k in ['m34herm.raw','m34herm2.raw'])
    hi=max(scores[k]['max'] for k in ['m34longum.raw','m34alata.raw'])
    res[r]=dict(passed=low>=4 and low>hi,positive_min=low,control_max=hi,table=scores)
    print(r,low,hi,res[r]['passed'])
if all(j['passed'] for j in res.values()):
    res['next']={k:all(j['table'][k]['min']>=j['positive_min'] for j in res.values()) for k in d if k.startswith('f')}
else:res['next']='not eligible; native image discrimination not inferred'
Path('judged.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
