"""Gibbs 2017: identical transcribed signs are not evidence of identical meanings."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import itertools,json,sys,re
from PIL import Image
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import study,plates
def load(n):return json.loads((D/n).read_text())
def h(b):return sha256(b).hexdigest()
def pin():
 for f in ('START','PHOTO-START'):
  for row in (D/f).read_text().splitlines():
   a,b=row.split('  ',1);assert h((D/b).read_bytes())==a
def checkprint():
 url='https://www.bibliotecapleyades.net/imagenes_ciencia2/manuscrito11_01.jpg'
 sha='017b688088e086cda3bfc1219dda0a45f1c19b3944f1472c312daad718d20f37'
 im=Image.open(plates.get('gib-fig.jpg',url,sha))
 assert im.size==(950,388)
 img=Image.new('RGB',(890,231),'white')
 img.paste(im.crop((32,13,922,124)),(0,0));img.paste(im.crop((32,210,922,313)),(0,128))
 import io
 b=io.BytesIO();img.save(b,format='PNG')
 assert h(b.getvalue())=='c1522f29a999c2784d0e1ddef0fb40ebb578abd5927b7a24252b72b0a7767a21'
 return dict(url=url,sha256=sha,blind=h(b.getvalue()))
def parts():
 T={}
 for label,lines in load('MAP.json').items():
  T[label]=[]
  for gl,ab in lines:T[label].extend(zip(gl.split(),ab.split(),strict=True))
 for a in T:
  read=''.join(x for x,y in T[a])
  assert read==['kooiincheofchorotaiinodainchordairshty','kchykchyshosholqotcholoeeesqotychordaiin'][a=='lower']
 return T
def dist(a,b):
 prev=list(range(len(a)+1))
 for i,e in enumerate(b):
  cur=[i+1]
  for j,c in enumerate(a):cur.append(min(prev[j+1]+1,cur[-1]+1,prev[j]+(c!=e)))
  prev=cur
 return prev[-1]
def locate(T,edition):
 z=study.read(edition)[1];valid={}
 for l,v in z.items():
  ep=''.join(v['w']).replace(',','')
  if re.fullmatch('[a-z]+',ep):valid[l]=ep
 def details(l):
  return dict(loc=l,transcribed=''.join(w+b for w,b in itertools.zip_longest(z[l]['w'],z[l]['b'],fillvalue='')))
 res=dict(total=len(z),eligible=len(valid),source=study.ED[edition],sha256=study.triples.HASH[study.ED[edition]],search={})
 for a,v in T.items():
  g=''.join(x for x,y in v)
  alts=[g.replace('f',f).replace('dair','dai'+r)for f in ('f','p','cfh') for r in ('r','s')]if a=='upper'else[g,g.replace('loeees','loeeer')]
  exact={e:[l for l,t in valid.items()if t==e] for e in alts}
  # Distance to the first, prespecified EVA spelling only, not optimised alternatives.
  m=10**5;ls=[]
  for l,t in valid.items():
   if abs(len(t)-len(g))>m:continue
   n=dist(g,t)
   if n<m:m=n;ls=[]
   if n==m:ls.append(l)
  res['search'][a]=dict(primary=g,strict=exact[g],admitted=exact,distance=m,nearest=[details(l) for l in ls])
 return res
def transfer(T,coalesce=False):
 norm=lambda val:'con' if coalesce and val=='cum' else val
 key=defaultdict(set)
 for s,t in T['upper']:key[s].add(norm(t))
 tests=[];counts=Counter()
 for i,(s,t)in enumerate(T['lower']):
  options=sorted(key.get(s,[]));match=norm(t)in options
  result='unseen' if not options else ('single_' if len(options)==1 else 'multi_')+('in' if match else 'out')
  counts[result]+=1
  tests.append(dict(unit=i+1,source=s,candidates=options,expected=t,judgment=result))
 return dict(n=len(tests),counts=counts,tests=tests)
def repeated(T):
 hits=[]
 for a,b in itertools.combinations_with_replacement(T,2):
  s,t=T[a],T[b]
  for i in range(len(s)):
   for j in range(i+1 if a==b else 0,len(t)):
    if i*j and s[i-1][0]==t[j-1][0]:continue
    n=0
    while i+n<len(s) and j+n<len(t) and s[i+n][0]==t[j+n][0]:n+=1
    if n<3:continue
    hits.append(dict(first=[a,i+1],second=[b,j+1],n=n,unit=[x for x,y in s[i:i+n]],abr1=[y for x,y in s[i:i+n]],abr2=[y for x,y in t[j:j+n]],same=s[i:i+n]==t[j:j+n]))
 return hits
def physical():
 rec=load('coords.json');reader=load('READERS.json')
 stats={}
 for label in ['A','B']:
  obs=reader[label];assert len(obs)==len(rec['items'])==12
  counts=Counter();hits={}
  for j,v in rec['items'].items():
   c=obs[int(j)-1];assert c in 'oy?'
   if v['role']=='control':counts[v['eva']]+=c==v['eva']
   else:hits[v['role']]=c
  stats[label]=dict(correct=counts,selected=hits)
 ok=all(min(v['correct'][k]for k in 'oy')>=4 for v in stats.values())
 same=all(stats['A']['selected'][t]==stats['B']['selected'][t]!='?' for t in ('target1','target2'))
 return dict(readers=stats,passed_controls=ok,both_resolved_and_agree=same,eligible=bool(ok and same),photo_sha256=rec['plate_sha256'])
def main():
 pin()
 T=parts()
 out=dict(figure=checkprint(),loci={ed:locate(T,ed)for ed in ('ZL','IT')},letter_transfer=transfer(T),con_cum=transfer(T,True)['counts'],maximal_repeats=repeated(T),photo=physical())
 for ed,k in out['loci'].items():
  u=k['search']['upper'];l=k['search']['lower']
  assert not u['strict'] and not l['strict'] and u['distance']==l['distance']==1
  assert [z['loc']for z in u['nearest']]==['f2v.1'] and [z['loc']for z in l['nearest']]==['f2v.2']
  assert [(g,p)for g,p in u['admitted'].items() if p]==[(u['primary'].replace('f','p'),['f2v.1'])]
  assert not any(l['admitted'].values())
 assert out['letter_transfer']['counts']==Counter(single_in=15,single_out=2,multi_in=3,unseen=5)
 assert out['con_cum']==Counter(single_in=16,single_out=1,multi_in=3,unseen=5)
 assert out['photo']['passed_controls'] and not out['photo']['eligible']
 s=json.dumps(out,indent=2,ensure_ascii=False)+'\n'
 if '--record'in sys.argv:(D/'result.json').write_text(s)
 else:assert (D/'result.json').read_text()==s
 print({ed:(d['total'],d['eligible'])for ed,d in out['loci'].items()})
 print(out['letter_transfer']['counts']);print(out['maximal_repeats']);print(out['photo'])
if __name__=='__main__':main()
