"""Diagnose one reproducible segmentation difference, not general emendation.
No author code is run. Reconstruct V2 database pass (scripts/build_database.py:96–125),
translation pass (scripts/translate_book_v17.py:83 > h12_decoder.py:361–421),
and a literal-plant diagnostic. Use the V2 vocabulary variant for all three."""
from common import *
import sqlite3
materialize({'core':M,'check':R})
sys.path.insert(0,str(R/'round33-sinhala'))
from key import key
from collections import Counter,defaultdict
z=zipfile.ZipFile(M/'m30kb4.zip'); b=z.read('translation/voynich_v20_corpus.db')
db=sqlite3.connect(':memory:');db.deserialize(b);db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON');db.row_factory=sqlite3.Row
assert db.execute("select type from sqlite_master where name='tokens'").fetchone()[0]=='table'
def ask(s,par=()):return [dict(d)for d in db.execute(s,par)]

z2=zipfile.ZipFile(M/'m30kb2.zip')
v17=key(z2)
def addr(x):
 return (x['folio'],x['paragraph'],x['line_no'],x['position'])
rows=ask('select token_id,folio,paragraph,line_no,position,is_label,eva,decoded_v17 from tokens order by token_id')
obs={addr(x):x['eva']for x in rows}
assert len(rows)==len(obs)
def parse(raw,mode):
 if mode=='reader':
  m=re.match(r'^<(f[0-9]+[rv][0-9]*)\.(\w+)\.(\d+);H>\s+(.*)', raw.rstrip())
 else:
  m=re.match(r'^<(f[0-9]+[rv][0-9]*)\.([A-Za-z]+[0-9]*)\.(\d+);H>\s+(.*)',raw)
 if not m:return
 page,para,num,s=m.groups();p=(page,para,int(num))
 if mode=='plant':
  s=s.replace('-{plant}','.')
 x=re.sub(r'\{[^}]*\}', '',s)
 if mode=='reader':
  x=re.sub(r'[-=]',' ', re.sub(r'[?!*]','',x))
  words=[w.strip()for w in x.split('.')if re.fullmatch('[a-z]+',w.strip())]
 else:
  x=re.sub(r'@\d+;','',re.sub('<[^>]*>', '',x))
  words=[re.sub('[^a-zA-Z]','',w).lower() for w in x.split('.')]
  words=[w for w in words if w]
 return p,words
def summary(m):
 tokens=[(pg,w,v17(w))for (pg,_,_),wlist in m.items()for w in wlist]
 def figures(q):
  return {'total':len(q),
          'written':{a:sum(y==a for _,y,_ in q)for a in ['choky','chokchy','chololy','chyky']},
          'v17':{a:sum(y==a for _,_,y in q)for a in ['ch-uga','ch-aga','ch-ulula']}}
 return {'nonempty_lines':sum(bool(x)for x in m.values()),'all':figures(tokens),'f49v':figures([x for x in tokens if x[0]=='f49v']),'f29r':figures([x for x in tokens if x[0]=='f29r'])}
src='data/voynich_eva_transcription.txt'
lines=z2.read(src).decode('latin1').split('\n')
maps={};internal=Counter()
r={'sha256':{x:digest(z2.read(x))for x in [src,'scripts/h12_decoder.py','scripts/translate_book_v17.py','scripts/build_database.py']}}
for mode in ('database','reader','plant'):
 d={};maps[mode]=d
 for raw in lines:
  pt=parse(raw,mode)
  if not pt:continue
  p,words=pt
  assert p not in d
  d[p]=words
  if mode=='database'and '-{plant}'in raw:internal[raw.count('-{plant}')]+=1
 r[mode]=summary(d)
 line=d['f49v','P',20]
 r[mode]['f49v.P.20']=[[a,v17(a)]for a in line]
 r[mode]['f49v_last_group']=line[-1]if line else None
d=maps['database']
exp={(*p,i):w for p,words in d.items()for i,w in enumerate(words)}
diff=sorted(k for k in obs.keys()|exp.keys()if obs.get(k)!=exp.get(k))
r['database_vs_release']={'n':len(exp),'release':len(obs),'different':len(diff),'first5_keys':diff[:5],'same_order':list(exp.items())==list(obs.items()),
 'label_neq_one_word':sum((row['is_label']==1)!=(len(d[addr(row)[:3]])==1)for row in rows if addr(row) in exp)}
r['literal_occurrences_per_line']=internal
r['plant_vs_database_changed_lines']=sum(a!=maps['plant'][k]for k,a in d.items())
r['all_plant_changed_match_slots']=[]
for k,a in d.items():
 after=maps['plant'][k]; before=a
 if before==after:continue
 def hit(words):
  return [(w,v17(w)) for w in words if v17(w) in ('ch-uga','ch-aga','ch-ulula')]
 if hit(before)!=hit(after):r['all_plant_changed_match_slots'].append([k,hit(before),hit(after)])
t='f49v.P.20;H'
r['v2_verbatim_locus']=next(x for x in lines if x.startswith('<'+t+'>'))
r['f49v_v4_tokenids']=[x['token_id']for x in rows if addr(x)[:3]==('f49v','P',20)]
r['f49v_v4_actual']=[[x['eva'],x['decoded_v17']]for x in rows if addr(x)[:3]==('f49v','P',20)]
r['f49v.40_4_editions']={}
for f in ['ZL3b-n.txt','structure/IT2a-n.txt','structure/RF1b-e.txt','calendar/RF1b-er.txt']:
 p=R/f;r['f49v.40_4_editions'][p.name]=next(x.split('>')[1][-30:]+ '>'+x.split('>')[2] for x in p.read_text('latin1').splitlines()if x.startswith('<f49v.40,'))
# Regression control for ordinary dot-separated tokens and a known figure marker.
for variant in maps:
 assert parse('<f9v.P.4;H> cat.dog=',variant)[1]==['cat','dog']
assert [parse('<f9v.P.4;H> cat!dy-{plant}dots-',m)[1]for m in maps]==[['catdydots'],[],['catdy','dots']]
dump(r)

