"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c102-capacity/capacity.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="0aeabe49ff4ef287393738afa07c06167515ad8ce6029879dbebe9b59ed9797e"
spec=importlib.util.spec_from_file_location("_verified117",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
prep=prev.prep
prep102B=prev.prep102B
bseg=prev.bseg

# C117: two opposing tries of shared entry endpoints.
def trie117(strings,side):
 groups=defaultdict(list)
 for s in strings:
  z=s if side=='L'else s[::-1]
  for a in range(len(z)+1):groups[z[:a]].append(len(z))
 return [(t,sorted(groups[t]))for t in sorted(groups,key=lambda t:(len(t),t))
         if not t or len(groups[t])>=2]

def pre117(raw):
 _,pages,p=prep102B(raw)
 assert fp(p)=='24cebeb32c6b75806f079d6e6e721520dee6d2b07892a21c2615e88628e33a9a'
 texts={k:[w for _,_,w in q]for k,q in prep(raw[0])[0].items()}
 desc={};sources={};positions={};book={}
 for k,lines in texts.items():
  for side in 'LR':
   tr=trie117(lines,side)
   assert tr[0][0]==''and len(tr[0][1])==359
   sources[k+side]=tr
   desc[k+side]=[len(lines),sum(map(len,lines)),max(map(len,lines)),len(tr),max(map(lambda z:len(z[0]),tr)),fp(tr)]
 for v,pp in pages.items():
  out=[];n=u=0
  for _,page in pp:
   out.extend([[8*(n+a)+b-a-1,len(s),s]for a,b,s in bseg(page)])
   u+=sum('#'in s for _,s in page);n+=len(page)
  assert u=={'ZL':61,'IT':8,'RF':9}[v]
  assert all((i<j)for (i,*_),(j,*_)in zip(out,out[1:]))
  positions[v]=[n,len(out),u,fp(out)];book[v]=out
 return texts,sources,book,[fp(p),desc,positions]

def greedy117(rows,minimum):
 end=amt=0
 for b,a,w in rows:
  if a>=end and w>=minimum:
   end=b;amt+=1
 return amt

def cap117(groups,segments,side,b):
 assert b>=1
 # For fixed projected width compute a line-disjoint capacity table for every observed string.
 out=[];bucket=-1
 for t,ls in groups:
  n=len(ls);w=b*len(t)
  if w!=bucket:
   table=defaultdict(list)
   for ix,m,s in segments:
    if m>=w:
     code=s[:w]if side=='L'else s[::-1][:w]
     a=ix//8
     table[code].append((a+ix%8+1,a,m))
   lists=sorted((sorted(x)for x in table.values()),key=lambda y:-len(y))
   memo={};bucket=w
  limits=sorted([(i,b*q)for i,q in enumerate(ls)if not i or q!=ls[i-1]],
                key=lambda p:p[0])
  best=0
  for pos,L in enumerate(lists):
   if best>=n or len(L)<=best:break
   h=n
   for i,k in limits:
    if i>=h:break
    if (pos,k)not in memo:memo[pos,k]=greedy117(L,k)
    h=min(h,i+memo[pos,k])
    if h<=best:break
   best=max(best,h)
  assert 0<=best<=n
  out.append(best)
 return out

def flow117(arcs,start,end):
 # Integer augmentation and independently summed source-side cut.
 adj=defaultdict(set);res=Counter()
 for (a,b),c in arcs.items():
  assert a!=b and c>=0 and (b,a)not in arcs
  adj[a].add(b);adj[b].add(a);res[a,b]+=c
 value=0
 while True:
  pred={start:None};Q=[start]
  for j in Q:
   for k in adj[j]:
    if k not in pred and res[j,k]>0:pred[k]=j;Q.append(k)
   if end in pred:break
  if end not in pred:
   assert value==sum(c for (a,b),c in arcs.items()if a in pred and b not in pred)
   break
  j=end;path=[]
  while j!=start:path.append((pred[j],j));j=pred[j]
  delta=min(res[t]for t in path);value+=delta
  for a,b in path:res[a,b]-=delta;res[b,a]+=delta
 balance=Counter()
 for (a,b),c in arcs.items():
  assert 0<=res[b,a]==c-res[a,b]<=c
  balance[a]+=res[b,a];balance[b]-=res[b,a]
 assert balance[start]==-balance[end]==value
 assert not any(z for x,z in balance.items()if x not in (start,end))
 return value

def network117(lines,trees,caps):
 N=len(lines)
 assert caps[0][0]==caps[1][0]
 root=caps[0][0];tops=[];ends=[];tree=[]
 for j,(nodes,cap)in enumerate(zip(trees,caps)):
  ids={u:i for i,(u,l)in enumerate(nodes)}
  assert ids['']==0 and len(ids)==len(nodes)==len(cap)
  aa=[]
  for s in lines:
   z=s if not j else s[::-1]
   while z not in ids:z=z[:-1]
   aa.append(ids[z])
  ends.append(aa)
  sums=Counter(aa)
  arcs={}
  for i in reversed(range(1,len(nodes))):
   t=ids[nodes[i][0][:-1]];assert t<i
   sums[t]+=min(cap[i],sums[i])
   a,b=(j,t),(j,i)
   arcs[(b,a)if j else(a,b)]=cap[i]
  tops.append(min(root,sums[0]));tree.append(arcs)
 cross=Counter(zip([(0,i)for i in ends[0]],[(1,i)for i in ends[1]]))
 assert sum(cross.values())==N
 ans=[]
 for i in (0,1,2):
  arcs=dict(cross)
  arcs[-1,(0,0)]=root;arcs[(1,0),-2]=root
  for j,t in enumerate(tree):
   arcs.update({a:v if i==2 or i==j else N for a,v in t.items()})
  ans.append(flow117(arcs,-1,-2))
 assert ans[:2]==tops and 0<=ans[2]<=min(tops)<=max(tops)<=root<=N
 return ans

def score117(texts,sources,book,pre):
 out={}
 for k,lines in texts.items():
  trees=[sources[k+j]for j in 'LR']
  for v,obs in book.items():
   last=None
   for b in range(1,4):
    cap=[cap117(tree,obs,side,b)for side,tree in zip('LR',trees)]
    if last is not None:
     assert all(x>=y for A,B in zip(last,cap)for x,y in zip(A,B,strict=True))
    last=cap
    left,right,flow=network117(lines,trees,cap)
    missed=len(lines)-flow;u=pre[-1][v][2]
    out[k+v+str(b)]=[fp(cap[0]),fp(cap[1]),cap[0][0],left,right,flow,missed,missed>29,missed>29+u]
 return out


def toys117():
 rng=random.Random(117)
 calls=0;queries=0;ways=0
 for j in range(32):
  n=2+j%5
  entries=[rng.choice(('','xy','xy','xa','bx','abc','cc','xbc','abc'))for _ in range(n)]
  if j==0:entries=['abc','abc']
  if j==1:entries=['xba','xa','xxa']
  trees=[trie117(entries,k)for k in 'LR']
  pages=[['','ac','ba'],['aa','cc']][:1+j%2]
  raw=[];s=0
  for p in pages:
   for i in range(len(p)):
    for w in range(1,len(p)-i+1):
     q=''.join(p[i:i+w]);raw.append((8*(i+s)+w-1,len(q),q))
   s+=len(p)
  for b in (1,2):
   caps=[]
   for d,tree in zip('LR',trees):
    cap=cap117(tree,raw,d,b);caps.append(cap)
    for i,(g,L)in enumerate(tree):
     m=b*len(g);T=defaultdict(list)
     for t,u,y in raw:
      z=y if d=='L' else y[::-1]
      if u>=m:T[z[:m]].append((set(range(t//8,t//8+t%8+1)),u))
     best=0
     for tab in T.values():
      r=len(L)
      for k in L:
       p=[x for x,l in tab if l>=b*k]
       f=max(sum(s)for s in product((0,1),repeat=len(p))if
           sum(len(x)for x,a in zip(p,s)if a)==len(set().union(*(x for x,a in zip(p,s)if a))))
       r=min(r,sum(z<k for z in L)+f)
       queries+=1
      best=max(best,r)
     assert best==cap[i]
   def compare():
    nonlocal calls
    exact=[0,0,0]
    for mask in product((0,1),repeat=len(entries)):
     ok=[]
     for d in range(2):
      test=[(x[::-1]if d else x)for x,a in zip(entries,mask)if a]
      ok.append(all(sum(s.startswith(g)for s in test)<=v for (g,_),v in zip(trees[d],caps[d])))
     for k,yes in enumerate([*ok,all(ok)]):
      if yes:exact[k]=max(exact[k],sum(mask))
     calls+=1
    assert exact==network117(entries,trees,caps)
   compare()
   # Additional random conflicting capacities: each item can be omitted once, not once per side.
   for d in range(2):
    caps[d]=[n]+[rng.randrange(len(L)+1)for g,L in trees[d][1:]]
   compare()
 # Force a complete, variable-width, noninjective encoder; left/right inverse cuts are not assumed.
 from itertools import permutations
 for a,c in product(('x','xx','xyz'),repeat=2):
  dic={'a':a,'c':c};items=['ac','ca','aa','aa','ac']
  for perm in permutations(range(5)):
   raw=[];texts=[''.join(dic[u]for u in items[i])for i in perm];L=[]
   for q in texts:L+=['',q]
   for i in range(len(L)):
    for w in range(1,min(7,len(L)-i)+1):
     z=''.join(L[i:i+w]);raw.append((i*8+w-1,len(z),z))
   trees=[trie117(items,side)for side in 'LR']
   caps=[cap117(t,raw,d,min(len(a),len(c)))for d,t in zip('LR',trees)]
   assert network117(items,trees,caps)==[5,5,5]
   ways+=1
 return [calls,queries,ways]

def audit117(p,s):
 for k in ('W1','W0'):
  for v,g in p[2].items():
   for b in range(1,4):
    h,i,c,u,t,F,d,y,z=s[k+v+str(b)]
    assert len(h)==len(i)==64 and 0<=F<=min(u,t)<=max(u,t)<=c<=359
    assert d==359-F and y==(d>29)and z==(d>29+g[2])
    if b>1:assert all(x>=y for x,y in zip(s[k+v+str(b-1)][2:6],[c,u,t,F]))
 assert len(s)==18

def main():
 assert toys117()==[3024,1834,1080]
 if sys.argv[1:]==['--toys']:
  print('Two-trie, subset, threshold and encoder toys passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit117(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Stored aggregate arithmetic passed.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR or --toys, --aggregates'
 raw=prev.source();args=pre117(raw)
 assert pre117(raw)==args and ser(args[-1])==ser(p)
 assert ser(score117(*args))==ser(s)
 print('Endpoint capacities, cuts and thresholds matched all 18 cases.')
if __name__=='__main__':main()
