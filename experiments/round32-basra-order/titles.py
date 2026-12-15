"""Literal anchor relations, preserving source roles. No assignment of meanings."""
from common import *
import unicodedata as U
materialize({'core':M})
V7=(M/'m30paper7.md').read_text().splitlines()
V6=zipfile.ZipFile(M/'m30supp6.zip').read('supplementary/RECIPE_FULL_BM_PARALLEL.md').decode().splitlines()
V4=zipfile.ZipFile(M/'m30kb4.zip').read('supplementary/RECIPE_AH_MAPPING.md').decode().splitlines()
anchors=V6[1314].split('with: ')[1].split('. This')[0].split(', ')
assert len(anchors)==12 and ', '.join(anchors) in V4[245]
def normalize(w):
 w=U.normalize('NFC',w.lower()).replace('ṣ','sh').replace('ṛ','ri')
 return re.sub('[^a-z]','',U.normalize('NFD',w))
def heads(ls,line_range):
 head={}
 for n in line_range:
  data=ls[n-1].split('|')
  if not data[1].strip().isdigit():continue
  k=data[2].strip()
  assert k not in head
  head[k]=data[4].split('(')[0].lower()
 assert len(head)==23
 return head
def max_pairs(g):
 # Maximum number of non-conflicting witnesses (one page, one anchor).
 out={}
 def expand(a,seen):
  for p in g[a]:
   if p in seen:continue
   seen.add(p)
   if p not in out or expand(out[p],seen):
    out[p]=a
    return True
  return False
 for a in g:expand(a,set())
 return len(out)
def summarize(g):
 return dict(anchor_hits=sum(bool(e) for e in g.values()),distinct_slots=len(set().union(*g.values())),injective=max_pairs(g),matches=g)
def search(texts,explicit=False):
 g={};partials={}
 for a in anchors:
  parts=[normalize(x)for x in re.split('[+-]',a)]
  h={sub:[i for i,x in texts.items()if sub in normalize(x)]for sub in parts}
  if len(h)>1:partials[a]=h
  g[a]=[k for k in texts if all(k in ids for ids in h.values())]
  assert g[a]==[k for k in texts if re.search('.*'.join(parts),normalize(texts[k]))]
 out=dict(literal=summarize(g),constituents=partials)
 if explicit:
  ext={a:ks.copy()for a,ks in g.items()}
  for a,k,condition in [('Unmada+Apasmara','f113r','unmada'),('Sarvaroga','f111r','roganidana'),('Sopha','f103v','sotha')]:
   assert condition in normalize(texts[k])
   if k not in ext[a]:ext[a].append(k)
  out['hypothesis_granted']=summarize(ext)
 return out
def result():
 v7=heads(V7,range(859,883))
 v4=heads(V4,range(100,125))
 cmp={int(row.split()[0]):row.split()[1] for row in Path('vstems.tsv').read_text().splitlines()if row.strip()and not row.startswith('#')}
 return dict(anchor_order=anchors,printed_V_Copenhagen=search(cmp),V7=search(v7,True),V4_retrospective=search(v4,True),source_locator=dict(V6=1315,V7=[859,882],V4=[100,124],comparator_1based_pdf=[248,249]))
if __name__=='__main__':dump(result())
