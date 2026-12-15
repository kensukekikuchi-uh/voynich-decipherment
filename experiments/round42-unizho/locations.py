"""Pin the three photographed locations, their roles and a minimum source witness.
Optional arguments are the original Yale photographs, in order 75r 77r 78r.
No image files are supplied over the network by this script."""
from aggregate import *
from edges import physical,terminal,NAMES
import sys
from PIL import Image
plates=[
 ('f75r',1006208,'6fd33917722a97ef0c93f905885963332645c1a1c81f60f03a165b12007a7fc3',
    [('75-4-body',(1920,515,2540,700)),('75-50-inset',(850,568,1145,940))]),
 ('f77r',1006212,'9ad387ccea37cd8a25ce9602817eb19af5105c545a238203715efe454e5b24ad',
    [('77-9',(1880,586,2220,699))]),
 ('f78r',1006214,'0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893',
    [('78-top',(100,180,2250,630))])]
def main():
    ask=sys.argv[1:]
    assert len(ask) in (0,3)
    src=source(); y=merged(src);ref,meta=obtain()
    doc={}
    for f,n,k,w,s,r,ordinal,line in [
       ('f75r',4,10,'qokeedy','P','H',10,21081),('f75r',4,11,'ok','P','C',8,21082),
       ('f75r',4,12,'ychty','L','H',1,21317),('f78r',1,7,'oky','P','H',7,23019),
       ('f78r',1,9,'oky','P','C',6,23020),('f78r',1,11,'oty','P','F',7,23021),
       ('f78r',1,12,'okchdldlo','X','H',1,23233),('f78r',1,13,'okchdldyo','X','V',1,23234)]:
        assert y[f,n][k-1]==(w,s,r,ordinal,line)
        assert ref[f,n][k-1]=='['+w+']'
        doc[f+'.'+str(n)+'#'+str(k)]=dict(echo=w,source=f+'.'+s+'.'+str(n)+';'+r,ordinal=ordinal,evt_line=line)
    assert [v[0] for v in y['f78r',2] if v[1]=='X']==['okchdy']
    u=gzip.decompress(blob('text16e6.evt.gz')).decode('latin1').splitlines()
    assert 'upper left' in u[23232-1] and 'upper right' in u[23237-1]
    terminal_a=terminal([physical(fname) for fname in NAMES])
    assert terminal_a==[('f77r',9),'loly']
    z=blob('ZL3b-n.txt').decode('latin1').splitlines()
    def locus(id):
        a=[s for s in z if s.startswith('<'+id+',')]
        assert len(a)==1
        return re.sub('<![^>]*>|<[%$]>','',a[0].split('>',1)[1]).strip()
    close={}
    for id,t in [('f75r.4','ok.shey.qokeedy'),('f75r.50','ychty'),('f78r.1','okchdldlo'),
                 ('f78r.2','okchdy'),('f78r.3','dy,qokol.oky'),('f77r.9','olkedy.loly')]:
        assert locus(id).endswith(t)
        close[id]=t
    pages={}
    for idx,(f,oid,h,cuts) in enumerate(plates):
        if ask:
            p=Path(ask[idx])
            assert sha256(p.read_bytes()).hexdigest()==h
            im=Image.open(p)
        target=f'https://collections.library.yale.edu/iiif/2/{oid}/'
        pages[f]=dict(oid=oid,sha256=h,yale=target+'full/full/0/default.jpg',xyxy={})
        for short,(x0,y0,x1,y1) in cuts:
            pages[f]['xyxy'][short]=dict(box=[x0,y0,x1,y1],
                iiif=target+f'{x0},{y0},{x1-x0},{y1-y0}/full/0/default.jpg')
            if ask:im.crop((x0,y0,x1,y1)).save(short+'.png')
    print(json.dumps(dict(printed_echoes=doc,additional_horizontally_separate_upper_right='f78r.X.2;H',
                           modern_ZL_tails=close,photos=pages),indent=2))
if __name__=='__main__':main()
