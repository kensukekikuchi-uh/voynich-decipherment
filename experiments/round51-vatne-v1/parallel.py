"""Middle English comparison witness. Hashes/line IDs and exact finite counts only."""
import xml.etree.ElementTree as ET
import math
from collections import defaultdict,Counter
from core import *
def flat(node):
 n=node.tag.split('}')[-1]
 if n=='expunction':return ''
 if n in ('supplied','gap','unclear'):return ' # '
 if n=='lb':return '\n'
 return (node.text or '')+''.join(flat(x)+(x.tail or '')for x in node)
def english(mode):
 p=D/'MS-ADD-09308.xml'
 assert digest(p.read_bytes())=='343c744096d36e190175c951c6cfee6a16bf01feb65ace57960c661be2bcd320'
 block=ET.parse(p).find('.//{*}body/{*}div')
 wd=[];loc=[];last=None;ln=0
 def put(s):wd.append(s);loc.append((last,ln))
 def stop():
  if wd and wd[-1]:put('')
 for b in block:
  name=b.tag.split('}')[-1]
  if name=='pb':stop();last=b.get('n');ln=0;continue
  if name!='ab' or not re.fullmatch(r'\d+[rv]',last) or last in ['1r','89v','90r','90v']:continue
  stop();glue=False
  for l in flat(b).split('\n'):
   if not l.strip():continue
   ln+=1
   words=re.findall(r'[^\W\d_]+|#',l,flags=re.U)
   words=[ij(w.lower().replace('þ','th').replace('ȝ','ʒ')) if w!='#' else ''for w in words]
   if words and words[0] and wd and wd[-1] and glue:wd[-1]+=words.pop(0)
   for w in words:
    if w:put(w)
    else:stop()
   if mode=='line':stop()
   glue=mode=='page' and l.rstrip().endswith('-')
  stop()
 return wd,loc
def sourcegroups(ed):
 f=body(edits[ed])[0]['9v'];acc=[]
 for i in range(1,5):
  for j,t in enumerate(f[i].split('<->')):
   for h,p in enumerate(pathwords(t)):
    assert p and all(plain(z)for z in p)
    acc.append((f'{i}.{j+1}.{h+1}',p))
 return acc
def mklex(wd,mode):
 # Every returned spelling is a full witness token, never a stem.
 vocab=set(wd)-{''}; trie={}
 for w in vocab:
  node=trie
  for c in w:node=node.setdefault(c,{})
  node['']=w
 opts=modes[mode]
 @lru_cache(None)
 def accepted(s):
  out=set()
  def visit(i,node):
   if i==len(s):
    if ''in node:out.add(node[''])
    return
   for k in atoms(s,i):
    for tok in opts[k]:
     nn=node
     for z in tok:
      nn=nn.get(z)
      if nn is None:break
     if nn is not None:visit(i+len(k),nn)
  visit(0,trie)
  assert all(fits(s,w,mode)for w in out)
  return frozenset(out)
 return accepted
def lattice(wd,lex):
 index=defaultdict(list)
 for j,w in enumerate(wd):
  if w:index[w].append(j)
 @lru_cache(None)
 def edges(s,flex):
  # A path records a partition of the input *within the group*, and one
  # spelling per resulting piece. Duplicated key spellings count once.
  n=len(s);free=[0]*(n+1);free[0]=1
  div=[0]*(n+1);div[0]=1
  ends=[defaultdict(set)for _ in range(n+1)]
  for i in range(n):
   if not free[i]:continue
   for j in range(i+1,n+1) if flex else [n]:
    terms=lex(s[i:j])
    if not terms:continue
    free[j]+=len(terms)*free[i];div[j]+=div[i]
    if i==0:
     for w in terms:
      for start in index[w]:ends[j][start].add(start+1)
    else:
     for start,neigh in ends[i].items():
      for pos in neigh:
       if pos<len(wd) and wd[pos]in terms:ends[j][start].add(pos+1)
  return free[n],div[n],dict(ends[n])
 return edges
def summary(groups,edges,flex,wd,loc):
 details={};unq={}
 for name,block in groups:
  top=(0,None);whole=0
  for i,s in enumerate(block):
   count,n,z=edges(s,flex);unq[s]=[count,n]
   ends=z
   for j in range(i,len(block)):
    if j>i:
     e=edges(block[j],flex)[2]
     ends={a:{t for b in zs for t in e.get(b,())}for a,zs in ends.items()}
     ends={a:b for a,b in ends.items()if b}
    if not ends:break
    if i==0 and j==len(block)-1:whole=sum(len(v)for v in ends.values())
    if j-i+1>top[0]:
     a=min(ends);b=min(ends[a]);top=j-i+1,[i+1,j+1,loc[a],loc[b-1],b-a,digest(' '.join(wd[a:b]))]
  rows=[unq[w] for w in block]
  details[name]={'groupN':len(block),'lexCovered':sum(q[0]>0 for q in rows),'independentPaths':math.prod(q[0] for q in rows),'maxParallelGroups':top[0],'firstMax':top[1],'completeRanges':whole}
 return {'lex':unq,'blocks':details,'possible':sum(v[0]>0 for v in unq.values()),'unique':len(unq),'span':max(v['maxParallelGroups']for v in details.values()),'entire':sum(v['completeRanges']>0 for v in details.values())}
def checks(w,l):
 # Positive repeated real trigram, locations distinct by numbered leaf, not recto/verso only.
 index={}
 for i in range(len(w)-2):
  t=tuple(w[i:i+3])
  if ''in t or len(set(t))<3:continue
  if t not in index:index[t]=i
  j=index[t]
  if l[j][0][:-1]!=l[i][0][:-1]:
   edges=lattice(w,lambda sub:{sub})
   starts={x for x in edges(t[0],False)[2] if x+1 in edges(t[1],False)[2] and x+2 in edges(t[2],False)[2]}
   assert i in starts and j in starts
   assert starts=={z for z in range(len(w)-2)if tuple(w[z:z+3])==t}
   assert i not in {x for x in edges(t[2],False)[2] if x+1 in edges(t[1],False)[2] and x+2 in edges(t[0],False)[2]}
   return [l[j],l[i],digest(' '.join(t)),len(starts)]
 raise AssertionError
def selftest():
 from random import Random
 r=Random(5103)
 for h in range(130):
  words=['a','b','c']
  seq=[r.choice(words+[''])for i in range(r.randint(3,15))]
  s='abcdefghi'[:r.randint(1,8)]
  vocab={s[i:j]:set(r.sample(words,r.randint(0,len(words))))for i in range(len(s))for j in range(i+1,len(s)+1)}
  solver=lattice(seq,vocab.get)
  for flex in (False,True):
   cnt=0;num=0;beg=defaultdict(set)
   for z in range(1<<(len(s)-1))if flex else [0]:
    cut=[0]+[i for i in range(1,len(s))if z>>(i-1)&1]+[len(s)]
    opts=[vocab[s[i:j]]for i,j in zip(cut,cut[1:])]
    num+=all(opts)
    for t in itertools.product(*opts):
     cnt+=1
     for b in range(len(seq)):
      if tuple(seq[b:b+len(t)])==t:beg[b].add(b+len(t))
   assert solver(s,flex)==(cnt,num,dict(beg))
def run():
 selftest()
 out={}
 for way in ['line','page']:
  wd,loc=english(way);r={'tokens':sum(map(bool,wd)),'types':len(set(wd)-{''}),'repeat':checks(wd,loc)}
  for mode in ['fold','ij']:
   lex=mklex(wd,mode)
   solver=lattice(wd,lex)
   for ed in edits:
    for flex in [False,True]:
     stat=summary(sourcegroups(ed),solver,flex,wd,loc)
     r[f'{mode}_{ed}_{int(flex)}']=stat
     if ed=='ZL':print(way,mode,flex,stat['possible'],stat['unique'],stat['span'],stat['entire'],list((k,v['groupN'],v['lexCovered'],v['maxParallelGroups'])for k,v in stat['blocks'].items()))
  print(way,r['tokens'],r['types'],r['repeat'][:2])
  out[way]=r
 save('parallel.json',out)
if __name__=='__main__':
 import math
 validate();run()
