from pathlib import Path
import io,os,sys,subprocess,hashlib,json,fitz
from PIL import Image
D=Path(__file__).resolve().parent
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
URL='https://umb.herbalgram.org/media/3jojkmox/issue100.pdf'
def obtain():
 p=C/'tuck-hg100.pdf'
 if not p.exists():
  assert '--fetch'in sys.argv
  C.mkdir(exist_ok=True,parents=True)
  b=subprocess.check_output(['curl','-fsSL','--max-time','360','--max-filesize','130000000','--retry','1',URL])
  assert b.startswith(b'%PDF-') and len(fitz.open(stream=b,filetype='pdf'))==108
  with p.open('xb')as f:f.write(b)
 return p
def shot(page,output=None,rect=None,zoom=1.4):
 doc=fitz.open(obtain());p=doc[page]
 pix=p.get_pixmap(matrix=fitz.Matrix(zoom,zoom),clip=fitz.Rect(*rect)if rect else None)
 path=output or C/('tuck-hg'+str(page)+'.png')
 pix.save(path);return path
if __name__=='__main__':
 p=obtain()
 print(sha(p),p.stat().st_size)
 for pg in sys.argv[1:]:
  if pg.isdigit():shot(int(pg))
