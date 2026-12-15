from pathlib import Path
from norm2 import *
from PIL import Image, ImageDraw,ImageFont
import zipfile, random
base=Path(os.environ.get('LF_PHOTO','/tmp/vm-units/raw'))
paths={'f75v':base/'f75v.jpg','f80v':Path(os.environ.get('LF_80','f80v.jpg'))}
ph_shas={'f75v':'654edf15a65d1a2bb0d7bb4995f8f6fba1625d5eed847c9b6969d1c44e385a23','f80v':'29c94fba8ec872eb71faab93fc4a02e09cd4ef31d1b9001bd44f011d141cfb0b'}
mfile=Path(os.environ.get('LF_MAP','/tmp/vm-units/glyph.zip'))
targets=[('f75v.59.w2',4,861,3227,'?'),('f80v.44.w1',4,984,3113,'?')]
def select():
    assert sha256(mfile.read_bytes()).hexdigest()=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    z=zipfile.ZipFile(mfile); meta={}
    for line in z.open('glyph-map/letters.tsv'):
        q=line.decode().split('\t')
        if q[4]not in paths or not q[10].strip():continue
        meta[q[0],int(q[1])]=(q[2],round(float(q[10])),round(float(q[11])))
    ans=targets[:]
    for ph in paths:
        pool=defaultdict(list)
        for line in z.open('glyph-map/words.tsv'):
            row=line.decode().strip().split('\t')
            if row[1]!=ph or row[2] in ('f75v.59','f80v.44'):continue
            w=row[4].replace(' ','')
            if not re.fullmatch('[a-z]+',w) or not all(w in raw(e)[0].get(row[2],'').replace('<%>','').replace('<$>','').split('.')for e in editions):continue
            for m in re.finditer('(.)([oa])l',w):
                j=m.start(2)+1
                if (row[0],j)not in meta:continue
                letter,x,y=meta[row[0],j];assert m[2]==letter
                rank=(0 if m[1]=='k'else 1 if m[1]=='t'else 2,hc('LFV-X/380571:'+row[0]+':'+str(j)))
                pool[letter].append((rank,(row[0],j,x,y,letter)))
        for a in ('a','o'):
            assert len(pool[a])>=4
            ans.extend(t for rank,t in sorted(pool[a])[:4])
    random.Random(380571).shuffle(ans)
    return ans
def main():
    a=select()
    for ph,path in paths.items():assert sha256(path.read_bytes()).hexdigest()==ph_shas[ph]
    photos={f:Image.open(path).convert('RGB')for f,path in paths.items()}
    b=Image.new('RGB',(6*170,3*188),'white'); d=ImageDraw.Draw(b)
    for i,(k,j,x,y,letter) in enumerate(a):
        xp=i%6*170;yp=i//6*188
        im=photos[k.split('.')[0]].crop((x-23,y-22,x+23,y+22)).resize((138,132),Image.Resampling.LANCZOS)
        b.paste(im,(xp+16,yp+34))
        d.text((xp+79,yp+3),str(i+1).zfill(2),fill='black',font=ImageFont.load_default())
        for v in [yp+21,yp+166]:
            d.line((xp+85,v,xp+85,v+12),fill='#e11e30',width=3)
    b.save('glyphs.png')
    print(json.dumps({'cells':a,'sha':sha256(Path('glyphs.png').read_bytes()).hexdigest()},indent=2))
if __name__=='__main__':main()

