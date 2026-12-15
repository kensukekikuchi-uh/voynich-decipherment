"""Python 3.10+, stdlib only. Text not bundled. See PLAN.md and README.md."""
from pathlib import Path
import hashlib,math,re,json,collections as C,argparse,subprocess,zipfile
import xml.etree.ElementTree as ET
import itertools as it
from fractions import Fraction

VBASE='https://www.voynich.nu/data/'
YALE='https://collections.library.yale.edu/iiif/2/'
INPUTS={
 'IT2a-n.txt':(VBASE+'IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'VT0e-n.txt':(VBASE+'VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'),
 'ZL3b-n.txt':(VBASE+'ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'goo.zip':('https://www.clarin.si/repository/xmlui/bitstream/handle/11356/1025/goo300k-tei.zip?isAllowed=y&sequence=1','670f69b58a56ac4e9dbbd1b0117d833eb86bb5563487bfae6a199c1e5d9526d4'),
}
PLATES={
 'codex.pdf':('https://www.ff.uni-lj.si/sites/default/files/documents/SLOVEN%C5%A0%C4%8CINA%2015.%20STOLETJA%20%28STI%C5%A0KI%20ROKOPIS%29.pdf','fa944b8ce17d9a8bd92db08e0784f6a95a6b9f632170c360bb2404f1252a2a06'),
 'slo1.png':('https://voynichslovenianmystery.com/wp-content/uploads/2021/12/VM1-1024x521.png','8f993bbdc6bf8810a96e7962dfae98d75ca32d46d33f3aa9500dacbdad061ecb'),
 'f3r.jpg':(YALE+'1006080/full/full/0/default.jpg','6ea4d4023a3b199463eee9e30508726a9314391f05a613bce3f87ae8d23fd151'),
}
def verify(root,inputs,fetch):
    for filename,(url,expected) in inputs.items():
        path=root/filename
        if fetch and not path.exists():
            b=subprocess.check_output(['curl','-fsSL','--max-time','150','--retry','2',url])
            if hashlib.sha256(b).hexdigest()!=expected:raise ValueError('input changed: '+filename)
            root.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=expected:raise ValueError('wrong local file: '+filename)

# Coarse written-word model only. These correspondences do not assign meanings.
AUX=dict(zip('saiin seiin sy ye shoiin sho shos shy'.split(),'sam sem si je bom bo boš bi'.split()))
FIRST={w for w,form in AUX.items() if form in {'sam','sem','bom'}}
AUX2=set(AUX)|{'s','boiin','bo','bos','by'}
PRED={'dal':'dal','daiin':'dam'}
def clip(word,lemma=None):
    if word in set(AUX.values()):return word if lemma is None or lemma=='biti' else '.'
    if word in {'dal','dam'}:return word if lemma is None or lemma=='dati' else '.'
    return '.'

def tei(root):
    """Keep external textual passages private to the run: output positions and short codes only."""
    with zipfile.ZipFile(root/'goo.zip') as z:
        pages=sorted(n for n in z.namelist() if n.endswith('.xml') and '/pages/' in n)
        assert len(pages)==1100
        for name in pages:
            page=ET.fromstring(z.read(name).decode().replace(' xmlns="http://www.tei-c.org/ns/1.0"',''))
            id0=page.get('{http://www.w3.org/XML/1998/namespace}id')
            work=id0.split('.pb.')[0]
            year=int(re.search(r'-(\d{4})$',work)[1])
            regs=[];origs=[];lems=[]
            for i,s in enumerate(page.iter('s'),1):
                rowregs=[];roworigs=[];rowlems=[]
                for x in s:
                    if x.tag not in ['choice','w']:
                        assert x.tag in ['pc','lb','c'];continue
                    if x.tag=='choice':
                        assert [child.tag for child in x]==['orig','reg']
                        reg=x.findall('reg/w');orig=x.findall('orig/w')
                    else:reg=orig=[x]
                    for w in reg:
                        word=(w.text or '').lower()
                        rowregs.append(clip(word));rowlems.append(clip(word,w.get('lemma','')))
                    for w in orig:roworigs.append(clip((w.text or '').lower().replace('ſ','s')))
                def row(words):
                    return work,id0+'#s'+str(i),words
                regs.append(row(rowregs));origs.append(row(roworigs));lems.append(row(rowlems))
            yield year,regs,origs,lems

def parse_mss(root,code):
    pattern=re.compile(r'<(f(\d+)[rv]\d*)\.(\d+),(.P0)>\s*(.+)')
    for ln in (root/(code+'-n.txt')).read_text(encoding='latin1').splitlines():
        if 'P0>' not in ln:continue
        m=pattern.fullmatch(ln)
        assert m,ln[:24]
        face,folio,n,kind,raw=m.groups()
        yield face,int(folio),int(n),kind,raw

def words(raw,mode='strict'):
    text=re.sub(r'<![^>]*>|<%>|<\$>|<@[^>]*>','',raw)
    text=re.sub(r'<[^>]*>|@\d+;','?',text).replace('{','').replace('}','')
    text=re.sub(r'\[[^\]]*\]','?',text)
    text=text.replace(',',{'strict':'? ?','join':'','split':'.'}[mode])
    return re.sub('[^a-z. ?]','?',text).replace('.',' ').split()

def cohort(folio):
    if 103<=folio<=116 and folio!=112:return 'main'
    if folio in {1,3,35,58,78,112}:return 'out'
    return 'other'

def read_mss(allrows,group,mode='strict',join_lines=False):
    seq=[]
    def record():
        if seq:
            r=seq[0]
            return r[0],r[1],sum((w for _,_,w in seq),[])
    for face,folio,line,kind,raw in allrows:
        if cohort(folio)!=group:continue
        if seq and (not join_lines or face!=seq[-1][0] or '<%>' in raw or kind[0] in '@*' or line!=lastline+1):
            yield record();seq=[]
        lastline=line
        for ix,part in enumerate(raw.split('<->')):
            if ix>0 and seq:yield record();seq=[]
            label=face+'.'+str(line)+(('#'+str(ix+1)) if '<->' in raw else '')
            seq.append((face,label,words(part,mode)))
        if '<$>' in raw:yield record();seq=[]
    if seq:yield record()

def exact(strata):
    """Condition on locations of DAL+DAM, labels and number of candidates per side in each stratum."""
    observed=sum(t[0] for t in strata.values())
    coefs=[1];denom=1;expect=0;active=0;variable=0
    for dh,dn,mh,mn in strata.values():
        a,b,n=dh+mh,dh+dn,dh+dn+mh+mn
        if not n:continue
        expect+=a*b/n
        lo,hi=max(0,b+a-n),min(a,b)
        if 0<b<n:active+=1
        if lo!=hi:variable+=1
        poly=[0]*lo+[math.comb(a,i)*math.comb(n-a,b-i) for i in range(lo,hi+1)]
        out=[0]*(len(coefs)+len(poly)-1)
        for i,x in enumerate(poly):
            if x:
                for j,y in enumerate(coefs):out[i+j]+=x*y
        coefs=out;denom*=math.comb(n,b)
    assert sum(coefs)==denom and coefs[observed]>0
    p=Fraction(sum(coefs[observed:]),denom)
    return {'strata_with_both':active,'informative_strata':variable,'expected_dal_hits':round(expect,5),'p_plus':float(p)}

def records(rows,keyset,labels,radius):
    aux_count=C.Counter();total=0;positions=[];strata=C.defaultdict(lambda:[0,0,0,0])
    for page,loc,w in rows:
        total+=len(w);aux_count.update(t for t in w if t in keyset)
        for i,t in enumerate(w):
            if t not in labels:continue
            hints=[(j-i,w[j]) for j in range(max(0,i-radius),min(len(w),i+radius+1)) if j!=i and w[j] in keyset]
            case=labels[t]
            strata[page][(0 if case=='dal' else 2)+(not hints)]+=1
            positions.append((loc,i+1,case,hints))
    tallies=[sum(x[i] for x in strata.values()) for i in range(4)]
    a,b,c,d=tallies;P=a+b;N=c+d
    return {'blocks':len(rows),'words':total,'aux':dict(sorted(aux_count.items())),
            'dal':[a,P],'dam':[c,N],'gap_pp':round(100*(a/P-c/N),4) if P*N else None,
            'strata':dict(sorted(strata.items())),**exact(strata)},positions

def case(rows,raw):
    keyset=set(AUX) if raw else set(AUX.values())
    lab=PRED if raw else {'dal':'dal','dam':'dam'}
    first=FIRST if raw else {'sam','sem','bom'}
    past=first-{'shoiin','bom'}
    base,positions=records(rows,keyset,lab,3)
    variants={}
    for k,ks,r in [('r1',keyset,1),('r5',keyset,5),('adjacent_first',first,1),
                   ('adjacent_past',past,1),('r3_first',first,3)]:
        v,_=records(rows,ks,lab,r);v.pop('strata');variants[k]=v
    if raw:
        for k,ks,r in [('b_and_s',AUX2,3),('false_sam',{'sam'},1)]:
            v,_=records(rows,ks,lab,r);v.pop('strata');variants[k]=v
        spans=[]
        for face,loc,w in rows:
            compact=''.join(w)
            for f in sorted(first):
                for pattern in ('dal'+f,f+'dal'):
                    for m in re.finditer('(?='+pattern+')',compact):
                        spans.append((loc,m.start()+1,pattern))
        variants['joined_in_segment']=spans
    return {'r3':base,'other':variants},positions

def historic(root):
    source=list(tei(root));reg=[];orig=[];lem=[];page=[];periods=C.defaultdict(list)
    for year,regs,origs,lems in source:
        reg.extend(regs);orig.extend(origs);lem.extend(lems)
        periods['to1695' if year<=1695 else '1700s' if year<=1799 else '1800s'].extend(regs)
        if regs:page.append((regs[0][0],regs[0][1].split('#')[0],sum((w for _,_,w in regs),[])))
    assert len(reg)==22065 and len({x[0] for x in reg})==89
    results={};locations={}
    for name,rows in [('regularized',reg),('original_long_s_to_s',orig),('lemma_checked',lem),('page_not_sentence',page),*sorted(periods.items())]:
        info,pos=case(rows,False)
        results[name]=info
        if name in ('regularized','original_long_s_to_s','lemma_checked'):locations[name]=pos
    return results,locations

def voy(root):
    results={};locations={};training={}
    for code in ['IT2a','VT0e','ZL3b']:
        allrows=list(parse_mss(root,code));entry=results[code]={};loc=locations[code]={}
        training[code]=training_checks(allrows)
        for group in ['main','other']:
            rows=list(read_mss(allrows,group))
            info,pos=case(rows,True)
            info['p0_lines']=sum(cohort(f)==group for _,f,*_ in allrows)
            info['faces']=len({x[0] for x in rows})
            info['unknown_tokens']=sum('?' in v for _,_,w in rows for v in w)
            entry[group]=info;loc[group]=pos
            for mode in ['split','join','cross']:
                if mode=='cross' and code=='VT0e':continue # no paragraph marks
                newrows=list(read_mss(allrows,group,'strict' if mode=='cross' else mode,mode=='cross'))
                v,_=records(newrows,set(AUX),PRED,3);v.pop('strata');info['other'][mode]=v
            if group=='main':
                # F103r.1–4, IT/ZL-marked opening paragraph; align VT by the same locus IDs.
                first=[(l,[PRED.get(w,AUX.get(w,'?' if '?' in w else '.')) for w in words(r)])
                       for face,f,l,k,r in allrows if face=='f103r' and l<=4]
                info['first_paragraph']=first
                eligible=[x for x in pos if x[2]=='dal']
                priority=[x for x in eligible if any(abs(d)==1 and v in FIRST for d,v in x[3])]
                one=priority or [x for x in eligible if x[-1]] or eligible
                info['illustration']=one[0] if one else None
    return results,locations,training

def training_checks(allrows):
    f3r=[(l,r) for face,_,l,_,r in allrows if face=='f3r']
    assert len(f3r)==20
    text=''.join(re.sub('<[^>]*>','',r) for l,r in f3r)
    return {'m':text.count('m'),'g':text.count('g'),
            'm_locations':{l:r.count('m') for l,r in f3r if 'm' in r},
            'f3r17_end':words(dict(f3r)[17])[-3:],
            'f3r20_s_aiin':'.s.aiin.' in dict(f3r)[20]}

def test():
    assert words('dal.daiin.saiin.seiin.sam')==['dal','daiin','saiin','seiin','sam']
    assert words('dal,saiin')==['dal?','?saiin']
    assert words('dal.[s:k]aiin.da{ii}n.<!a>sho')==['dal','?aiin','daiin','sho']
    fake=[('f103r',103,1,'@P0','<%>sho.x.x.dal.sam'),('f103r',103,2,'+P0','daiin.x.x.x.saiin<->dal<$>')]
    a=list(read_mss(fake,'main'))
    r,pos=case(a,True)
    assert (r['r3']['dal'],r['r3']['dam'],len(pos))==([1,2],[0,1],3)
    assert r['other']['adjacent_first']['dal']==[0,2]
    assert r['other']['false_sam']['dal']==[1,2]
    assert exact({'x':[2,0,0,2]})['p_plus']==1/6
    assert exact({'x':[2,0,0,2],'y':[1,0,0,1]})['p_plus']==1/12
    # check scalar probabilities against exact allocations of labels in two small strata
    for a,b in it.product(range(1,5),range(1,4)):
        n=a+b
        for k in range(n+1):
            s=sorted(sum(i<k for i in comb) for comb in it.combinations(range(n),a))
            for h in set(s):
                p=exact({'x':[h,a-h,k-h,b-k+h]})['p_plus']
                assert p==sum(v>=h for v in s)/len(s)
def dump(path,data):path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('data',type=Path)
    ap.add_argument('--download',action='store_true');ap.add_argument('--plates',action='store_true')
    ap.add_argument('--output',type=Path,default=Path('.'))
    ap.add_argument('--only',choices=['history','ms','both'],default='both');args=ap.parse_args()
    test()
    verify(args.data,INPUTS,args.download)
    if args.plates:verify(args.data,PLATES,args.download)
    args.output.mkdir(parents=True,exist_ok=True)
    if args.only!='ms':
        result,locations=historic(args.data)
        dump(args.output/'control.json',result);dump(args.output/'control-loci.json',locations)
        for key,v in result.items():print(key,{k:v['r3'][k] for k in ['words','dal','dam','gap_pp','p_plus','informative_strata']})
    if args.only!='history':
        result,locations,training=voy(args.data)
        dump(args.output/'sample.json',training)
        dump(args.output/'transfer.json',result);dump(args.output/'transfer-loci.json',locations)
        for code,tests in result.items():
            for key,v in tests.items():print(code,key,{k:v['r3'][k] for k in ['words','dal','dam','gap_pp','p_plus','informative_strata']},v.get('illustration'))
