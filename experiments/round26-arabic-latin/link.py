"""Cross-identify manuscript photos at the archive and Penn without equating n numbers with folios."""
from check import D,np,json,hashlib
from PIL import Image
def sig(f):
    return hashlib.sha256((D/f).read_bytes()).hexdigest()
def frame(f):
    return np.asarray(Image.open(D/f).convert('L').resize((116,168),resample=Image.Resampling.BICUBIC),dtype=float).ravel()
def get():
    fn="m26penn.json"
    j=json.load(open(D/fn))['items']
    c={'catalog':'https://digitalcollections.library.upenn.edu/items/ea81b0ca-6e55-46e1-a19c-0febd6a98c00',
       'manifest':'https://digitalrepository.library.upenn.edu/iiif/items/ea81b0ca-6e55-46e1-a19c-0febd6a98c00/manifest',
       'manifest_sha256':sig(fn),'thumbnails':{},'IA_Penn':[]}
    for n in range(117,121):
        f=f'm26p{n}.jpg'
        c['thumbnails'][f]=dict(url=j[n]['items'][0]['items'][0]['body']['id'],sha256=sig(f),label=j[n]['label'])
    for n,box in [(118,'225,3835,2660,895'),(119,'1110,548,2610,885')]:
        grid={k:round(float(np.corrcoef(frame(k),frame(f'm26ljs355-{n}.jpg'))[0,1]),6) for k in c['thumbnails']}
        chosen=max(grid,key=grid.get)
        assert chosen==f'm26p{n-1}.jpg'
        url=c['thumbnails'][chosen]['url'].replace('full/!200,200',box+'/max')
        f=f'm26penn{n}-frag.jpg'
        assert Image.open(D/f).size==tuple(int(v)for v in box.split(',')[2:])
        c['IA_Penn'].append(dict(IA_n=n,correlation=grid,highest=chosen,canvas=j[n-1]['id'],crop_url=url,
                                 crop_filename=f,crop_sha256=sig(f)))
    c['ocr_helpers']={k:dict(sha256=sig(k),url="https://archive.org/download/bub_gb_KFbsVhOVfasC/bub_gb_KFbsVhOVfasC_hocr_"+u) for k,u in [('m26canonh.json.gz','pageindex.json.gz'),('m26canonh.txt.gz','searchtext.txt.gz')]}
    return c
if __name__=='__main__':print(json.dumps(get(),indent=2))
