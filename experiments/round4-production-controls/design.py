"""Select passages by a part-specific collation, verifying recto and verso in two indices."""
from pathlib import Path
from xml.etree import ElementTree as ET
import json,re,hashlib
CODES=dict(E='MS-EMMANUEL-COLLEGE-00069',D='MS-DD-00011-00045',J='MS-JESUS-COLLEGE-Q-D-00001')
CATS=dict(E='Emmanuel',D='University%20Library',J='Jesus')
PRINCIPAL={'E':list(range(26,183,12)), 'D':[36,48,60,72],'J':[97,136,148]}
AUX={'J':[16,39,51,77,85],'D':[24]}
RECTOS=[str(k+d)+'r' for k in [86,98,124,137,149] for d in range(3)]
def sha(b):return hashlib.sha256(b).hexdigest()
def selections():
    for code,ends in PRINCIPAL.items():
        for n in ends:
            yield code,str(n)+'v','boundary'
            yield code,str(n-1)+'v','inside'
    for code,ends in AUX.items():
        for n in ends:yield code,str(n)+'v','auxiliary'
    for n in RECTOS:yield 'J',n,'recto'
def indexes(path,code):
    ident=CODES[code]
    root=ET.parse(path/(ident+'.xml')).getroot()
    for e in root.iter():e.tag=e.tag.split('}')[-1]
    def plain(e):return ' '.join(''.join(e.itertext()).split())if e is not None else ''
    src=json.loads((path/(code+'.json')).read_bytes())
    assert src['@id'].endswith('/'+ident)
    labels=[(x.get('n'),x.find('graphic').get('url'))for x in root.findall('.//surface')]
    surfaces=src['sequences'][0]['canvases']; assert len(labels)==len(surfaces)
    info={}
    for i,((n,uri),c) in enumerate(zip(labels,surfaces),1):
        if not re.fullmatch('[0-9]+[rv]',n or ''):continue
        assert n==c['label'],(n,c['label'])
        id_='https://images.lib.cam.ac.uk/iiif/'+uri+'.jp2'
        assert id_==c['images'][0]['resource']['service']['@id'] and n not in info
        info[n]=dict(canvas=i,iiif=id_,view='https://cudl.lib.cam.ac.uk/view/'+ident+'/'+str(i))
    top=root.find('.//msDesc')
    parts=top.findall('./msPart') or [top]
    text=lambda x:plain(x.find('./physDesc/objectDesc/supportDesc/collation'))
    ff=lambda x:plain(x.find('./physDesc/objectDesc/supportDesc/foliation'))
    if code=='E':
        assert len(parts)==1 and 'ff. 15-194' in text(top) and 'ff. 201-204' in text(top)
        assert '105' in plain(top.find('.//extent')) and '210' in ff(top)
        assert all(info[str(n)+'v']['canvas']==2*n+6 for n in range(1,211))
        assert 'decorative banderols' in text(top)
    if code=='J':
        assert 'skips number' in ff(top) and '134' in ff(top) and '134r' not in info and '134v' not in info
        assert 'ff. 124-160' in text(parts[3]) and 'ff. 86r-109v' in text(parts[2])
        assert 'No catchwords.' in text(parts[3]) and 'last versos of all quires' in text(parts[2])
        assert 'One catchword' in text(parts[1]) and 'Quire 4' in text(parts[1])
        assert info['133v']['canvas']+1==info['135r']['canvas']
        assert len([k for k in info if k.endswith('v') and 124<=int(k[:-1])<=160])==36
    if code=='D':
        assert 'ff. 25-84' in text(parts[0]) and 'Catchwords in frames' in text(parts[0])
        assert '85-88' in ff(top)
    for idx in {'E':[0],'D':[0],'J':[1,2,3]}[code]:
        part=parts[idx]
        assert '15th century' in plain(part.find('.//origin')) and 'England' in plain(part.find('.//origin'))
        assert 'quarto' in plain(part.find('.//support'))
    for n in PRINCIPAL[code]+AUX.get(code,[]):
        pos=[info[s]['canvas'] for s in [str(n-1)+'v',str(n)+'r',str(n)+'v',str(n+1)+'r']]
        assert pos==list(range(pos[0],pos[0]+4))
    return info
if __name__=='__main__':
    import sys
    path=Path(sys.argv[1])
    for code in CODES:print(code,len(indexes(path,code)),'numbered surfaces; metadata checks OK')
    assert len(list(selections()))==63
