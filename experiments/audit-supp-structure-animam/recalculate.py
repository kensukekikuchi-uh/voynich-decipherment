#!/usr/bin/env python3
"""Independent restrained counts for MS408 f37r and the ancient/medieval Latin phrase control."""
import gzip,hashlib,json,re,sys,unicodedata,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from xml.etree import ElementTree
import numpy as np
from PIL import Image
from numpy.lib.stride_tricks import sliding_window_view

P=Path(sys.argv[1])
S=Path(sys.argv[2])
proven=json.loads((S/'sources.json').read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
for name,ref in proven.items():
    if name=='published': continue
    assert sha((P/name).read_bytes())==ref['sha256'],name
print('inputs',len(proven)-1)

BASE={'otal','otol','tal','tol'}
VERB={'shor','shory'}

def manuscript(name):
    h=name.endswith('.gz')
    b=(P/name).read_bytes()
    for line in (gzip.decompress(b) if h else b).decode('latin1').splitlines():
        hdr,mark,tail=line.partition('>')
        if not hdr.startswith('<') or not mark: continue
        tag,valid,role=hdr[1:].partition(';' if h else ',')
        if not valid or (h and role!='H'):continue
        if not h and not re.fullmatch(r'[^.]+\.\d+',tag):continue
        body=(tag.split('.')[1]=='P' if h and '.' in tag else role[1:]=='P0')
        if h:
            tail=tail.split('%',1)[0].strip().strip('=-').replace('!','').replace('-{plant}','|').replace('{plant}','|')
            tail=re.sub(r'-?\{[^}]*\}', '.', tail)
        else:
            tail=re.sub(r'<@[H]=[^>]*>|<![^>]*>|<\$>|<%>','',tail)
            tail=tail.replace('<->','|').strip()
        yield tag,body,tail

def splitline(w,mode):
    w=w.replace(',','.' if mode=='divide' else '' if mode=='conflate' else ',')
    parts=[tuple(x for x in v.split('.') if x) for v in w.split('|')]
    off=[]; n=0
    for part in parts[:-1]:
        n+=len(part); off.append(n)
    return tuple(y for part in parts for y in part),off

for file,ref in proven.items():
    if ref['kind'] not in ('ivtff','Stolfi'):continue
    rows=list(manuscript(file))
    for mode in ('literal','divide','conflate'):
        nbody,ntotal=0,0; freq=Counter(); hits=[]; anchors={}
        for tag,body,tail in rows:
            if '..' in tag: continue
            words,breaks=splitline(tail,mode)
            ntotal+=len(words)
            if body:
                nbody+=len(words);freq.update(x for x in words if x in BASE or x in VERB)
            if tag in ('f37r.8','f37r.P.8','f16r.8','f16r.P2.8'):
                anchors[tag]=(words,breaks)
            for idx,(a,b) in enumerate(zip(words,words[1:]),1):
                if a in BASE and b in VERB:
                    hits.append((tag,body,idx,a,b,idx in breaks))
        print('vm',file,mode,nbody,ntotal,*[freq[n] for n in ('otal','otol','tal','tol','shor','shory')],repr(hits),sep='\t')
        if mode=='literal':print('anchor',file,repr(anchors),sep='\t')
        assert len(hits)==1 and hits[0][0].startswith('f37r.') and hits[0][2:5]==(5,'otal','shor')

def centers(img,x0,x1,y1,threshold,filter_green):
    pix=img[1215:y1,x0:x1,:]
    a=pix[:,:,0]<threshold
    if filter_green:a &= pix[:,:,0]>=pix[:,:,1]
    den=sliding_window_view(np.sum(a,axis=1),17).sum(axis=1)
    peaks=[]
    for p in sorted(range(len(den)),key=lambda i:(-int(den[i]),i)):
        if all(abs(p-i)>50 for i in peaks):
            peaks.append(p)
            if len(peaks)==3:break
    return sorted(p+1223 for p in peaks)
im=np.asarray(Image.open(P/'1006146.jpg').convert('RGB'))
for mode in ('original','green-mask','right-crop'):
    for d in (0,-15,15):
        for t in (140,120,160):
            l=centers(im,1095+d,1322+d,1480,t,mode=='green-mask')
            r=centers(im,1660+d,1855+d,1440 if mode=='right-crop' else 1480,t,mode=='green-mask')
            off=((r[1]-l[1])+(r[2]-l[2]))/2
            m=(r[0]-l[0]-off,r[1]-l[0]-off)
            print('geometry',mode,d,t,*l,*r,off,*m,sep='\t')

def ww(dname,iname):
    nouns=defaultdict(list); verbs=defaultdict(list)
    # Parse actual field labels instead of splitting arbitrary endings as a combined regex.
    for i,line in enumerate((P/iname).read_text('latin1').splitlines(),1):
        tok=line.partition('--')[0].split()
        if not tok: continue
        if tok[0]=='V' and tok[3:6]==['PRES','ACTIVE','INF']:
            idx,chars=int(tok[8]),int(tok[9])
            tail=tok[10] if chars else ''
            verbs[tok[1],tok[2]].append((i,idx,tail))
        elif tok[0] in ('N','ADJ') and tok[3:5]==['ACC','S']:
            k=6 if tok[0]=='N' else 7
            idx,chars=int(tok[k]),int(tok[k+1])
            tail=tok[k+2] if chars else ''
            nouns[(tok[0],tok[1],tok[2])].append((i,idx,tail,tok[5] if tok[0]=='N' else tok[6]))
    norms=lambda w:w.lower().replace('h','').replace('j','i')
    matcher=lambda w,strict:re.fullmatch('[fp][aeio]'+('+' if strict else '*')+'r{1,2}(?:[mn]|gn|mn|mm|nn)?[aeio]*[vu][aeio]*r{1,2}e',norms(w))
    vv=defaultdict(set); nv=defaultdict(set)
    for i,line in enumerate((P/dname).read_text('latin1').splitlines(),1):
        tag=line[76:].split()[:4]
        if not tag or tag[0] not in ('N','ADJ','V'):continue
        p,a,b,g=tag
        stems=[line[x:x+19].strip().lower() for x in range(0,76,19)]
        for x,y in set(((a,b),(a,'0'),('0',b),('0','0'))):
            if p=='V':
                for j,k,end in verbs[x,y]:
                    if not 1<=k<=4 or stems[k-1] in ('','-','zzz'):continue
                    surface=stems[k-1]+end
                    if re.fullmatch('[a-z]+',surface) and matcher(surface,False):
                        vv[surface].add((i,j,a,x,g,'yes' if matcher(surface,True) else 'no'))
            else:
                for j,k,end,gen in nouns[p,x,y]:
                    if not 1<=k<=4 or stems[k-1] in ('','-','zzz'):continue
                    if not (gen in ('X',g) or (p=='N' and gen=='C' and g!='N') or (p=='ADJ' and g=='X')): continue
                    surface=stems[k-1]+end
                    if not re.fullmatch('[a-z]+',surface):continue
                    for cardinal,pattern in [('otal','am'),('otol','um')]:
                        for scope,nasals in [('one','[mn]'),('all','(?:[mn]|gn|mn|mm|nn)')]:
                            whole='[aeio]*'+nasals+'[aeio]*'+nasals+pattern
                            if re.fullmatch(whole,norms(surface)):
                                nv[cardinal,scope].add(surface)
    for name in ('otal','otol'):
        for scope in ('one','all'):
            print('ww_nominal',dname,name,scope,len(nv[name,scope]),','.join(sorted(nv[name,scope])),sep='\t')
    for w,vals in sorted(vv.items()):
        print('ww_verb',dname,w,repr(sorted(vals)),sep='\t')
    for label,predicate in (
      ('unfiltered',lambda f:True),
      ('active-nonDEP',lambda f:f[4]!='DEP'),
      ('gap',lambda f:f[4]!='DEP' and f[-1]=='yes'),
      ('short-ending',lambda f:f[4]!='DEP' and f[2:4]==('3','3')),
      ('gap+short-ending',lambda f:f[4]!='DEP' and f[-1]=='yes' and f[2:4]==('3','3')),
    ):
        matches={w for w,row in vv.items() if any(predicate(f) for f in row)}
        print('ww_set',dname,label,len(matches),','.join(sorted(matches)),sep='\t')
    return nv['otal','all']|nv['otol','all'],set(vv)

d1=ww('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT')
d2=ww('m38whitaker.txt','m38inflect.txt')
assert d1==d2 and tuple(map(len,d1))==(25,9)

def convert(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
u_v=lambda s:s.translate(str.maketrans('v','u'))
targets={'animam','animum','permouere','permovere','feruere','fervere'}
skipped={'note','fw','del','title','head'}
tag=lambda e:e.tag.split('}')[-1]
def txt(e):
    out=[e.text or '']
    for ch in e:
        if tag(ch) not in skipped:out.append(txt(ch))
        out.append(ch.tail or '')
    return ''.join(out)
def blocks(e):
    if tag(e) in skipped:return
    if tag(e) in ('p','l'): yield txt(e)
    for ch in e:yield from blocks(ch)
rx=re.compile(r'\b(\w+)\s+(?=(\w+)\b)',re.UNICODE)
f_n={u_v(n) for n in d1[0]};f_v={u_v(n) for n in d1[1]}
for file in ('m69all.zip','m69cltk.zip'):
    counts=Counter(); prefixes=[]; allhits=[]; files=0; all_blocks=0
    with zipfile.ZipFile(P/file) as z:
        for e in z.infolist():
            path=e.filename
            if file=='m69all.zip':
                if not re.fullmatch(r'.+/data/.+\.opp-lat[123]\.xml',path):continue
                raw=z.read(e); body=ElementTree.fromstring(raw).find('.//{*}body')
                if body is None:continue
                if path.endswith('stoa0045a.stoa001.opp-lat1.xml'):
                    assert raw==(P/'m69cts.xml').read_bytes()
                nodes=blocks(body)
            else:
                if not path.endswith('.txt'):continue
                raw=z.read(e)
                try:nodes=[raw.decode('utf-8')]
                except UnicodeDecodeError:nodes=[raw.decode('latin1')]
            files+=1
            for n,s in enumerate(nodes,1):
                all_blocks+=1
                t=convert(s)
                counts.update(x for x in re.findall(r'\w+',t) if x in targets)
                for m in rx.finditer(t):
                    a,b=m.groups()
                    an,bn=u_v(a),u_v(b)
                    broad=an in f_n and bn in f_v
                    core=a in ('animam','animum') and bn in ('permouere','feruere')
                    if not (broad or core):continue
                    pos=n if file=='m69all.zip' else t.count('\n',0,m.start())+1
                    if broad:allhits.append((path.split('/',1)[1],pos,a,b))
                    if core:prefixes.append((path.split('/',1)[1],pos,a,b))
    print('latin',file,files,all_blocks,dict(sorted(counts.items())),repr(prefixes),repr(allhits),sep='\t')
