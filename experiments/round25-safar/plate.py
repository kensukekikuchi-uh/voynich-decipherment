"""One selective, non-semantic after-check: report independently visible ambiguity only."""
import csv,io,hashlib,json,sys,os,re,random
from pathlib import Path
from PIL import Image,ImageDraw
import zipfile
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
sha=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
def run(glyphs,img):
 assert sha(glyphs)=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 assert sha(img)=='c6caadfdcdcc2afb0351ecb3b9f94cdc8c61be0cf005aa16d16aea024e336ccd'
 agreed={}
 for filename in ['ZL3b-n.txt','structure/IT2a-n.txt','calendar/RF1b-er.txt']:
  for s in (R/filename).read_text('latin1').splitlines():
   q=re.match(r'<(f104v\.\d+),[^>]*>\s*(.*)',s)
   if not q:continue
   rows=re.sub('<[^>]+>','',q[2].replace('<->','.'))
   for w in set(re.split('[,.]',rows)):agreed[q[1],w]=agreed.get((q[1],w),0)+1
 def sortkey(v):return hashlib.sha256(('Saf85|'+str(v)).encode()).hexdigest()
 T='f104v.1.w1'
 with zipfile.ZipFile(glyphs)as z:
  def data(key):
   return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+key+'.tsv')),delimiter='\t')
  words={r['word_id']:r['reading'].replace(' ','')for r in data('words')if r['page']=='f104v'}
  rows=[]
  for x in data('letters'):
   name=x['word_id']
   if name not in words or x['eva']not in ['a','o']:continue
   j=int(x['letter']);w=words[name]
   if not 1<j<len(w):continue
   a,b,u,v=[int(x[r])for r in ('x0','y0','x1','y1')]
   if name!=T and not(16<=u-a<=30 and 16<=v-b<=30 and agreed.get((name.split('.w')[0],w))==3 and re.fullmatch('[a-z]+',w)):continue
   rows.append((name,j,x['eva'],(a+u)//2,(b+v)//2))
 subset=[q for q in rows if q[0]==T and q[1]==5]
 assert len(subset)==1
 for e in ['o','a']:
  count=0
  for r in sorted(rows,key=sortkey):
   if r[2]==e and all(t[0]!=r[0]for t in subset):
    subset.append(r);count+=1
    if count==7:break
  assert count==7
 random.Random(22664349).shuffle(subset)
 orig=Image.open(img)
 out=Image.new('RGB',(3*192,5*188),'white');q=ImageDraw.Draw(out)
 for i,(name,j,e,x,y)in enumerate(subset):
  xx=i%3*192;yy=i//3*188
  patch=orig.crop((x-22,y-18,x+22,y+18)).resize((176,144),Image.Resampling.BICUBIC)
  out.paste(patch,(xx+8,yy+21));q.text((xx+6,yy+3),('%02d'%(i+1)),fill='black')
  for t in [4,167]:q.line((xx+96,yy+t,xx+96,yy+t+15),fill='#c02136',width=2)
 out.save('blind.png')
 print(json.dumps({'plate_sha256':sha('blind.png'),'rows':subset},indent=1))
if __name__=='__main__':run(*sys.argv[1:])
