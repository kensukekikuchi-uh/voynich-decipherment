"""Verify exact, preregistered 'OY' and clock-role tests. All lexical fields from checked transcriptions."""
import os, re, json, math, itertools, hashlib, glob
from collections import Counter
from pathlib import Path
from statistics import mean
from scipy.stats import fisher_exact
from fractions import Fraction
from PIL import Image
root=Path(__file__).resolve().parent
d=Path(os.environ.get('OYINPUTS','/tmp/vm-units/turkic/months'))
zodd=Path(os.environ.get('OYZOD','/tmp/zodlayers/frozen-inputs.uhwyKHwV/inputs'))
raw=Path(os.environ.get('VM_INK','/tmp/vm-units'))/'raw'
phys=Path(os.environ.get('OYPHYS','/tmp/phys4'))
archive=root.parent
scopes={'ZL':Path(os.environ.get('ZL',str(archive/'ZL3b-n.txt'))),'IT':Path(os.environ.get('IT',str(archive/'structure'/'IT2a-n.txt')))}
def save(p,s):
 s=json.dumps(s,ensure_ascii=False,sort_keys=True,indent=1)+'\n';p=Path(p)
 if p.exists():assert p.read_text()==s,p
 else:p.write_text(s)
def get(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify_input():
 entries={}
 def note(i,p,url,expect=None):
  check=sha(p)
  if expect is not None:assert check==expect,p
  entries[i]={'sha256':check,'url':url,'size':Path(p).stat().st_size}
 for n,p in scopes.items():note(n,p,'https://www.voynich.nu/data/'+p.name)
 note('book',Path(os.environ.get('OYBOOK',str(archive.parent/'voy_marginal'/'m13ata1.pdf'))),'https://www.turkicresearch.com/files/articles/17.pdf')
 note('calibration',Path(os.environ.get('OYCONTROL',str(archive/'round8-solar-object'/'inputs'/'W73_5r.jpg'))),'https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000011_sap.jpg')
 for i in range(19,31):
  name=str(i)+'.jpg'
  note(name,d/name,'https://www.turkicresearch.com/images/CodedWords/'+name)
  entries[name]['gloss']='https://www.turkicresearch.com/Readings/Detail/'+str(i)+'?type=2'
 for name,no in [('f67r',1006194),('f68r',1006196),('f85r+f86v-part',1006229)]:
  note(name+'.jpg',raw/(name+'.jpg'),'https://collections.library.yale.edu/iiif/2/'+str(no)+'/full/full/0/default.jpg')
 note('f67r1.json',phys/'f67r1.json','https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f67r1.json')
 zd=get(archive/'round4-zodiac-layers'/'sources.json')
 for n in geometry:
  for k in [n+'.json',str(geometry[n]['scan'])+'.jpg']:
   if k not in entries:note(k,zodd/k,zd[k]['url'],zd[k]['sha256'])
 note('geometry',archive/'round4-zodiac-layers'/'geometry.json','../round4-zodiac-layers/geometry.json')
 save('sources.json',entries)
def parse(p):
 out={};roles={}
 for row in p.read_bytes().decode('latin1').splitlines():
  m=re.match(r'^<(f\d+[rv]\d*\.\d+),.(\w+)>\s*(.*)$',row)
  if m:
   body=re.sub(r'<![^>]*>|<[#$%]>','',m[3].strip().replace('<->','.'))
   assert m[1]not in out
   out[m[1]]=[w for w in body.split('.')if w];roles[m[1]]=m[2]
 return out,roles
raws={n:parse(p)[0] for n,p in scopes.items()}
roles=parse(scopes['ZL'])[1]
def simple(w):return bool(w and re.fullmatch('[a-z]+',w))
def clean(k,n):
 L=[w for w in raws['ZL'].get(k,[]) if simple(w)]
 I=[w for w in raws['IT'].get(k,[]) if simple(w)]
 if n=='common':return list((Counter(L)&Counter(I)).elements())
 return L if n=='ZL'else I
def counts(ks,n):
 A=[w for k in ks for w in clean(k,n)]
 total=sum(len(raws[n][k])for k in ks)if n!='common'else None
 return dict(n=len(A),excluded=total-len(A)if total is not None else None,onset=sum(w.startswith('ot')for w in A),standalone=A.count('ot'),interior_only=sum('ot'in w and not w.startswith('ot') for w in A))
moon=['f68r1.37','f68r2.6','f68r3.22']
other=['f68r2.31','f68v3.14','f85r2.24']
def ring_stats(n):
 strata={k:[k] for k in moon+other+['f68r3.1']}
 for i in (1,2,3):
  pn='f68r%d.'%i;strata[pn+'Ls']=[k for k,r in roles.items() if k.startswith(pn) and r=='Ls']
 strata['f68r1.Pb']=['f68r1.'+str(x)for x in range(5,8)]
 strata['P0_all']=[k for k,r in roles.items() if r=='P0' and k in raws['IT'] and k in raws['ZL']]
 tab={k:counts(v,n) for k,v in strata.items()}
 def f(k):return Fraction(tab[k]['onset'],tab[k]['n'])
 def compare(keys,m):
  if not all(tab[k]['n']for k in keys):return None
  def d(idx):return mean(f(k)for k in idx)-mean(f(k)for k in keys if k not in idx)
  obs=d(keys[:m]);null=[d(ss)for ss in itertools.combinations(keys,m)]
  return dict(keys=keys,delta=str(obs),n_ge=sum(x>=obs for x in null),N=len(null))
 pair=[moon[1],other[0]];fr=[(tab[k]['onset'],tab[k]['n']-tab[k]['onset'])for k in pair]
 fish=float(fisher_exact(fr,alternative='greater').pvalue)
 return dict(counts=tab,direct=compare(pair,1),direct_fisher=fish,same_sheet=compare(moon+other[:2],3),broad=compare(moon+other,3))
geometry=get(archive/'round4-zodiac-layers'/'geometry.json')['data']
order={'f70v2':3,'f70v1':4,'f71r':4,'f71v':5,'f72r1':5,'f72r2':6,'f72r3':7,'f72v3':8,'f72v2':9,'f72v1':10,'f73r':11,'f73v':12}
def clockpos():
 ref=get(phys/'f67r1.json');out={}
 for j in range(1,13):
  loc='f67r1.'+str(8+j%12)
  W=[w for w in ref['words'] if ref['lines'][w[1]][0]==loc]
  x0,y0,x1,y1=W[0][2]
  # measured radial centre approximately from the visible central disk, not estimated from positions
  phi=math.degrees(math.atan2((x0+x1)/2-1303,1858-(y0+y1)/2))%360
  err=round((phi-30*j+180)%360-180,2)
  out[j]=dict(locus=loc,gloss_image=j+18,box=W[0][2],angle_distance_deg=err)
 return out
def targets(n):
 out={};idx=3 if n=='ZL'else 4
 for name,g in geometry.items():
  mid=order[name];d=get(zodd/(name+'.json'))
  locus=name+'.'+str(g['circ'])
  W=[w for w in d['words']if d['lines'][w[1]][0]==locus]
  cx,cy=g['center']
  cand=[i for i,w in enumerate(W)if w[2]and w[2][0]<=cx<=w[2][2] and w[2][3]<cy]
  t=out[name]=dict(month=mid,center=g['center'],candidates=[W[i][0]for i in cand])
  if len(cand)!=1:t['abstain']='no unique crossing' if g['circ'] else 'no central ring';continue
  k=cand[0]
  if k+1>=len(W):t['abstain']='no second slot';continue
  a,b=W[k:k+2];t['boxes']=[a[2],b[2]]
  t['stable']=a[2][0]<=cx-10 and cx+10<=a[2][2]
  if not b[2] or b[2][0]<a[2][2] and b[2][2]<=a[2][2]:
   t['abstain']='missing or overlapping next box';continue
  pair=[a[idx],b[idx]]
  if not all(map(simple,pair)):t['abstain']='missing edition reading for one of two positions';continue
  row=raws[n][locus]
  if not any(row[i:i+2]==pair for i in range(len(row)-1)):t['abstain']='not an adjacent clean pair in raw witness';continue
  t['words']=pair
 return out
def test_scores(T,S):
 M=sorted(T)
 def scores(orient):
  return sum(int(bool(S.get(v)) and all(row[:len(S[v])]==S[v] for row in T[k])) for k,v in zip(M,orient))
 if not M:return None
 observed=scores(M)
 d=[[1+((k-1)*sign+off)%12 for k in M] for sign in [1,-1]for off in range(12)]
 modes=[scores(x)for x in d]
 lab=Counter(scores(a)for a in itertools.permutations(M))
 return dict(months=M,n=len(M),hits=observed,dihedral=modes,n_ge_24=sum(z>=observed for z in modes),
  perm_ge=sum(v for z,v in lab.items() if z>=observed),perm_N=sum(lab.values()),perm_hist=lab)
def month(n,A):
 T=targets(n);S={}
 for j,b in A.items():
  row=raws[n][b['locus']];S[j]=row if 1<=len(row)<=2 and all(map(simple,row))else None
 groups={m:[v for k,v in T.items()if v['month']==m]for m in range(3,13)}
 results={}
 for stability in [False,True]:
  targets_ok={m:[a['words']for a in v]for m,v in groups.items()if S[m]and all('words'in a and (not stability or a['stable']) for a in v)}
  planted={m:[S[m]if len(S[m])==2 else S[m]+['zzzz'] for _ in w]for m,w in targets_ok.items()}
  results['stable'if stability else 'nominal']=dict(actual=test_scores(targets_ok,S),injection=test_scores(planted,S))
 return dict(safe_source={str(j):bool(T)for j,T in S.items()},slots=T,scores=results)
def run():
 verify_input();A=clockpos();print('residuals', [v['angle_distance_deg']for v in A.values()])
 save('clock_source.json',A)
 rings={n:ring_stats(n)for n in ['ZL','IT','common']};save('rings.json',rings)
 for n,R in rings.items():print(n,'rings',[[k,v['onset'],v['n'],v['standalone']]for k,v in R['counts'].items()]);print(R['direct'],R['broad'])
 months={n:month(n,A)for n in ['ZL','IT']};save('months.json',months)
 for n,R in months.items():
  print(n,{k:v.get('abstain')for k,v in R['slots'].items()if v.get('abstain')});print(R['scores']['nominal']['actual'])
if __name__=='__main__':run()
