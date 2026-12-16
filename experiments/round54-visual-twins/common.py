"""Attack 169 paper replication. Read only verified immutable inputs, no imported code."""
import os,sys,hashlib,re,json,math,itertools,random
from pathlib import Path
from collections import defaultdict,Counter
from functools import lru_cache
C=Path(os.environ["VM_ASC"]); D=Path(os.environ["VOY_MARG_DATA"]); R=Path(os.environ["VM_ROOT"])
commit="7489d4fdc2371fa391b2ccb527a7bde9d1445d9c"
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def save(f,x):
 p=Path(f);s=js(x)
 if p.exists():assert p.read_text()==s,'changed: '+f
 else:p.write_text(s)
assert sha(Path("LOCK").read_bytes())=="47295928f3bab3f0b75756e9f1a5b9b6812aafe5b9c5d6d4c36dadc157980b90"
assert sha(Path('PLAN.md').read_bytes())==Path('LOCK').read_text().split()[0]
urls={}
def see(n,ext,h):
 path=next(C.glob(f"54attack{n}_*.{ext}"));data=path.read_bytes();assert sha(data)==h
 key=('data/' if ext=='json'else'tools/')+path.name[2:]
 urls['C:'+path.name]=dict(path=key,sha256=h)
 return json.loads(data)if ext=='json'else data.decode('utf8')
A=see(169,'json','26c1cb05d9c5236e29b2a3e56abe241b6de314bbdcb91e1c989f56b2a00dab1f')
src=see(169,'py','52c6ff1e530b3adc2246026d51bbcb49159169ee7d42543c901213a9b8578a8b')
B=see(115,'json','fe31380e1dd4dc3ff2382b6c6ef0827b8cf8e5fdfd51e264b201d7b7077f861d')
other=see(115,'py','229360b1258f0fe4546175bedde7070f57d1b717892e99d8de8747a1484222a0')
# Verify the literal data positions in both source and deposited result. No eval.
literal=src.split('VISUAL_TWIN_PAIRS = [')[1].split('\n]')[0]
sources=json.loads('['+re.sub(r',\s*([}\]])',r'\1',literal+']'))
assert len(sources)==12
for p,q in zip(sources,A['twin_pairs']):assert all(q[k]==v for k,v in p.items())
Z=R/'ZL3b-n.txt';Zhash=sha(Z.read_bytes());assert Zhash=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
urls['R:ZL3b-n.txt']=dict(path='data/ZL3b-n.txt',sha256=Zhash)
urls['D:m47fix.md']=dict(path='notes/VISUAL_TWINS_MARGIN_KEYS_AND_STAR_PARITY_CODE.md',sha256='a697b80b6a0ab823764866e9f5f3630f20f41c2a3c143526ce0cd6fd84b811b8')
assert sha((D/'m47fix.md').read_bytes())==urls['D:m47fix.md']['sha256']
twins=[(s['herbal_folio'],s['pharma_folio'],tuple(int(v)for v in s['pharma_register_lines'])) for s in sources]
labels=[p for _,p,_ in twins]
herbs=[h for h,_,_ in twins]
fixed=[(p,t)for h,p,t in twins]
def clean(raw):
 raw=re.sub(r'<!.*?>','',raw)
 raw=re.sub(r'\[([^:\]]+):[^\]]+\]',lambda m:m[1],raw)
 raw=re.sub(r'@\d+;','',raw.replace('{','').replace('}',''))
 return ''.join(a for a in raw if a.isascii()and a.isalpha()).lower()
@lru_cache(None)
def stem(w):
 assert clean(w)==w
 single={'ch':'C','sh':'S','ckh':'K','cth':'T','cph':'P','cfh':'F'}
 expansion={'C':'ch','S':'sh','K':'kh','T':'th','P':'ph','F':'fh'}
 for a,b in single.items():w=w.replace(a,b)
 w=re.sub(r'([ei])\1+',r'\1',w)
 for a in ('qo','o','y','d','s'):
  if w.startswith(a)and len(w)-len(a)>1:w=w[len(a):];break
 for b in ('aiin','ain','iin','in','edy','ody','ey','dy','ol','or','al','ar','am','y','m','s'):
  if w.endswith(b)and len(w)-len(b)>1:w=w[:-len(b)];break
 return ''.join(expansion.get(c,c)for c in w)
def parse():
 data=defaultdict(dict);meta={};comments=[]
 for n,s in enumerate(Z.read_text('utf8').splitlines(),1):
  if (m:=re.match(r'<(f\d+[rv]\d*)>',s)):
   fol=m[1]
   meta[fol]=dict(re.findall(r'\$([A-Z])=([A-Za-z0-9]+)',s))
  elif (m:=re.match(r'<([^.]+)\.([^,>]+),([^>]+)>\s+(.+)$',s)):
   f,num,role,raw=m.groups()
   raw=re.sub(r'<!.*?>','',raw).replace('<%>','').replace('<$>','').replace('<->','.')
   v=tuple(filter(bool,map(clean,re.split(r'[.,\s]+',raw))))
   idx=int(num)if num.isdecimal()else num
   if not v:continue
   assert idx not in data[f]
   data[f][idx]=role,v
  elif re.match('# Same (root|plant) as ',s):comments.append([n,fol,s[2:]])
 return data,meta,comments
rows,meta,notes=parse()
def gather(f,t=None,sel=None):
 return tuple(x for n,(a,v)in rows[f].items() if (t is None or n in t)and(sel is None or sel in a)for x in v)
all_words={f:gather(f)for f in rows}
N=len(all_words)
DF=Counter(x for v in all_words.values()for x in set(v))
def roots(v):return {stem(x)for x in v if len(stem(x))>=2}
def shared(h,y):
 v=all_words[h];m=set(v)&set(y)
 return sorted(m),sorted(roots(v)&roots(y))
def rare(m):return sorted(DF[x]for x in m if DF[x]<=45)
def weight(m):return math.fsum(math.log(N/x)**2 for x in m)
classH=[meta[f]['L']for f in herbs]
alias=[fixed.index(x)for x in fixed]
assert sorted(Counter(fixed).values())==[1]*6+[2]*3
assert len({a[0]for a in twins})==12
def matrix(right=fixed,left=herbs):
 out=[]
 for hf in left:
  line=[]
  for pf,idx in right:
   names,stems=shared(hf,gather(pf,idx))
   line.append([len(names),len(stems),len(set(all_words[hf])&set(all_words[pf])),rare(names)])
  out.append(line)
 return out
def generate():
 m=matrix()
 public={'N':N,'matrix':m,'equiv':alias,'classes':classH,'omit':6}
 save('neutral.json',public)
 print(sha(Path('neutral.json').read_bytes()),N,'observed',sum(v[j][0]for j,v in enumerate(m)))
if __name__=='__main__':generate()
