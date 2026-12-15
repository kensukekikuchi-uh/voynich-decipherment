#!/usr/bin/env python3
"""Identify candidate intervals geometrically, do not output their letter strings.
Ryan Allen, Voynich glyph map, CC BY 4.0; original photos Beinecke MS 408, Yale.
Public IIIF comparisons may be viewed from links. No original image distributed."""
import sys,json,collections as co
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round2-units'))
from prepare import DATA,MAP,FILES,fetch,digest,setup,transfile,table,zipfile,re,subprocess,hashlib
from ink import parse,FIGURE
PAGES='f1v f2r f7r f8r f8v f9r f9v f15r f22r f23v f27r f28r f29v f32v f38v f42v f45v f47v f49v f51v f54r f87v f93v'.split()
EXTRA='f11v f17r f88r f99r f99v'.split()
CACHE=DATA/'figroute'
def prep():
    setup();S=parse(transfile('ZL3b-n.txt'))
    a=co.Counter(l.loc.split('.')[0] for l in S.values() if l.hand=='1' and l.section=='H' and FIGURE in l.mark)
    assert set(PAGES)=={p for p,n in a.items() if n>=7 and re.fullmatch(r'f\d+[rv]',p)}
    with zipfile.ZipFile(MAP) as z:
        pg={q['image']:q for q in table(z,'pages')}
        W={}
        for w in table(z,'words'):
            p=w['image']
            if p not in PAGES or not all(w.get('ink_'+k,'').isdigit() for k in ('x0','y0','x1','y1')):continue
            x,y,u,v=[int(w['ink_'+k]) for k in ('x0','y0','x1','y1')]
            W[w['word_id']]=(p,[x,y,u+1,v+1],w['reading'].replace(' ','').replace('+',''))
    return pg,S,W
def compare(p,S,W,source):
    groups=[];drops=co.Counter();n=0
    width,height=int(source['width']),int(source['height'])
    for loc,l in S.items():
        if loc.split('.')[0]!=p or FIGURE not in l.mark:continue
        for i,f in enumerate(l.mark):
            if f!=FIGURE:continue
            n+=1;left=l.index[i][0];right=l.index[i+1][0]
            wa=W.get(loc+'.w'+str(left));wb=W.get(loc+'.w'+str(right))
            if not wa or not wb or wa[0]!=p or wb[0]!=p:drops['missing']+=1;continue
            x,y,u,v=wa[1];x2,y2,u2,v2=wb[1]
            if x2-u<40:drops['short']+=1;continue
            Y=round((v+v2)/2-8)
            leftx=max(x-5,u-160,0);topy=max(0,Y-100);endx=min(width,u2+5,x2+160);boty=min(height,Y+100)
            xywh=[leftx,topy,endx-leftx,boty-topy]
            url=source['iiif_image'].replace('/full/full/','/'+','.join(map(str,xywh))+'/full/')
            groups.append(dict(name=loc+'w'+str(right),row=int(loc.split('.')[1]),R=right,
                      start=u,stop=x2,y=Y,agreement=(l.words[left-1]==wa[2] and l.words[right-1]==wb[2]),
                      bounds=[wa[1],wb[1]],crop=url))
    return dict(raw_gaps=n,excluded=drops,candidates=groups)
def info():
    pg,S,W=prep();D={}
    for p in PAGES+EXTRA:
        d=pg[p];url=d['iiif_image']
        assert re.fullmatch(r'https://collections.library.yale.edu/iiif/2/\d+/full/full/0/default.jpg',url)
        q=dict(source=url,width=int(d['width']),height=int(d['height']),preview=url.replace('/full/full/','/full/555,/'))
        if p in PAGES:q.update(compare(p,S,W,d))
        D[p]=q
    return D
def save():
    D=info()
    (HERE/'candidates.json').write_text(json.dumps(D,indent=1)+'\n')
    if '--inspect' not in sys.argv:return
    CACHE.mkdir(exist_ok=True,parents=True)
    def get(p):
        url=D[p]['preview'];dst=CACHE/(p+'.jpg')
        try:
            if not dst.exists():
                data=subprocess.check_output(['curl','-sfSL','--max-time','45','--retry','1','--max-filesize','3000000',url])
                with dst.open('xb') as f:f.write(data)
            with Image.open(dst) as im:
                assert im.width==555
                print(p,im.height,'ready',flush=True)
            return digest(dst)
        except Exception as ex:print('FAIL',p,str(ex)[:70],flush=True);return None
    with ThreadPoolExecutor(2) as t:
        checks=dict(zip(D,t.map(get,D)))
    if all(checks.values()):(HERE/'inspected.json').write_text(json.dumps(checks,indent=1)+'\n')
if __name__=='__main__':save()

