"""Re-evaluate an independent visual reader's locked categories. No raw images."""
from pathlib import Path
from inventory import SHA,acquire
from collections import Counter
import argparse,re,json,hashlib
LABEL='otoky'
ORDER=sorted(range(1,13),key=lambda n:hashlib.sha256(('green-room4:'+str(n)).encode()).hexdigest())
NAMES=('part','root','leaf','cluster','stem')
# part: ? unclear, R root only, B root + substantial leafy stem
# root: single S, thick multiple M, fine bundle F, ? unclear
# leaf: absent 0, simple uncut U, deeply divided D, other or unclear ?
# cluster: N absent, Y present, ? unclear; stem: C recurved/coil, F forked, ? unclear
REFERENCE='RS0N?'
BLIND={'A':'??UN?', 'B':'BF?NF', 'C':'?F??C', 'D':'BFUNF', 'E':'BMDNC', 'F':'BFUNF',
       'G':'?F?NF','H':'RS0N?', 'I':'?M?N?', 'J':'RM0NF', 'K':'BSUNF', 'L':'BF??F'}
# Unblinded common-case coding, f89r1 #23–32, *separate*.
# For #29 count a slim leaf attached to a curving stem as a leafy shoot, also report uncertainty.
# A nodule with one united body is counted S here. Uncertain leads only to less similarity.
COMMON={23:'RS0N?',24:'BMUNF',25:'BSDNF',26:'BSDNC',27:'BSDNF',28:'RM0NF',29:'BSUNC',30:'BMDNF',31:'BMUNF',32:'BM?Y?'}
COM_REF='RS0N?'
def score(a,b):
 h=[name for name,x,y in zip(NAMES,a,b) if x==y and x not in '?0N']
 return dict(matches=h,total=len(h),part_and_trait=('part' in h and len(h)>=2))
def tab(ref,table,key):
 rows={str(k):dict(code=v,**score(ref,v))for k,v in table.items()}
 tr=rows[str(key)]
 return dict(reference=ref,rows=rows,target=key,target_score=tr['total'],target_meets=tr['part_and_trait'],
     ge=sum(d['total']>=tr['total'] for d in rows.values()),n=len(rows),
     any_hit=sum(d['total']>0 for d in rows.values()),satisfying=sum(d['part_and_trait'] for d in rows.values()))
def outside(raw):
 # Post-selection scope check: include Ri, other labels and running text, any whole token.
 sites=[]
 for line in raw.splitlines():
  m=re.fullmatch(r'<(f[0-9]+[rv][0-9]*\.\d+),.(..)>\s*(.*)',line)
  if not m:continue
  loc,t,r=m.groups()
  r=re.sub(r'<![^>]*>|<[%$]>','',r).replace('<->','.')
  if LABEL in r.split('.'):sites.append([loc,t])
 return sites
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=Path('..'))
 p.add_argument('--freeze',action='store_true');a=p.parse_args()
 commitments={'PLAN.md':'1fbfbbbdac9d978b41ecbc6540af0a65d42c3317f7be5614ce7958f696c4a271','inventory.json':'16b52be8a297b6c7f9b4a34ae4108effcc2fe802d7a178225b93bf9e6a7353a0',
 'REGISTER.md':'d711e4fa35075e4f9ea46791eafc6ca51361755013feaed323d1b932a855e93f','PREDICTIONS.md':'3b60d1a6c6fc67ba1ae6de46d1447e645a95c3fdd45988cd89732770bf9e4a47'}
 assert all(hashlib.sha256(Path(k).read_bytes()).hexdigest()==h for k,h in commitments.items())
 key=dict(zip(BLIND,ORDER));target=next(k for k,v in key.items()if v==4)
 scoped={n:outside(acquire(a.input,n)) for n in SHA}
 expected=[['f67r1.9','Ri'],['f88r.5','Lf'],['f99v.9','Lf']]
 assert all(v==expected for v in scoped.values())
 alt=BLIND|{'J':'RS0NF'}
 result=dict(key=key,full_scope=scoped,committed=commitments,
  files={'reference.png':'9c448d3076071769f8d9321f431cbdd26c7487e1a227c2bb45e17ab535c61b18','set.png':'0b14fbd4a3558c6b895e7fc8432ad5171355a3da379673aee5d2942a1f8219aa'},
  main=tab(REFERENCE,BLIND,target),row=tab(REFERENCE,{k:v for k,v in BLIND.items()if key[k]<=5},target),
  weaker_alt_J=tab(REFERENCE,alt,target),common_unblinded=tab(COM_REF,COMMON,25),
  common_strict=tab(COM_REF,{k:v for k,v in COMMON.items() if k in [23,24,25,26,28,30]},25))
 assert result['main']['ge']==1 and result['weaker_alt_J']['ge']==2
 d=Path('scores.json')
 if a.freeze:d.write_text(json.dumps(result,sort_keys=True,indent=1)+'\n')
 else:assert json.loads(d.read_text())==result
 print('ZL/IT/RF whole-token locations',expected)
 for k,v in result.items():
  if 'rows' not in v:continue
  print(k,{b:c for b,c in v.items()if b!='rows'})
if __name__=='__main__':main()
