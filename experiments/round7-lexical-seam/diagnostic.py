"""Post-primary check: is changing *the target measurement only* enough to account for score behavior?"""
from score import *
assert sha(BASE/'BASELINE')=='5dce9abee2da08c636dc19ebac582417646d0b46a8b76a2e7a7d4d0f6c627c6e'
for row in (BASE/'BASELINE').read_text().splitlines():
 h,n=row.split('  ');assert h==sha(BASE/n)
def main():
 pred=read('vo-prediction');m=read('outcomes');modes={}
 for name in ('ZL','IT'):
  t=ink.parse(triples.source(V[name]));eligible=[];ct=Counter();keep=Counter()
  for r,z in zip(pred,m,strict=True):
   loc,i=r['loc'].split(':');i=int(i)
   if loc not in t:ct['no_line']+=1;continue
   l=t[loc];s=r['word']
   if name=='IT':
    positions=[k for k in range(len(l.letters)-7)if l.letters[k:k+8]==s and ink.FIGURE not in l.mark[k:k+7]]
    if len(positions)!=1:ct['ambiguous_occurrence']+=1;continue
    i=positions[0]+3
   assert l.letters[i-3:i+5]==s
   if l.mark[i]not in (0,1):ct['uncertain_cut']+=1;continue
   physical=z['status']in('wide','narrow')
   if physical:keep[z['status']+('-split'if l.mark[i]else'-joined')]+=1
   eligible.append(dict(r,answer=l.mark[i],physical=physical))
  print(name,ct,keep)
  modes[name]=dict(excluded=dict(ct),direct_overlap=dict(keep),all=evaluate(eligible),clear_photo_only=evaluate([r for r in eligible if r['physical']]))
 dumps(BASE/'diagnostic.json',modes)
if __name__=='__main__':main()
