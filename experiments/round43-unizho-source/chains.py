"""Input provenance test, using R42's frozen API parser and grade, not downloaded code."""
from pathlib import Path
from hashlib import sha256,sha1
import io,csv,os,re,sys,json,gzip
from collections import defaultdict,Counter
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parents[1]))
PRE=R/'round42-unizho'
assert sha256((PRE/'SHA256SUMS').read_bytes()).hexdigest()=='ab167f6df395d190545c44f0e1355030e5a3d05f23b9503e92c1ba5b31e3cf82'
for v in (PRE/'SHA256SUMS').read_text().splitlines():
 h,n=v.split('  ')
 if n in ('INPUT.json','aggregate.py','validate.py','result.json','SOURCES.json'):
  assert sha256((PRE/n).read_bytes()).hexdigest()==h
sys.path.insert(0,str(PRE))
from aggregate import SHOW,obtain,learn,merged,source,digest,blob,freeze,C
from validate import grade,groups,summary
SOURCES=json.loads((Path(__file__).resolve().parent/'CORPORA.json').read_text())
N=['43pubwords.txt','43words.txt']
def raw(name):
 b=(C/name).read_bytes()
 q=SOURCES[name]
 assert sha256(b).hexdigest()==q['sha256']
 assert sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==q['blob']
 return b
def long_table(name):
 b=raw(name)
 assert not b'\\"' in b
 assert all(l.count(b'\t')==16 for l in b.splitlines())
 reader=csv.DictReader(io.StringIO(b.decode()),delimiter='\t')
 ts=Counter();out=[];rejections=Counter();line_records=[]
 for i,row in enumerate(reader,2):
  f=row['folio'];s=row['line_number'];r=row['transcriber'];g=row['placement']
  ts[r]+=1
  if f not in SHOW:continue
  j=int(row['line_initial']);w=row['word']
  line_records.append([i,row])
  if not re.fullmatch('[0-9]+',s):rejections['nondecimal-line']+=1;continue
  if not w:rejections['empty-word']+=1;continue
  out.append((i,f,int(s),g,r,j,w))
 return dict(all_transcribers=ts,whole_file=sum(ts.values()),on_faces=len(line_records),
     excluded_on_faces=rejections,tokens_on_faces=len(out)),out,line_records
def passage(ev,mode):
 m=defaultdict(list);seen=set()
 for i,f,n,g,r,j,w in ev:
  if mode=='H' and r!='H':continue
  k=(f,n,j,w)
  if mode!='raw' and k in seen:continue
  seen.add(k);m[f,n].append((w,g,r,j,i))
 return m
def line(k):return k[0]+'.'+str(k[1])
def only_echo(ref):
 return {k:[('?' if t.startswith('[') and not re.fullmatch(r'\[[a-z]+\]',t) else t) for t in z] for k,z in ref.items()}
def test(rows,pub,words,prior):
 scores={k:grade(t,rows.get(k,[]),words) for k,t in pub.items()}
 out={}
 for g,ks in groups(pub).items():
  s=summary(scores[k] for k in ks)
  d={z:v for z,v in s.items() if z!='perm_fraction'}
  d['old_now']=Counter(('pass' if prior[line(k)]['lit_ok'] else 'fail')+'->'+('pass' if scores[k]['lit_ok'] else 'fail') for k in ks)
  d['mismatches']={line(k):dict(pub=scores[k]['m'],src=scores[k]['n'],diff=scores[k]['diff'],dict_diff=scores[k]['wrong'])
                   for k in ks if not scores[k]['both']}
  out[g]=d
 return out
def aux_locations(rows,pub):
 out={}
 for k in [('f75r',4),('f78r',1),('f78r',2),('f78r',35),('f75v',99)]:
  out[line(k)]=[ [idx,w,g,r,j,i]for idx,(w,g,r,j,i) in enumerate(rows.get(k,[]),1)
   if idx<=len(pub[k]) and pub[k][idx-1]=='['+w+']']
 return out
def delta(a,b):
 # Differences in the regrouped word sequences and in the raw worksheets.
 rowsA,rowsB,rawA,rawB=a[0],b[0],a[1],b[1]
 changed=[]
 for k in sorted(set(rowsA)|set(rowsB)):
  va=[z[0] for z in rowsA.get(k,[])];vb=[z[0]for z in rowsB.get(k,[])]
  if va!=vb:changed.append(line(k))
 by_col={}
 for col in rawA[0][1]:
  left=[z[col] for _,z in rawA]
  right=[z[col] for _,z in rawB]
  by_col[col]=left==right
 return dict(changed_word_sequences=changed,left_table_rows_in_four_faces=len(rawA),
             right_table_rows_in_four_faces=len(rawB),identical_ordered_columns=by_col)
def main():
 result={};archive=raw('43r.evt')
 assert archive==gzip.decompress(blob('text16e6.evt.gz'))
 for n in ['43code0.Rmd','43code1.Rmd']:raw(n)
 assert freeze()==json.loads((PRE/'INPUT.json').read_text())
 ref,meta=obtain()
 known=learn(ref,merged(source()))
 prior=json.loads((PRE/'result.json').read_text())['index']['per_line']
 assert {w:digest(t)for w,t in known.items()}==json.loads((PRE/'INPUT.json').read_text())['hashed_key']
 sheets=[]
 for name in N:
  info,ev,table=long_table(name)
  r=result[name]={'table':info}
  for mode in ['index','raw','H']:
   m=passage(ev,mode)
   work=test(m,ref,known,prior)
   if mode=='index':
    try: exact=(learn(ref,m)==known)
    except AssertionError:exact=False
    r['same_pilot']=exact
    r['locations']=aux_locations(m,ref)
    r['extra_lines']=sorted([line(k) for k in m if k not in ref])
    r['alpha_only']=test(m,only_echo(ref),known,prior)
    sheets.append((m,table))
   r[mode]=work
 result['changes_primary_secondary']=delta(*sheets)
 print(json.dumps(result,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
