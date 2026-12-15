from common import *
import sqlite3,itertools
materialize({'core':M,'edition':R})
from collections import Counter,defaultdict
z=zipfile.ZipFile(M/'m30kb4.zip'); b=z.read('translation/voynich_v20_corpus.db')
db=sqlite3.connect(':memory:');db.deserialize(b);db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON');db.row_factory=sqlite3.Row
assert db.execute("select type from sqlite_master where name='tokens'").fetchone()[0]=='table'
def ask(s,par=()):return [dict(d)for d in db.execute(s,par)]
w=zipfile.ZipFile(M/'m30kb2.zip');alt=zipfile.ZipFile(M/'m30supp6.zip')
zz=alt.read('supplementary/PHARMA_EXHAUSTIVE_ANALYSIS.md').decode().splitlines()
rec=ask("select token_id,folio,paragraph,line_no,position,eva,decoded_v17 from tokens where folio='f89v2' and is_label=1 order by token_id")

ack=[]
for line in range(295,308):
 g,n,out=[v.strip()for v in zz[line-1].strip('|').split('|')[:3]]
 k=int(n);byword=[d for d in rec if d['decoded_v17']==out]
 sameN=[d for d in byword if d['line_no']==k]
 full=[d for d in sameN if d['paragraph']==g]
 ack.append(dict(paper=line,group=g,n=k,v17=out,full=len(full),lineOnly=len(sameN),
                 candidates=byword))
assert len(ack)==len(rec)==13
groups=('L1','L2','L3')
perms={','.join(p):sum(any(d['line_no']==a['n'] and d['paragraph']==p[groups.index(a['group'])] for d in a['candidates'])for a in ack) for p in itertools.permutations(groups)}
count=Counter((a['group'],a['n'])for a in ack)
H=[l for l in w.read('data/voynich_eva_transcription.txt').decode(errors='ignore').splitlines()if l.startswith('<f89v2.L') and ';H' in l]
X={p.name:[l.strip()for l in p.read_text('latin1').splitlines()if re.match(r'^<f89v2\.[1-6],@L',l)]for p in [R/'ZL3b-n.txt',R/'structure'/'IT2a-n.txt',R/'structure'/'RF1b-e.txt',R/'calendar'/'RF1b-er.txt']}
dump(dict(claims=ack,groups=groups,duplicates=[(g,n,m)for(g,n),m in count.items() if m>1],
          exact=sum(bool(d['full'])for d in ack),sameNumber=sum(bool(d['lineOnly'])for d in ack),
          sameNumberUnique=sum(d['lineOnly']==1 for d in ack),claimedGroupsReplacedBy=perms,
          transcriptionH=H,proposedTopRow=X,
          seenIn=[fn for f in (z,alt,w)for fn in f.namelist() if fn.endswith('CANONICAL_PLANT_IDENTIFICATIONS.md')]))

