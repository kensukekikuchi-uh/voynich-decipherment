"""C71-A: dual-view diplomatic / expanded word alignments.
Run from an isolated interpreter with one argument: directory of three BDD XML files.
Only aggregate counts and digests go to stdout. No external retrieval.
"""
from urllib.parse import unquote
import re,hashlib,json,sys,itertools,unicodedata as ud
from collections import defaultdict,Counter
from pathlib import Path
import xml.etree.ElementTree as et
ids=[["B","bamberg-sb-c-6-01-v1.xml","https://gitlab.rlp.net/api/v4/projects/38735/repository/files/tei%2Fmss%2Fbamberg-sb-c-6%2Fbamberg-sb-c-6-01-v1.xml/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8","0ad9b8b7a1145a24b96ee95b841d5e1a5ea558a7c7e092c210406886bebae120"],["F","frankfurt-ub-b-50-01-v1.xml","https://gitlab.rlp.net/api/v4/projects/38735/repository/files/tei%2Fmss%2Ffrankfurt-ub-b-50%2Ffrankfurt-ub-b-50-01-v1.xml/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8","65e2cac7c277f828f6c16fa53b0bdd4709d5d5ca7412a2a8f7389dc81c35ff8e"],["Va","vatican-bav-pal-lat-585-01-v1.xml","https://gitlab.rlp.net/api/v4/projects/38735/repository/files/tei%2Fmss%2Fvatican-bav-pal-lat-585%2Fvatican-bav-pal-lat-585-01-v1.xml/raw?ref=8f8bc91e4bbe9fa931a94f047b61780a4a2f84a8","3182752dcd2b02e397336793e56b484c18aa0a2cf5e7294bbcb37dca933fd143"]]
def h(x):return hashlib.sha256(x).hexdigest()
def read71():
 if not __debug__:raise RuntimeError('Run without -O')
 if len(sys.argv)!=2:raise SystemExit('Use one directory holding the three verified XML inputs')
 out={}
 for w,name,url,d in ids:
  raw=(Path(sys.argv[1])/name).read_bytes()
  assert h(raw)==d
  t=et.fromstring(raw)
  for x in t.iter():x.tag=x.tag.split('}')[-1]
  out[w]=t.find('.//body')
 return out

def dump(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n'
def fp(x):return h(dump(x).encode('ascii'))
def anchors(books):
 allids={}
 refs={}
 for w,book in books.items():
  sel={};ptr={}
  for d in book.iter('div'):
   if d.get('type')!='chapter':continue
   k=d.get('{http://www.w3.org/XML/1998/namespace}id')
   assert k and k not in sel
   sel[k]=d
   ptr[k]={unquote(s.rsplit('#',1)[1])if '#'in s else s for s in d.get('corresp','').split()}
  allids[w]=sel;refs[w]=ptr
 def matches(x,y,id):return refs[x][id]&allids[y].keys()
 tuples=[]
 for bid in allids['B']:
  f=matches('B','F',bid);v=matches('B','Va',bid)
  if len(f)!=1 or len(v)!=1:continue
  t=(bid,next(iter(f)),next(iter(v)))
  names=dict(zip(('B','F','Va'),t))
  if all(matches(x,y,names[x])=={names[y]}for x in names for y in names if x!=y):tuples.append(t)
 return allids,tuples
def normal(s):
 return ud.normalize('NFD',s.lower())
def letter(c):
 v=ud.category(c)
 return v.startswith(('L','M')) or v=='Co'

barrier=(None,None,0)
split=('','',0)
def inside(t):
 if t.tag=='g' and not len(t) and not t.text:return '\x00'
 if t.tag in ('lb','cb','pb'):return ''if t.get('break')=='no' else ' '
 return (t.text or '')+''.join(inside(u)+(u.tail or '')for u in t)
def choice(t):
 if sorted(u.tag for u in t)!=['abbr','expan']:return barrier
 if any(u.get('cert','').lower()not in ('','high','certain','1','1.0')for u in t.iter()):return barrier
 if any(z.tag not in ('g','hi','seg','lb','cb','pb')for u in t for v in u for z in v.iter()):return barrier
 a,e=(normal(inside(t.find(z)).strip())for z in ('abbr','expan'))
 if not a or not e or not all(map(letter,a+e)):return barrier
 return a,e,1

def markers(txt):
 for c in normal(txt or ''):
  yield (c,c,0)if letter(c)else split
def events(t):
 yield from markers(t.text)
 for u in t:
  if u.tag=='choice':yield choice(u)
  elif u.tag=='g' and not u.text and not len(u):yield barrier
  elif u.tag in ('g','hi','seg','sic','orig','abbr'):yield from events(u)
  elif u.tag in ('lb','cb','pb'):
   if u.get('break')!='no':yield split
  elif u.tag in ('pc','num','fw','label','head'):yield split
  elif u.tag not in ('anchor','handShift'):yield barrier
  yield from markers(u.tail)
def slots(p):
 assert all(z is p for z in p.iter('p'))
 group=[];out=[]
 for evt in itertools.chain(events(p),[split]):
  if evt!=split:group.append(evt);continue
  if group:
   if barrier in group:out.append(None)
   else:
    a,e,c=zip(*group);out.append([''.join(a),''.join(e),sum(c)])
   group=[]
 return out
def remove_gold(data):
 return [[[q and q[0]for q in par]for par in sect] for sect in data]
def flat71(data):return [q for sect in data for par in sect for q in par]
def census(xs,T=None):
 ok=[x for x in flat71(xs)if x]
 unq={x[0]for x in ok}
 h=None if T is None else [x for x in ok if x[0] not in T]
 return [len(xs),sum(map(len,xs)),len(flat71(xs)),len(ok),len(unq),sum(len(a)for a,e,c in ok),sum(len(e)for a,e,c in ok),sum(c>0 for a,e,c in ok),sum(a!=e for a,e,c in ok),
  None if h is None else len(h),None if h is None else sum(a!=e for a,e,c in h),fp(remove_gold(xs)),fp(xs)]
def extract71():
 doc,trip=anchors(read71())
 assert list(map(len,doc.values()))==[234,237,234]
 assert len(trip)==233 and fp(sorted(trip))=='9c622ec000d7dab7fcfa27e1aaaddb642b28cdf61034b4e41b57ca73b7587d3f'
 out={'anchors':fp(trip)}
 corp={}
 for j,w in enumerate(('B','F','Va')):
  frames=[[slots(p) for p in doc[w][r[j]].iter('p')]for r in trip]
  t,y=frames[::2],frames[1::2]
  corp[w]=(t,y)
  out[w+'T']=census(t)
  out[w+'Y']=census(y,{v[0]for v in flat71(t)if v})
 return out,corp

def toys71():
 unit=lambda t:slots(et.fromstring('<p>'+t+'</p>'))
 assert unit('Ab<hi>C</hi>d<lb break="no"/>E<lb/>f')==[['abcde','abcde',0],['f','f',0]]
 assert unit('A<choice><expan>DE</expan><abbr><g>x</g></abbr></choice>b')==[['axb','adeb',1]]
 assert unit('n<choice><abbr> o </abbr><expan>j<lb break="no"/>k</expan></choice>P')==[['nop','njkp',1]]
 assert unit('m<note/>n  u<g/>b <supplied>op</supplied> k<anchor/>q')==[None,None,None,['kq','kq',0]]
 assert unit('a<choice><abbr> </abbr><expan>b</expan></choice>u')==[None]
 assert unit('a<choice><abbr>x<choice/></abbr><expan>w</expan></choice>')==[None]
 assert unit('É,\ue057<pc>z</pc>d')==[['e\u0301','e\u0301',0],['\ue057','\ue057',0],['d','d',0]]
 assert unit('abc<!--g-->d<lb break="no"/><g>\u0301</g>')==[['abcd\u0301','abcd\u0301',0]]
 r={x:et.fromstring('<body><div type="chapter" xml:id="'+x+'" corresp="#B #F #Va"/></body>')for x in ('B','F','Va')}
 assert anchors(r)[1]==[('B','F','Va')]
 r['F'][0].set('corresp','Va')
 assert not anchors(r)[1]
 return [10,ud.unidata_version]
