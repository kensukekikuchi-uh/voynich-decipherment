"""Independent spelling-only reproduction. Reads the source as data, never executes it."""
import ast,re,os,hashlib,collections,itertools
from pathlib import Path
from functools import lru_cache
SRC=Path(os.environ.get('VM_SAFAR','../sraw'))
h=lambda q: hashlib.sha256(q).hexdigest()
def raw(name,sha):
 p=SRC/name
 if not p.is_file():p=SRC/(name+'.txt')
 q=p.read_bytes();assert h(q)==sha
 return q.decode()
def assignments():
 text=raw('cappelli_filter.py','8d2982dd28e81cbe04ccca493123fd3c2f9f6727dc3aa1a182ec132d98e285bf')
 fields={}
 for node in ast.walk(ast.parse(text)):
  if isinstance(node,ast.Assign)and isinstance(node.targets[0],ast.Name):
   k=node.targets[0].id
   if k in {'VERSION','PREFIXES','STEMS','TOXICITY_LOCKS','BANNED_SPECIFIC_TAXA'}:
    fields[k]=ast.literal_eval(node.value)
 assert fields['VERSION']=='1.7.0'
 # No taxonomy override can change these classifications: labels contain
 # no banned string, even after joining with a space in the documented order.
 for a,b in itertools.product([*fields['STEMS'].values(),'N/A'],[*fields['PREFIXES'].values(),'N/A']):
  assert not any(t in (a+' '+b).lower()for t in fields['BANNED_SPECIFIC_TAXA'])
 return fields
F=assignments()
prefix=tuple(sorted(F['PREFIXES'],key=len,reverse=True))
stem=tuple(sorted(F['STEMS'],key=len,reverse=True))
locks=tuple(sorted(F['TOXICITY_LOCKS']))
def examples():
 text=raw('README.md','62b30c0aa1d15c9159f4a63586855c9e927d71495601d527f3ecd3ceb09637f9')
 rows=[]
 for line in text.splitlines()[53:56]:
  w,x,y,z=re.findall(r'\x60-?([a-z]+)-?\x60',line)
  assert w==x+y+z
  rows.append([w,x,y,z])
 assert len(rows)==3
 return rows
def sanitize(s):
 if s.startswith('#'):return []
 for pattern,flags in [(r'<[^>]+>',0),(r'\(text not printable\)|\{figure\}|\{ábra\}',re.I),(r'[!*%=\-]',0)]:
  s=re.sub(pattern,'',s,flags=flags)
 return [w.strip()for w in s.strip().split('.')if w.strip()]
@lru_cache(None)
def read(w):
 assert w
 guard=any(s in w for s in locks)
 a=next((s for s in prefix if w.startswith(s)),'')
 has=any(s in w for s in stem)
 color='G'if guard or (a and has)else 'Y'if a or has or len(w)<=2 else 'R'
 tail=w[len(a):]
 b=next((s for s in stem if s in tail),'')
 c=tail.replace(b,'')if b else tail
 # Could *any* pair of fixed units spell an ordered prefix/stem split?
 exact=tuple((p,s,w[len(p+s):])for p in prefix for s in stem if w.startswith(p+s))
 if guard:kind='lock'
 elif not a:kind='no_prefix'
 elif not b:kind='stem_lost_after_prefix'if has else 'no_stem'
 elif a+b+c!=w:kind='order_or_copy_loss'
 else:kind='direct'
 assert not exact or color=='G'
 if kind=='direct':assert (a,b,c)in exact
 return (a,b,c),color,kind,exact
def test():
 assert sanitize('<fA.1,@P0>  x.y,z.<->a.?b.c.d-')==['x','y,z','a','?b','c','d']
 # All two-part planted positives followed by a reserved sign.
 pairs=0
 for p,s in itertools.product(prefix,stem):
  w=p+s+'z';(a,b,c),color,k,exact=read(w)
  assert color=='G'and (p,s,'z')in exact and (p,s,'z')==(a,b,c)
  pairs+=1
 # Read fields without the saved original spelling, not the dictionary as
 # a whole. The following cases deliberately leave the *same* residue.
 trio=['qotcheeyz','qotzcheey','qotcheeycheeyz']
 assert len({read(w)[0]for w in trio})==1
 assert list(map(lambda x:read(x)[2],trio))==['direct','order_or_copy_loss','order_or_copy_loss']
 assert read('pchedy')[2]=='stem_lost_after_prefix'
 # Ordered split can be possible despite the greedy choice of a longer
 # stem that starts later. Never equate greedy failure to impossibility.
 assert read('qotchedzzcheey')[2]=='order_or_copy_loss'and read('qotchedzzcheey')[3]
 return {'positive_pairs':pairs,'control_collision':trio,'shared_fields':read(trio[0])[0]}
