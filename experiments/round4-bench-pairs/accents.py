"""Inspection-only crops of the two discovery captions and same-block handwriting controls."""
from discover import C,clip,rotate,sys,subprocess,Path,sha256,Image
clip('raw9',(3740,2630,4070,2865))
rotate('sharp9',(3740,2630,4070,2865),172,3)
rotate('sharp22',(2140,2397,2420,2540),-2,3)
clip('same-corner',(2850,484,3770,1130),670)
def source(i,h):
 p=C/f'{i}-full.jpg'
 if '--fetch' in sys.argv and not p.exists():
  subprocess.run(['curl','-fsSL','--max-time','200','--retry','2',f'https://collections.library.yale.edu/iiif/2/{i}/full/full/0/default.jpg','-o',str(p)],check=True)
 if not p.exists():p=Path('/tmp/voy-fold')/p.name
 assert sha256(p.read_bytes()).hexdigest()==h
 return Image.open(p)
def panel(p,n,box):
 p.crop(box).save(C/(n+'.png'))
a=source(1006194,'0518312a566ee713a46c9887d8b8b9d7141d14095e360661789c1dad9b5c0d1c')
panel(a,'controls',(3327,2755,3975,3005))
b=source(1006196,'4b0f31d1e08b8f026886aa599232b7dfcd33417b1eef43a44e619c3ebd21faa5')
panel(b,'ctrl68a',(1796,345,2278,697))
panel(b,'ctrl68b',(3200,520,3740,742))
