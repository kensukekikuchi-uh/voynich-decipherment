#!/usr/bin/env python3
import sys,re,json,collections as co
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
HERE=Path(__file__).resolve().parent
PANEL=HERE.parent/'round3-figure-flow'
sys.path.insert(0,str(PANEL))
from collect import MAP,DATA,PAGES,CACHE,transfile,FIGURE,table,zipfile,setup,parse,compare,subprocess,digest,Image
def sources():
    setup();S=parse(transfile('ZL3b-n.txt'))
    a=co.Counter(l.loc.split('.')[0] for l in S.values() if FIGURE in l.mark)
    main=set(int(re.search(r'[0-9]+',q)[0]) for q in PAGES)
    d={}
    for p,n in a.items():
        if not re.fullmatch('f[0-9]+[rv]',p) or int(p[1:-1]) in main:continue
        l=next(l for l in S.values() if l.loc.split('.')[0]==p)
        if (l.section=='H' and l.hand in '1235' and n>=3) or (l.section=='B' and n>=5):d[p]=(l.hand,l.section,n)
    assert len(d)==36
    with zipfile.ZipFile(MAP) as z:
        pg={q['image']:q for q in table(z,'pages')}
        W={}
        for w in table(z,'words'):
            p=w['image']
            if p=='f94v+f95r' and w['page']=='f94v':p='f94v'
            if p not in d or not all(w.get('ink_'+k,'').isdigit() for k in ('x0','y0','x1','y1')):continue
            x,y,u,v=[int(w['ink_'+k]) for k in ('x0','y0','x1','y1')]
            W[w['word_id']]=(p,[x,y,u+1,v+1],w['reading'].replace(' ','').replace('+',''))
    D={}
    for p,(hand,section,count) in d.items():
        x=pg['f94v+f95r' if p=='f94v' else p];url=x['iiif_image']
        assert re.fullmatch(r'https://collections.library.yale.edu/iiif/2/\d+/full/full/0/default.jpg',url)
        q=dict(source=url,width=int(x['width']),height=int(x['height']),preview=url.replace('/full/full/','/full/555,/'),
               hand=hand,section=section,rows=count)
        q.update(compare(p,S,W,x))
        if p=='f94v':
            q['spread_width']=q['width'];q['width']=2900
            q['preview']=url.replace('/full/full/','/0,0,2900,3801/555,/')
        D[p]=q
    return D
def save():
    D=sources()
    (HERE/'candidates.json').write_text(json.dumps(D,indent=1)+'\n')
    if '--inspect' not in sys.argv:return
    CACHE.mkdir(exist_ok=True,parents=True)
    def get(p):
        url=D[p]['preview'];dst=CACHE/(p+'.jpg')
        try:
            if not dst.exists():
                data=subprocess.check_output(['curl','-sfSL','--max-time','35','--retry','1','--max-filesize','3000000',url])
                with dst.open('xb') as f:f.write(data)
            with Image.open(dst) as im:
                assert im.width==555
                print(p,im.height,'ready',flush=True)
            return digest(dst)
        except Exception as ex:print('FAIL',p,str(ex)[:70],flush=True);return None
    with ThreadPoolExecutor(2) as t:checks=dict(zip(D,t.map(get,D)))
    if all(checks.values()):(HERE/'inspected.json').write_text(json.dumps(checks,indent=1)+'\n')
if __name__=='__main__':save()

