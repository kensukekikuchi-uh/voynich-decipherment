#!/usr/bin/env python3
"""Independent frozen-data validation, with explicit physical and semantic limits."""
from collections import Counter,defaultdict
from hashlib import sha256
import csv,gzip,json,re,sys,unicodedata
from pathlib import Path

data, lock, target=map(Path,sys.argv[1:4])
results=json.loads((lock/'results.json').read_text())
manifest=json.loads((lock/'sources.json').read_text())
B={key:data/key for key,v in manifest.items() if 'sha256' in v}
assert len(B)==len(manifest)-1
for k,p in B.items():
 assert sha256(p.read_bytes()).hexdigest()==manifest[k]['sha256'],k

def tsv(n,header,rows):
 with (target/n).open('w',encoding='utf-8') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(header);w.writerows(rows)
def parse_six(source):
 b={}
 if source=='Stolfi-H':
  for ln in gzip.open(B['text16e6.evt.gz'],'rt',encoding='latin1'):
   if not ln.startswith('<f'):continue
   header,sep,body=ln.strip().partition('>')
   if not sep or not header.endswith(';H'):continue
   b[header[1:-2]]=body.lstrip()
 else:
  for ln in B[source].read_text(encoding='latin1').splitlines():
   header,sep,body=ln.strip().partition('>')
   if not sep or not header.startswith('<f') or ',' not in header:continue
   k=header[1:].split(',')[0]
   if re.fullmatch(r'f\d+[rv]\d*\.\d+',k):
    b[k]=body.lstrip()
 return b

targets=[
 ('f16r',12,'f16r.2','f16r.P1.2','otly',1),
 ('f16r',56,'f16r.10','f16r.P2.10','daly',1),
 ('f37r',34,'f37r.5','f37r.P.5','otoly',-1),
 ('f42r',6,'f42r.16','f42r.P3.16','sholy',-1),
 ('f84r',4,'f84r.5','f84r.X.5','loly',0),
 ('f84r',10,'f84r.11','f84r.X.11','otoly',0),
]
allrows=[]
for src in ['m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt','RF1b-er.txt','Stolfi-H']:
 b=parse_six(src)
 for f,num,key,hk,expected,position in targets:
  linekey=hk if src.startswith('Stolfi') else key
  raw=b[linekey]
  text=re.sub('<[%$]>|<![^>]*>|[!%]','',raw).replace('<->','|')
  if src.startswith('Stolfi'):
   text=re.sub(r'-?\{(?:plant|crease|figure)[^}]*\}', '|', text)
   text=re.sub(r'\{[^}]*\}', '', text)
  text=text.strip('. ,=|-')
  z=re.split(r'[.,|]',text)
  word=z[position] if (f,num)!=('f16r',56) else text.split('.')[1]
  reference=next(x for x in results['readings'][src]['slots'] if x[:2]==[f,num])
  assert reference[4:]==[word,word==expected],(src,key,word,reference)
  allrows.append([src,key,num,word,expected,word==expected,'observations only' if num==56 else 'same position'])
tsv('version-crosswalk.tsv',['edition','phys_site','author_position','raw_missing_or_boundary_preserved','coarse_eva_target','direct_match','scope'],allrows)
tot=Counter()
for _,key,_,_,_,positive,_ in allrows:tot[key]+=int(positive)
assert dict(tot)=={'f16r.2':3,'f16r.10':0,'f37r.5':6,'f42r.16':6,'f84r.5':3,'f84r.11':6},tot

M='(?:m|n|gn|mn|mm|nn)'
V='[aeio]*'
H='(?:us|is)'
W='[vbuy]'
# Origin's broad spelling envelope, not an invertible glyph or historical probability model.
patterns={
 '@tly':V+M+V+M+V+M+H, '@toly':V+M+V+M+V+W+V+M+H,
 'eseoly':V+'[fp][aeio]+r{1,2}(?:'+M+')?'+V+W+V+M+H,
 'loly':V+M+V+W+V+M+H, 'daly':V+'l{1,2}'+V+'a'+M+H}
C={k:re.compile(rv) for k,rv in patterns.items()}
norm=lambda x:x.replace('h','').replace('j','i')
def morph(d,l):
 endings=[]
 for entry in B[l].read_text(encoding='latin1').splitlines():
  fields=entry.partition('--')[0].split()
  if len(fields)<10 or fields[0]!='V':continue
  if fields[3:5]!=['PRES','ACTIVE'] or fields[6:8]!=['1','P'] or fields[5] not in ('IND','SUB'):continue
  cls,alt=fields[1:3]
  ind=int(fields[8]); n=int(fields[9])
  end=fields[10].lower() if n else ''
  assert len(end)==n
  endings.append((cls,alt,fields[5],ind,end))
 out=defaultdict(set)
 for line in B[d].read_text(encoding='latin1').splitlines():
  p=line[76:99].split()
  if len(p)<3 or p[0]!='V':continue
  cls,alt=p[1:3]
  for c,a,md,i,end in endings:
   if c not in ('0',cls) or a not in ('0',alt) or not (1<=i<=4):continue
   stem=line[19*(i-1):19*i].strip().lower()
   if stem in ('-','zzz'): continue
   form=stem+end
   if form.isascii() and form.isalpha():
    for k,reg in C.items():
     if reg.fullmatch(norm(form)):out[k].add((form,md))
 return out

outs=[]
for ed,d,l in (
 ('WW2016','m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),
 ('WWlater','m38whitaker.txt','m38inflect.txt')):
 o=morph(d,l)
 for k,b in o.items():
  assert set(results[ed]['compatibility'][k])=={form for form,md in b}
  for m in ['IND','SUB']:
   old={w for w,r in results[ed]['compatibility'][k].items() if any(q[2]==f'PRES ACTIVE {m} 1 P' for q in r)}
   new={f for f,typ in b if typ==m}
   assert old==new,(ed,k,m)
   outs.extend([ed,k,m,w] for w in sorted(new))
tsv('verb-compatible.tsv',['edition','coarse_cipher','mode_PRES_ACTIVE_1PL','surface'],outs)

def mac(x):return ''.join(c for c in unicodedata.normalize('NFD',x.casefold()) if not unicodedata.combining(c))
def neutral(x):return mac(x).replace('v','u')
train={neutral(row[3]) for row in outs}
col=[]
sizes={}
for file in sorted(k for k,v in manifest.items() if v['kind']=='UD'):
 n=0;sid=None
 for ln,line in enumerate(B[file].read_text(encoding='utf-8').splitlines(),1):
  if not line.strip(): sid=None; continue
  if line.startswith('# sent_id = '): sid=line[12:]
  fields=line.split('\t')
  if len(fields)!=10 or not fields[0].isdigit():continue
  n+=1
  if fields[3]=='VERB' and neutral(fields[1]) in train:
   col.append((file,ln,sid,fields[0],fields[1],fields[2],fields[5]))
 sizes[file]=n
assert sum(sizes.values())==results['UD']['n']==903662,sizes
assert {tuple(r[:7]) for r in results['UD']['other_present_first_plural_forms_tagged_VERB']}==set(col)
assert {r[4] for r in col}=={'manemus','monemus'}
for file,v in results['UD']['files'].items():
 assert sizes[file]==v['words']
tsv('UD-clashes.tsv',['corpus_file','line','sent_id','token','form','lemma','analysis'],sorted(col))
print('6 location counts',dict(tot))
print('2 dictionary versions verified: indicative and subjunctive forms, 5 patterns')
print('UD: 903662 positions;',[(r[0],r[4]) for r in col])
