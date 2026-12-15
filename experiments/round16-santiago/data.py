"""Reconstruction from the frozen documents, not an execution/import of the downloaded verifier."""
from pathlib import Path
import os,csv,zipfile,re,io,json,hashlib,itertools,collections
from collections import Counter,defaultdict
from score import sha,evaluate,summarize,CLAIMS,SPECIFIC,hits
from roles import base,GROUP,classify
import numpy as np
ROOT=Path(os.environ.get("SANTIAGO",".."))
def archive():
 z=zipfile.ZipFile(ROOT/'ven.zip');names=z.namelist()
 return [z.read(n).decode("utf-8-sig") for n in names]
def norm(w):
 return re.sub('i+','i',re.sub('e+','e',re.sub('[fpkt]','G',w))).replace('a','o')
def clean_full(raw):
 # Mirror order: remove angle markup, choose the first bracket reading, remove braced text,
 # spaces/hyphens/equals/commas/dots -> cut, other non-lowercase chars -> delete.
 s=re.sub(r'<[^>]*>','',raw)
 s=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',s)
 s=re.sub(r'\{[^}]*\}','',s)
 s=re.sub('[-=,.]',' ',s)
 return re.sub('[^a-z ]','',s).split()
def strict(raw):
 # With both external seams confirmed as hard dots or physical ends, no comma joins or assisted readings.
 s=re.sub(r'^(?:<%>)+|(?:<\$>)+$','',raw.strip())
 return [x if re.fullmatch('[a-z]+',x) else '' for x in s.split('.')]
def parse():
 header={};rows=[]
 for line in (ROOT/'ZL3b.txt').read_text(encoding='utf-8',errors='ignore').split('\n'):
  m=re.match(r'<(f\w+)>\s+<.*?\$I=(\w)',line)
  if m:header[m[1]]=m[2]; continue
  m=re.match(r'<(f\w+)\.(\d+),([^>]+)>\s+(.*)',line)
  if not m:continue
  face,num,tag,raw=m.groups()
  ev=clean_full(raw)
  if not ev:continue
  rows.append((face+'.'+num,face,header[face],tag,raw.strip(),ev,tuple(map(norm,ev)),'P' in tag and len(ev)>=3))
 return rows,header
def printed(doc):
 key={};o={}
 for line in doc.splitlines():
  if line.startswith('## Folio '):
   f=line.split()[2];key[f]=re.findall(r'\x60([A-Z])\x60',line)[0]
   o[f]={'heading':line,'eva':[],'norm':[],'text':[],'labels':[]}
  elif line.startswith('- **EVA ('):o[f]['eva'].extend(line.split(':** ',1)[1].split())
  elif line.startswith('- **119B:'):o[f]['norm'].extend(line.split(':** ',1)[1].split())
  elif line.startswith('- **Venetian / N. Italian:'):o[f]['text'].extend(line.split(':** ',1)[1].split())
  elif line.startswith('- **Label/Wheel ('):
   m=re.fullmatch(r'- \*\*Label/Wheel \(\x60([^\x60]+)\x60\):\*\* \x60([^\x60]+)\x60 → (.+?) — .+',line)
   if not m:raise ValueError(line[:44])
   o[f]['labels'].append((m[1],len(o[f]['eva']),m[2].split()))
   o[f]['eva'].extend(m[2].split())
   o[f]['norm'].extend(map(norm,m[2].split()))
   o[f]['text'].extend(m[3].split())
 return key,o
readme,verifier,dcsv,doc=archive()
entries=list(csv.DictReader(io.StringIO(dcsv)))
allkey={row['Voynich_119B']:row for row in entries}
assert len(allkey)==len(entries)
core={k for k,r in allkey.items() if r['Confidence_Layer'].startswith('Layer_1')}
def gloss(w):return allkey[w]['Venetian_Northern_Italian']
def supports(w):return tuple(float(allkey[w][k]) for k in ('ZL3b_Bootstrap_Support','v101_Bootstrap_Support'))
dual={k for k in core if min(supports(k))>=.12}
assert set(GROUP)<={base(gloss(k)) for k in core}
mapped,printed_text=printed(doc)
records,sections=parse()
def cov(rs):
 cnt=Counter(w for r in rs for w in r[6])
 def num(keys):return int(sum(cnt[t] for t in keys))
 return {'rows':len(rs),'tokens':sum(cnt.values()),'types':len(cnt),'L1':num(core),'L1_joint':num(dual),'L2':sum(n for w,n in cnt.items()if w in allkey and allkey[w]['Confidence_Layer'].startswith('Layer_2')),'L3':sum(n for w,n in cnt.items()if w in allkey and allkey[w]['Confidence_Layer'].startswith('Layer_3')),'all':num(allkey)}
def sample(section,panels=sections,keep=core,clean=False):
 out=[]
 for loc,face,sec,tag,raw,ev,ws,p in records:
  if p and panels[face] in section:
   if clean:ws=[norm(x) if x else '!' for x in strict(raw)]
   out.append((loc,[(w,gloss(w)if w in keep else '?')for w in ws]))
 return out
def pair_examples(sets):
 out={}
 for name,a in sets.items():
  lines=[]
  for x,r in a:
   q=[classify(w)[1]for c,w in r]
   for i,(l,h) in enumerate(zip(q,q[1:])):
    if (l,h) in [('vino','bianco'),('olio','rosato'),('acqua','caldo'),('acqua','rosato')]:lines.append((x,i+1,l,h))
  out[name]={'present':lines,'singles':{' '.join((k,)):sum(1 for _,row in a for c,w in row if classify(w)[1]==k)for k in ['vino','bianco','olio','rosato','acqua','caldo']}}
 return out
def alignment():
 z=defaultdict(list);u=defaultdict(list);p=defaultdict(list);h=defaultdict(list)
 for loc,f,sec,tag,raw,ev,words,par in records:
  for t,w in zip(ev,words):
   z[f].append(t);u[f].append(w);p[f].append(('**'+gloss(w)+'**') if w in core else gloss(w));h[f].append(loc)
 out=defaultdict(list)
 for f,o in printed_text.items():
  if o['eva']!=z[f]:
   out['eva'].append(f)
  if o['norm']!=u[f]:out['norm'].append(f)
  if o['text']!=' '.join(p[f]).split():out['italian'].append(f)
  if sum(t in core for t in u[f])!=int(o['heading'].split('Verified: '+chr(96))[1].split('/')[0]):out['header'].append(f)
 return dict(out)
if __name__=='__main__':
 print('parse',len(records),len(printed_text),len(mapped),len(sections))
 for typ,rs in [('All',records),('paragraph',[r for r in records if r[-1]]),('other',[r for r in records if not r[-1]])]:print(typ,cov(rs))
 try:print('alignment',[(k,len(v),v[:4])for k,v in alignment().items()])
 except Exception as e: print(str(e)[:100])
 for r in records:
  if r[1]=='f10v':print(r[0],all(x in core for x in r[6]),all(strict(r[4])),[(x,gloss(x))for x in r[6] if x not in core])

