"""Pinned external inputs; only the version bytes verified by SHA256 are used. No external code."""
from pathlib import Path
import argparse,re,hashlib,subprocess,sys,unicodedata
import fitz
codes=['IT2a','VT0e','ZL3b']
osf='https://osf.io/download/'
yale='https://collections.library.yale.edu/iiif/2/'
PINS={
  'o1.pdf':(osf+'68bde6d9fb75074a9c74e847/','136f5dcb577c30aacca3dc5f12c631bb162c5ac4e7ce48c7d33dd6d7c34b404f'),
  'o2.pdf':(osf+'68c636d4c8601905619e1cb7/','62122e39204b314da31f47564e76965323a386969428d52e40dfc9ecc2769a78'),
  'evaref.pdf':('https://www.voynich.nu/hist/gabriel/eva2_reference.pdf','2f9a9c7e81dedfbd934e49eeac47de07e7e0855eda46f063a0624958d3e524fc'),
  'f78r.jpg':(yale+'1006214/full/full/0/default.jpg','0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893'),
  'f58r.jpg':(yale+'1006188/full/full/0/default.jpg','2897cf3214d13176c9d708a9f4f9030752a50922271ade7286c0c2cd73b811fd'),
  **{c+'-n.txt':('https://www.voynich.nu/data/'+c+'-n.txt',h) for c,h in zip(codes,[
 '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',
 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'])}}
def get(root,download=False):
    for name,(url,h) in PINS.items():
        f=root/name
        if download and not f.exists():
            b=subprocess.check_output(['curl','-fsSL','--max-time','180','--retry','2',url])
            if hashlib.sha256(b).hexdigest()!=h:raise ValueError(name)
            root.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=h:raise ValueError(name)
def txt(pdf,i):
    return unicodedata.normalize('NFC',pdf[i-1].get_text().replace('\u200b','').replace('\xa0',' '))
def article(root):
    d1,d2=[fitz.open(root/('o%d.pdf'%v)) for v in (1,2)]
    assert len(d1)==73 and len(d2)==105
    assert not any(re.search('58[rv]',p.get_text()) for p in d1)
    assert 'Translation of f58r' in txt(d2,70)
    assert all(k in txt(d2,10) for k in ['ezezkoz','ez'])
    # Version 1 gives Original text before analysis for the first two sections.
    old=[]
    for i in [15,18]:
        raw=txt(d1,i).split('Original text',1)[1]
        old.extend(re.findall(r'(?m)^ *(\d+)\.\s*(?:–\s*)?(.*)$',raw)[:7])
    # Version 2: use only Original, not literal or smooth or handwritten reviews.
    v2=re.findall(r'Line\s+(\d+)\s*Original:\s*(.*?)\s*Word Analysis:', '\n'.join(txt(d2,n) for n in range(15,39)),re.S)
    added=re.findall(r'(?m)^\s*(\d+)\.\s*([^\n]+)$',txt(d2,71))
    assert len(old)==14 and len(v2)==len(added)==41
    def stable(rows):
        assert [int(i) for i,x in rows]==list(range(1,len(rows)+1))
        return [x.split() for i,x in rows]
    return {k:stable(v) for k,v in zip(['v1_a','f78r','f58r'],[old,v2,added])}
def rows(root,face,code):
    pattern=re.compile(r'<'+face+r'\.(\d+),.P0>\s*(.+)')
    out=[]
    for line in (root/(code+'-n.txt')).read_text('latin1').splitlines():
        m=pattern.fullmatch(line)
        if m:out.append((int(m[1]),m[2]))
    assert list(sorted(set(l for l,x in out)))==[l for l,x in out]
    return out
# EVA representation of the published alphabet. See PLAN.md. Longer units take precedence.
chart=dict(zip('ch sh k m q o cth p y s d ckh iin in a e f t r l cfh cph'.split(),
               'a ã b c(ts) d e g h i j k l m n o r s t u z gs lh'.split()))
assert len(chart)==22
def key(name='v2'):
    d=chart.copy()
    if name=='v1':d['m']='zi'
    elif name=='RS':d['r'],d['s']=d['s'],d['r']
    elif name=='KT':d['k'],d['t']=d['t'],d['k']
    elif name=='AO':d['a'],d['o']=d['o'],d['a']
    elif name=='m-ts':d['m']='ts'
    elif name!='v2':raise ValueError(name)
    return d
def decode(word,d):
    out=[];k=0
    while k<len(word):
        for i in [3,2,1]:
            atom=word[k:k+i]
            if len(atom)==i and atom in d:
                out.append(d[atom]);k+=i;break
        else:
            out.append('?');k+=1
    return ''.join(out)
def split(s,mode='literal'):
    # Bracketed critical variants, gaps and nonstandard glyphs are not rescued by guesswork.
    s=re.sub(r'<![^>]*>|<%>|<\$>|<@[^>]*>','',s)
    s=re.sub(r'<->','.',s)
    s=re.sub(r'<[^>]*>|@\d+;','?',s).replace('{','').replace('}','')
    s=re.sub(r'\[[^]]*]',lambda m:m[0][1:-1].split(':')[0] if mode=='relaxed' else '?',s)
    if mode=='literal':s=s.replace(',','? ?')
    elif mode=='join':s=s.replace(',','')
    else:s=s.replace(',','.')
    return re.sub('[^a-z. ?]','?',s).replace('.',' ').split()
def normalized(words,relax=False):
    if not relax:return words.copy()
    def normal(w):
        w=w.replace('c(ts)','ts')
        w=re.sub(r'\(\?\)','',w).replace('_','')
        w=re.sub(r'm$','n',w)
        return w
    return [normal(w) for w in words]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('data',type=Path);p.add_argument('--download',action='store_true')
    a=p.parse_args();get(a.data,a.download)
    print('8 inputs verified.')
