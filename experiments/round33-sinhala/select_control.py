"""Existence check only: no claim this procedure was used in discovery."""
import zipfile,sqlite3,os,sys,json,re
from pathlib import Path
from fractions import Fraction
from collections import defaultdict,Counter
import audit,key

root=Path(os.environ['VOY_MARG_DATA'])
a=audit.read(root)
with zipfile.ZipFile(root/'m30kb2.zip') as z:
 dec=key.key(z)
with zipfile.ZipFile(root/'m30kb4.zip') as z:
 data=z.read('translation/voynich_v20_corpus.db')
db=sqlite3.connect(':memory:');db.deserialize(data)
db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
q="SELECT folio,paragraph,line_no,position,token_id,eva,decoded_v17 FROM tokens WHERE is_label=0 AND paragraph IN ('P','P1','P2') ORDER BY token_id"
pool=defaultdict(list)
nslots=0
for f,p,n,j,t,e,v in db.execute(q):
 if re.fullmatch(r'f(?:10[3-9]|11[0-5])[rv]|f116r',f) is None: continue
 nslots+=1
 if not re.fullmatch('[a-z]+',e or '') or not re.fullmatch('[a-z]+',v or '') or v in a['V7'].values():continue
 pool[v].append([f,p,n,j,t,e])
db.close()
b={}
rank={}
for i in audit.IDs:
 x=a['Pali'][i]
 allowed=sorted(w for w in pool if len(w)==len(a['V7'][i]) and w not in b.values())
 if not allowed:
  print(json.dumps({'missing_station':i}));sys.exit(0)
 vals=[audit.lev(w,x) for w in allowed]
 best=allowed[vals.index(min(vals))]
 b[i]=best
 # Output condition and earliest record, rederive surface form independently.
 rank[i]={'eligible_types':len(allowed),'tied_best':vals.count(min(vals)),'chosen':best,'target_cost_unscaled':min(vals),
          'first_location_F-P-L-pos-id-EVA':pool[best][0],
          'positions':len(pool[best]),'n_key_equal':sum(dec(r[-1])==best for r in pool[best])}
a['Alternative']=b
path=Path('control_dist.json')
if len(sys.argv)>1:
 a=audit.read_manual(sys.argv[1],a)
 assert audit.make({k:v for k,v in a.items() if k!='Alternative'})==json.loads(Path('distance.json').read_text())
 audit.pairs=(('Alternative','Bell'),('Alternative','Sh'))
 mat=audit.make(a)
 if path.exists():assert mat==json.loads(path.read_text())
 else:path.write_text(json.dumps(mat,indent=1)+'\n')
D=json.loads(path.read_text())
for k in ('Alternative','V7','Pali'):assert audit.sha(' '.join(a[k].values()).encode())==D['hashes'][k]
print(json.dumps(dict(slots=nslots,types=len(pool),counts_by_length=dict(sorted(Counter(map(len,pool)).items())),
                      selection=rank,scores={k:audit.calc(m) for k,m in D['dist'].items()}),indent=1))
