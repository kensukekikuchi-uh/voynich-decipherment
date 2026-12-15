"""Evaluate fixed dictionary feasibility via two directional LZ complexity constraints.
Compile frontier.cpp locally before launch. No external programs are fetched."""
from streams import *
from time import monotonic
front=Path(os.environ.get('VM_LZ_BIN',D/'frontier')).resolve()
PCT=(75,80,90,100,120)
def run(arr,req):
 keys={u:i for i,u in enumerate(sorted(set(arr)))}
 command=[str(len(arr)),str(len(req))]+[str(keys[t])for t in arr]
 for n,a,b in req:command+=list(map(str,(n,a,b)))
 data=subprocess.check_output([str(front)],input=(' '.join(command)+'\n').encode()).decode()
 out=[]
 for (n,a,b),line in zip(req,data.splitlines(),strict=True):
  nums=list(map(int,line.split()))
  mx,where,f,r,num=nums[:5]
  assert 0<=mx<=f<=len(arr) and mx<=r<=len(arr)
  assert len(nums)==5+7*num
  pcts=[j for j in PCT if (n*j+99)//100<=len(arr)]
  assert len(pcts)==num
  floors={}
  for i,pct in enumerate(pcts):
   q,k,j,m,start,o,revstart=nums[5+7*i:5+7*i+7]
   assert q==(pct*n+99)//100
   assert (not k and j==-1)or(k>0 and j>=0 and mx>=q)
   floors[str(pct)]=dict(length=q,starts=len(arr)-q+1,passAtLength=k,firstExact=j,
    minForward=m,minForwardOffset=start,minReversed=o,minReversedOffset=revstart,
    additionalBeyondBudget=max(0,m-a,o-b),longEnough=mx>=q)
  out.append(dict(maxBoth=mx,offset=where,maxForward=f,maxReversed=r,floor=floors))
 return out
def controls(checks,ref):
 rng=random.Random(141118);alerts={}
 pat=(P/'PASINI.txt').read_text();sources={'Pasini':crypt([st.ABC.index(c)+1 if c!='?'else 0 for c in pat if not c.isspace()])}
 for i,row in enumerate(st.ro(),1):sources[f'R{i}']=crypt([c for r in row for c in r])
 for tag,s in ref.items():sources[tag]=synthetic(s)[:2]
 for tag,(t,key)in sources.items():
  plain=''.join(key[c]for c in t)
  p=checks['historical'][tag]if tag in checks['historical']else checks['controls'][tag]['synthetic']
  assert sig(plain)==p['forward']['destinationHash']
  n=len(t);a=p['forward']['constructive'];b=p['backward']['constructive']
  # Constructive bound for this known table; and the looser unknown-table E=8.
  req=[(n,a,b),(n,p['forward']['zInput']+8,p['backward']['zInput']+8)]
  got=run(plain,req)
  assert all(u['maxBoth']==len(plain) for u in got)
  bad=list(plain);rng.shuffle(bad);bad=''.join(bad)
  trial=run(bad,req)
  alerts[tag]=dict(limit=req,positive=got,letterShuffle=trial,shuffleHash=sig(bad))
 # A legal stateful two-state table (initial b then a thereafter) on a one-letter stream: hard contradiction for a single static table.
 src='a'*20;pt='b'+'a'*19
 assert z(pt)>z(src) or z(pt[::-1])>z(src)
 arm=run(pt,[(len(src),z(src),z(src))])[0]
 assert arm['maxBoth']<len(pt)
 alerts['intentionalNonexample']=arm
 return alerts
def main():
 counts=list(map(int,subprocess.check_output([str(front),'--check']).decode().split()))
 s=json.loads((D/'sources.json').read_text());checks=json.loads((D/'checks.json').read_text());refs,files=corpus()
 assert checks['viennaFiles']==files
 result={'brute':counts,'controls':controls(checks,refs),'data':{}}
 meta={q:(v['N'],v['bF'],v['bB'])for q,v in sorted(s.items())}
 for name,txt in refs.items():
  assert checks['controls'][name]['inputHash']==sig(txt)
  tic=monotonic()
  line=run(txt,list(meta.values()))
  target=result['data'][name]={}
  for key,w in zip(meta,line,strict=True):
   for info in w['floor'].values():
    info['minimumE']=max(0,info['minForward']-s[key]['zForward']-3*s[key]['U'],
     info['minReversed']-s[key]['zBack']-3*s[key]['U'])
   target[key]=w
  print(name,len(txt),round(monotonic()-tic,2),'s',
      [(w,q['maxBoth'],q['floor'].get('90',{}).get('minimumE'))for w,q in target.items()if w.startswith('ZL:')and ':raw:full'in w],flush=True)
 saved('intervals.json',result)
if __name__=='__main__':main()
