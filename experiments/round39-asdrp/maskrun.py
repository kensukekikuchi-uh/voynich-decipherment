from pathlib import Path
import io,zipfile,csv,os,json,hashlib
from PIL import Image, ImageDraw, ImageFont
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(M):
    z=zipfile.ZipFile(M/'glyph.zip')
    assert sha((M/'glyph.zip').read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    def it(n):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+n+'.tsv')),delimiter='\t')
    pages={r['image']:r for r in it('pages')}
    ww=list(it('words'))
    font=ImageFont.truetype('DejaVuSans.ttf',34)
    box=lambda r:[int(r['box_'+q]) for q in ('x0','y0','x1','y1')]
    cases={'f4r.3':1,'f5v.5':4,'f9r.5':8,'f13r.5':6,'f13r.6':4}
    out={}
    for locus,target in cases.items():
        f=locus.split('.')[0]
        p=pages[f]
        photo=M/(p['iiif_image'].split('/')[5]+'.jpg')
        assert sha(photo.read_bytes())==p['sha256']
        rows=[r for r in ww if r['locus']==locus]
        # Non-target rows on f4r and f13r have missing boxes for nearby words.
        if locus in ('f5v.5','f9r.5'):assert [int(r['word']) for r in rows]==list(range(1,len(rows)+1))
        frow,=[r for r in rows if int(r['word'])==target]
        assert frow['reading'].replace(' ','')==('q' if locus=='f13r.6' else '')+'otchol'
        cmp={'url':p['iiif_image'],'sha256':p['sha256'],'id':frow['word_id'],'trust':frow['trust'],'box':box(frow)}
        if locus in ('f5v.5','f9r.5'):
            z0='A' if locus=='f5v.5' else 'B'
            img=Image.open(photo)
            w,h=img.size
            tile=img.crop((0,0,w,1900))
            draw=ImageDraw.Draw(tile)
            for r in rows:
                x,y,X,Y=box(r)
                draw.rectangle((x,y,X-1,Y-1),fill='#faf7ef',outline='#21508e',width=3)
                draw.text(((x+X)//2,(y+Y)//2),r['word'],fill='#0d2460',anchor='mm',font=font)
            path=M/(z0+'.png')
            tile.save(path)
            cmp.update(plate=z0,xyz=[box(r) for r in rows],tile_sha=sha(path.read_bytes()))
        out[locus]=cmp
    return out
if __name__=='__main__':print(json.dumps(emit(Path(os.environ['M39'])),indent=1))
