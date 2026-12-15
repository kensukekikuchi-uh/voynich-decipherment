"""Only accepted photograph-registration positions enter independent reader file."""
from match import *
import random
from PIL import ImageOps,ImageDraw
res=json.loads((D/'positions.json').read_text())
seq=[k for k,v in res.items()if v['pass_rule']]
assert seq==['10','11','13','17','18']
random.Random(145219).shuffle(seq)
paths={}
def prepare(pth):
 out=Path(pth);out.mkdir(parents=True,exist_ok=True)
 for i,key in enumerate(seq,1):
  x=res[key];p=x['expected'];b=x['ranked'][0][1]['rect']
  pth=sourcefig('f'+p+'.jpg',p)
  with Image.open(pth)as src:
   m,n,a,c=b
   inset=src.crop((m,n,a,c))
   extra=src.crop((max(0,m-148),max(0,n-68),a+158,c+88))
   inset.thumbnail((785,340));extra.thumbnail((872,385))
   canvas=Image.new('RGB',(900,760),'white')
   dst=(12,22);canvas.paste(inset,dst)
   me=(12,380);canvas.paste(extra,me)
   draw=ImageDraw.Draw(canvas)
   draw.text((14,4),'BLOCK '+str(i).zfill(2)+'     READ TOP ONLY / CONTEXT BELOW',fill='black')
   draw.text((14,360),'CONTEXT ONLY',fill='black')
   canvas=canvas.crop((0,0,900,min(760,395+extra.height)))
   f=out/f'A{i:02d}.jpg';canvas.save(f,quality=93,optimize=True)
   paths[f.name]={'fig':key,'folio':p,'hex':sha(f.read_bytes()),'rect':b}
 # Public key appears only in independent task, separate from reading set.
 with fitz.open(fetch('g.pdf',RGP,PDF))as d:
  q=fitz.Pixmap(d,93)
  Image.frombytes('RGB',[q.width,q.height],q.samples).save(out/'KEY.png')
 return paths
if __name__=='__main__':
 out=C/'reader'
 s=json.dumps(prepare(out),indent=1)+'\n'
 (D/'reader-links.json').write_text(s)
 print(sha(s.encode()))
