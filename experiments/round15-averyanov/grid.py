"""Standalone reimplementation of public data definitions; never execute archived code."""
import csv,re,io,zipfile,os
from collections import defaultdict,Counter
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
import json
ALPHA='abcdefghilmnopqrstuvxyz'
DECK=dict(alpha=28,beta1=14,beta2=11,beta3=11,gamma1=7,gamma2=7)
PAGES=dict(pisces=['f70v2'],aries=['f71r','f70v1'],taurus=['f71v','f72r1'],
 cancer=['f72r3'],leo=['f72v3'],virgo=['f72v2'],libra=['f72v1'],scorpio=['f73r'],sagittarius=['f73v'])
SIGNS=tuple(PAGES)
TRAIN=SIGNS[:5];TEST=SIGNS[5:]
MONTHS='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
VIC=dict(zip(SIGNS,'Mar Apr May Jul Aug Sep Oct Nov Dec'.split()))
ARC='c01688ebd93e9f6dc99a06dee26f13e27f71054c6672a0cbcc43af32f2865fc2'
PATH=Path(os.environ.get('AVZIP','../v.zip'))
assert sha256(PATH.read_bytes()).hexdigest()==ARC
Z=zipfile.ZipFile(PATH)
def datafile(n):
 b=Z.read('voynich_replication/data/'+n)
 inputs[n]=sha256(b).hexdigest()
 return b
inputs={}
def read(n):return datafile('research/'+n).decode('utf-8-sig')
def export(obj,p):
 Path(p).write_text(json.dumps(obj,indent=1,ensure_ascii=False,allow_nan=False)+'\n')
def crib_astro():
 stop=set('ascendit ascendunt apparet vir viri homo homines mulier mulieres due duo tres unus una alius alia et in cum'.split())
 result={}
 for sign in sorted((*SIGNS,'gemini','capricorn','aquarius')):
  rows={}
  for d,c in re.findall(r'^\|\s*(\d+)\s*\|([^|]+)\|',read('astrolabium/'+sign+'.md'),re.M):
   d=int(d)
   if not 1<=d<=30:continue
   assert d not in rows
   words=[w for w in re.findall('[a-z]+',c.lower())if w not in ['ascendit','ascendunt','apparet']]
   w=next((w for w in words if w not in stop),words[0]if words else '')
   w=w.replace('j','i').replace('v','u')
   rows[d]=w[:2] if len(w)>=2 else None
  assert set(rows)==set(range(1,31))
  result[sign]=[rows[d] for d in range(1,31)]
 assert [(s,i+1)for s,r in result.items()for i,b in enumerate(r)if not b]==[('libra',6)]
 return {s:result[s] for s in SIGNS}
def crib_vic():
 days={};stop=set('octava octavae sancti sanctae sanctorum festum vigilia commemoratio translatio conceptio in de domini beati beatae'.split())
 for s in read('corpora/calendar_vic1496_usuarium.tsv').splitlines():
  q=s.split('\t')
  if s.startswith('#') or len(q)<4:continue
  m,d,title=q[:3];key=(m,int(d))
  assert key not in days
  terms=[''.join(c for c in word if c in ALPHA) for word in title.lower().replace('.',' ').replace('j','i').split()]
  days[key]=next((w[:2]for w in terms if len(w)>=2 and w not in stop),None)
 assert len(days)==365
 by={};last=None;copies={}
 for m in MONTHS:
  arr=[];copies[m]=0
  for d in range(1,31):
   cur=days.get((m,d))
   last=cur or last
   copies[m]+=not cur
   arr.append(last or 'xx')
  by[m]=arr
 return by,copies
def table():
 n='corpora/naibbe_tables_greshko2025.csv'
 rows=list(csv.DictReader(io.StringIO(read(n))))
 assert inputs['research/'+n]=='4e7cfd54b7ec66515d39a51e11ec97e8e19b643b0b189124eebc3982e707dcec'
 result={}
 for row in rows:
  r,t,c=row['code'].split('_');result[r,t,c]=row['glyphs']
 assert len(rows)==len(result)==414 and all(result[r,t,c] for r in ('unigram','prefix','suffix')for c in ALPHA for t in DECK)
 return result
def shifted(by):
 return {s:[a[(j-23)%30] for j in range(30)]for s,a in by.items()}
def target_lists():
 astro=shifted(crib_astro());vc,counts=crib_vic();vic=shifted(vc)
 return {'Astrolabium':astro,'Vic':{s:vic[m] for s,m in VIC.items()}}, {'Astrolabium':astro,'Vic':vic},counts
@lru_cache(None)
def glyphs(w):return tuple(re.findall('cth|ckh|cph|cfh|ch|sh|.',w))
@lru_cache(None)
def parts(w,trim=True):
 if not w:return None
 g=glyphs(w)
 if trim and g[0]=='o':g=g[1:]
 if len(g)<4:return None
 return ''.join(g[:2]),''.join(g[-2:])
def clean(s):
 s=re.sub(r'<[^>]*>',' ',s)
 s=re.sub(r'\[([^\]:]*):[^\]]*\]',r'\1',s)
 s=re.sub(r'\[[^\]]*\]',' ',s)
 s=re.sub(r'\{[^}]*\}','',s)
 return re.sub(r'@\d+;','#',s)
def segments(t):return [x.strip()for x in re.split(r'[.,]',clean(t))if x.strip()]
def lines(tag):
 n='transcripts/'+tag+'.txt'
 b=datafile(n)
 assert inputs[n] in ('bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
 return b.decode('latin-1').splitlines()
def folios():
 z=False;res=defaultdict(list)
 for t in lines('ZL3b-n'):
  if t.startswith('#')or not t.strip():continue
  h=re.match(r'^<(f\d+[rv]\d?)>\s+<!\s*(.*?)>',t)
  if h:z='$I=Z' in h[2];continue
  m=re.match(r'^<(f\d+[rv]\d?)\.[^,]+,[@+=*!&]?L[^>]*>\s*(.*)$',t)
  if z and m:res[m[1]].extend(w for w in segments(m[2]) if re.fullmatch('[a-z]+',w))
 return dict(sorted(res.items()))
def loci(tag):
 q=defaultdict(list)
 for t in lines(tag):
  a=re.match(r'^<(f\d+[rv]\d?)\.(\d+),[@&]Lz>\s*(.*)$',t)
  if not a:continue
  p,n,raw=a.groups()
  words=segments(raw);w=re.sub('[^a-z]','',words[0]) if words else ''
  x=raw.strip()
  y=re.sub(r'^<![0-9]{2}:[0-9]{2}>','',x).strip()
  q[p].append(dict(page=p,locus=int(n),raw=raw,word=w,words=len(words),literal=bool(re.fullmatch('[a-z]+',x)),clean=bool(re.fullmatch('[a-z]+',y))))
 return q
def grids():
 zl=loci('ZL3b-n');it=loci('IT2a-n')
 official=list(csv.DictReader(io.StringIO(read('labels_dataset/zodiac_rings.tsv')),delimiter='\t'))
 assert len(official)==270
 rows=[];oc=Counter();orig={}
 for s,faces in PAGES.items():
  arr=[]
  for p in faces:
   z=zl[p];b=it[p];orig[p]=[len(z),len(b)]
   for i,r in enumerate(z):
    if not r['word']:continue
    w=r['word'];e=parts(w) or ('','')
    meta=(s,p,str(r['locus']),str(len(arr)+1),w,' '.join(glyphs(w)),str(int(w.startswith('o'))),*e)
    ref=tuple(official[len(rows)].values())
    assert meta==ref,(meta,ref)
    t=b[i] if len(b)==len(z)else None
    agree=bool(r['clean']and t and t['clean']and w==t['word'])
    row=dict(**r,sign=s,j=len(arr)+1,page_slot=i+1,it_agree=agree,it_locus=t['locus']if t else None)
    rows.append(row);arr.append(row)
  assert len(arr)==30
 keys={'first':'word','raw':'literal','single':'clean','both':'it_agree'}
 arms={k:{s:[r['word']if r[v]else None for r in rows if r['sign']==s]for s in PAGES}for k,v in keys.items()}
 assert all(len(a)==30 for z in arms.values()for a in z.values())
 index={s:[r for r in rows if r['sign']==s] for s in SIGNS}
 return arms,index,dict(roster=orig,n_ordered_rows=sum(x for x,y in orig.values()),exported=len(rows),
   multi=sum(x['words']>1 for x in rows),no_lowercase_first=sum(not r['word'] for p in orig for r in zl[p]),
   time_tags=sum(bool(re.match(r'^<![0-9]{2}:[0-9]{2}>',r['raw']))for r in rows),
   retained={tag:{s:sum(bool(w)for w in ws)for s,ws in d.items()}for tag,d in arms.items()})
def main():
 a,u,c=target_lists();v,r,m=grids();f=folios();t=table()
 assert all((x is None or len(x)==2 and set(x)<=set(ALPHA)) for d in a.values()for row in d.values()for x in row)
 print(m,'\n',len(f),sum(map(len,f.values())),c)
 export(dict(sha256=inputs,roll=m,authors_34_folio_sizes={k:len(v)for k,v in f.items()},
  equality_grid=dict(exact_all_fields=True,n=270),permitted_unscored=['Libra degree 6'],feria_carry_or_missing_vic=c,
  cell_inventory={r:len({t[r,h,c]for h in DECK for c in ALPHA})for r in ['prefix','suffix']}),'grid.json')
if __name__=='__main__':main()
