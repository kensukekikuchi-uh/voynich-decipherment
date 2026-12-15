"""Compare pre-specified provisional q-e-o sequence with q-o, q-o-e and their exact tails.
No letter switches, replacements, or search over alternate indices. See PLAN.md.
"""
from pathlib import Path
from collections import Counter, defaultdict
import json,re,os,hashlib,sys
from urllib.request import urlopen
H=Path(__file__).resolve().parent; D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H/'PLAN.md')=='1ec6fd33cbf91c2b9faad651d2be1e5e168762abfaeceaaa248be8183cfba629'
def tx(s):
 spec=json.loads((H/'transcription_sources.json').read_text())[s]
 fn=spec['source']
 p=next((d/fn for d in (D,H.parent,H.parent/'structure') if (d/fn).exists()),D/fn)
 if not p.exists() and '--fetch' in sys.argv:
  D.mkdir(exist_ok=True,parents=True);p.write_bytes(urlopen('https://www.voynich.nu/data/'+fn,timeout=40).read())
 assert sha(p)==spec['sha256']
 return p.read_text(encoding='latin1').splitlines()
def getrows(s):
 for line in tx(s):
  m=re.fullmatch(r'<(f[0-9]+[rv][0-9]*)\.([^,>]+),(.)([A-Z][a-z0-9])>\s*(.*)',line.strip())
  if not m:continue
  page,n,sep,typ,raw=m.groups()
  leaf=int(re.match('f([0-9]+)',page).group(1))
  payload=re.sub(r'<(?:![^>]*|%|\$)>','',raw).translate(str.maketrans('','','{} '))
  words=re.split(r'\.|<->',payload)
  yield page,leaf,n,typ,words
def trusted(w):return re.fullmatch('[a-z]+',w) is not None
def run(s):
 src=list(getrows(s))
 locs=['f43r.13','f112r.11','f100r.12','f107v.31','f114r.43']
 target={}
 records=[]
 for page,leaf,n,typ,words in src:
  key=page+'.'+n
  if key in locs:
   target[key]=dict(n=len(words),strings={i+1:w for i,w in enumerate(words) if w.startswith('q') or 'qeo' in w or not trusted(w)})
  for i,w in enumerate(words):
   if 'qeo' in w:records.append(dict(locus=key,word=i+1,word_text=w,field=typ,head=w.startswith('qeo') and trusted(w)))
 assert set(target)==set(locs)
 # First look at f43r physical location; entire rest reported independently.
 def data(drop):
  return [(p,l,n,i+1,w) for p,l,n,t,words in src if t=='P0' and l not in drop for i,w in enumerate(words) if trusted(w)]
 def summary(z):
  c=Counter(w for p,l,n,i,w in z)
  initial={k:sum(v for w,v in c.items() if w.startswith(k)) for k in ('q','qo','qeo','qoe','qeeo','qe')}
  fullword={k:c[k] for k in initial}
  return dict(n=len(z),types=len(c),initial=initial,fullword=fullword)
 def transfer(z,pre,alt,keep):
  occurrences=defaultdict(list)
  source=[]
  for p,l,n,i,w in z:
   occurrences[w].append((p,l,n,i))
   if w.startswith(pre) and len(w)>len(pre):source.append((p,l,n,i,w))
  out=[];hits=0;tokens=set();matched=set();leafs=set()
  for p,l,n,i,w in source:
   x=w[len(pre):];probe=alt+x;tokens.add(w);leafs.add(l)
   foreign=[a for a in occurrences[probe] if a[1]!=l]
   if foreign:
    matched.add(w);hits+=1
   if keep:out.append(dict(locus=p+'.'+n,i=i,w=w,tail=x,probe=probe,foreign=len(foreign),nleaves=len(set(a[1] for a in foreign)),first=foreign[:3]))
  return dict(tokens=len(source),types=len(tokens),leaves=len(leafs),matched_tokens=hits,matched_types=len(matched),rows=out)
 original=data(set());free=data({43})
 heads={name:summary(v) for name,v in [('with',original),('without43',free),('43r',[r for r in original if r[0]=='f43r']),('43v',[r for r in original if r[0]=='f43v'])]}
 moves={pre+'->'+alt:transfer(free,pre,alt,pre=='qeo') for pre,alt in [('qeo','qo'),('qoe','qo'),('qeo','eo'),('qeo','o'),('eo','o')]}
 assert moves['qeo->qo']['types']<10 # Advance gate: not enough qeoX for a counterfactual comparison.
 in_scope=transfer(original,'qeo','qo',True)
 return dict(selected=target,literal_all=records,heads=heads,moves=moves,illustrative_all=in_scope)
def main():
 result={s:run(s) for s in ('ZL','IT','VT','RF')}
 for s,r in result.items():
  print(s,r['heads']['with'],r['heads']['without43'],r['illustrative_all']['rows'])
 groups=defaultdict(list)
 for s,r in result.items():
  for v in r['literal_all']:
   if v['field']=='P0' and v['head']:groups[v['locus']].append(s)
 print(groups)
 dst=H/'test.json';dst.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
 print('Results',sha(dst))
if __name__=='__main__':main()

