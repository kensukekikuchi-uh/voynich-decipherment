"""Independent check with your own reading of the photographed register; no writes to archive."""
import decode,sys,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import json
def main():
 if len(sys.argv)!=2:sys.exit('python -B independent_check.py your-reading.txt')
 p=Path(sys.argv[1]).resolve()
 x=p.read_text(encoding='utf8').splitlines()
 if len(x)!=8 or not all(s.startswith('%02d '%k) for k,s in enumerate(x,1)):
  sys.exit('Supply exactly eight numbered lines 01 ... to 08 ..., with only expansions in parentheses.')
 print('Alternative independent reading; not the frozen transcription. Input SHA:',hashlib.sha256(p.read_bytes()).hexdigest())
 z={k:[decode.latin(s[3:],m)for s in x]for k,m in [('visible',False),('expanded',True)]}
 old=json.loads((decode.D/'verification.json').read_text())
 for k in z:
  print(k,'equal frozen digest at lines',[l for l,_,h in old['arms'][k]['fingerprint']if h==decode.hc(z[k][l-1].encode())])
 decode.plain=lambda:z
 print('true distances, normalized and expanded; eligible substrings may move if the text differs')
 for mode,ref in z.items():
  for r in decode.ro():
   q=''.join(decode.KEY.get(v,'?') for v in sum(r,[]))
   print(mode,decode.dyn(q,''.join(ref)),len(q))
 # Distance and all null distributions: run in isolation; source inputs remain untouched.
 with TemporaryDirectory(prefix='venice_compare_')as td:
  old=decode.D
  for k in ('PASINI.txt','R1.txt','R2.txt'):(Path(td)/k).write_bytes((old/k).read_bytes())
  decode.D=Path(td)
  decode.calc()
if __name__=='__main__':main()

