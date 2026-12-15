"""Optional local source-image reconciliation. Only in a temporary directory."""
from common import *
import tempfile,subprocess
d=Path(os.environ['BM_PUBLIC']).resolve()
materialize({'comparator':d,'visual':M})
assert digest((d/'jpts.pdf').read_bytes())==Path('additional.tsv').read_text().splitlines()[0].split('\t')[2]
hashes={f:h for h,f in (line.split()for line in Path('IMAGES').read_text().splitlines())}
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td)
 for f,sz,stem,pgs in [(d/'kbdk.pdf',2000,'cmp',range(246,250)),(d/'jpts.pdf',1900,'jpts',[10]),(M/'m31bm1.pdf',1750,'vol1',[3]),(M/'m30bm.pdf',1750,'vol2',[8,9]),(M/'m30bm.pdf',1670,'p',[62,70,74,192,195,209,248,249,252])]:
  for i in pgs:
   subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-scale-to',str(sz),'-png','-gray',f,tmp/stem],check=True)
 for name,h in hashes.items():verify(tmp/name,h)
print(len(hashes),'source renders verified (Poppler 25.03.0).')
