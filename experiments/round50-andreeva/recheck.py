"""Independent route: enumerate line segmentations and propagate a prefix automaton.
No core import and no use of its incidence until the final comparison."""
import re,json,os,itertools,functools
from pathlib import Path
from collections import defaultdict,Counter
R=Path(os.environ['VM_ROOT'])
def read(p):return json.loads(Path(p).read_text())
def lines(file):
 chosen=read(R/'round19-linear-leaf/images.json')
 found=defaultdict(list)
 for line in file.read_text().splitlines():
  if not line.startswith('<f'):continue
  tag,sep,tail=line.partition('>')
  if not sep or '. ' in tag or '.' not in tag:continue
  page,_,code=tag[1:].partition('.')
  if page not in chosen or not re.match(r'\d+,[^P]?P[0-9]',code):continue
  groups=re.sub(r'<.*?>',lambda a:'|'if a[0]in ('<->','<~>')else'',tail.strip()).split('|')
  options=[]
  for group in groups:
   a=group.split(',')
   alls=[]
   for sep in itertools.product(['','.'],repeat=len(a)-1):
    b=a[0]+''.join(sep[k]+v for k,v in enumerate(a[1:]))
    alls.append(tuple(t for t in re.split(r'[\s.]+',b)if t))
   options.append(alls)
  found[page].append((int(code.partition(',')[0]),options))
 return found
@functools.lru_cache(maxsize=None)
def opts(w):
 m=re.search(r'\[([^][]*)\]',w)
 if not m:return [w]
 return [y for alt in m[1].split(':')for y in opts(w[:m.start()]+alt+w[m.end():])]
@functools.lru_cache(maxsize=None)
def ok(word,target,mode):
 if mode=='literal':return word==target
 for z in opts(word):
  z=z.translate(str.maketrans('','','{}'))
  assert not re.search(r'[\[\]:]',z),(word,z)
  if mode=='preserve':
   z=re.sub(r"@\d+;|[?']", '.*',z)
   assert not re.search('[^a-z.*]',z),z
   if re.fullmatch(z,target):return True
  elif z==target:return True
 return False
def scenarios(chart):
 flat=lambda codes:tuple(tuple(t.split('.'))for c in codes for t in chart[c])
 for broad in [False,True]:
  stem=flat(['L12','L12b']+(['R12','R12b']if broad else []))
  root=flat(['R04']+(['L04']if broad else []))
  seeds=flat(['L01','R01','R01b']);grows=flat(['L07'])
  for key,roles in [('both2',[stem,root]),('p636',[stem,seeds,root]),('p672',[stem,root,grows])]:
   prefix=('wide' if broad else 'narrow')+'-'+key
   yield prefix,roles
   yield prefix+'-rev',roles[::-1]
def dp(records,roles,mode):
 # A line ending in an earlier matched prefix can never improve an extension.
 # Keep all start/finish states *within* each line before taking the maximum.
 route=()
 for nr,segments in records:
  for choices in segments:
   best=route
   for words in choices:
    state={0:route}
    for i in range(len(words)):
     prior=state[i];k=len(prior)
     if i+1 not in state or len(state[i+1])<k:state[i+1]=prior
     if k==len(roles):return prior
     for needle in roles[k]:
      j=i+len(needle)
      if j<=len(words) and (j not in state or len(state[j])<=k) and all(ok(w,t,mode)for w,t in zip(words[i:j],needle)):
       state[j]=prior+((nr,'.'.join(words[i:j]),'.'.join(needle)),)
    if len(state[len(words)])>len(best):best=state[len(words)]
   route=best
 return route
def incidence(records,chart):
 a=set()
 for i,segs in records:
  for choices in segs:
   for parts in choices:
    a.update(parts)
    a.update(v+'.'+w for v,w in zip(parts,parts[1:]))
 return sorted(k for k,v in chart.items()if not a.isdisjoint(v))
def main():
 chart=read('chart.json')
 inventory={};examples={};views={}
 for e,p in [('IT',R/'calendar/IT2a-n.txt'),('RF',R/'calendar/RF1b-er.txt'),('ZL',R/'ZL3b-n.txt')]:
  faces=lines(p)
  assert len(faces)==120
  inventory[e]={f:incidence(rows,chart)for f,rows in faces.items()}
  for mode in ('literal','alternates','preserve'):
   mark=e+'-'+mode
   examples[mark]={};views[mark]={}
   for key,roles in scenarios(chart):
    found={}
    for f,rows in faces.items():
     path=dp(rows,roles,mode)
     if f=='f9v':views[mark][key]=path
     if len(path)==len(roles):found[f]=path
    examples[mark][key]=found
   print(mark,len(examples[mark]['narrow-p672']),len(examples[mark]['narrow-p636']),views[mark]['narrow-p672'])
 vals=read('incidence.json');seq=read('order.json')
 for edit in inventory:
  idx='HerbP-whole-'+edit
  assert inventory[edit]==vals[idx], edit
  for face,names in seq[idx].items():
   assert sorted(k for k,d in examples[edit+'-literal'].items()if face in d)==names
 Path('recheck.json').write_text(json.dumps(dict(complete=examples,f9v_prefixes=views),sort_keys=True,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
