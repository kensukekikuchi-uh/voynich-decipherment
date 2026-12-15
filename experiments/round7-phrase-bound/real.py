"""Check two real, nonidentical textual witnesses without converting edit matches into exact matches."""
from factors import *
def gm(s,k):
 return Counter(s[j:j+k]for j in range(len(s)-k+1))
def dgrams(a,b):
 z=0
 for k in range(1,13):
  u=gm(a,k);v=gm(b,k)
  z=max(z,(max(sum((u-v).values()),sum((v-u).values()))+k-1)//k)
 return z
def ed(a,b):
 z=list(range(len(b)+1))
 for i,c in enumerate(a,1):
  w=[i]
  for j,d in enumerate(b,1):w.append(min(w[-1]+1,z[j]+1,z[j-1]+(c!=d)))
  z=w
 return z[-1]
def probe(s,h,obs):
 pt=''.join(h[a]for a in s.t);n=len(pt);d=ed(pt,obs)
 floor=dgrams(pt,obs);assert floor<=d
 mx,mass=Ref(obs).stats();L=[len(h[a])for a in s.g];x=np.array(L+[max(0,l-1)for l in L])
 def ok(u):
  penalty=u*np.arange(1,K+1)
  A,b,_=s.constraints((mx+penalty,mass+penalty));return bool(np.all(A@x<=b))
 assert ok(d)
 i=0;j=d
 while i<j:
  m=(i+j)//2
  if ok(m):j=m
  else:i=m+1
 assert ok(i)and(i==0 or not ok(i-1))
 return dict(decoded=n,observed=len(obs),edits=d,knownTokenGramFloor=floor,
   knownLengthsOnlyFloor=max(abs(n-len(obs)),i),lengthsOnlyExcludingLength=i,
   private=s.u,obsHash=sig(obs))
def checktoy():
 w=[''.join(u)for n in range(6)for u in itertools.product('ab',repeat=n)]
 for x in w:
  for y in w:assert dgrams(x,y)<=ed(x,y)
 return len(w)**2
def omont():
 B=ROOT/'round4-fontana';data=Path(os.environ['VOY_MARG_DATA'])
 rows=json.loads(d.ck(data/'font-printed.json','cd57caa05888c8ac35a350d2657c1cd7cb4a5e82ef95972999a1fef3c799da5d').read_text())
 r=d.ck(B/'replication-ids.txt','824d24f049471bd17d46b0fe6538cb7b6adf017435c77b017e5a13e401eb389e').read_text()
 key='abcdefghiklmnopqrstuxyz'
 assert key in d.ck(B/'KEY.md','da09fbae3554053a5190618029773e56d5db44bb3b2f90fdd9b81d0cde560435').read_text()
 x=[];h={};n=0
 for a in re.findall(r'\d\d|[?*]',r):
  if a in ('?','*'):n+=1;a='?'+str(n);h[a]='?'
  else:h[a]=key[int(a)-1]
  x.append(a)
 assert len(x)==69 and n==15
 spans={(tag,i+1):''.join(w[i:i+11])for tag,w in rows.items()for i in range(len(w)-10)}
 assert len(spans)==140
 return Source(tuple(x)),h,spans
def main():
 rng=random.Random(141187)
 def contrast(src,h,obs):
  y=list(obs);rng.shuffle(y)
  return probe(src,h,''.join(y))
 ctr=control_sources({});out={'toy':checktoy(),'Venice':{}}
 for tag,rs in st.plain().items():
  txt=''.join(rs)
  for name in ('R1','R2'):
   x,h=ctr[name];s=Source(x);pt=''.join(h[c]for c in x)
   dist,b,a=st.dyn(pt,txt);obs=txt[a:b];vs=probe(s,h,obs)
   assert vs['edits']==dist
   out['Venice'][tag+':'+name]=dict(span=[a,b],original=vs,shuffle=contrast(s,h,obs))
 s,h,windows=omont();marked=('87r',22)
 vals={l:probe(s,h,w)for l,w in windows.items()}
 def rank(criterion):
  p=vals[marked][criterion];arr=[v[criterion]for v in vals.values()]
  return dict(less=sum(z<p for z in arr),equal=arr.count(p),of=len(arr),medianUpper=sorted(arr)[len(arr)//2])
 out['Fontana']=dict(original=vals[marked],shuffle=contrast(s,h,windows[marked]),
     rank={x:rank(x)for x in ('edits','knownTokenGramFloor','knownLengthsOnlyFloor')},allScoresHash=sig(list(vals.values())))
 print(json.dumps(out,indent=1));saved('real.json',out)
if __name__=='__main__':main()
