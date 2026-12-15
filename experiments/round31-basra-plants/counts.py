"""Exact role-aware count reconstruction, official V7 paper / bundled V4 database.
Cross-edition spelling sensitivity. No species labels are assigned in this script.
"""
from common import *
import sqlite3
materialize({'core':M,'edition':R,'check':R})
sys.path.insert(0,str(R/'round33-sinhala'))
from key import key
from collections import Counter,defaultdict
z=zipfile.ZipFile(M/'m30kb4.zip'); b=z.read('translation/voynich_v20_corpus.db')
db=sqlite3.connect(':memory:');db.deserialize(b);db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON');db.row_factory=sqlite3.Row
assert db.execute("select type from sqlite_master where name='tokens'").fetchone()[0]=='table'
def ask(s,par=()):return [dict(d)for d in db.execute(s,par)]

article=(M/'m30paper7.md').read_text()
manifest=(M/'m30manifest7.md').read_text()
v=article.splitlines()
assert 'chololy' in v[1101] and 'choky/chokchy' in v[1102] and '57 tokens' in v[1102]
claim=['ch-uga','ch-ulula','ch-aga']
written={'ch-uga':['choky','chokchy'],'ch-ulula':['chololy'],'ch-aga':['chyky']}
stems=set(sum(written.values(),[]))
named='fig-tree (Ficus racemosa)'
releases={'standalone':key(),'supplied':key(zipfile.ZipFile(M/'m30kb2.zip'))}
declared=re.search(r'DB SHA256:\*\*\s*(\w{64})',manifest)[1]
meta=dict(database=digest(b),manifest=declared,identical=declared==digest(b))
ss=ask('select token_id,folio,section,paragraph,line_no,position,is_label,eva,decoded_v17,decoded_v19,decoded_v20,meaning,meaning_fixed,tier_source,evidence_tier from tokens order by token_id')
d17='decoded_v17'
def tally(rs,k):return Counter(str(d[k])for d in rs)
def counts(rs):
 return dict(n=len(rs),faces=len(set(d['folio'] for d in rs)),by_eva=tally(rs,'eva'),by_section=tally(rs,'section'),by_tier=tally(rs,'evidence_tier'),labels=sum(d['is_label']==1 for d in rs))
def gloss(x):
 if x==named:return 'target_F'
 if 'nuga without n-' in str(x):return 'nuga_or_other'
 if 'PHARMA variant: ch-aga' in str(x):return 'variant_ch_aga'
 if str(x).startswith('Terminalia bellirica'):return 'target_T_with_suffix' if '+' in x else 'target_T'
 if 'unidentified' in str(x):return 'unidentified'
 if 'ugura/ugula'in str(x):return 'unrelated'
 return 'other'
def info(d): 
 x={k:s for k,s in d.items() if k not in ('meaning','meaning_fixed','tier_source')}
 x.update(before=gloss(d['meaning']),fixed=gloss(d['meaning_fixed']))
 return x
O={'meta':meta,'db_size':len(ss),'section_sizes':tally(ss,'section'),'comparison':{},'forward':{},'editions':{}}
V=tally(ss,'eva')
for code,decode in releases.items():
 a={w:decode(w) for w in V}
 O['forward'][code]={'tokens_by_snd':{snd:{w:V[w]for w in sorted(V)if a[w]==snd}for snd in claim},
  'words':{w:a[w] for w in sorted(stems|{'chykchy'})},
  'assignments':decode.vocab,
  'difference_tokenids':[d['token_id'] for d in ss if a[d['eva']]!=d[d17] and (a[d['eva']]in claim or d[d17]in claim)]}
L=[]
for snd in claim:
 whole=[d for d in ss if d[d17]==snd];L+=whole
 u=[d for d in ss if d['eva']in written[snd]]
 spec=[d for d in whole if d['meaning_fixed']==named]
 O['comparison'][snd]={'written':counts(u),'written_v17':tally(u,d17),'sound':counts(whole),
 'later_columns':{str(i):tally(whole,'decoded_v'+str(i)) for i in [19,20]},
 'by_word_and_fixed_role':Counter(d['eva']+' '+gloss(d['meaning_fixed'])for d in whole),
 'rows':[info(d) for d in whole]}
 if snd=='ch-uga':
  O['comparison'][snd].update(fixed=counts(spec),written_fixed=counts([d for d in u if d['meaning_fixed']==named]),before=counts([d for d in whole if d['meaning']==named]))
 O['comparison'][snd]['folio_subsets']={f:[d['token_id']for d in whole if d['folio']==f] for f in ['f3r','f18r','f29r','f49v','f88v','f99r','f106v','f113v']}
O['tier']=tally(L,'evidence_tier')
O['tier_source']=tally(L,'tier_source')
O['cooccurrence']=sorted(set(d['folio']for d in L if d[d17]=='ch-uga')&set(d['folio']for d in L if d[d17]=='ch-aga'))
O['diagnostics_not_primary']={
 'whole_forms':{w:counts([d for d in ss if d[d17]==w])for w in ['ulu','ch-ulu','q-ulu','ulula','ch-ulula','q-ulula']},
 'ad_hoc_ulu_or_ulula_prefix':[info(d)for d in ss if d[d17]=='ch-ulu' or (d[d17]or'').startswith('ch-ulula')],
 'RECIPE_any_ulula':[info(d) for d in ss if d['section']=='RECIPE'and 'ulula'in (d[d17]or'')],
 'RECIPE_gloss_T':{field:Counter(d[d17]for d in ss if d['section']=='RECIPE'and 'terminalia bellirica'in str(d[field]).lower()) for field in ('meaning','meaning_fixed')}}
O['register99']={str(d['line_no']):d['eva']for d in ss if d['folio']=='f99r' and d['paragraph']=='L2'}
# A strict token is enclosed by literal dots, structural separators, or a locus end.
# Transcription alternatives, ligature brackets, uncertainty, contamination, etc.
# are NOT silently interpreted as evidence for any word. Other readings in comparison only.
tag=re.compile(r'^<(f\d+[rv]\d*)\.(\d+)(?:[a-z])?,([^>]+)>\s*([^#\s]+)')
def parse(t,mode):
 t=t.replace('<->','.').replace('<~>','.')
 t=re.sub(r'<![^>]*>', '',t)
 t=t.replace(',',{'dot':',','split':'.','join':''}[mode])
 return t.strip('=$').split('.')
for f in ['ZL3b-n.txt','structure/IT2a-n.txt','structure/RF1b-e.txt','calendar/RF1b-er.txt']:
 p=R/f;raw=p.read_text('latin1').splitlines()
 # Reject rather than force an illegal reading. Numeric addresses below retain line-mode index.
 data=[m.groups()for row in raw if(m:=tag.match(row))]
 obj={'lines':len(data),'source':digest(p.read_bytes()),'register99':{num:t for page,num,k,t in data if page=='f99r' and 19<=int(num)<=27}}
 for md in ['dot','split','join']:
  T=[];n=0;bad=0
  for page,num,kind,blob in data:
   for pos,w in enumerate(parse(blob,md),1):
    if not re.fullmatch('[a-z]+',w):
     bad+=bool(w);continue
    n+=1
    q={k:key(w)for k,key in releases.items()}
    if w in stems or w=='chykchy' or set(q.values())&set(claim):
     T.append((f'{page}.{num}.{pos}',kind,w,q['standalone'],q['supplied']))
  obj[md]={'eligible_lowercase':n,'other_nonempty':bad,'written':{w:sum(t[2]==w for t in T)for w in sorted(stems|{'chykchy'})},
   'snd':{c:{s:sum(t[ix]==s for t in T) for s in claim}for ix,c in [(3,'standalone'),(4,'supplied')]},
   'selected':[t for t in T if t[0].split('.')[0]in ['f3r','f18r','f29r','f49v','f88v','f99r','f106v','f113v']]}
  if md=='dot':obj[md]['all_preimages']=T
 O['editions'][p.name]=obj
for obj in O['editions'].values():
 d={t[0]:t[2]for t in obj['dot']['all_preimages']}
 for k,w in [('f18r.2.3','chykchy'),('f18r.11.2','chokchy'),('f99r.23.1','choky')]:assert d[k]==w,(k,d.get(k))
pt=json.loads(Path('points.json').read_text())
O['visual']={}
for n in ['A','B']:
 r=re.search(r'^'+n+r': ([oy? ]+)$',Path('READERS.md').read_text(),re.M)[1].split()
 assert len(r)==len(pt)==15
 O['visual'][n]={k:Counter('?' if y=='?' else ('match' if d['letter']==y else 'conflict')for d,y in zip(pt,r)if d['target']==t)for t,k in [(True,'target'),(False,'control')]}
dump(O)

