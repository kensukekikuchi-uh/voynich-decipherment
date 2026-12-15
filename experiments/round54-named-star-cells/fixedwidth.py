"""Fixed-width IAU parse, no module reused from audit.py. ZL f68r1 only."""
import os,json,string
from pathlib import Path
from collections import Counter,defaultdict
D=Path(os.environ['VOY_MARG_DATA'])
S=json.load(open('results.json'))
def A(s):
 return sum(string.ascii_uppercase.index(c)+1 for c in s.upper() if c in string.ascii_uppercase)%257
R=[(z[:18].strip(),z[80:86].strip(),z[86:89].strip(),float(z[114:125])) for z in (D/'m54mm').read_text().splitlines()[13:464]]
lines=(D/'m47fixzl.txt').read_bytes().decode('latin1').splitlines()
words={i-3062:lines[i-1].split()[1] for i in range(3070,3099) if i!=3092}
assert all(lines[3061+i].startswith('<f68r1.%d,@Ls>'%i) and word.isalpha() for i,word in words.items())
out={}
for limit in [6,3]:
 pool=defaultdict(list)
 for name,m,band,dec in R:
  if band=='V' and float(m)<=limit and dec>50.0875-90:pool[A(name)].append(name)
 assert sum(len(x) for x in pool.values())==S['IAU'][str(limit)]['stars']
 def sc(tok):
  mult={k:pool.get(A(t),[]) for k,t in tok.items()}
  return [sum(bool(v) for v in mult.values()),[k for k,v in mult.items() if not v],{k:v[0] for k,v in mult.items() if len(v)==1}]
 score=sc(words)
 assert [score[0],len(score[2])]==S['summary']['ZL f68r1'][str(limit)]['hit_and_singular']
 values={i:len(pool.get(A(x),[])) for i,x in words.items()}
 for i,n in values.items():assert S['by_locus']['ZL']['f68r1.'+str(i)][3 if limit==6 else 4]==n
 trans=str.maketrans('fl','lf')
 replaced={i:s.translate(trans) for i,s in words.items()}
 out[limit]={'hit_absent_singular':score,'exchange_fl':sc(replaced),'options_for_alternative_okeor':pool.get(A('okeor'),[])}
 assert all(replaced[i]==words[i] for i in [16,18,24])
 assert sorted(words[10])==sorted(words[35]) and A(words[10])==A('Sirius')==95
 out[limit].update(pair10_35=pool[95],distinct_cells=len(set(A(v) for v in words.values())))
for s,a in zip(['daiin','ar','chedy','okear','ytchody','otykchs'],[37,19,45,50,100,101]):assert A(s)==a
print(json.dumps(out,ensure_ascii=False,indent=1))
