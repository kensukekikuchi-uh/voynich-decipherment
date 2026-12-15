#!/usr/bin/env python3
"""Word-final glyph ranking and deterministic occupancy bounds; no lexical reading."""
import collections
import hashlib
import itertools
import json
import math
import pathlib
import re
import sys
import unicodedata

here, root, latin, vernacular = map(pathlib.Path,sys.argv[1:])
sha=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()
assert sha(here/'PLAN.md')=='ef77822d504564190e843d38ea8f6abf138f948a27a7dc2715c7dc54a7c4236b'
lock=json.loads((here/'input-lock.json').read_text())
for base,k in ((root,'native'),(latin,'latin'),(vernacular,'vernacular')):
 for f,want in lock[k].items(): assert sha(base/f)==want,(base,f)
def native(path,commas=False):
 out=collections.defaultdict(collections.Counter)
 q=None
 for s in path.read_bytes().decode('latin1').splitlines():
  mm=re.match(r'^<f\d+[rv]\d*>\s*<!\s*\$Q=(\w)',s)
  if mm:q=mm.group(1)
  if q not in ('C','M','T'):continue
  mm=re.match(r'^<f\d+[rv]\d*\.\d+,.[P]0>\s*(.+)',s)
  if not mm:continue
  if '<->' in s or '<~>' in s:content=mm.group(1).replace('<->','|').replace('<~>','|')
  else:content=mm.group(1)
  content=re.sub(r'<[^>]*>','',content)
  for tok in re.split(r'[.|,]' if commas else r'[.|]',content):
   tok=tok.strip()
   if not tok:continue
   out[q]['groups']+=1
   if not re.fullmatch(r'[a-z]+',tok):
    out[q]['opaque']+=1
   else:
    out[q]['last:'+tok[-1]]+=1
 out['CMT']=out['C']+out['M']+out['T']
 return out
vowels='aeiou'
def norm(s):
 s=''.join(x for x in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(x)!='Mn')
 return s.replace('œ','oe').replace('æ','ae')
def textwords(s):
 # Roman letters after explicit NFD accent processing; no alternates chosen from context.
 # Surface text instead of ordinary split UD words keeps contractions as printed.
 return re.findall(r'[a-z]+',norm(s))
tail=['m','um','s','e','que']
def corpora(inputs,base):
 bank=collections.defaultdict(collections.Counter)
 for fs in inputs:
  text=None
  sid=None
  ref=None
  def add():
   if text is None:return
   if fs.startswith('la_udante'):
    k='Dante/'+sid.split('-',1)[0]
   elif fs.startswith('la_ittb'):
    if not ref or 'ittb-scg-' not in ref:return
    k='Thomas-Aquinas/SCG'
   elif fs.startswith('la_llct'):
    k='Late-Latin-charters'
   elif fs.startswith('it_old'):
    k='Dante/Comedy-old-Italian'
   elif fs.startswith('fro_altm'):
    k='Norman-legal-old-French'
   else:raise ValueError(fs)
   row=bank[k]
   row['sentences']+=1
   for w in textwords(text):
    row['last:'+w[-1]]+=1
    for s in tail:
     if w.endswith(s):row['suffix:'+s]+=1
  for raw in (base/fs).read_text().splitlines()+['']:
   if not raw:
    add()
    text=sid=ref=None
   elif raw.startswith('# text = '):text=raw[9:]
   elif raw.startswith('# sent_id = '):sid=raw[12:]
   elif raw.startswith('# reference = '):ref=raw[14:]
 return bank
def dist(c):
 a={k[5:]:v for k,v in c.items() if k.startswith('last:')}
 return sum(a.values()),a
def merge(m,pairs):
 c=dict(m)
 for k,z in pairs:
  c[k]=c.get(k,0)+c.get(z,0)
  c.pop(z,None)
 return c
def ranked(a,b):
 def norm(a):
  t=sum(a.values())
  return sorted((n/t for n in a.values()),reverse=True)
 x,y=norm(a),norm(b)
 R=max(26,len(x),len(y))
 x=x+[0.0]*(R-len(x));y=y+[0.0]*(R-len(y))
 def h(p,q):
  return sum(a*math.log2(2*a/(a+b)) for a,b in zip(p,q) if a)
 return [round(.5*sum(abs(a-b) for a,b in zip(x,y)),9),round(.5*(h(x,y)+h(y,x)),9)]
def variants(pc,counts,n):
 r={}
 for pair in itertools.combinations('ylnr',2):
  leftover=sorted(set('ylnr')-set(pair))
  for mw,ew in (leftover,leftover[::-1]):
   a=(counts.get(mw,0)/n,sum(counts.get(z,0) for z in pair)/n,counts.get(ew,0)/n)
   r[f'{mw}:m,{"".join(pair)}:s,{ew}:e']=round(sum(max(0,x-y) for x,y in zip(a,pc)),9)
 return r
def difference(cs,n,A,strict=False,pool=False):
 N,a=dist(A)
 pc=(A[f'suffix:{"um" if strict else "m"}']/N,A['suffix:s']/N,A['suffix:e']/N)
 target=(cs.get('y',0)/n,(cs.get('n',0)+cs.get('r',0))/n,(cs.get('l',0)+(cs.get('e',0)if pool else 0))/n)
 gaps=[max(0,x-y) for x,y in zip(target,pc)]
 exc=[round(g,9) for g in gaps]
 controls=variants(pc,cs,n) if not strict and not pool else {}
 return {'native_m_s_e':target,'control_m_s_e':pc,'mass_excess_m_s_e':exc,
  'lower_bound':round(sum(gaps),9),
  'max_share_y_compatible':round(min(1,pc[0]/target[0]),9) if target[0] else 1,
  'same_four_pool_assignments':controls}
def synthetic(a):
 N,c=dist(a)
 y=c.get('m',0);s=c.get('s',0);e=c.get('e',0)
 comp={'y':y,'n':s//2,'r':s-s//2,'l':e,'z':N-y-s-e}
 assert difference(comp,N,a)['lower_bound']==0.0
 for change in (0,10):
  if comp['z']<change:continue
  counter=comp|{'y':comp['y']+change,'z':comp['z']-change}
  assert abs(difference(counter,N,a)['lower_bound']-change/N)<1e-8
 return [N,y,s,e]
assert textwords('Dicíque! hæc l\'homme œcumenicus')==['dicique','haec','l','homme','oecumenicus']
assert merge({'n':3,'p':7,'r':2},[('n','r')])=={'n':5,'p':7}
assert ranked({'a':55,'b':33,'c':12},{'x':55,'z':33,'w':12})==[0.0,0.0]
A=corpora(lock['latin'],latin)
A.update(corpora(lock['vernacular'],vernacular))
for k in ('Dante/Mon','Dante/DVE','Thomas-Aquinas/SCG','Late-Latin-charters'):assert k in A,k
B={key: {'N':dist(c)[0], 'sentences':c['sentences'],'end_hist':dist(c)[1],
    'suffix':{x:c[f'suffix:{x}'] for x in tail}, 'synthetic_zero_and_10_relabel_control':synthetic(c)}
   for key,c in A.items()}
V={k:{bound:native(root/f,bound=='comma_split') for bound in ('clear_dots','comma_split')}
   for k,f in (('ZL','ZL3b-n.txt'),('IT','structure/IT2a-n.txt'))}
res={}
for v,G in V.items():
 res[v]={}
 for mode,grp in G.items():
  res[v][mode]={}
  for q,c in grp.items():
   N,X=dist(c)
   assert N==c['groups']-c['opaque'] and N>0
   cell={'N':N,'groups_before_clear_filter':c['groups'],'opaque':c['opaque'],'end_hist':X,'comparisons':{}}
   for label,a in A.items():
    _,Y=dist(a)
    row={'rank_only_TV_JSD':[ranked(merge(X,p),Y) for p in ([],[('n','r')],[('n','r'),('l','e')])]}
    if label not in ('Dante/Comedy-old-Italian','Norman-legal-old-French'):
     row['anchored']={nm:difference(X,N,a,strict,pool) for nm,strict,pool in (
      ('last_m_s_e',False,False),('last_m_s_e+pooled_l_e',False,True),('last_um_s_e',True,False),('last_um_s_e+pooled_l_e',True,True))}
    cell['comparisons'][label]=row
   res[v][mode][q]=cell
print(json.dumps({'comparands':B,'native_groups':res},indent=2,ensure_ascii=False,sort_keys=True))
