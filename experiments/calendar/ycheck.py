"""Independent position-aware audit of initial EVA 'y' and its native counterparts."""
from anchors import BASE,PATH,HASH
from collections import Counter,defaultdict
from typing import NamedTuple
import hashlib,re,json
import numpy as np
FILES={**PATH,'RFr':BASE/'RF1b-er.txt','CD':BASE/'CD2a-n.txt','FG':BASE/'FG2a-n.txt','GC':BASE/'GC2a-n.txt'}
HASHES={**HASH,'RFr':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2','CD':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5','FG':'a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06','GC':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'}
NATIVE={'CD':('9','4','O','8'),'FG':('G','4','O','8'),'GC':('9','4','o','8')}
class W(NamedTuple):
 loc:str; page:str; leaf:int; hand:str; quire:str; word:str; initial:bool
def load(v):
 src=FILES[v];assert hashlib.sha256(src.read_bytes()).hexdigest()==HASHES[v]
 rows={}
 for x in src.read_text('latin-1').splitlines():
  if not x.startswith('<f'): continue
  head,x=x[1:].split('>',1)
  if '.' not in head:
   pg=head;tags=dict(re.findall(r'\$(\w)=(.)',x)); hand=tags.get('H','?')
   continue
  if '<@H=' in x:hand=x[x.find('<@H=')+4]
  if not head.endswith('P0'):continue
  id_,kind=head.split(',')
  if not re.match('f[0-9]+',id_):continue
  assert id_.split('.')[0]==pg
  rows[id_]=(kind[0],x.strip(),hand,tags.get('Q','?'))
 return rows
def sample(v,space='join',strict=False,nodraw=False,repeat='yes',edge=False,position='start'):
 meta=load('ZL') if v in ('RF','RFr') else load(v); src=load(v)
 out=[];count=Counter()
 for id_,(k,t,h,q) in src.items():
  if id_ not in meta:continue
  pg,n=id_.split('.');p=pg+'.'+str(int(n)-1)
  paragraph='<%>' in meta[id_][1]
  cont=(not paragraph and k=='+' and p in src and p in meta and src[p][2]==h and '<$>' not in meta[p][1])
  if nodraw and '<->' in t:continue
  s=t.replace('<->','\1').replace('<~>','?')
  s=re.sub(r'<[^>]*>','',s)
  s=re.sub(r'\[.*?\]|@\d+;','?',s)
  if space=='join':s=s.replace(',','')
  elif space=='split':s=s.replace(',','.')
  elif space=='reject':s=s.replace(',','?')
  else:raise ValueError(space)
  if edge:s=re.sub(r"[{}']","?",s)
  else:s=re.sub(r"[{}']","",s)
  for m in re.finditer(r'[^.\x01]+',s):
   # Boundaries are measured on the original slots: never shift the first
   # remaining good token to the line edge after excluding an uncertain one.
   left=m.start()==0;w=m[0];post=m.end()
   if post==len(s) or s[post]!='.':continue
   if position=='second':
    if left or s[m.start()-1]!='.' or chr(1) in s[:m.start()]:continue
    left=s[:m.start()].count('.')==1
   elif position=='drawing':
    if left:continue
    left=s[m.start()-1]==chr(1)
   if not left and s[m.start()-1]!='.':continue
   if left and (paragraph or (strict and not cont)):continue
   if '?' in w or ' ' in w or (v not in NATIVE and not re.fullmatch('[a-z]+',w)):continue
   if repeat=='none' and re.search(r'(.)\1',w):continue
   if repeat=='first' and len(w)>1 and w[1]==w[0]:continue
   out.append(W(id_,pg,int(re.findall('^f(\\d+)',pg)[0]),h,q,w,left))
   count['start' if left else 'mid']+=1
 return out
def compact(w):
 return re.sub('ckh|cth|cph|cfh|ch|sh',lambda m:dict(ckh='K',cth='T',cph='P',cfh='F',sh='S',ch='C')[m[0]],w)
def ci_sign(v,bootstrap=9999,seed=251216):
 # Each leaf contributes the sum of weighted within-cell contrasts on its sides.
 rng=np.random.default_rng(seed);n=len(v); V=np.array(list(v.values()))
 pix=rng.integers(n,size=(bootstrap,n)); res=V[pix,1].sum(1)/V[pix,0].sum(1)
 # Pairwise leaf-level sign-flip as a sensitivity test of a symmetric null.
 sim=((rng.integers(2,size=(bootstrap,n))*2-1)*V[:,1]).sum(1)
 return dict(leaves=n,CI95=np.round(100*np.quantile(res,[.025,.975]),3).tolist(),p_ge=round((1+int((sim>=V[:,1].sum()-1e-9).sum()))/(bootstrap+1),5))
def test(S,pref,replace='o',scale='page',match=0,hold='five',glyph='raw',allow=lambda r:True,rec=False):
 fold={'five':lambda r:r.leaf%5,'quire':lambda r:r.quire,'one':lambda r:r.leaf}[hold]
 allwords=Counter(x.word for x in S if not x.initial)
 excluded=Counter((fold(x),x.word) for x in S if not x.initial)
 groups=defaultdict(lambda:[[],[]]);c=Counter(); first=[]
 for r in S:
  w=r.word
  if not (allow(r) and w.startswith(pref) and len(w)>len(pref)):continue
  core=w[len(pref):];i=fold(r)
  def att(z):return int(allwords[z]>excluded[i,z])
  ff=att(w);cc=att(core);fix=att(replace+core)
  status=(ff,cc,cc-ff,cc*(1-ff),ff*(1-cc),int(ff==cc==0),att(w[:-1]),att(w[:len(pref)]+core[1:]),fix)
  m=compact(core) if glyph=='compact' else core
  lead=(core[:2] if core[:2] in ('ch','sh') else core[:1]) if glyph=='bench' else m[:match]
  key=(getattr(r,scale),r.hand,len(m),lead)
  groups[key][0 if r.initial else 1].append((r,status))
  if r.initial:first.append(r)
 total=0;ni=0;ss=0;B=defaultdict(lambda:np.zeros(3))
 ah=np.zeros(9);bh=np.zeros(9); examples=[]
 for a,b in groups.values():
  if not (a and b):continue
  ss+=1;n=len(a);total+=n;ni+=len(b)
  f=sum((np.array(y) for x,y in a));g=np.mean([y for x,y in b],axis=0)*n
  ah+=f;bh+=g
  for x,y in a:
   B[x.leaf]+=np.array([1,y[2],y[1]])
   if rec:examples.append([x.loc,x.word,int(y[0]),int(y[1]),int(y[-1])])
  for x,y in b:B[x.leaf]-=n/len(b)*np.array([0,y[2],y[1]])
 if not total:return {}
 z=(ah-bh)/total
 s=ci_sign({k:(x[0],x[1]) for k,x in B.items() if x[0]>0}) if scale=='page' else None
 cs=ci_sign({k:(x[0],x[2]) for k,x in B.items() if x[0]>0}) if scale=='page' else None
 if scale=='page':assert abs(sum(x[1] for x in B.values())/total-z[2])<1e-7
 keys=('whole','core','net_gain','new','lost','neither','drop_final','drop_next','o_swap')
 def lines(x): return dict(zip(keys,np.round(x,6).tolist()))
 val=dict(eligible_heads=len(first),matched_heads=total,controls=ni,strata=ss,head=lines(ah/total),inner=lines(bh/total),diff=lines(z),leaf_gain=s,leaf_core=cs)
 if rec:val['matched_examples']=examples
 return val
def run():
 result={}
 for v in FILES:
  first,q,o,d=NATIVE.get(v,('y','q','o','d'));S=sample(v)
  dct={'interior':sum(1 for x in S if not x.initial),'starts':sum(1 for x in S if x.initial)}
  for marker in [first,d,q,q+o]:
   dct['marker_'+marker]=test(S,marker,o,rec=marker==first)
  opts={'strict':dict(strict=True),'strict_clean':dict(strict=True,space='reject',edge=True),'split':dict(space='split'),'drop_double_head':dict(repeat='first'),'drop_all_doubles':dict(repeat='none'),'without_drawing':dict(nodraw=True)}
  for z,kw in opts.items():dct[z]=test(sample(v,**kw),first,o)
  for z,kw in [('page_next',dict(match=1)),('quire_next',dict(scale='quire',match=1)),('leave_quire',dict(hold='quire')),('leave_leaf',dict(hold='one'))]:
   dct[z]=test(S,first,o,**kw)
  if v not in NATIVE:
   dct['page_bench']=test(S,first,o,glyph='bench')
   dct['quire_bench']=test(S,first,o,glyph='bench',scale='quire')
   for mode,kw in opts.items():dct['page_bench_'+mode]=test(sample(v,**kw),first,o,glyph='bench')
   dct['page_compact']=test(S,first,o,glyph='compact')
   dct['page_compact_next']=test(S,first,o,glyph='compact',match=1)
   dct['quire_compact_next']=test(S,first,o,glyph='compact',match=1,scale='quire')
   dct['keep_chsh']=test(S,first,o,allow=lambda x:x.word.startswith(('ych','ysh')))
   dct['omit_chsh']=test(S,first,o,allow=lambda x:not x.word.startswith(('ych','ysh')))
  result[v]=dct
  print(v,dct['starts'],dct['interior'],flush=True)
  for z,kw in dct.items():
   if type(kw)!=dict or not kw:continue
   print(z,kw['matched_heads'],kw['controls'],*[round(100*kw['diff'][k],2) for k in ('whole','core','net_gain','drop_final','drop_next','o_swap')],kw['leaf_gain']['CI95'] if kw['leaf_gain'] else '-',flush=True)
 (BASE/'ycheck.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':run()
