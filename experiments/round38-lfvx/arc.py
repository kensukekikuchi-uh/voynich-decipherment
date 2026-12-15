import re,zipfile,json,random,os
from tiles38 import *
SOURCES={'f78r':'0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893','f75v':ph_shas['f75v'],
  'f76v':'affdb2ff70e84ae277d3d30d18b3a468bd4eded393f70514978ad8b0c48df49e','f78v':'9c574f3a564cc55252633174784745a075689be93a9c7249f381f71434f282e0'}
def select_tiles():
    assert sha256(mfile.read_bytes()).hexdigest()=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    z=zipfile.ZipFile(mfile)
    c={}
    for line in z.open('glyph-map/letters.tsv'):
        v=line.decode().strip().split('\t')
        if v[4] in SOURCES and v[10]:c[v[0],int(v[1])] = (float(v[10]),float(v[11]))
    cases=[('f78v.10.w5.man',2017,913,'?',None)]
    q=defaultdict(list)
    for l in z.open('glyph-map/words.tsv'):
        v=l.decode().strip().split('\t')
        if v[1] not in SOURCES:continue
        w=v[4].replace(' ','')
        if v[2]=='f78v.10' and v[0]!='f78v.10.w2':continue
        if not re.fullmatch('[a-z]+',w) or not all(w in raw(e)[0].get(v[2],'').replace('<%>','').replace('<$>','').split('.')for e in editions):continue
        m=re.search('k(e|ee|ch)d',w)
        if not m:continue
        loc=[c[v[0],j+1]for j in range(m.start(1),m.end(1))]
        x,y=map(lambda u:round(sum(u)/len(u)),zip(*loc))
        if v[2]=='f78v.10':cases.append((v[0],x,y,'?',m[1]))
        else:q[v[1],m[1]].append((hc('lfarc38:'+v[0]),(v[0],x,y,'S'if m[1]=='e' else 'M',m[1])))
    for ph in SOURCES:
        for k in ['e','ee','ch']:
            n=({'e':2,'ee':3,'ch':0}[k]if ph=='f78v' else 1)
            assert len(q[ph,k])>=n
            cases.extend(a for h,a in sorted(q[ph,k])[:n])
    assert len(cases)==16 and sum(v[3]=='?'for v in cases)==2
    random.Random(386581).shuffle(cases)
    return cases
def main():
    a=select_tiles();imgs={}
    for ph,h in SOURCES.items():
        path=Path(os.environ.get('LF_78R',str(root/'../voy_language/newkey/kh/f78r.jpg')))if ph=='f78r'else base/(ph+'.jpg')
        assert sha256(path.read_bytes()).hexdigest()==h
        imgs[ph]=Image.open(path).convert('RGB')
    b=Image.new('RGB',(4*318,4*238),'white');d=ImageDraw.Draw(b)
    for i,(loc,x,y,gold,g)in enumerate(a):
        xp=i%4*318;yp=i//4*238
        im=imgs[loc.split('.')[0]].crop((x-76,y-68,x+76,y+34)).resize((304,204),Image.Resampling.LANCZOS)
        b.paste(im,(xp+7,yp+26))
        d.text((xp+150,yp+4),str(i+1).zfill(2),fill='black',font=ImageFont.load_default())
    b.save('arc.png')
    print(json.dumps(dict(cells=a,sha=sha256(Path('arc.png').read_bytes()).hexdigest()),indent=1))
if __name__=='__main__':main()
