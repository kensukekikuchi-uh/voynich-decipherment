"""R45: original claimant filter vs panel and direct orthography checks. No claimant programs run."""
from pathlib import Path
import os,re,json,hashlib
from zipfile import ZipFile
from collections import Counter,defaultdict
R=Path(os.environ.get('VM_ROOT','..'))
D=Path(os.environ.get('VOY_MARG_DATA','../../voy_marginal'))
C=Path(os.environ.get('VM_ASC','/tmp/voy_cipher/next/lstrong'))
nii=D/'m19Nii.zip'
files={'ZL':R/'ZL3b-n.txt','IT':R/'calendar/IT2a-n.txt','RF':R/'calendar/RF1b-e.txt','ER':R/'calendar/RF1b-er.txt'}
term='qokeey'
commit='c11c64137ff319d4fe30ef69970e8ec616fcd2c4'
rep='https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/'+commit+'/'
paths=['DEFINITIVE_DICTIONARY_AND_TRANSLATION.md','analysis/validation/cross_validation_translation.md',
       'analysis/recipe/measurement_system_validation.md','analysis/illustration/dioscorides_mapping.md',
       'FINAL_PAPER_v3.md','README.md','archive/scripts/validate_qo2.py','archive/data/RF1b-e.txt']
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(n,v):Path(n).write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def comparison():
 z=ZipFile(nii); prefix='voynich-manuscript-analysis-'+commit+'/'
 assert sha(nii.read_bytes())=='b28c1c3332812a9ea680ff85fc92f564440deed9daa72c1b03686e1b30c3dbb4'
 b=[z.read(prefix+f)for f in paths]
 assert b[-1]==files['RF'].read_bytes()
 dump('claims.json',{f:dict(url=rep+f,sha256=sha(r))for f,r in zip(paths,b)})
 text=b[0].decode().splitlines()
 pos=text.index('**EVA text (20 lines):**',187)
 assert text[pos+1]=='\x60'*3 and text[pos+22]=='\x60'*3
 c={'f3r.'+str(i+1):t.split('.') for i,t in enumerate(text[pos+2:pos+22])}
 row=b[1].decode().splitlines()[709]
 assert row.startswith('**Line 8**: ')
 c['f90r1.8']=row.split(': ',1)[1].split('.')
 return c
def load(f,panels=True,words='author'):
 # 'author': exact substitutions in claimant's L24–28; other branches retain visible symbols
 # as literal unknowns (never silently drop an unreadable q-qualifier).
 rx=r'<(f\d+[rv]\d*|fRos)\.(\d+)'if panels else r'<(f\d+[rv]?)\.(\d+)'
 last=None
 for t in f.read_text(encoding='utf8').splitlines():
  s=t.strip()
  if s.startswith('<f') and '$I='in s:
   last=s.split('>')[0][1:]
   sec=re.search(r'\$I=(\w+)',s)[1];q=re.search(r'\$Q=(\w+)',s)[1];continue
  m=re.match(rx,s)
  if not m or not last:continue
  pg,num=m.groups();assert pg==last
  loc=pg+'.'+num;label,original=s.split('>',1);original=original.strip()
  if words=='author':
   z=re.sub(r'@\d+;?','',original)
   z=re.sub(r'\{[^}]+\}','',z).replace('<->','.')
  else:
   z=re.sub('<[^>]*>','',original.replace('<->','.'))
   if words=='join':z=z.replace(',','')
  a=[w for w in re.split(r'[.,\s]+',z)if w]
  yield dict(page=pg,locus=loc,kind=label.split(',')[-1],I=sec,Q=q,raw=original,w=a)
def detail(lst):
 rows=list(lst);acc=Counter();db=Counter();pals=[]
 for r in rows:
  a=r['w'];acc.update(a)
  for i,(u,v)in enumerate(zip(a,a[1:]),1):
   if u==v:db[u]+=1
   if u==v==term:pals.append([r['locus'],i])
 n=acc[term];t=acc.total()
 return dict(lines=len(rows),pages=len(set(x['page']for x in rows)),hits=n,tokens=t,
             per1000=round(1000*n/t,6)if t else None,pairs=db[term],
             doubledQok={v:n for v,n in db.most_common()if v.startswith('qok')and len(v)<=10},
             hit_pages=len(set(x['page']for x in rows if term in x['w'])),pair_starts=pals)
def data(rows):
 res={};res['all']=detail(rows)
 for f in ('I','Q'):
  xs=sorted(set(r[f]for r in rows)|set('ABCHPSTZ'if f=='I'else ''))
  res[f]={x:detail(r for r in rows if r[f]==x)for x in xs}
 for s in 'ABCHPSTZ':
  h=Counter()
  for r in rows:
   if r['I']==s:h[r['page']]+=r['w'].count(term)
  res.setdefault('pages',{})[s]=dict(h.most_common())
 for flag in (True,False):
  res['BP'if flag else 'rest']=detail(r for r in rows if (r['I'] in 'BP')==flag)
 a,b=res['BP'],res['rest']
 res['BP_over_rest_per_token']=a['hits']*b['tokens']/(b['hits']*a['tokens'])
 return res
def main():
 c=comparison()
 d={};alignment=defaultdict(dict);hits={}
 for k,f in files.items():
  for branch in ((['restricted','panels']if k=='RF'else [])+['split','join']):
   tag=k+'-'+branch;ls=list(load(f,branch!='restricted',branch if branch in ('split','join')else'author'))
   d[tag]=data(ls)
   if k=='RF' and branch=='panels':
    hits={r['locus']:[r['I'],r['Q'],r['kind'],[i for i,u in enumerate(r['w'],1)if u==term]]for r in ls if term in r['w']}
   by={r['locus']:r for r in ls};assert len(by)==len(ls)
   for loc,pub in c.items():
    if loc not in by:
     alignment[loc][tag]=None;continue
    r=by[loc];row=r['w']
    alignment[loc][tag]=dict(raw=r['raw'],equal=(row==pub),n=len(row),hit=[i for i,w in enumerate(row,1)if w==term],
       head4=(row[:4]==pub[:4]),qo4=all(w.startswith('qo') for w in row[:4])and len(row)>=4,
       match_elsewhere=[x['locus']for x in ls if x['page']==r['page']and x['w']==pub and x['locus']!=loc])
   if branch!='restricted':
    assert [r['locus']for r in ls if r['page']=='f90r1'and r['kind'].endswith('P0')][7]=='f90r1.8'
   print(tag,'f3r rows',sum(bool(alignment[l][tag]and alignment[l][tag]['equal'])for l in c if l.startswith('f3r.')),
      'lines,tokens,hits,pairs',[d[tag]['all'][v]for v in ('lines','tokens','hits','pairs')],
      'A,S',d[tag]['I']['A']['hits'],d[tag]['I']['S']['hits'],'BP/other',round(d[tag]['BP_over_rest_per_token'],3))
 dump('counters.json',d);dump('alignment.json',alignment);dump('loci.json',hits)
if __name__=='__main__':main()
