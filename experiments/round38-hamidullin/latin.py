"""Coarse-form collisions in real Latin and a fixed inflection table; no contextual/VMS fitting."""
import contextlib,io,json,os,re
from collections import Counter
from pathlib import Path
from xml.etree.ElementTree import parse
with contextlib.redirect_stdout(io.StringIO()):
 from probe import root,scorelatin,norm
def ud(path):
 for line in path.open():
  p=line.strip().split('\t')
  if len(p)!=10 or not p[0].isdecimal(): continue
  t=norm(p[1])
  if re.fullmatch('[a-z]+',t):yield t
def pog(path):
 for lem in parse(path).getroot().findall('.//{*}body//{*}lem[@wit="#Transcription"]'):
  t=norm(''.join(lem.itertext())).strip()
  if re.fullmatch(r'facetia [ivxlc]+[.]?',t):continue
  yield from (s for s in re.findall(r'\b[a-z]+\b',t))
def stats(tr,te,loose):
 d={}
 for ch in 'io':
  top=''; da=[]
  for b in (tr,te):
   c=Counter({k:v for k,v in b.items() if scorelatin(k,loose)==ch})
   da.append(dict(n=c.total(),variants=len(c),ali=c['ali'+ch],hal=c['hal'+ch],unigram_oracle=max(c.values(),default=0),selected=top,transfer=c[top]))
   if not top and c:top=min(c,key=lambda k:(-c[k],k))
  d[ch]=da
 return dict(train=tr.total(),test=te.total(),byEnd=d)
def compare(loose):
 tr,te=Counter(),Counter()
 corp={}
 for code in ('ittb','udante','llct','proiel','perseus'):
  a,b=[Counter(ud(root/f'la_{code}-ud-{group}.conllu')) for group in ('train','test')]
  tr+=a;te+=b;corp[code]=stats(a,b,loose)
 corp['pooled_UD']=stats(tr,te,loose)
 poggio=Counter(w for i in (5,13,27,54,81) for w in pog(root/f'm38pog{i}.xml'))
 corp['transfer_UD_to_Poggio']=stats(tr,poggio,loose)
 return corp
def whitaker():
 stems=[]
 for line in (root/'m38whitaker.txt').read_text(encoding='latin-1').splitlines():
  if len(line)<86:continue
  root1=line[:19].strip()
  if root1 not in ('hal','ali'):continue
  stems.append([line[k:k+19].strip() for k in (0,19,38,57)]+[line[76:86].split()])
 def form(word):
  matches=[]
  for row in (root/'m38inflect.txt').read_text(encoding='latin-1').splitlines():
   p=row.split('--')[0].split()
   if not p or p[0] not in ('N','ADJ','V') or len(p)<10:continue
   j={'ADJ':7,'V':8,'N':6}[p[0]]
   if not p[j].isnumeric() or not p[j+1].isnumeric() or not 1<=int(p[j])<=4:continue
   for st in stems:
    tag=st[-1]
    if tag[0]=="N": continue  # restrict to the hypothesized adjective and verb
    if not (p[0]==tag[0] and p[1] in ('0',tag[1]) and p[2] in ('0',tag[2])):continue
    inf=p[j+2] if int(p[j+1])>0 else ''
    if st[int(p[j])-1]+inf==word:matches.append(' '.join(p[:j+1]))
  return matches
 return {'base_entries':stems,'direct_stem_plus_inflections':{word:form(word) for word in ('hali','halo','alii','alio')}}
print(json.dumps(dict(strict=compare(False),loose=compare(True),WW=whitaker()),indent=1,ensure_ascii=False))
