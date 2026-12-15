from contact import *
from verify39 import *
def lev(x,y):
    z=list(range(len(y)+1))
    for i,c in enumerate(x,1):
        new=[i]
        for j,g in enumerate(y,1):
            new.append(min(new[-1]+1,z[j]+1,z[j-1]+int(c!=g)))
        z=new
    return z[-1]
def f5r(M):
    z=zipfile.ZipFile(M/'glyph.zip')
    assert sha((M/'glyph.zip').read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    def it(n):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+n+'.tsv')),delimiter='\t')
    fund=next(p for p in it('pages') if p['image']=='f5r')
    path=M/'1006084.jpg'
    assert sha(path.read_bytes())==fund['sha256']
    image=Image.open(path)
    pool=[r for r in it('letters') if r['image']=='f5r' and r['letter']=='3' and r['eva'] in ('o','e')]
    focus='f5r.2.w9'
    choices=[next(r for r in pool if r['word_id']==focus)]
    for ref,k in [('e',6),('o',5)]:
        options=[r for r in pool if r['eva']==ref and r['word_id']!=focus]
        choices+=sorted(options,key=lambda r:sha(('R39B|sample|'+r['word_id']).encode()))[:k]
    assert len(choices)==12
    choices.sort(key=lambda r:sha(('R39B|mix|'+r['word_id']).encode()))
    out=[];grid=Image.new('RGB',(840,540),'#fffdf9')
    for i,r in enumerate(choices):
        cx=round(float(r['cx']));cy=round(float(r['cy']))
        xy=[cx-32,cy-22,cx+32,cy+22]
        img=image.crop(xy).resize((192,132),Image.Resampling.BICUBIC)
        tx=i%4*210+9;ty=i//4*180+30
        grid.paste(img,(tx,ty))
        dr=ImageDraw.Draw(grid)
        x=tx+32*3
        dr.line([x,ty-14,x,ty-1],fill='#c31414',width=3)
        dr.line([x,ty+132,x,ty+144],fill='#c31414',width=3)
        dr.text((tx+1,ty-23),str(i+1).zfill(2),font=ImageFont.truetype("DejaVuSans.ttf",19),fill='#171818')
        out.append(dict(i=i+1,id=r['word_id'],xy=xy,trust=r['trust'],reference=r['eva'],is_target=r['word_id']==focus))
    dest=M/'rounds.png'
    grid.save(dest)
    # Diagnosed after prior calculations: only one full token within Levenshtein distance 1.
    near=[(l,i,w)for l,s in stream()[1] if l.startswith('5r.') for i,w in enumerate(tokens(s,'split'),1) if lev(w,'okce')<=1]
    assert near==[('5r.2',9,'okoe')]
    here={e:ivt(e)['5r.2'].split('.')[-1] for e in BOUND}
    assert here=={'GC2a':'okoe','ZL3b':'otol','IT2a':'otol'}
    return dict(near=near,across_v101=query(stream()[1],'okce'),terminal=here,
      link=fund['iiif_image'],source=fund['sha256'],plate=digest(dest.read_bytes()),items=out)
if __name__=='__main__':print(json.dumps(f5r(Path(os.environ['M39'])),indent=1))
