"""Check predictions, occurrence, control shifts, and grammar-reader transcriptions."""
from select_case import *
from collections import Counter
def plain(s):
 return ' '.join(''.join(z for z in s.lower()if z.isalpha()or z.isspace()).split())
def folded(s):
 return plain(s).translate(str.maketrans({'ъ':'','ѥ':'є','ѣ':'і'})).replace('коупил','купил')
def score():
 lock('BLIND');q=generate()
 assert q==json.loads((D/'masked.json').read_text(),object_hook=lambda d:{int(a)if a.isdecimal()else a:v for a,v in d.items()})
 masks=q['masks'];shown={t['group']:t['shown']for t in masks.values()}
 for n in ('native','long'):
  u=shown[n];v=shown['shuffled_'+n]
  assert u!=v and sorted(''.join(u))==sorted(''.join(v)) and list(map(len,u))==list(map(len,v))
 assert q['target']['chosen']['prediction']==shown['native']
 tags={'short':CHOICE[20],'long':CHOICE[12]}
 alphabet=set(''.join(json.loads((k.D/'keys.json').read_text())['keys'].values()))
 report=dict(coverage=q['target'],unavailable_in_rule={t:sorted(set(''.join(shown[t]))-alphabet)for t in tags})
 readers=json.loads((D/'readings.json').read_text())
 for who in ('reader1','reader2'):
  evaluations={}
  for m,t in masks.items():
   prop,conf,note=readers[who][m];g=t['group']
   r=evaluations[m]=dict(type=g,confidence=conf)
   if prop is None:r['offered']=False;continue
   assert len(prop)==3 and all(set(plain(v))<=c.alphabet|set('ъѥѣ ') for v in prop)
   valid=[c.cons(x)==y for x,y in zip(prop,t['shown'])]
   r.update(offered=True,valid_groups=valid)
   if g in tags:
    for key,method in [('literal',plain),('orthographic',folded)]:
     r[key]=[bool(valid[j]and method(a)==method(b))for j,(a,b)in enumerate(zip(prop,tags[g]))]
  report[who]=evaluations
 report['same_full_restoration']={m:(False if any(readers[w][m][0]is None for w in ('reader1','reader2'))else list(map(plain,readers['reader1'][m][0]))==list(map(plain,readers['reader2'][m][0])))for m in masks}
 return report
if __name__=='__main__':
 r=score();f=D/'scores.json'
 s=json.dumps(r,indent=1,ensure_ascii=False)+'\n'
 if '--record'in sys.argv:
  with f.open('x')as fo:fo.write(s)
 else:assert f.read_text()==s
 print(r['coverage'],r['unavailable_in_rule'])
 for w in ('reader1','reader2'):
  for m,t in r[w].items():
   print(w,m,t['type'],t['confidence'],sum(t.get('valid_groups',[])),*[sum(t[q])for q in ('literal','orthographic')if q in t])
 print('agreement',r['same_full_restoration'],c.sha(s.encode()))
