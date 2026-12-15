"""Check the printed glyph sequence, placement of divisions, and code-group carryover. Code points in the tables, no target-language interpolation."""
from pathlib import Path
import os,re,json,sys,hashlib,itertools,functools,collections
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
sys.path.insert(0,str(H.parent/'round16-sherwood'))
from ava import tx,sha
read=lambda f:json.loads((H/f).read_text())
for r in (H/'conditions.lock').read_text().splitlines():
 h,f=r.split();assert sha(H/f)==h
K=read('key.json');J=read('T4.json');f2e=K['fsg2eva']
def pure(w):return w.replace('c','T').replace('d','T')
def eva(w):
 w=w.replace('(t)','□').replace(' ','')
 res=''
 while w:
  if w.startswith('□'):
   res+='□';w=w[1:];continue
  k=w[:2] if w[:2] in f2e else w[:1]
  res+=f2e[k];w=w[len(k):]
 return res
def fetch(file,url,h):
 p=D/file
 if not p.exists() and '--fetch' in sys.argv:
  p.parent.mkdir(exist_ok=True,parents=True)
  b=urlopen(Request(url,headers={'User-Agent':'Academic replication for historical manuscript'}),timeout=155).read()
  assert hashlib.sha256(b).hexdigest()==h
  p.write_bytes(b)
 assert sha(p)==h,p
 return p
FSG=fetch('m20FSG.txt',K['FSG'],K['FSG_sha256']).read_text('latin1')
if '--references' in sys.argv:
 for f,k in (('m20eva.pdf','reference'),('m20arcsi.pdf','pdf')):
  fetch(f,K[k],K[k+'_sha256'])
 fetch('m20cappelli.pdf',J['cappelli']['facsimile_url'],J['cappelli']['sha256'])
 for name,sp in J['photos'].items():
  ref=Path(os.getenv('MSS_CACHE',D))/('f'+name+'.jpg')
  if ref.exists():assert sha(ref)==sp['sha256']
  else:fetch('f'+name+'.jpg',sp['url'],sp['sha256'])
def fsgbody(face):
 chunk=re.split(r'# folio\s+'+face+r'\s*\n',FSG)[1].split('\f')[0]
 return [k.rstrip('-=').strip().split(',')for k in chunk.splitlines()if not k.startswith('#') and k.strip()]
f=fsgbody('66r')
assert f[0][:2]==['RARG','G'] and f[1][0]=='O'
authors={t:K[t] for t in ['T1','T2','T3']};authors['T4']=J['T4']
groups={t:[x.replace(' ','') for x in r] for t,r in authors.items()}
expected={t:list(map(eva,v)) for t,v in groups.items()}
def match(a,b):
 assert len(a)==len(b)
 return dict(n=len(a),match=sum(u==v for u,v in zip(a,b)),mismatches=[(i,u,v)for i,(u,v)in enumerate(zip(a,b),1)if u!=v])
def vals(m):
 book={}
 for r in tx(m):
  q=re.fullmatch(r'<f(66r|80r)\.(\d+),[^>]*>\s*(.*)',r)
  if q:
   f,n,s=q.groups()
   book[f,int(n)]=s.strip().replace('<%>','').replace('<$>','')
 t2=book['66r',50].split('.')+book['66r',51].split('.')[:2]
 t3=[book['80r',i] for i in range(1,11)]
 t4=book['66r',82]
 return {'T2':match(expected['T2'],t2),'T3':match(expected['T3'],t3),'T4_raw':t4,'T4_continuous_equal':''.join(expected['T4'])==re.sub(r'[.,]','',t4),'T4_provisional_groups':(match(expected['T4'],re.split(r'[.,]',t4)) if len(re.split(r'[.,]',t4))==5 else None)}
def boundaries(t):
 rows=authors[t];cuts=[]
 for n,v in enumerate(rows,1):
  cells=v.split()
  for i,(a,b)in enumerate(zip(cells,cells[1:]),1):
   left=a[-1]in K['large'];right=b[0]in K['large']
   cuts.append({'group':n,'gap':i,'pair':a+'|'+b,'L':left,'R':right})
 pop=sum(len(g.replace('(t)','?'))-1 for g in groups[t])
 cand=sum(u in K['large'] or v in K['large'] for g in groups[t] for u,v in zip(g.replace('(t)','?'),g.replace('(t)','?')[1:]))
 return {'n_actual':len(cuts),'touch_large':sum(c['L']or c['R']for c in cuts),'not_touching':[c['pair'] for c in cuts if not(c['L']or c['R'])],'actual':cuts,'all_positions':pop,'all_touching':cand}
def parts(w,lex):
 @functools.lru_cache(None)
 def f(i):
  if i==len(w):return ((),)
  return tuple((s,)+v for s in sorted(lex) if w.startswith(s,i)for v in f(i+len(s)))
 return [' '.join(x)for x in f(0)]
def cells(t):return ' '.join(authors[t]).split()
def trace(prev,t):
 prevcells=set(itertools.chain.from_iterable(map(cells,prev)))
 new=cells(t)
 seen=[w for w in new if w in prevcells]
 seg=[parts(g,prevcells)for g in groups[t]]
 assert all((s in x)==all(q in prevcells for q in s.split())for x,s in zip(seg,authors[t]))
 evprev=set(map(eva,prevcells))
 return {'n_units':len(new),'n_types':len(set(new)),'reused_occurrences':len(seen),'reused_types':sorted(set(seen)),'new_types':sorted(set(new)-prevcells),'partial_segmentation':seg,'n_groups':len(seg),'some_full':sum(map(bool,seg)),'unique_full':sum(len(x)==1 for x in seg),'printed_full':sum(s in x for s,x in zip(authors[t],seg)), 'unique_printed_full':sum(x==[s] for s,x in zip(authors[t],seg)), 'eva_sensitivity': [parts(eva(g),evprev)for g in groups[t]]}
basef=f[0][2:]+f[1][1:3]
out={'table_EVA':expected,'FSG_66_top':match(list(map(pure,groups['T2'])),basef),'transcriptions':{m:vals(m) for m in ('ZL','IT','VT','RF')},'boundary':{k:boundaries(k) for k in ['T2','T3','T4']}}
assert basef[0]=='P8AM' and len(basef)==11
out['transfer']={'+'.join(p)+'->'+t:trace(p,t)for p,t in [(['T2'],'T3'),(['T1'],'T3'),(['T1','T2'],'T3'),(['T1','T2','T3'],'T4')]}
tt=out['transfer']
assert tt['T2->T3']['reused_types']==sorted(K['same_T2_T3'])
assert tt['T1+T2+T3->T4']['reused_types']==sorted(J['overlap_prior'])
assert all(cells('T4').count(u)==1 for u in J['overlap_prior'])
out['reused_lexical_surface']={'T2->T3':sum(w in K['same_T2_T3']for w in cells('T3')),'T1->T3':tt['T1->T3']['reused_occurrences']-sum(w in K['T3_changed_T1'] for w in cells('T3')),'T1+T2+T3->T4':len(J['same_surface_strict']),'bracket_sensitivity':len(J['same_surface_editorial_sensitivity'])}
out['T4_lexeme_and_grammar']=J['differences']
if __name__=='__main__':
 target=H/'results.json'
 target.write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
 print('Original FSG',out['FSG_66_top'])
 for name,v in out['transcriptions'].items():print(name,v)
 for name,v in out['boundary'].items():print(name,{k:h for k,h in v.items()if k!='actual'})
 for t,a in tt.items():print(t,a)
 print(out['reused_lexical_surface']); print(sha(target))
