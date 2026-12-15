"""Two signs each have two charts. How unusual is a word shared by both and nowhere else?"""
from anchors import *
from ycheck import FILES,HASHES
PAGES=list(folio)
PAIRS=(('f70v1','f71r'),('f71v','f72r1')) # Aries and Taurus
HALF=[k for pair in PAIRS for k in pair]
ALT=chr(0xe000+152)
def arrangements(pages):
 for a,b,c,d in itertools.combinations(pages,4):
  yield ((a,b),(c,d));yield ((a,c),(b,d));yield ((a,d),(b,c))
def render(w):
 return re.sub('[\ue000-\uefff]',lambda m:'@'+str(ord(m[0])-0xe000)+';',w)
def data(v,alt=0):
 PATH[v]=FILES[v];HASH[v]=HASHES[v]
 return read(v,alt)
def coding(L,v):
 probe={'ZL':('okeodaly',)*2,'IT':('okeodaly',)*2,'RFr':('okeodaly',)*2,'RF':('okeodaly','okeo'+ALT+'aly'),'GC':('ohco8ae9','ohco7ae9')}
 forms=probe[v]
 T=collections.Counter(w for r in L.values() for w in r['words'])
 ret=[]
 for key,word in zip(['f71v.1','f72r1.1'],forms):
  ws=L[key]['words'];assert ws.count(word)==1
  j=ws.index(word)
  ret.append(dict(locus=key,entry=j+1,form=render(word),full_count=T[word],prev=render(ws[j-1]),after=render(ws[j+1])))
 return ret
def compare(L,join=False):
 hits=collections.defaultdict(list);outer={f:next(k for k,r in L.items() if r['page']==f and r['kind']=='Cc') for f in PAGES}
 for k,r in L.items():
  if join:wds=tuple(x for x in r['text'].replace(',','').split('.') if x)
  else:wds=r['words']
  for w in wds:
   if '?' in w or not w: continue
   hits[w].append((k,r['page'],r['kind'],k in outer.values()))
 rows=[]
 for w,ls in hits.items():
  if len(ls)==2 and all(r[1] in PAGES for r in ls) and ls[0][1]!=ls[1][1]:rows.append((w,ls))
 out={}
 for subset,keep in {'both_outer_Cc':lambda a:all(r[3] for r in a),'both_Cc':lambda a:all(r[2]=='Cc' for r in a),'any':lambda a:True,'both_Lz':lambda a:all(r[2]=='Lz' for r in a)}.items():
  count=collections.Counter();found=[]
  for w,ls in rows:
   if not keep(ls):continue
   count[frozenset(r[1] for r in ls)]+=1
   found.append([render(w),ls[0][0],ls[1][0]])
  def value(a):return [count[frozenset(pair)] for pair in a]
  real=value(PAIRS);z=dict(occurrences=found,counts=real)
  for tag,pages in [('all_12',PAGES),('four_split_only',HALF)]:
   dist=collections.Counter(sum(value(a)) for a in arrangements(pages))
   total=sum(dist.values())
   z[tag]=dict(N=total,tail=sum(n for x,n in dist.items() if x>=sum(real))/total,distribution=dist)
  out[subset]=z
 return out
def special(L):
 A={}
 for first,second in PAIRS:
  pages={first,second}
  def shared(mode):
   raw={p:{w for k,r in L.items() if r['page']==p for w in
           ((r['join'],) if mode=='complete_label' and r['kind']=='Lz' else r['words'] if mode=='all_words' or mode=='Cc' and r['kind']=='Cc' else ()) if '?' not in w} for p in PAGES}
   common=raw[first]&raw[second]
   exclusive=common-set.union(*(raw[p] for p in PAGES if p not in pages))
   return dict(shared=len(common),exclusive=sorted(render(v) for v in exclusive))
  A[first+'+'+second]={m:shared(m) for m in ('complete_label','Cc','all_words')}
 return A
def variants(L,v):
 a,b=('d',ALT) if v=='RF' else ('8','7')
 z={}
 for g,f in [('Taurus',lambda r:r['page'] in PAIRS[1]),('zodiac',lambda r:r['page'] in PAGES),('all',lambda r:True)]:
  z[g]=[sum(w.count(k) for r in L.values() if f(r) for w in r['words']) for k in [a,b]]
 return z
def family_scan(L):
 # For every set of four panels ask for the longest complete prefix
 # (or suffix) present on precisely those panels, among ring words.
 # Selection of the six-glyph token itself is retrospective.
 result={}
 for side in ('prefix','suffix','either'):
  groups=collections.defaultdict(list)
  for mode in (['prefix','suffix'] if side=='either' else [side]):
   occurrences=collections.defaultdict(set)
   for r in L.values():
    if r['kind']!='Cc' or r['page'] not in PAGES:continue
    for w in r['words']:
     if '?' in w:continue
     for n in range(1,len(w)+1):
      occurrences[w[:n] if mode=='prefix' else w[-n:]].add(r['page'])
   for seg,g in occurrences.items():
    if len(g)==4:groups[frozenset(g)].append((len(seg),mode,render(seg)))
  def maximum(P):return max([0]+[s[0] for s in groups.get(frozenset(P),[])])
  obs=maximum(HALF);out={'max_length':obs,'forms':groups.get(frozenset(HALF),[])}
  for label,choices in [('any_4',itertools.combinations(PAGES,4)),('adjacent_4',[PAGES[i:i+4] for i in range(9)])]:
   dist=collections.Counter(maximum(g) for g in choices)
   out[label]=dict(N=sum(dist.values()),ge=sum(m for k,m in dist.items() if k>=obs),distribution=dist)
  result[side]=out
 return result
def main():
 out={}
 for v in ['ZL','IT','RFr','RF','GC']:
  L=data(v)
  z={'candidate':coding(L,v),'restricted':special(L),'base':compare(L),'join_unclear':compare(L,True),'last_alternative':compare(data(v,-1))}
  z['split_four_substrings']=family_scan(L)
  if v in ('ZL','IT','RFr'):
   z['prefix_occurrences']=[[k,w] for k,r in L.items() for w in r['words'] if w.startswith('okeoda')]
  if v in ('RF','GC'):z['d_variant_counts']=variants(L,v)
  out[v]=z
  print(v,z['candidate'],z['restricted'])
  for kind,d in z['base'].items():print(kind,len(d['occurrences']),d['counts'],d['all_12']['tail'],d['four_split_only']['tail'])
 assert out['ZL']['base']['both_outer_Cc']['counts']==[0,1]
 assert out['ZL']['base']['both_outer_Cc']['four_split_only']['tail']==1/3
 (BASE/'split_wheels.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
