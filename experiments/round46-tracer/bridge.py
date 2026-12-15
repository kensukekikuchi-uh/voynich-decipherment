"""R46 Tracer90 publication/evidence layers. Read text markup only, never downloaded executable content."""
from pathlib import Path
import os,re,json,hashlib,itertools
from lxml import html
from collections import Counter,defaultdict
R=Path(os.getenv('VM_ROOT','..'))
C=Path(os.getenv('VM_ASC','/tmp/voy_cipher/next/lstrong'))
A=Path(os.getenv('VM_INK','/tmp/vm-units'))
files={'IT':R/'calendar/IT2a-n.txt','ZL':R/'ZL3b-n.txt','RF':R/'calendar/RF1b-e.txt','ER':R/'calendar/RF1b-er.txt'}
demo=C/'46tracer.html'
sha=lambda b:hashlib.sha256(b).hexdigest()
def dump(f,x):Path(f).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def asrow(a):
 return sha(' '.join(a).encode())[:16]
def htmlcards():
 data=demo.read_bytes()
 assert sha(data)=='8683ea411c2acb5aed58b1e706439cb5e5ef97c1730b5de8b5d57c09d719ba51'
 assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()=='f1dfb3754ce6b6d54da67b0661ed9f12f8698229'
 b=html.fromstring(data.decode('utf8'));cards={}
 for c in b.xpath('//div[@class="page-card"]'):
  f=c.xpath('.//span[@class="page-num"]')[0].text_content().strip()
  rows=[]
  for z in c.xpath('./div[@class="page-row"]'):
   vm=z.xpath('./div[@class="vm"]')[0].text_content().strip().split()
   dec=z.xpath('./div[@class="dec"]')[0]
   spans=[(i.get('class'),i.text_content().strip())for i in dec.xpath('.//span')]
   rows.append((vm,spans))
  assert f not in cards;cards[f]=rows
 assert len(cards)==12 and sum(map(len,cards.values()))==73
 return cards
cards=htmlcards()
timed={('f100r',1),('f26r',2)}
digs=re.compile(r'@\d{3};')
def rawrows(k):
 sec=None;Q=None
 for s in files[k].read_text().splitlines():
  if not s.startswith('<f'):continue
  if '$I='in s:
   sec=re.search(r'\$I=(\w+)',s)[1];Q=re.search(r'\$Q=(\w+)',s)[1];continue
  match=re.match(r'<((f\d+[rv]\d*|fRos)\.(\d+)),(.)([^>]+)>\s*(.*)$',s)
  if not match:raise AssertionError(s[:32])
  L,f,n,typ,g,a=match.groups()
  face=re.sub(r'\d+$','',f)
  yield dict(locus=L,face=face,n=int(n),page=f,kind=g,flag=typ,raw=a,I=sec,Q=Q)
def normalize(w,which='source'):
 if which=='literal':return re.findall('[a-z]+|[0-9]+',w)
 if which=='no_picture_join':w=w.replace('<->',' ')
 if which=='brace_contents':w=w.replace('{','').replace('}','')
 if which=='keep_codes':
  # Treat code itself as one independent sign, in contrast to extracting its decimal identifier.
  w=re.sub(r'<[^>]*>',' ',w)
  return re.findall(r'@\d{3};|[a-z]+|[0-9]+',w)
 if which=='attached':
  w=re.sub(r'<[^>]*>',' ',w)
  return [p for p in re.split(r'[.,\s]+',w)if p]
 w=re.sub(r'<[^>]*>|\{[^}]*\}|\[[^\]]*\]','',w)
 return re.findall('[a-z0-9]+',w)
def edit(a,b):
 d=list(range(1+len(a)))
 for i,x in enumerate(b,1):
  nxt=[i]
  for j,y in enumerate(a,1):
   nxt.append(min(d[j]+1,nxt[-1]+1,d[j-1]+(x!=y)))
  d=nxt
 return d[-1]
def trace(k,settings):
 faces=defaultdict(list)
 for r in rawrows(k):
  if r['kind']=='P0':faces[r['face']].append((r['locus'],normalize(r['raw'],settings),r['raw']))
 out={}
 for f,rs in cards.items():
  src=faces[f]
  for j,(w,dec)in enumerate(rs):
   tag=f+'#'+str(j+1);pilot=(f,j+1)in timed
   hope=src[j]if j<len(src)else None;wrong=src[(j+1)%len(src)]if src else None
   hits=[L for L,t,_ in src if t==w]
   minD=min((edit(w,t)for L,t,_ in src),default=None)
   closest=[L for L,t,_ in src if edit(w,t)==minD]
   out[tag]=dict(pilot=pilot,paper_groups=len(w),paper_sha16=asrow(w),ordinal_locus=hope and hope[0],
      ordinal_sha16=asrow(hope[1])if hope else None,ordinal_exact=bool(hope and hope[1]==w),
      face_hits=hits,closest=closest,min_edit=minD,shift=bool(wrong and wrong[1]==w),
      pilot_raw=hope[2]if pilot and hope else None)
 return out
def report(out):
 tab={}
 for phase in ['pilot','hold','untouched']:
  x=[r for t,r in out.items() if (r['pilot']if phase=='pilot'else (not r['pilot'] if phase=='hold' else t.split('#')[0]not in ['f26r','f100r']))]
  tab[phase]=[len(x),sum(r['ordinal_exact']for r in x),sum(bool(r['face_hits'])for r in x),sum(r['shift']for r in x)]
 return tab
def digits(k):
 locs=defaultdict(list);f56=[];toc=Counter()
 for r in rawrows(k):
  a=r['raw'];L=r['locus']
  a=re.sub('<[^>]*>',' ',a)
  for x in digs.findall(a):
   toc[x]+=1
   if x in ('@138;','@168;'):locs[x].append(L)
  if '56'in re.findall(r'[a-z0-9]+',digs.sub('X',a)):f56.append(L)
 return dict(displayed_codes=locs,opaque_56=f56,total_high_ASCII=toc.total(),different=len(toc))
if __name__=='__main__':
 source={};rr={};summary={};all_digits={}
 for k in files:
  print(k)
  for mode in ['source','literal','keep_codes','attached','no_picture_join','brace_contents']:
   out=trace(k,mode)
   if mode=='source':rr[k]=out
   summary[k+'-'+mode]=report(out)
   print(mode,*summary[k+'-'+mode].values())
  all_digits[k]=digits(k)
 for t in rr['ZL']:
  found=[k for k in files if rr[k][t]['face_hits']]
  source[t]=' '.join(found)or 'none'
 print('ZL mismatches',[(t,r['closest'],r['min_edit'])for t,r in rr['ZL'].items()if not r['face_hits']])
 print('classes',Counter(v for t,v in source.items()if not rr['ZL'][t]['pilot']))
 print('codes',all_digits)
 dump('source_counts.json',dict(report=summary,digits=all_digits,by_face_hit=source))
 dump('row_audit.json',rr)
