"""V7PRT Appendix diagnostic, not a proposed decipherment."""
from study import *
from itertools import product

def variant_words(line,mode):
 for v in iv.variants(line):
  if mode=='literal':
   # commas adjacent to any token invalidate its use as an unquestioned reading
   yield v.split('.')
  else:
   parts=v.split(',')
   for joins in product(['','.'],repeat=len(parts)-1):
    yield (parts[0]+''.join(x+y for x,y in zip(joins,parts[1:]))).split('.')
def compat(x,y):
 return len(x)==len(y) and all(a==b or '?'in(a,b) for a,b in zip(x,y))
def recs(q,frags,mode):
 ans=set()
 for loc,i,part in frags:
  for words in variant_words(part,mode):
   for j in range(len(words)-1):
    if all((a==b if mode=='literal' else compat(a,b))for a,b in zip(words[j:j+2],q)):
     nxt=words[j+2] if j+2<len(words)else '<end>'
     ans.add((loc,i,j+1,nxt))
 return sorted(ans)
def study(ed,rows):
 d=iv.sample(ed);f=list(strict_fragments(ed))
 g=defaultdict(set);repl=defaultdict(list)
 for loc,i,part in f:
  x=part.split('.')
  for j in range(len(x)-3):
   a,b,c,_=x[j:j+4]
   if all(map(iv.clear,[a,b,c,_])):
    g[a,b,c].add(face(loc));repl[a,b,c].append([loc,i,j+1])
 positives=sorted(k for k,x in g.items()if len(x)>=2)
 assert positives
 retested=0
 # Each corresponding real shared three-token start, selected without soft spaces.
 for prefix,sub in __import__('itertools').groupby(positives,key=lambda k:k[:2]):
  q={face(l) + ':'+t for l,i,j,t in recs(prefix,[(l,i,x)for l,i,x in f if '.'.join(prefix) in x],'literal')}
  for k in sub:
   assert all((s+':'+k[2])in q for s in g[k]);retested+=1
 out=dict(positive_shared_triples=len(positives),recovered_positive_shared_triples=retested)
 for mode in ['literal','flexible']:
  tables={}
  for page,words in [rows[2],rows[6]]:
   cand=recs(words[:2],f,mode)
   tables[page]=dict(prefix=words[:2],unspaced_across_loci=iv.permissive(words[:2],{p:w for p,w in d.items() if face(p)==page}),on_page=[a for a in cand if face(a[0])==page],full_corpus=len(cand),additional_if_short=[a for a in cand if face(a[0])!=page]if len(cand)<=10 else None)
  third=[set(v[3]for v in row['on_page'] if v[3]!='<end>' and ',' not in v[3]) for row in tables.values()]
  out[mode]=dict(pages=tables,third_pair_intersection=sorted([a,b] for a,b in product(*third) if compat(a,b)))
 return out
if __name__=='__main__':
 idf,rows=source()
 assert [rows[i][0]for i in (2,6)]==['f8v','f103r']and rows[2][1][2]==rows[6][1][2]
 print(json.dumps({ed:study(ed,rows)for ed in iv.files},indent=2))
