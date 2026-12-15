"""IT2a line handling; IVTFF <-> is a graphic break, equal to a space for word parsing.
Raw record kept, unknowns retained; no filling or reinterpretation.
"""
from pathlib import Path
import os,re,hashlib
def source():
 path=Path(os.environ.get('VM_ROOT','..'))/'structure/IT2a-n.txt'
 b=path.read_bytes()
 assert hashlib.sha256(b).hexdigest()=='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
 return b.decode('latin-1').splitlines()
def read_rows():
 for line in source():
  m=re.match(r'^<(?P<loc>f[^.,<>]+[.]\d+[a-z]?),(?P<tag>[^>]+)>\s*(?P<body>.*)',line)
  if not m:
   assert not re.match(r'^<f[^.,<>]+[.]',line)
   continue
  loc,tag,body=m.groups()
  clean=re.sub('<[^>]+>','',body.replace('<->','.')).strip()
  assert re.fullmatch(r'[a-z?.]*',clean)
  words=[x for x in clean.split('.') if x]
  yield (loc,tag,body,words)
def profile():
 rows=list(read_rows())
 words=[t for _,_,_,words in rows for t in words]
 return {'lines':len(rows),'unique_lines':len(set(loc for loc,_,_,_ in rows)),
  'words':len(words),'types':len(set(words)),'nonseparators':sum(map(len,words)),
  'unknown_marks':sum(w.count('?') for w in words),'rows_with_unknowns':sum('?' in x for _,_,x,_ in rows),
  'words_with_unknowns':sum('?' in t for t in words),'only_unknowns':sum(set(t)=={'?'} for t in words),
  'hyphens':sum(x.count('<->') for _,_,x,_ in rows)}
if __name__=='__main__':print(profile())
