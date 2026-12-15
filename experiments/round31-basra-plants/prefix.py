"""Follow-up sensitivity: a prefix total is not the same word."""
from common import *
import sqlite3
materialize({'core':M})
from collections import Counter,defaultdict
z=zipfile.ZipFile(M/'m30kb4.zip'); b=z.read('translation/voynich_v20_corpus.db')
db=sqlite3.connect(':memory:');db.deserialize(b);db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON');db.row_factory=sqlite3.Row
assert db.execute("select type from sqlite_master where name='tokens'").fetchone()[0]=='table'
def ask(s,par=()):return [dict(d)for d in db.execute(s,par)]

raw=zipfile.ZipFile(M/'m30supp6.zip').read('supplementary/HERBAL_EXHAUSTIVE_REMAINING.md').decode()
claims=defaultdict(list)
for i,x in enumerate(raw.splitlines(),1):
 a=re.match(r'^\|\s*(f\d+[rv]\d*)\s*\|',x)
 if a:
  for typ,n in re.findall(r'\b(ch-uga|ficus)\s*[x×]\s*(\d+)\b',x,re.I):claims[a[1],int(n)].append([i,typ])
rows=ask("select token_id,folio,eva,decoded_v17 as v,meaning_fixed as m from tokens where decoded_v17 like 'ch-uga%'order by token_id")
named='fig-tree (Ficus racemosa)'
def metrics(rs):
 return {'prefix':len(rs),'fixed':sum(a['m']==named for a in rs),'exact':sum(a['v']=='ch-uga' for a in rs),'listed':sum(a['eva']in ['choky','chokchy']for a in rs)}
def panel(x):
 d=[a for a in rows if a['folio']==x]
 return dict(**metrics(d),extra_tokens=[(a['token_id'],a['eva'],a['v'],a['m']==named)for a in d if a['v']!='ch-uga'])
def score(pairs):
 return {m:sum(n==panel(p)[m]for p,n in pairs)for m in ('prefix','exact','fixed','listed')}|{'n_distinct_folio_value_pairs':len(pairs)}
res={'scope':'Prefix diagnostic only; same-data, no test of a language, author intention or taxa.',
 'whole_corpus':metrics(rows),
 'extra_corpus_fixed_matches':sum(a['m']==named for a in rows if a['v']!='ch-uga'),
 'check_rows':[{'page':p,'claimed':n,'source_lines':loc,'numbers':panel(p)}for (p,n),loc in sorted(claims.items())],
 'by_previous_inspection':{'all':score(claims),'other_than_f29r_or_f49v':score([(p,n)for p,n in claims if p not in ('f29r','f49v')])},
 'other_text_anchors':{p:panel(p)for p in ['f88v','f106v','f113v']}}
dump(res)
