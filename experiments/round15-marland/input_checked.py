"""Literal 16e6 H / ZL / IT layout comparison. This is not a decoder."""
import gzip,hashlib,json,re,os
from collections import Counter,defaultdict
from pathlib import Path
here=Path(__file__).resolve().parent;os.chdir(here)
DATA={a:Path(os.environ.get(k,f))for a,k,f in [
 ('H','MAR_E6','../../voy_language/verify8/text16e6.evt.gz'),
 ('ZL','MAR_ZL','../ZL3b-n.txt'),('IT','MAR_IT','../calendar/IT2a-n.txt')]}
HASH={'H':'d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da','ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'}
def sha(b):return hashlib.sha256(b).hexdigest()
base='https://www.voynich.nu/data/'
ext={'H':'https://www.ic.unicamp.br/en/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz','ZL':base+'ZL3b-n.txt','IT':base+'IT2a-n.txt'}
vis='https://collections.library.yale.edu/iiif/2/1006272/175,1130,2205,115/full/0/default.jpg'
raweva=re.compile(r'^<(f\d+[rv]\d*)\.([a-zA-Z0-9.]+);([A-Z])>[ \t]*(.+)$')
rawivt=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),(.)(P\w)>[ \t]*(.+)$')
r0is=re.compile(r'[a-z]+')
def strip_comments(v,h):
 if h:
  return re.sub(r'{[^{}]*}','',v)
 return re.sub(r'<![^>]*>|<%>|<\$>','',v)
def slots(w,h,wide):
 b=strip_comments(w,h)
 if h:
  b=b.replace('!','').replace('%','').replace('=','')
  b=re.split(r'[.,-]' if wide else r'[.]',b.rstrip('-'))
 else:
  b=b.replace('<->','-')
  b=re.split(r'[.,-]' if wide else r'[.]',b)
 return [s.strip()for s in b if s.strip()]
def strict(q):return [a for a in q if r0is.fullmatch(a)]
def counts_group(records,h):
 n=Counter()
 for p,v in records:
  for w in (False,True):
   k='wide'if w else 'strict'
   q=slots(v,h,w)
   n[k+'_slots']+=len(q)
   n[k+'_clear_lowercase_slots']+=len(strict(q))
 n['loci']=len(records)
 return dict(n)
def rows(path,ed):
 b=path.read_bytes()
 if ed in HASH:assert sha(b)==HASH[ed]
 s=(gzip.decompress(b)if ed=='H'else b).decode('latin-1')
 target={}
 if ed=='H':
  gr=defaultdict(list)
  for row in s.splitlines():
   m=raweva.fullmatch(row)
   if m:
    p,k,a,d=m.groups()
    if p=='f114r'and k=='P1.16':target[a]=d
    if k and p!='f0':gr[a].append((p+'.'+k,d))
  assert len(gr)>1 and 'H'in target
  assert sum(p.startswith(('f114r.P','f114r.T'))for p,v in gr['H'])==45
  info=dict(all_h=counts_group(gr['H'],True),all_parallel_rows=counts_group([xy for v in gr.values()for xy in v],True),by_id={k:counts_group(v,True)for k,v in gr.items()})
  assert b'Last edited on 1998-12-05' in gzip.decompress(b)[:240]
  chosen=target['H'];loc='f114r.P1.16;H'
  f=lambda w: {k:slots(v,True,w) for k,v in sorted(target.items())}
 else:
  m=[r.groups()for line in s.splitlines() if(r:=rawivt.fullmatch(line))and r[1]=='f114r']
  assert len(m)==45 and m[15][1]=='16'
  chosen=m[15][-1];loc='f114r.'+m[15][1]+','+m[15][2]+m[15][3]
  info={}
  f=lambda w:{}
 vals={}
 for wide in (False,True):
  ww=slots(chosen,ed=='H',wide)
  mx=str(wide).lower()
  vals[mx]=dict(n_slots=len(ww),n_clear=len(strict(ww)),selected=ww,parallel=f(wide))
 return dict(file=path.name,url=ext[ed],sha=sha(b),locus=loc,full_input_counts=info,target=vals)
def perform():return dict(physical=dict(img=vis,object_id=1006272,physical_line=16,n_body_lines=45,full_size=[2599,3787],sha='fc76cfcb2e6f8911b3928c59772c9c4eca7854dd2a260bec81972f78b883aa37'),files={k:rows(p,k)for k,p in DATA.items()})
def write(p,v):
 a=Path(p);s=json.dumps(v,sort_keys=True,indent=1,ensure_ascii=False)+'\n'
 if not a.exists():a.write_text(s)
 else:assert a.read_text()==s,p
if __name__=='__main__':
 v=perform();write('input.json',v)
 for k,d in v['files'].items():print(k,d['locus'],[(a,b['n_slots'],b['n_clear'])for a,b in d['target'].items()])
 print(v['files']['H']['full_input_counts']['all_h']);print(v['files']['H']['full_input_counts']['all_parallel_rows'])

