import argparse,csv,hashlib,io,json,zipfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser()
p.add_argument('result',type=Path);p.add_argument('glyph_zip',type=Path)
p.add_argument('image_dir',nargs='+',type=Path);p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
assert hashlib.sha256(a.glyph_zip.read_bytes()).hexdigest()=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
with zipfile.ZipFile(a.glyph_zip) as z:
    def t(k):return list(csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+k+'.tsv'),encoding='utf8'),delimiter='\t'))
    pages={p['image']:p for p in t('pages')}
    allwords={w['word_id']:w for w in t('words')}
photo=json.loads(a.result.read_bytes())['photo_examples']['choices']
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
a.out.mkdir(parents=True,exist_ok=True)
records=[]
cache={}
for i,item in enumerate(photo,1):
    frame=Image.new('RGB',(760,220),'#f3f5f6')
    d=ImageDraw.Draw(frame);d.text((13,8),f'{i:02d}',font=font,fill='black')
    grids=[]
    for j,k in enumerate((0,3)):
        loc,ordinal,shape=item[k:k+3]
        ref=allwords.get(f'{loc}.w{ordinal}');page=loc.split('.')[0]
        pp=pages[page]
        row=dict(row=i,side=j+1,locus=loc,word=ordinal,locked=shape,photo=pp['iiif_image'],sha256=pp['sha256'])
        if ref is None or ref['reading'].replace(' ','')!=shape:
            row.update(status='ordinal not registered')
        else:
            if page not in cache:
                names=(page+'.jpg', pp['iiif_image'].split('/')[5]+'.jpg')
                possibles=[x/n for x in a.image_dir for n in names if (x/n).is_file()]
                cache[page]=next((x for x in possibles if hashlib.sha256(x.read_bytes()).hexdigest()==pp['sha256']),None)
            hit=cache[page]
            if hit is None:
                row.update(status='locked Yale photo not available')
            else:
                refbox=[int(ref[t]) for t in ('box_x0','box_y0','box_x1','box_y1')]
                x0,y0,x1,y1=refbox
                cv=[max(x0-22,0),max(y0-28,0),min(x1+22,int(pp['width'])),min(y1+28,int(pp['height']))]
                im=Image.open(hit).convert('RGB').crop(cv)
                scale=min(2,310/im.width,170/im.height)
                L=30+370*j+(310-round(im.width*scale))//2
                im=im.resize(tuple(round(k*scale) for k in im.size))
                top=38+(170-im.height)//2
                frame.paste(im,(L,top))
                for xx in (int((x0-cv[0])*scale+L),int((x1-cv[0])*scale+L)):
                    d.line((xx,top,xx,top+8),fill='#c51e31',width=2)
                    d.line((xx,top+im.height-8,xx,top+im.height),fill='#c51e31',width=2)
                row.update(status='viewable nonblind crop',trust=ref['trust'],xyxy=cv,original_box=refbox)
        records.append(row)
    frame.save(a.out/f'{i:02d}.png')
order=sorted(range(1,len(photo)+1),key=lambda n:hashlib.sha256(f'15cd-filler:{n}'.encode()).hexdigest())
for i in range(0,len(order),4):
    rs=order[i:i+4]
    sheet=Image.new('RGB',(760,220*len(rs)), '#eee')
    for j,idx in enumerate(rs):sheet.paste(Image.open(a.out/f'{idx:02d}.png'),(0,220*j))
    sheet.save(a.out/f'sheet{i//4+1}.png')
print(json.dumps(records,indent=2,ensure_ascii=False))
