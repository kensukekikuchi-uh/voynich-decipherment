"""Direct R53 computations. Read sibling code through a pinned, locally verified path."""
import os,sys,hashlib,json,itertools,statistics,tempfile,subprocess,math
from pathlib import Path
from collections import Counter,defaultdict,deque
scratch=Path.cwd()
p52=Path(os.environ['VM_ROOT']).resolve()/'round52-piko'
sums=(p52/'SHA256SUMS').read_bytes()
assert hashlib.sha256(sums).hexdigest()=='327a2b924c6303416ed3e3931c2710dd034002fb3f1f7397a81a7d3da2749391'
for ln in sums.decode().splitlines():
 h,f=ln.split('  ')
 assert hashlib.sha256((p52/f).read_bytes()).hexdigest()==h
sys.path.insert(0,str(p52))
os.chdir(p52)
from native import native_groups
from certify import calculate,checktoy,pattern
from bound import paircodes,alphabet
from parentheses import hist,segments,markup,fold,unicodedata
from common import *
os.chdir(scratch)
ed53={'Torat':'53Mish1.json','Wiki':'53Wiki.json'}
def alphafields():
 print('letter order',' '.join(str(ord(i))for i in K['R49']),flush=True)
def calendar(edition):
 p=C/ed53[edition];o=json.loads(p.read_text())
 assert o['ref']=='Mishneh Torah, Sanctification of the New Month'
 e=o['versions'][0];assert e['language']=='he'and len(e['text'])==19
 assert e['versionTitle']=={'Torat':'Torat Emet 363','Wiki':'Wikisource Mishneh Torah'}[edition]
 seq={};ns=[]
 for n,chap in enumerate(e['text'],1):
  ns.append(len(chap))
  for k,s in enumerate(chap,1):
   assert isinstance(s,str)
   z=markup.unescape(re.sub('<[^>]*>','',s));z=''.join(x for x in unicodedata.normalize('NFC',z) if not unicodedata.category(x).startswith('M')).translate(fold)
   parts,idx,op,cl=segments(z);assert op+cl==0
   for j,w in enumerate(parts):seq[n,k,j+1]=w
 sign={'name':o['ref'],'book':o['indexTitle'],'version':e['versionTitle'],'language':e['language'],'license':e['license'],'source':e['versionSource'],'chapter_depth':ns,'raw_sha':sha(p.read_bytes()),'content_sha':sha(json.dumps(e['text'],ensure_ascii=False,separators=(',',':')).encode()),'url':'https://www.sefaria.org/api/v3/texts/Mishneh_Torah,_Sanctification_of_the_New_Month?version=hebrew'+('%7CWikisource%20Mishneh%20Torah'if edition=='Wiki'else ''),'filename':p.name}
 return seq,sign
def reference():
 _,dictionary,_,nos=hist();assert not nos
 return {k:v for k,v in dictionary.items()if not k.startswith('Deut')}
def physical(ed,split,rev,key=None):
 data={}
 tags={}
 for f in 'rv':
  p='f58'+f
  for n,kind,raw in page(p,ed):
   if kind not in ('P0','Pc'):continue
   base=native_groups(raw,split=split);words=[scan(w,K['EVA'])for w in base]
   if rev:
    words=[x[::-1]if x else None for x in words[::-1]];base=base[::-1]
   name=p+'.'+str(n)
   data[name]=[tuple(a)if a else None for a in words];tags[name]=[k+1 for k,x in enumerate(words)if not x]
 assert len(data)==80
 return data,tags
def physq(data):
 return [(k,j+1,(a,b)if a and b else None)for k,u in data.items()for j,(a,b)in enumerate(zip(u,u[1:]))]
def real(n,t):
 return [ (r,j+1,(a,b)) for r,row in t.items()if n=='all' or (n=='1-10')==(r[0]<=10) for j,(a,b) in enumerate(zip(row,row[1:]))]
def pos(s,idx,ref):
 # Full within-register overlap; collect only location references for exact occurrences.
 d={}
 for label in ('all','1-10','11-19'):
  pairs=real(label,s)
  hits=[(key,j,idx[v]) for key,j,v in pairs if v in ref]
  d[label]={'first':hits[:1],'total':len(pairs),'matches':len(hits),'units':sum(r[0]<=10 if label=='1-10'else r[0]>=11 if label=='11-19'else True for r in s)}
 return d
def matchlen(q,test,ref):
 pool=defaultdict(deque)
 for k,p,w in real('all',test):pool[tuple(map(len,w))].append((k,p,w in ref))
 found=[];available=[];hits=0
 for i,(loc,j,v)in enumerate(q):
  if v is None: continue
  lengths=tuple(map(len,v))
  if pool[lengths]:
   a,b,g=pool[lengths].popleft();hits+=g;available.append(i);found.append([a,b,g])
 return {'n':len(found),'hits':hits,'selected_digest':sha(dump(found).encode())},available
def phases(data,tt,ref,block='all'):
 req=[len(z) for z in data.values()]
 rows=[t for k,t in tt.items()if block=='all'or (k[0]<=10 if block=='1-10'else k[0]>=11)]
 length=len(rows);correct=[]
 for start in range(length):
  cursor=start;hits=0;ok=True
  for ln in req:
   while cursor<start+length and len(rows[cursor%length])<ln:cursor+=1
   if cursor==start+length:ok=False;break
   t=rows[cursor%length]
   hits+=sum(tuple(t[i:i+2])in ref for i in range(ln-1));cursor+=1
  if ok:correct.append(hits)
 c={'eligible':len(correct),'starts':length,'denominator':sum(req)-len(req)}
 if correct:c.update({'first':correct[0],'min':min(correct),'median':statistics.median(correct),'max':max(correct),'hist':dict(Counter(correct))})
 return c
def regular(q,ref,ref_loc):
 d={}
 for v in ['R49','R50']:
  hits=[]
  for loc,j,pair in q:
   if pair is None:continue
   a=tuple(render(u,v)for u in pair)
   if a in ref:hits.append((loc,j,ref_loc[a]))
  d[v]=hits
 return d
def getref():
 ref=reference();loc={}
 for k,t in ref.items():
  for j,u in enumerate(zip(t,t[1:])):loc.setdefault(tuple(u),(k,j+1))
 assert sum(map(len,ref.values()))==278009
 return ref,loc
def main():
 ref,loc=getref();S={};evidence={};st={}
 for code in ed53:
  s,version=calendar(code);S[code]=s;evidence[code]=version;st[code]=pos(s,loc,loc)
  print(code,st[code],flush=True)
 data={}
 for ed,split,rev in itertools.product(editions,[True,False],[False,True]):
  name=ed+('-S' if split else '-J')+('-R' if rev else '-F')
  rows,tags=physical(ed,split,rev);q=physq(rows);N=len(q);M=sum(m is None for k,i,m in q);d={'n':N,'missing':M,'n_words':len(rows)+N,'word_unknown':{u:t for u,t in tags.items()if t},'Pubs':regular(q,loc,loc),'lines_digest':sha(dump(rows).encode())}
  d['calendars']={}
  for code,test in S.items():
   stats,ix=matchlen(q,test,loc)
   d['calendars'][code]={'length':stats,'phase':{block:phases(rows,test,loc,block)for block in ['all','1-10','11-19']}}
  data[name]=d
  cv=d['calendars']['Torat']
  print(name,N,M,[len(t)for t in d['Pubs'].values()],cv['length']['hits'],cv['length']['n'],[r.get('min') for r in cv['phase'].values()],flush=True)
 save('calendar.json',{'edition':evidence,'actual':st,'analysis':data,'n_ref_units':len(ref),'n_ref_unique':len(loc)})
if __name__=='__main__': main()
