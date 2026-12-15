"""Localized, selected after inspecting the leave-one contrasts, not the primary test."""
from sensitivity import panels
import carrier as c,ranklaw as k
from pathlib import Path
import json,os,collections,sys,re
D=Path(__file__).resolve().parent
def series(tag):
 groups=c.vms(tag);other=panels(tag)
 out={'fit':groups['fit'],'B2':groups['B2'],'S3':groups['S3'],'H1':groups['H1']}
 for key in ('H2_B_DG','H3_B_Q','H5_B_FH','S3_A_58'):out[key]=other[key]
 flags=c.locface('ZL'if tag=='RF'else tag)
 out['H2_N']=[];out['H2_f115r']=[]
 for line in c.d.read(tag):
  if line.hand!='2' or not (line.sheet[0]=='N' or line.page=='f115r'):continue
  name='H2_N' if line.sheet[0]=='N'else'H2_f115r'
  leaf=re.match(r'f[0-9]+',line.page)[0]
  for i,w in enumerate(line.words):
   j=c.one(w,'k','t')
   if j is None or w[j-1]+w[j+1]=='ch':continue
   mask=w[:j]+'_'+w[j+1:];p=line.page
   out[name].append(c.Occ(f'{p}.{line.no}.{i+1}',(p,flags.get((p,line.no),-1),(i==0,i==len(line.words)-1),j,len(w)),p,leaf,mask,(w[j-1],w[j+1]),int(w[j]=='k')))
 return {label:[o for o in x if o.context[0]in 'lo' and o.context[1]in 'ae']for label,x in out.items()}
def text(o):return o.masked.replace('_','k'if o.y else't')
def test(q):
 freq=collections.Counter((o.context[0],o.y)for o in q)
 ph=[o._replace(cell=o.cell+(o.masked[:o.masked.index('_')-1]+'_'+o.masked[o.masked.index('_')+1:],))for o in q]
 scores=[int(o.context[0]=='l')for o in ph]
 trial=k.diagnose(k.prep(scores,ph))
 fields=collections.defaultdict(list)
 for o in ph:fields[o.cell].append(o)
 # Direct counts of discordant pairs, l-positive versus o-positive at identical spelling frame.
 a=b=0;examples={}
 for f,items in fields.items():
  u=collections.Counter((o.context[0],o.y)for o in items)
  a+=u['l',1]*u['o',0];b+=u['l',0]*u['o',1]
  for left,right in ((1,0),(0,1)):
   lab='aligned'if left else'exceptional'
   if not u['l',left] or not u['o',right] or lab in examples:continue
   p=next(o for o in items if o.context[0]=='l'and o.y==left)
   r=next(o for o in items if o.context[0]=='o'and o.y==right)
   examples[lab]=[p.loc,text(p),r.loc,text(r)]
 assert a-b==trial['U2']-trial['pairs']
 trial.update(sameFrameWins=a,sameFrameLosses=b,inputN=len(q),counts=[freq[g]for g in [('l',1),('l',0),('o',1),('o',0)]],examples=examples)
 return trial
def consensus(x):
 def index(rows):return {r.loc:(r.masked,r.y,r.cell[3:5])for r in rows}
 return {name:[o for o in g if all(ix.get(o.loc)==(o.masked,o.y,o.cell[3:5])for ix in (j,m))]
  for name,g in x['ZL'].items()for j,m in [(index(x['IT'][name]),index(x['RF'][name]))]}
def main():
 ss={t:series(t)for t in c.SRC};ss['shared']=consensus(ss)
 out={}
 for t,groups in ss.items():
  out[t]={}
  for label,q in groups.items():
   z=out[t][label]={'all':test(q),'first':test(c.dedup(q))}
   u=z['all']
   print(t,label,u['counts'],[(v['N'],v['sameFrameWins'],v['sameFrameLosses'],v['twoSidedP'],v.get('leafFlip'))for v in z.values()],flush=True)
   if t=='shared':
    z['lt']=[(o.loc,text(o)) for o in q if o.context[0]=='l'and o.y==0]
 blob=json.dumps(out,sort_keys=True,indent=1)+'\n'
 if '--check'in sys.argv:assert blob==(D/'localized.json').read_text()
 else:(D/'localized.json').write_text(blob)
 print('SHA:',c.sha(blob.encode()))
if __name__=='__main__':main()

