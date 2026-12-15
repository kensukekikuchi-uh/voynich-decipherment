#!/usr/bin/env python3
"""Collect IIIF sources for a visibility pilot. No copyrighted images distributed."""
from layout import *
from prepare import table, MAP
import zipfile, json, subprocess, hashlib, concurrent.futures as cf
from PIL import Image
from io import BytesIO
BASE=DATA/'prod'/'edge'
records=[
 ('O19','MS-TRINITY-COLLEGE-O-00001-00009',[('72v',156),('73v',158),('74r',159)]),
 ('Dd352','MS-DD-00003-00052',[('7v',18),('8v',20),('11r',21)])]
def fill(url,path):
    if path.is_file():return path.read_bytes()
    v=subprocess.check_output(['curl','-sSfL','--max-time','55','--max-filesize','5000000',url])
    path.write_bytes(v);return v
def allrows():
    out=[]
    for name,id,tags in records:
        url='https://cudl.lib.cam.ac.uk/iiif/'+id
        book=json.loads(fill(url,BASE/(name+'.json')))
        for tag,i in tags:
            d=book['sequences'][0]['canvases'][i-1]
            assert d['label']==tag
            source='https://images.lib.cam.ac.uk/iiif/'+id+'-000-'+str(i).zfill(5)+'.jp2'
            assert d['images'][0]['resource']['service']['@id']==source
            out.append((name,tag,source,d['width'],d['height']))
    with zipfile.ZipFile(MAP) as z:
        data={q['image']:q for q in table(z,'pages')}
    for n in [8,16,24]:
        for t in [str(n-1)+'v',str(n)+'v',str(n+1)+'r']:
            q=data['f'+t];u=q['iiif_image'].split('/full/full/')[0];assert u.startswith('https://collections.library.yale.edu/iiif/2/')
            out.append(('MS408',t,u,int(q['width']),int(q['height'])))
    return out
def get(row):
    name,tag,source,w,h=row
    key=name+'_'+tag
    height=h//4;y=h-height if tag.endswith('v') else 0
    source=source+f'/0,{y},{w},{height}/1200,/0/default.jpg'
    path=BASE/(key+'.jpg')
    try:
        b=fill(source,path);im=Image.open(BytesIO(b))
        desc=dict(url=source,width=im.width,height=im.height,sha=hashlib.sha256(b).hexdigest())
    except Exception as ex:
        desc=dict(url=source,error=type(ex).__name__)
    print(key,desc.get('width'),flush=True)
    return key,desc
def main():
    BASE.mkdir(parents=True,exist_ok=True)
    with cf.ThreadPoolExecutor(max_workers=2) as pool:results=dict(pool.map(get,allrows()))
    (ROOT/'edge.json').write_text(json.dumps(results,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()

