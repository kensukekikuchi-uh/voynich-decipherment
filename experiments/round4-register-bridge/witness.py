"""Optional Pepys 1307 calibration. No image, catalogue, or text is redistributed.
Run: python -B witness.py <ReF directory> <Pepys directory> [--download]
Inspect pinned publisher images directly in their own viewer. No HTR is claimed.
"""
import hashlib,sys,json,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
ID='MS-MAGDALENE-COLLEGE-PEPYS-01307'
H={'cam.xml':'170db4c011e34f1939003f36cf6764bd8398158d7021bfc9851069db0fa892a4',
   'cam.json':'6a20bc9e6831d21f4304be330bc78c5121f7eb26b98f41d19feab9f9ae5d304e',
   '1r.jpg':'e58ce74b501a1712883b30cdef51d3d929f1318b5ad93c12bd73d53507275c9c',
   '41r.jpg':'bcbcc5742494a32fbf6aaf72d1796cbc1dc847cda7ee0221727977a83406efd6',
   '51r.jpg':'5e62020f38eceaf09a4268c6c6c649a18e3d7cddda617633e912bf27533bd903'}
# Manually delimited y intervals at official displayed size; NOT automatic letter recognition.
# Distinguish adjacent red initials that touch each other. Do not include heading H or previous Z.
samples={'1r':(5,120,260,[(380,524),(1420,1547)]),
         '41r':(85,69,173,[(535,650),(946,1014),(1052,1137),(1152,1233),(1253,1307),(1307,1367),(1484,1569)]),
         '51r':(105,95,167,[(744,812),(812,847),(865,898),(915,956),(962,1002),(1014,1056),
                            (1065,1101),(1111,1146),(1159,1197),(1209,1248),(1261,1298),(1314,1351),
                            (1368,1400),(1416,1456),(1460,1502),(1507,1548),(1555,1597),(1602,1646),(1652,1697)])}
def take(directory,name,url,download):
    p=directory/name
    if not p.is_file() and download:
        directory.mkdir(exist_ok=True,parents=True)
        with urllib.request.urlopen(url,timeout=100)as q:b=q.read(8000001)
        assert len(b)<=8000000 and hashlib.sha256(b).hexdigest()==H[name],name+' changed; inspect the catalogue revision'
        with p.open('xb')as target:target.write(b)
    assert digest(p)==H[name],name
    return p
def main(D,P,download):
    r=ET.parse(take(P,'cam.xml','https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/'+ID+'/',download))
    manifest=json.load(take(P,'cam.json','https://cudl.lib.cam.ac.uk/iiif/'+ID,download).open())
    out={'sha256':H,'pages':{}}
    for label,(i,left,right,windows)in samples.items():
        o=manifest['sequences'][0]['canvases'][i-1]
        assert o['label']==label
        u='https://images.lib.cam.ac.uk/iiif/'+ID+'-000-'+str(i).zfill(5)+'.jp2'
        assert u==o['images'][0]['resource']['service']['@id']
        photo=take(P,label+'.jpg',u+'/full/1200,/0/default.jpg',download)
        im=Image.open(photo)
        # Confirm selected windows contain the red ink seen on visual inspection.
        amounts=[]
        for top,bottom in windows:
            n=sum((R-G>58 and R-B>55)for y in range(top,bottom)for x in range(left,right)for R,G,B in [im.getpixel((x,y))])
            assert n>150;amounts.append(n)
        out['pages'][label]=dict(canvas=i,size=list(im.size),viewer='https://cudl.lib.cam.ac.uk/view/'+ID+'/'+str(i),
                                  x_interval=[left,right],y_intervals=windows,manually_marked=len(windows),red_pixels=amounts)
    F=D/'F167.xml';assert digest(F)=='75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563'
    f=ET.parse(F);heads=[f.find(".//token[@id='t"+str(n)+"']/tok_anno")for n in range(1,5)]
    ha=[t.get('ascii').lower() for t in heads]
    assert heads[2].get('utf')=='herba4'and ha[2]=='herbarum'
    assert heads[3].find('lemma').get('tag')=='beifusz'
    names={}
    for lex in r.findall('.//{*}incipit'):
        l=lex.find('{*}locus')
        if l is not None and l.text in samples:names[l.text]=l.tail.lower().split()
    x,y=names['1r'],names['41r']
    assert x[:3]==['aurea','alexandrina','recipe'] and y[:5]==['aure','alexandrina','is','good','for']
    z=names['51r']
    def dist(a,b):
        prev=list(range(len(a)+1))
        for i,y in enumerate(b,1):
            row=[i]
            for j,x in enumerate(a,1):
                row.append(min(prev[j-1]+(x!=y),row[-1]+1,prev[j]+1))
            prev=row
        return prev[-1]
    assert [dist(a,b)for a,b in zip(x[:2],y[:2])]==[1,0]
    assert [dist(a,b)for a,b in zip(ha[:3],z[:3])]==[2,0,0] and z[3]=='mogwort' and ha[3]=='byfoyss'
    out['checks']=dict(two_headings_have_one_edit=True,different_following_formula=True,herbal_word_edits=[dist(a,b)for a,b in zip(ha,z)],
                       distinct_vernacular=True)
    Path(__file__).with_name('witness.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('Pepys 1307: three photographs and TEI incipits verified.',out['checks'])
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),'--download'in sys.argv)
