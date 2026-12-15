from match import *
ALTS={'32v':('1006137','full','e664856322574dcfb8bcf225a9d880ce28ab6d65bf6236e47624ae05c7d3764b'),'30v':('1006133','555,','3966d36bbb7350059e615536605b130b4a7a292042be243a8a5e2b87ff5fdeb9')}
sources.update(ALTS)
def go():
 lock('REVERSE-LOCK');o={}
 figs=json.loads((D/'figs.json').read_text())
 primary=json.loads((D/'positions.json').read_text())
 with fitz.open(fetch('g.pdf',RGP,PDF))as d:
  for j,p in {'14':'32v','15':'32v','16':'30v'}.items():
   with Image.open(sourcefig('f'+p+'.jpg',p))as src:
    w,h=src.size;z=src.resize((555,round(555*h/w)),R);x=contrast(z)
   a=fitz.Pixmap(d,figs[j]['xr'])
   t=Image.frombytes('RGB',(a.width,a.height),a.samples)
   vals=scan(t,x,integral(x),integral(x*x))
   score,b,c,tw,th,si=vals[0]
   s=round(score,6);m=max(round(vals[1][0],6),primary[j]['ranked'][0][1]['score'])
   o[j]=dict(new_page=p,score=s,runner=m,pass_rule=s>=.72 and s-m>=.09,full_xyxy=[round(b*w/555),round(c*h/x.shape[0]),round((b+tw)*w/555),round((c+th)*h/x.shape[0])])
 return o
if __name__=='__main__':
 s=json.dumps(go(),indent=1)+'\n';p=D/'reverse.json'
 if '--record'in sys.argv:
  with p.open('x')as f:f.write(s)
 else:assert p.read_text()==s
 print(s,sha(s.encode()))
