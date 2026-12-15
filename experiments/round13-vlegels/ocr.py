"""OCR public-domain historical parallel witnesses; no raw OCR redistributed."""
from pathlib import Path
from hashlib import sha256
import os,subprocess,sys,concurrent.futures
BOOK=Path('Spano.pdf')
PAGES=list(range(1,76))+list(range(77,84))
RANGE={'Laurenziano':range(1,53),'Tesoro':range(53,76),'Aldobrandino':range(77,84)}
CACHE=Path('ocr')
def hashcheck():
 assert sha256(BOOK.read_bytes()).hexdigest()=='a04f0ca60f2b9070ea2f3ed6953e90f461d8569c9a8e2cccdc72dba322a73450'
 assert sha256((CACHE/'ita.traineddata').read_bytes()).hexdigest()=='b8f89e1e785118dac4d51ae042c029a64edb5c3ee42ef73027a6d412748d8827'
def page(n):
 return subprocess.check_output(['pdftoppm','-r','210','-f',str(n+36),'-l',str(n+36),'-singlefile','-gray',str(BOOK)])
def x(n):
 f=CACHE/f'p{n:03d}.tsv'
 if not f.exists():
  env={**os.environ,'OMP_THREAD_LIMIT':'1','OMP_NUM_THREADS':'1'}
  out=subprocess.check_output(['tesseract','stdin','stdout','-l','ita','--tessdata-dir',str(CACHE),
    '--psm','6','-c','tessedit_create_tsv=1'],input=page(n),env=env)
  assert out.startswith(b'level\tpage_num')
  f.write_bytes(out)
 return sha256(f.read_bytes()).hexdigest()
def run():
 hashcheck()
 with concurrent.futures.ThreadPoolExecutor(2) as pool:
  hs=[]
  for i,h in zip(PAGES,pool.map(x,PAGES)):
   hs.append(h)
   if i%20==0:print('printed p.',i,flush=True)
 print('Page TSV file hashes joined LF',sha256('\n'.join(hs).encode()).hexdigest(),flush=True)
if __name__=='__main__':run()
