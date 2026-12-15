from pathlib import Path
from collections import Counter
import os,json
base=Path(os.environ['VOY_MARG_DATA'])
def sentences(path):
 doc='?'; sid='?';row=[];mwt=0
 for line in path.read_text().splitlines()+['']:
  if line.startswith(('# doc_id =','# newdoc id =')):doc=line.split('=',1)[-1].strip()
  if line.startswith('# sent_id ='):sid=line.split('=',1)[-1].strip()
  if not line:
   if row:yield doc,sid,row
   row=[];mwt=0
  elif not line.startswith('#'):
   f=line.split('\t');j=f[0]
   if '.' in j:continue
   if '-' in j:
    mwt=int(j.split('-')[1]);row.append((f[1],'MWT'))
   elif int(j)>mwt:row.append((f[1],f[3]))
def probe(code):
 out=[];counts=Counter()
 for split in ['train','dev','test']:
  for doc,sid,row in sentences(base/f'm39{code}-{split}.conllu'):
   counts['sentences']+=1;counts['tokens']+=len(row)
   for j in range(len(row)-1):
    if row[j][0].lower()!='au' or row[j+1][0].lower()!='nom':continue
    def context(pos):return row[pos] if 0<=pos<len(row) else ('','BOUNDARY')
    l=context(j-1);r=context(j+2);u=context(j-2) if l[0].lower() in ('et','est') else l
    def n(tok):return tok[1] in ('NOUN','PROPN')
    out.append(dict(doc=doc,sid=sid,split=split,position=j+1,cap=row[j][0][0].isupper(),left=l,right=r,marker_left=u,two_nouns=n(l) and n(r),either=n(l) or n(r),marker_either=n(u) or n(r),de=r[0].lower() in ('de','du','des')))
 return dict(n=counts,hits=out)
print(json.dumps({k:probe(k) for k in ('fro','frm')},ensure_ascii=False,indent=1))
