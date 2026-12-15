"""Keep article and supplement versions separate; original statements tested before sensitivity."""
from common import *
materialize({'core':M,'check':R})
from openers import order,cells,z2,A,key
G='data/decoded_vocabulary.tsv'; WG=z2.read(G).decode().split('\n')
class Mask:
 def __init__(self,target):
  self.target=target
 def read(self,f):
  if f!=G:return z2.read(f)
  return '\n'.join(row for n,row in enumerate(WG,1)if n!=self.target).encode()
def ablate():
 hits=[]
 for n,x in enumerate(WG,1):
  a=x.strip().split('\t')
  if len(a)>11 and a[2].strip().translate(str.maketrans('ēæī','eei'))in ('tedala','tedula'):
   hits.append([n,*[a[i]for i in (0,1,2,11)]])
 assert [x for x in hits if x[4]in ('LOCKED','HIGH')]==[[8038,'7961','teedal','tēdala','HIGH']]
 d=key(Mask(8038));plain=key(); normal=key(z2)
 xs=json.loads(Path('openers.json').read_text())['rows']
 def show(x):
  e=x['db']['eva']
  return dict(eva=e,before=normal(e),after=d(e),direct=plain(e),folio=x['folio'])
 changes=[show(x)for x in xs if show(x)['before']!=show(x)['after']]
 return dict(keyed_forms=hits,affected=changes,tested=len(xs),masked_reproduced=sum(d(x['db']['eva'])==x['opener']for x in xs))
def chapter_changes():
 published=order(); s6=[n for n in range(1121,1146)if n not in (1133,1134)];diff=[]
 for x,n in zip(published,s6,strict=True):
  a=cells(A[n-1]); assert x['folio']==a[1]
  old=[]if a[3]in ('ABSENT','NONE')else list(map(int,a[3].split('/')))
  if old!=x['bm']:diff.append(dict(v6_line=n,folio=x['folio'],v6=old,v7=x['bm'],v7_line=x['v7line']))
 return diff
def result():
 return dict(v6_to_v7_unglossed_numbers_changes=chapter_changes(),lexicon_effect=ablate())
if __name__=='__main__':dump(result())

