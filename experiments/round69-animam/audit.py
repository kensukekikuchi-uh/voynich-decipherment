"""R69. Explicit checks, not a semantic reading model."""
import os,re,hashlib,json,gzip,unicodedata
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='d227200ee19b4fcc6027c914690c97844d54b3e4f77da6e0249ff12d3fa040ab'
assert digest(Path('GEOMETRY.md').read_bytes())=='92ef642439569fab1525bd2ee23fa4f18ea4ddde2b21eaa7b82ba2e96825cb69'
assert digest(Path('SENSITIVITY.md').read_bytes())=='75be4368a315b7a973f9468adcc1c46a060e4649ab7cf12fc8d70dff07812ecb'
assert digest(Path('CHECKS.md').read_bytes())=='70fd2295ccf40105bf099101610a93e9efbf0deda743515db911e06744d96ed4'
def get(k):
    base=Path(os.environ.get("ZOD_DIR",str(inputs))) if src[k]["kind"] in ("positional","image") else inputs
    b=(base/k).read_bytes()
    assert digest(b)==src[k]['sha256'],k
    return b
def rows(k):
    return get(k).decode('latin1').splitlines()
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def norm(s):
    return mac(s).replace('h','').replace('j','i')
g='[aeio]*'
def records(lines):
    for lnum,l in enumerate(lines,1):
        tags=l[76:100].split()
        if not tags or tags[0] not in ('N','ADJ','V'):continue
        stems=[l[i:i+19].strip().lower() for i in range(0,76,19)]
        yield lnum,stems,tags
def endings(lines):
    val=[]
    for n,l in enumerate(lines,1):
        k=l.split('--')[0].split()
        if not k or k[0] not in ('N','V','ADJ'):continue
        p={'N':6,'ADJ':7,'V':8}[k[0]]
        e=k[p+2] if int(k[p+1]) else ''
        if len(e)!=int(k[p+1]):
            # Nov 2016 non-target entry, N 2 7 GEN, length 2 conflicting with 'yos'.
            assert n==242 and k[:3]==['N','2','7'] and e=='yos'
            continue
        val.append((n,k[:p],int(k[p]),e.lower()))
    return val
def declension(tags,ending):
    pos,a,b,g=tags[:4]
    if ending[0]!=pos or ending[1] not in ('0',a) or ending[2] not in ('0',b):return False
    if pos=='N':return ending[5] in (g,'X') or (ending[5]=='C' and g!='N')
    if pos=='ADJ':return g=='X' or ending[6] in (g,'X')
    return True


# Necessary-form test only, not a complete parser, idiom finder, or translation.
def lex(kd,ki):
    refs=list(records(rows(kd))); ei=endings(rows(ki))
    @lru_cache(None)
    def acc(t):
        return [(n,e,index,end) for n,e,index,end in ei if declension(t,e)
                and ((t[0]=='V' and e[3:6]==['PRES','ACTIVE','INF'])
                  or (t[0] in ('N','ADJ') and e[3:5]==['ACC','S']))]
    data={}
    for code,M in [('simple','[mn]'),('clusters','(?:mn|gn|mm|nn|n|m)')]:
        rx={'otal':re.compile(g+M+g+M+'am'),'otol':re.compile(g+M+g+M+'um'),
            'shor':re.compile('[fp]'+g+'rr?(?:'+M+')?'+g+'[vu]'+g+'rr?e')}
        spans={key:defaultdict(list) for key in rx}
        for n,s,t in refs:
            for sn,e,index,end in acc(tuple(t[:4])):
                if not index or index>4 or s[index-1] in ('','-','zzz'):continue
                w=s[index-1]+end
                if not re.fullmatch('[a-z]+',w):continue
                v=norm(w)
                for letter,r in rx.items():
                    if (t[0]=='V')!=(letter=='shor'):continue
                    if r.fullmatch(v):spans[letter][w].append([n,sn,t[:4],e])
        data[code]=spans
    always=data['clusters']['shor']
    def allowed(must_have_vowel,strict):
        def allow(w,v):
            if v[2][3]=='DEP':return False
            if must_have_vowel and not re.match('[pf][aeio]',norm(w)):return False
            if strict and not (v[2][1]=='3' and v[3][1]=='3' and w.endswith('ere')):return False
            return True
        return {w:[v[0] for v in a if allow(w,v)] for w,a in always.items() if any(allow(w,v) for v in a)}
    return dict(rows=len(refs),families=data,sensitivity={
         name:allowed(gap,strict) for gap,strict,name in [(False,False,'drop_DEP'),(True,False,'drop_DEP_gap'),
                            (False,True,'drop_DEP_short'),(True,True,'drop_DEP_gap_short')]})
def lookup(ww):
    forms=ww['m60hisDICTLINE.GEN']['families']['clusters']
    for src in ww.values():assert {k:set(v) for k,v in src['families']['clusters'].items()}=={k:set(v) for k,v in forms.items()}
    names=set(forms['otal'])|set(forms['otol'])
    verbs=set(forms['shor'])
    assert len(names)==25 and len(verbs)==9
    def options(forms):return '('+'|'.join(re.sub('[uv]','[uv]',v) for v in sorted(forms))+')'
    return re.compile(r'\b'+options(names)+r'\s+'+options(verbs)+r'\b')
def raw(key):
    if key.endswith('.gz'):
        for row in gzip.decompress(get(key)).decode('latin1').splitlines():
            m=re.match(r'<([^;>]+);H>\s+(\S.*)',row)
            if not m:continue
            tag,s=m.groups(); face=tag.split('.')[0]
            s=s.rstrip().split('%')[0].strip()
            s=re.sub(r'-?\{plant\}', '|',s)
            s=re.sub(r'-?\{[^}]*\}', '.', s)
            yield (face,tag,tag.split('.')[1],'?','?',False,s.endswith('='),s.replace('!','').rstrip('-='))
    else:
        q=h='?'
        for row in rows(key):
            if re.match(r'<([^,.>]+)>\s+<!',row):
                meta=dict(re.findall(r'\$([A-Z])=([^> ]+)',row))
                q,h=meta.get('Q','?'),meta.get('H','?')
            m=re.match(r'<([^,>.]+\.\d+),.(\w+)>\s*(.*)',row)
            if not m:continue
            tag,kind,s=m.groups()
            face=tag.split('.')[0]
            for hh in re.findall(r'<@H=([^>]+)>',s):h=hh
            s=re.sub('<![^>]*>|<@H=[^>]*>','',s)
            yield (face,tag,kind,q,h,'<%>' in s,'<$>' in s,s.replace('<%>','').replace('<$>','').replace('<->','|').strip())


def toks(s,mode='keep'):
    s=s.replace('|','.|.')
    if mode!='keep':s=s.replace(',','.' if mode=='split' else '')
    plain=[];gaps=[]
    for w in s.split('.'):
        if not w:continue
        if w=='|':
            gaps.append(len(plain))
        else:plain.append(w)
    return plain,gaps
def project(w):return re.sub('sh|ch|s',lambda m:{'sh':'ese','ch':'ee','s':'z'}[m[0]],w)
def align(u,sha):return [i+1 for i in range(max(len(u),len(sha))) if i>=len(u) or i>=len(sha) or digest(project(u[i]).encode())!=sha[i]]
def vm(data,h,article):
    target={'f37r.P.8' if h else 'f37r.8':'f37r','f16r.P2.8' if h else 'f16r.8':'f16r'}
    res={}
    for mode in ('keep','split','join'):
        marg=defaultdict(Counter);valid=defaultdict(int);anchors={}
        pairs=defaultdict(list);stars=defaultdict(list);echo=defaultdict(list)
        x0=('otal','otol','tal','tol')
        x1=('shor','shory')
        for f,t,b,q,hand,start,end,s in data:
            words,gaps=toks(s,mode)
            cls='body' if b==('P' if h else 'P0') else 'label' if b.startswith('L') else 'other'
            valid[cls]+=len(words)
            if t in target:
                ssha=article[target[t]]['span_sha']
                anchors[t]=dict(gaps=gaps,words=words,mismatches_at=align(words,ssha))
            for j,w in enumerate(words):
                if w in x0+x1:marg[cls][w]+=1
                if w not in x0:continue
                if j+1<len(words) and words[j+1] in x1:
                    pairs[w+'.'+words[j+1]].append([t,b,cls,j+1,'image' if j+1 in gaps else 'word'])
                if b.startswith('L'):stars[w].append([t,b,j+1])
                if j and words[j-1] in x1 and j+1<len(words) and words[j+1] in x1:
                    echo[w].append([t,b,j+1,words[j-1],words[j+1]])
        assert len(anchors)==2,list(anchors)
        res[mode]=dict(anchors=anchors,words=valid,counts=marg,pairs=pairs,labels=stars,repeat=echo)
    return res

def geometry(mode="first"):
    import io
    from PIL import Image
    im=Image.open(io.BytesIO(get("1006146.jpg")))
    def centers(x0,x1,threshold):
        # 17 px centered sums. Ties settled by topmost center.
        low,high=1215,(1440 if mode=="crop" and x0>1500 else 1480)
        win=im.crop((x0,low,x1,high)).getchannel('R').tobytes()
        if mode=='mask':
            green=im.crop((x0,low,x1,high)).getchannel('G').tobytes()
            win=bytes(255 if r<g else r for r,g in zip(win,green))
        p=[sum(v<threshold for v in win[y*(x1-x0):(y+1)*(x1-x0)]) for y in range(high-low)]
        obs=sorted(((-sum(p[i-8:i+9]),i+low) for i in range(8,len(p)-8)))
        c=[]
        for _,y in obs:
            if c and min(abs(u-y) for u in c)<=50:continue
            c.append(y)
            if len(c)==3:return sorted(c)
        raise ValueError('insufficient centers')
    out=[]
    for d in (0,-15,15):
        for t in (140,120,160):
            a=centers(1095+d,1322+d,t)
            b=centers(1660+d,1855+d,t)
            off=(b[1]-a[1]+b[2]-a[2])/2.
            raw=[b[i]-a[0] for i in (0,1)]
            out.append([d,t,a,b,off,raw,[v-off for v in raw]])
    return out

def cltk(pair):
    import zipfile,io
    with zipfile.ZipFile(io.BytesIO(get("m69cltk.zip"))) as z:
        sizes=Counter()
        cc=Counter()
        xml=[]; broad=[]
        prog=re.compile(r'\b(anim[au]m)\s+((?:permo|fer)[uv]ere)\b')
        for k in z.namelist():
            if not k.endswith('.txt'):continue
            name=k.split('/',1)[1]
            raw=z.read(k)
            try:x=raw.decode('utf8')
            except UnicodeDecodeError:
                sizes['latin1']+=1
                x=raw.decode('latin1')
            sizes['txt']+=1
            s=mac(x)
            for m in pair.finditer(s):broad.append([name,s.count('\n',0,m.start())+1,m.group(1),m.group(2)])
            for word in ('animam','animum','permovere','permouere','fervere','feruere'):
                if word not in s:continue
                cc[word]+=len(re.findall(r'\b'+word+r'\b',s))
            if not any(w in s for w in ('fervere','feruere','permovere','permouere')):continue
            for m in prog.finditer(s):
                xml.append([name,s.count('\n',0,m.start())+1,m.group(1),m.group(2)])
        return dict(sizes=sizes,margins=cc,positions=xml,broad=broad)

def tei(pair):
    import zipfile,io,xml.etree.ElementTree as X
    with zipfile.ZipFile(io.BytesIO(get("m69all.zip"))) as z:
        files=[];errors=[]
        sizes=Counter();cc=Counter()
        xml=[]; broad=[]
        pat=r'\b(anim[au]m)\s+((?:permo|fer)[uv]ere)\b'
        prog=re.compile(pat)
        for k in z.namelist():
            if not re.search(r'/data/.*\.opp-lat[123]\.xml$',k):continue
            name=k.split('/',1)[1]
            raw=z.read(k)
            if name.endswith('stoa0045a.stoa001.opp-lat1.xml'):assert raw==get('m69cts.xml')
            try:root=X.fromstring(raw)
            except X.ParseError as e:
                errors.append([name,str(e)]);continue
            files.append(name)
            body=root.find('.//{*}body')
            if body is None:errors.append([name,"missing body"]);continue
            for x in body.iter():
                tag=x.tag.split('}')[-1]
                if tag in ('note','fw','del','title','head'):
                    keep=x.tail
                    x.clear();x.tail=keep
            sizes['files']+=1; local=0
            for p in body.iter():
                if p.tag.split('}')[-1] not in ('p','l'):continue
                s=mac(''.join(p.itertext()))
                sizes['tags']+=1; local+=1
                for m in pair.finditer(s):broad.append([name,local,m.group(1),m.group(2)])
                for word in ('animam','animum','permovere','permouere','fervere','feruere'):
                    if word not in s:continue
                    cc[word]+=len(re.findall(r'\b'+word+r'\b',s))
                if not any(w in s for w in ('fervere','feruere','permovere','permouere')):continue
                for m in prog.finditer(s):xml.append([name,local,m.group(1),m.group(2)])
        return dict(sizes=sizes,margins=cc,positions=xml,broad=broad,errors=errors)

def articleCheck():
    a=json.loads(Path('article.json').read_text())
    assert len(a)==10 and [50,'@tal','Animam'] in a['f37r']['mapped'] and [51,'eseor','permovēre'] in a['f37r']['mapped']
    prior=Path('../round65-movemus/ends.json')
    if prior.exists():
        e=json.loads(prior.read_text())
        assert len(a)==len(e) and all(a[k]['sha256']==e[k]['sha256'] for k in e)
    return a
def main():
    a=articleCheck()
    for k,v in src.items():
        if v['kind']=='photo':get(k)
    keys=[k for k,v in src.items() if v['kind']=='ivtff' or k.endswith('.evt.gz')]
    out={'transcription':{k:vm(list(raw(k)),k.endswith('.gz'),a) for k in keys},
         'geometry':{v:geometry(v) for v in ['first','mask','crop']},
         'WW':{kd:lex(kd,ki) for kd,ki in [('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),('m38whitaker.txt','m38inflect.txt')]},
         }
    pair=lookup(out['WW'])
    out.update(CLTK=cltk(pair),CSEL=tei(pair))
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()
