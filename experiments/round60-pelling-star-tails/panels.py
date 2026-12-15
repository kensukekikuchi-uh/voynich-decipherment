"""R60 contact sheets. Runs only against cached public images; masked layout is reproducible."""
import argparse, json,hashlib,random,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
X={
'f104v':{1:384,2:406,3:408,4:408}, 'f104r':{10:326,11:332},'f103r':{19:368},'f116r':{2:148},
'f105r':{2:232,4:278,7:294,9:320}, 'f107v':{2:480,6:436,11:420,14:430},
'f111r':{2:224,6:280,12:260,16:254}, 'f113v':{2:334,6:356,11:392,14:416}}
D={
'training':['f104v'],
'objections':['f104r','f103r','f116r'],
'held':['f105r','f107v','f111r','f113v']}
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def hashof(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()
def roster(cache,margins):
 M=json.loads(margins.read_text()); ro={}
 for key,folia in D.items():
  rows=[]
  for fol in folia:
   N=len(M[fol])
   if key=='held':
    assert list(X[fol])==sorted({2,N//3+1,2*N//3+1,N-1})
   p=cache/(fol+'.jpg');w,h=Image.open(p).size
   for i,x in X[fol].items():
    y=round((M[fol][i-1]-28)*h/1260)
    rows.append(dict(folio=fol,mark=i,x=x,y=y,box=[x-76,y-75,x+76,y+156],size=[w,h],sha256=hashof(p)))
  if key=='held':
   random.Random(1042016).shuffle(rows)
  ro[key]=rows
 return ro
def draw(cache,rows,p,mask,offset=1):
 W,H=160,255
 cols=4
 out=Image.new('RGB',(cols*W,((len(rows)+cols-1)//cols)*H),'#faf7ed')
 d=ImageDraw.Draw(out); font=ImageFont.truetype(FONT,13)
 for j,r in enumerate(rows):
  mm=Image.open(cache/(r['folio']+'.jpg'))
  crop=mm.crop(r['box']).convert('RGB')
  a,b=(j%cols)*W,(j//cols)*H
  d.text((a+4,b+2),f'{j+offset:02d}' if mask else f"{r['folio']} #{r['mark']}",font=font,fill='#445989')
  out.paste(crop,(a+4,b+22));d.rectangle((a+3,b+21,a+4+crop.width,b+22+crop.height),outline='#ccccbb')
 out.save(p)
def main():
 p=argparse.ArgumentParser();p.add_argument('cache',type=Path);p.add_argument('margins',type=Path);p.add_argument('output',type=Path)
 a=p.parse_args(); c=roster(a.cache,a.margins);out=a.output
 out.mkdir(exist_ok=True)
 draw(a.cache,c['held'][:8],out/'neutral1.png',True)
 draw(a.cache,c['held'][8:],out/'neutral2.png',True,9)
 draw(a.cache,c['training'],out/'training.png',False)
 draw(a.cache,c['objections'],out/'objections.png',False)
 print(json.dumps(c,ensure_ascii=False,sort_keys=True,indent=1))
if __name__=='__main__': main()

