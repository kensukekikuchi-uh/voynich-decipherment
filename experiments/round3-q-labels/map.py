"""Map VT words to Yale by page-specific P0 anchors not involving candidate lines.
VT boxes are data only, parsed via JSON. No original images redistributed.
"""
from identify import *
import csv,zipfile,difflib,io
import numpy as np
from PIL import Image
GLYPH=Path(os.environ['GLYPH_MAP'])
VT=Path(os.environ['VM_CONTROLS'])
Y=Path(os.environ['VM_PHOTOS'])
VT_DIGEST={'f77r':'b9e5672132c0a2f20fe3490a76e4ffb1c267087edd35f4a3177b9970f07aeb82',
'f82v':'1bf52aebf86915bf4fcff4213b2cde220dbcef4a97601a57395bc2d31d7ea612',
'f83v':'4bec46a2b90daf668e7b388b010c7a8c6b85bfe6a258c569f4af416d92adbc68',
'f88r':'00eca3add31015207d9163e70b014a5f51e20eed0071f1d4e26a6838ecffb0c7'}
def readmap(pages):
    assert sha(GLYPH.read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    with zipfile.ZipFile(GLYPH)as f:
        def table(k):return csv.DictReader(io.TextIOWrapper(f.open('glyph-map/'+k+'.tsv'),'utf8'),delimiter='\t')
        meta={p['image']:p for p in table('pages')if p['image']in pages}
        anchors=defaultdict(dict)
        for r in table('words'):
            pg=r['image']
            if pg not in pages or r['page']!=pg or not r['ink_x0']:continue
            i=int(r['locus'].split('.')[1]);j=int(r['word'])
            a=r['reading'].replace(' ','').replace('+','')
            x=(float(r['ink_x0'])+float(r['ink_x1']))*.5;y=(float(r['ink_y0'])+float(r['ink_y1']))*.5
            anchors[pg][i,j]=(a,x,y)
    return meta,anchors
def locate(p,lines):
    raw=(VT/(p+'.js')).read_bytes();assert sha(raw)==VT_DIGEST[p]
    val,box=json.loads(raw)
    terms=[val[q][0]for q,x,y,w,h in box]
    idx=[];words=[]
    for (s,i),rec in lines.items():
        if s!=p:continue
        for j,w in enumerate(rec['vals'],1):idx.append((i,j));words.append(w.replace(',',''))
    align=difflib.SequenceMatcher(a=words,b=terms,autojunk=False)
    result={}
    for i,j,k in align.get_matching_blocks():
        for t in range(k):
            key=idx[i+t];q=j+t
            assert words[i+t]==terms[q]
            result[key]=[terms[q],box[q][1:]]
    return result
def robust(anchors):
    a=np.array([i for i,j in anchors]);b=np.array([j for i,j in anchors])
    keep=np.ones(len(a),dtype=bool)
    assert len(a)>=12
    for cycle in range(8):
        trans=np.linalg.lstsq(a[keep],b[keep],rcond=None)[0]
        err=np.linalg.norm(a@trans-b,axis=1)
        new=err<=max(18.,3*np.median(err))
        if np.all(keep==new):break
        keep=new
    return trans,dict(total=len(a),retained=int(keep.sum()),median_all=round(float(np.median(err)),2),
             p90_all=round(float(np.percentile(err,90)),2),fitted=np.round(trans,6).tolist())
def run():
    d=examples();assert d==json.loads((D/'candidates.json').read_text())
    targets=defaultdict(set)
    for group in d['matched']:
        for r in [group['label']]+group['body']:targets[group['page']].add(r['no'])
    refs=pull('VT');meta,anchors=readmap(targets);out={}
    for p,ix in sorted(targets.items()):
        info=meta[p];file=Y/(p+'.jpg')
        assert sha(file.read_bytes())==info['sha256']
        img=Image.open(file).convert('L')
        assert img.size==(int(info['width']),int(info['height']))
        box=locate(p,refs);matches=[]
        for (i,j),(word,x,y) in anchors[p].items():
            if i in ix or(i,j)not in box:continue
            term,(u,v,w,h)=box[i,j]
            if term==word and refs[p,i]['typ']=='P0':
                matches.append(([u+w/2,v+h/2,1],[x,y]))
        T,stats=robust(matches);rows={}
        for i in sorted(ix):
            term,(u,v,w,h)=box[i,1]
            corners=np.array([[r,s,1]for r in(u,u+w)for s in(v,v+h)])@T
            x0,y0=np.floor(corners.min(0)).astype(int);x1,y1=np.ceil(corners.max(0)).astype(int)
            x=max(0,x0-72);y=max(0,y0-48);width=min(x1+72,img.width)-x;height=min(y1+48,img.height)-y
            url=info['iiif_image'].replace('full/full',','.join(map(str,(x,y,width,height)))+'/full')
            crop=np.asarray(img.crop((x,y,x+width,y+height)))
            assert crop.size>0
            rows[str(i)]=dict(vt=[u,v,w,h],word_roi=list(map(int,[x0,y0,x1,y1])),
                estimate_crop=list(map(int,[x,y,width,height])),iiif=url,
                region_sha256=sha(crop.tobytes()))
        out[p]=dict(photo_sha256=info['sha256'],iiif=info['iiif_image'],registration=stats,rows=rows)
        print(p,stats,flush=True)
    put(out,'boxes.json')
if __name__=='__main__':run()
