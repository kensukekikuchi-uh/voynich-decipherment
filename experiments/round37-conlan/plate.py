from pathlib import Path
import os,random,hashlib,json
from PIL import Image,ImageDraw,ImageFont
P=Path(os.environ.get('VM_YALE','/tmp/vm-units/raw'))
images={'f58r':(1006188,'2897cf3214d13176c9d708a9f4f9030752a50922271ade7286c0c2cd73b811fd'),
        'f103r':(1006254,'28a65644ebf9a16dc41c073e6535117d924765fae6af474dbd1e3fe2b167beda')}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    data={}
    for f,(n,checksum) in images.items():
        p=P/(f+'.jpg')
        assert sha(p)==checksum,(f,sha(p))
        data[f]=Image.open(p)
    regions=[('f58r',(562,118,752,338)),('f58r',(322,1173,579,1441)),('f58r',(367,1753,595,1989)),('f103r',(205,205,343,339)),('f103r',(209,393,337,520)),('f103r',(242,526,371,634))]
    random.Random(580621).shuffle(regions)
    out=Image.new("RGB",(3*275,2*285),(255,255,255));d=ImageDraw.Draw(out)
    for i,(f,box)in enumerate(regions):
        a=data[f].crop(box).convert('RGB')
        a=a.resize(tuple(round(i*232/max(a.size))for i in a.size),Image.Resampling.LANCZOS)
        x=(i%3)*275;y=(i//3)*285
        out.paste(a,(x+(275-a.width)//2,y+27+(235-a.height)//2))
        d.text((x+127,y+4),str(i+1).zfill(2),font=ImageFont.load_default(),fill="#111111")
    out.save('stars.png')
    print(json.dumps(dict(sources=images,ordered=regions,masked=sha(Path('stars.png'))),indent=2))
if __name__=='__main__':main()
