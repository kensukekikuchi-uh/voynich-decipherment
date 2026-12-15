"""Fixed 23-opener concordance; never run publisher code."""
from common import *
import sqlite3
materialize({'core':M,'edition':R,'check':R})
sys.path.insert(0,str(R/'round33-sinhala'))
from key import key
z2=zipfile.ZipFile(M/'m30kb2.zip')
S=(M/'m30paper7.md').read_text().splitlines()
A=zipfile.ZipFile(M/'m30supp6.zip').read('supplementary/RECIPE_FULL_BM_PARALLEL.md').decode().splitlines()
def cells(txt):return [c.strip().strip('*').strip('`')for c in txt.strip('|').split('|')]
def order():
 out=[]
 for line in list(range(859,871))+list(range(872,883)):
  i,folio,opener,category,ref,confidence=cells(S[line-1]);i=int(i)
  bm=[] if ref.startswith('AH ')else list(map(int,re.split(r'[-/]',re.match(r'BM Ch\.(\d+(?:[-/]\d+)?) ',ref)[1])))
  note=1247+i
  p,o,e,t,g=cells(A[note-1])
  assert (folio,opener)==(p,o) and i==len(out)+1
  conf=g.split('— ')[1].split()[0]
  # retain only locator and short prepublished anchors: no prose.
  out.append(dict(i=i,folio=folio,v7line=line,opener=opener,bm=bm,v6line=note,v6confidence=conf,v7confidence=confidence))
 assert [a['folio']for a in out]==[f'f{f}{s}'for f in [*range(103,109),*range(111,117)]for s in ('rv'if f!=116 else'r')]
 return out
from collections import Counter,defaultdict
z=zipfile.ZipFile(M/'m30kb4.zip'); b=z.read('translation/voynich_v20_corpus.db')
db=sqlite3.connect(':memory:');db.deserialize(b);db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON');db.row_factory=sqlite3.Row
assert db.execute("select type from sqlite_master where name='tokens'").fetchone()[0]=='table'
def ask(s,par=()):return [dict(d)for d in db.execute(s,par)]

def first():
 rows={}
 for t in ask("select token_id,folio,section,paragraph,line_no,position,is_label,eva,decoded_v17,decoded_v19,decoded_v20 from tokens where section='RECIPE' order by token_id"):
  if not t['is_label']and re.fullmatch('P[0-9]*',t['paragraph']):rows.setdefault(t['folio'],t)
 return rows
files={'IT':'structure/IT2a-n.txt','ZL':'ZL3b-n.txt','RF':'structure/RF1b-e.txt','RF-reduced':'calendar/RF1b-er.txt'}
def input_heads(pages):
 H=z2.read('data/voynich_eva_transcription.txt').decode('latin1').splitlines()
 heads=defaultdict(dict)
 for n,s in enumerate(H,1):
  m=re.match(r'<(f\d+[rv])\.(P\d*)\.(\d+);H>\s+(\S+)',s)
  if m and m[1]in pages:
   raw=m[4].split('.')[0]
   heads[m[1]].setdefault('H',dict(line=n,raw=raw,ref=s.split()[0],author_preprocessing=raw.replace('!','')))
 for edition,f in files.items():
  lines=(R/f).read_text('latin1').splitlines()
  for n,s in enumerate(lines,1):
   m=re.match(r'<(f\d+[rv])\.(\d+),.P.>\s+(\S+)',s)
   if not m or m[1]not in pages or edition in heads[m[1]]:continue
   tok=re.sub(r'^(?:<%>|<@H=[^>]+>)+','',m[3])
   r=re.match(r'([^.,]+)([.,])',tok)
   assert r,(f,n,s)
   raw,edge=r.groups()
   h=dict(line=n,raw=raw,ref=s.split()[0],boundary=edge)
   if edge==',': h['joined_to_dot']=tok.split('.')[0].replace(',','')
   heads[m[1]][edition]=h
 return heads
def result():
 rows=first(); info=order(); heads=input_heads(rows)
 assert sorted(rows)==[a['folio']for a in info]
 d0,d1=key(),key(z2)
 by=defaultdict(Counter);groups=defaultdict(list)
 for x in info:
  f=x['folio'];v=rows[f];target=x['opener'];eva=v['eva'];h=heads[f]
  assert v['position']==0 and v['line_no']==1 and h['H']['author_preprocessing']==eva
  assert all(s in h for s in files)
  x.update(db=v,editions=h,v17_direct=d0(eva),v17_assisted=d1(eva))
  groups[target].append(f)
  for label,value in [('v17_direct',d0(eva)),('v17_assisted',d1(eva)),('v17_db',v['decoded_v17']),('v19_db',v['decoded_v19']),('v20_db',v['decoded_v20'])]:
   by[label]['eligible']+=1
   by[label]['opener_match']+=int(value==target)
   if value!=target:by[label][f]=value
  for e in files:
   for policy in ('strict','split','join'):
    j=h[e];label=e+'_'+policy
    if policy=='strict'and j['boundary']==',':continue
    raw=j.get('joined_to_dot',j['raw'])if policy=='join'else j['raw']
    if not re.fullmatch('[a-z]+',raw):continue
    out=d1(raw); j['v17_'+policy]=out
    by[label].update(dict(eligible=1,exact_eva=int(raw==eva),opener_match=int(out==target)))
    if out!=target:by[label][f]=out
 dbsha=digest(b); manifest=re.search(r'DB SHA256:\*\* ([a-f0-9]{64})',(M/'m30manifest7.md').read_text())[1]
 return dict(raw_db_sha=dbsha,manifest_db_sha=manifest,same=dbsha==manifest,collisions={k:v for k,v in groups.items()if len(v)>1},opener_spellings=len(groups),v6_conf=Counter(x['v6confidence']for x in info),v7_conf=Counter(x['v7confidence']for x in info),scores=by,rows=info)
if __name__=='__main__':dump(result())

