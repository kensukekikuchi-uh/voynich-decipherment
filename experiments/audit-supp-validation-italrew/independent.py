#!/usr/bin/env python3
"""Independent exact public loci, glyph proxy windows, and Hebrew morphology audit."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import json,re,sys
ROOT=Path(sys.argv[1])
Z=Path(sys.argv[2])
ED={
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')}
H='607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a'
U09={'f3r','f9v'}
SHAPE=re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
OK=re.compile('[a-z]+').fullmatch
F={'t','f','cth','cfh'}
G=F|{'k','p','ckh','cph'}
M={'strict':(F,{'l'},{'r'}),'allgallows':(G,{'l'},{'r'}),'either':(G,{'l','r'},{'l','r'})}
allbody={'P0','P1','Pc','Pr','Pt'}

def text_rows(p,dig):
 b=p.read_bytes();assert sha256(b).hexdigest()==dig
 for l in b.decode('utf-8-sig').splitlines():
  if not l.startswith('<'):continue
  id,_,text=l[1:].partition('>')
  loc,sep,code=id.partition(',')
  if not sep or loc.count('.')!=1:continue
  page,N=loc.split('.')
  if not(N.isdigit() and page.startswith('f') and len(code)>=2):continue
  k=re.match(r'f(\d+)[rv]',page)
  if not k:continue
  yield page,int(k[1]),int(N),code,text.strip()

def tokenize(raw,mode):
 # Handle each IVTFF markup as a unit rather than splitting any <-> substrings in remarks.
 s=re.split(r'(<[^>]*>)',raw)
 w=''.join('§' if x in ('<->','<~>') else '' if x.startswith('<') else x for x in s)
 if mode=='join':w=w.replace(',','')
 return [tuple(a.split()) for a in w.replace('.',' ').replace(',',' ').split('§')]

def hit(parts,rev=False):
 z=[(u,i) for i,x in enumerate(parts) for u in SHAPE.findall(x)]
 if rev:z=z[::-1]
 possible=list(combinations(z,3))
 out={}
 for n,(a,b,c) in M.items():
  match=[(x,y,w) for x,y,w in possible if x[0] in a and y[0] in b and w[0] in c]
  if match:out[n]=any(len({t[1] for t in tr})==len(parts) for tr in match)
 return out

def early_scope(rr,mode,roles,lim):
 corpus=defaultdict(Counter); words=defaultdict(lambda:defaultdict(list))
 for page,f,n,c,body in rr:
  if c[1:] not in roles or f>lim:continue
  for idx,s in enumerate(tokenize(body,mode),1):
   if not s:continue
   d=corpus[page]; d['raw']+=len(s);d['plain']+=sum(bool(OK(q)) for q in s)
   for N in range(1,4):
    for j in range(len(s)-N+1):
     k=s[j:j+N]
     if not all(OK(q) for q in k):continue
     d[f'N{N}']+=1
     if N==2:words[page][k].append([n,idx,j+1])
     for rev in (False,True):
      for key,touchesall in hit(k,rev).items():
       k2=f'{key}:{N}:'+('rev' if rev else 'native')
       d[k2]+=1
       if touchesall:d['touch:'+k2]+=1
 def nfaces(k):
  return sum(c[k]>0 for c in corpus.values())
 both=sorted(words['f3r'].keys()&words['f9v'].keys())
 hits=[[list(seq),words['f3r'][seq],words['f9v'][seq]]for seq in both]
 D=('daiin','cthy')
 pairs={p:v[D] for p,v in sorted(words.items()) if D in v}
 keys=['N1','N2','N3','strict:1:native','strict:2:native','strict:3:native','either:1:native','either:3:native','touch:either:3:native',
       'strict:1:rev','either:1:rev']
 return {'faces':len(corpus),'missing_numbered_faces':[f'f{i}{s}' for i in range(1,lim+1) for s in 'rv' if f'f{i}{s}' not in corpus] if lim==56 else [],
         'target':{p:{k:corpus[p][k] for k in ['raw','plain']+keys} for p in sorted(U09)},
         'shared_exact':hits,'exact_other_occurrence_count':sum(len(loc)for p,loc in pairs.items() if p not in U09),
         'exact_other_face_count':len(pairs.keys()-U09),'exact_other_faces':sorted(pairs.keys()-U09),
         'eligibility':{k:sum(c[k]for c in corpus.values())for k in ['raw','plain','N1','N2','N3']},
         'face_opportunity':{k:nfaces(k)for k in keys}}

rs={}
for v,(f,h) in ED.items():
 rr=list(text_rows(ROOT/f,h))
 rec=[]
 count=0
 for p,fnum,n,c,b in rr:
  if p!='f1r':continue
  if c[1:] in {'P0','Pc'}:count+=1
  elif c[1:]=='Pt':rec.append([count,n,c]);count=0
 rs[v]={'f1r_groups_then_pt':rec,'unassigned_body_rows_after_last':count,
        'scopes':{mode+'-'+scope:early_scope(rr,mode,roles,lim)
         for mode,scope,roles,lim in [
           ('split','fixed',{'P0','Pc'},56),
           ('join','fixed',{'P0','Pc'},56),
           ('split','all-body',allbody,56),
           ('split','whole-range',{'P0','Pc'},116)]}}

assert sha256(Z.read_bytes()).hexdigest()==H
heb={}
refs={'Gen.2.2':'השביעי','Gen.10.7':'שבא','Exod.20.10':'השביעי','Prov.24.16':'שבע'}
with ZipFile(Z) as zip:
 for f in zip.namelist():
  if not re.search(r'/wlc/(Gen|Exod|Prov)\.xml$',f):continue
  for verse in ET.fromstring(zip.read(f)).iter('{http://www.bibletechnologies.net/2003/OSIS/namespace}verse'):
   label=verse.get('osisID')
   if label not in refs:continue
   tokens=[i for i in verse if i.tag.endswith('}w')]
   ims=[]
   for j,word in enumerate(tokens,1):
    txt=''.join(word.itertext())
    if re.sub('[^א-ת]','',txt)==refs[label]:
     ims.append([j,txt,word.get('lemma'),word.get('morph')])
   heb[label]=ims
assert [len(heb[x])for x in refs]==[2,1,1,1]
print(json.dumps(dict(book=rs,wlc=heb),indent=2,ensure_ascii=False,sort_keys=True))

