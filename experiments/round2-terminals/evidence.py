#!/usr/bin/env python3
"""Catalogue vs leaves, prepared on 2026-12-15. Fetch only the fixed, public catalogue
records and IIIF facsimile page set given in protocol.md and README.md.
Licensing: Cambridge Digital Library, see each institutional catalogue/manifest.
No images or full catalogue transcriptions distributed here. Python 3.10+ stdlib.
"""
import re,math,itertools,os,json,sys,hashlib,unicodedata,statistics
from urllib.request import Request,urlopen
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher
HOME=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',HOME/'inputs'))
D.mkdir(exist_ok=True,parents=True)
IDS=["MS-ADD-04087","MS-ADD-09308","MS-DD-00005-00076","MS-EE-00001-00015","MS-GONVILLE-AND-CAIUS-00178-00211","MS-GONVILLE-AND-CAIUS-00451-A-00750","MS-SJC-B-00015","MS-TRINITY-COLLEGE-O-00008-00002"]
FOCUS=[[565,566,567],[190,191,192,193,194],[59,156,183,184,185,192],[299,300,301,302,309,310,311],[577,578,579,580,581,582,583,584,585,586,587,588,589,590,598],[44,45,46,47],[329,330,331,332],[179,180,181]]
BRIDGE=[[],[64,79,110,112,144,145],[92,99],[],[],[],[],[165]]
OWNER=['University%20Library']*4+['Gonville%20and%20Caius']*2+['St%20John%27s','Trinity']
def fetch(file,url):
    p=D/file
    if not p.exists() and '--fetch' in sys.argv:
        if not url.startswith(('https://images.lib.cam.ac.uk/iiif/','https://cudl.lib.cam.ac.uk/iiif/','https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/')):
            raise RuntimeError('unexpected image endpoint')
        print('fetch',file,flush=True)
        b=urlopen(Request(url,headers={'User-Agent':'Academic source comparison/1.0'}),timeout=120).read()
        if file.endswith('.jpg'):assert b[:2]==b'\xff\xd8'
        p.write_bytes(b)
    b=p.read_bytes()
    return {'url':url,'size':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def el(z,t):return z.findall('.//{*}'+t)
def txt(z):return ' '.join(''.join(z.itertext()).split())
def attrs(z):
    return [u.get('from','') for u in el(z,'locus')]
def table():
    corp={};roots=[];total=Counter()
    for k,(doc,focus,side,who) in enumerate(zip(IDS,FOCUS,BRIDGE,OWNER),1):
        path=doc+'.xml';mf=doc+'.manifest.json'
        a=fetch(path,'https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/'+doc+'/')
        b=fetch(mf,'https://cudl.lib.cam.ac.uk/iiif/'+doc)
        t=ET.parse(D/path);m=json.loads((D/mf).read_text())
        assert m['seeAlso'].rstrip('/')==a['url'].rstrip('/')
        d=el(t,'msDesc')[0];roots.append(t)
        tags={g:len(el(d,g)) for g in ('msItem','colophon','explicit','finalRubric')}
        tags['mentions_colophon']=len(re.findall(r'\bcolophons?\b',txt(d),re.I))
        for tag in ('explicit','finalRubric'):
            tags['literal_in_'+tag]=sum(bool(re.search(r'\b(?:explicit\w*|expliciu\w*)',txt(i),re.I)) for i in el(d,tag))
        total.update(tags)
        places={}
        for tag in ('explicit','finalRubric'):
            places[tag]=[attrs(i)[:1] for i in el(d,tag)]
        views={}
        for n in focus+side:
            canvas=m['sequences'][0]['canvases'][n-1]
            service=canvas['images'][0]['resource']['service']['@id']
            surface=el(t,'surface')[n-1]
            assert canvas['label']==surface.get('n')
            assert service.split('/')[-1]==surface.find('{*}graphic').get('url')+'.jp2'
            rec=fetch(f'c{k}-{n}.jpg',service+'/full/800,/0/default.jpg')
            rec.update(folio=canvas['label'],link=f'https://cudl.lib.cam.ac.uk/view/{doc}/{n}',purpose='end_leaf' if n in focus else 'comparison')
            views[str(n)]=rec
        corp[doc]=dict(tei=a,manifest=b,tags=tags,catalogue='https://medieval.lib.cam.ac.uk/catalogue/'+who+'/'+doc,end_loci=places,views=views)
    return dict(records=corp,tag_counts=total,n_end=sum(map(len,FOCUS)),n_comparison=sum(map(len,BRIDGE))),roots
def norm(x):
    s=unicodedata.normalize('NFKD',x.replace('þ','th').replace('Þ','Th').replace('ȝ','z').lower().replace('ſ','s'))
    s=''.join(ch for ch in s if not unicodedata.combining(ch))
    s=re.sub('([a-z])- +([a-z])',r'\1\2',s).replace('v','u').replace('j','i')
    return re.findall('[a-z]+|[+]',s)
def grams(tokens,n):
    x=' '.join(tokens)
    return Counter(x[i:i+n] for i in range(len(x)-n+1))
def similarity(source,docs,n):
    df=Counter(t for doc in docs for t in grams(doc,n))
    def vec(z):
        w={t:math.log((len(docs)+1)/(1+df[t]))*k for t,k in grams(z,n).items()}
        norm=math.sqrt(sum(v*v for v in w.values())) or 1
        return {k:v/norm for k,v in w.items()}
    u=vec(source)
    return [sum(u.get(k,0)*v for k,v in vec(d).items()) for d in docs]
def test_queries(roots):
    doc=el(roots[1],'body')[0];p=None;pages=[]
    for i in doc.iter():
        if i.tag.endswith('}pb'):p=i.get('n')
        elif i.tag.endswith('}ab'):pages.append((p,norm(txt(i))))
    assert len({x for x,t in pages})==183 and len(pages)==186
    # 22r, 43v, 69v each have an extra one-word block; don't concatenate editorial blocks.
    dups=Counter()
    def next_label(x):
        dups[x]+=1
        return x if dups[x]==1 else x+'#'+str(dups[x])
    pages=[(next_label(x),t) for x,t in pages]
    notes=[txt(z) for z in el(el(roots[2],'msDesc')[0],'note')]
    def note(s):
        q=next(v for v in notes if s in v)
        return q.split(': ',1)[1].split('Translation',1)[0]
    def part(tag):
        return next(txt(v) for v in el(el(roots[5],'msDesc')[0],tag) if '20r' in attrs(v)).removeprefix('20r ')
    tri=next(txt(z) for z in el(el(roots[7],'msDesc')[0],'note') if 'tria nomina' in txt(z))
    tri=tri[tri.index('Experimentum probatum'):].split('[see Jones',1)[0]
    # Latin-letter material is a SEARCH VARIANT, not translation of the Voynich script.
    queries={'Dd.5.76 f43v':(note('dysentery (f. 43v)'), '33r'),
             'Dd.5.76 f47r':(note('insomnia (f. 47r)'), '48v'),
             'Caius 451a f20r incipit':(part('incipit'),'25v'),
             'Caius 451a f20r explicit':(part('explicit'),'25v'),
             'Trinity O.8.2 f83r':(tri,None),
             '116v_ZL_row3':('fix + marix + mocix + vix + ahra + maria +',None),
             '116v_alt_r':('six + marix + morix + vix + abra + maria +',None),
             '116v_short':('anchiton oladabas + multos + te + cer + portas +',None),
             '116v_ZL_row4_tail':('valsch vbren so nim gaf mich o',None)}
    out={}
    for k,(src,target) in queries.items():
        obs={}
        for cross in [False,True]:
            keep=lambda t:[x for x in t if cross or x!='+']
            q=keep(norm(src));ds=[keep(t) for p,t in pages];results={}
            for n in [3,4,5]:
                sc=similarity(q,ds,n)
                ranking=sorted(range(len(ds)),key=lambda j:-sc[j])
                pos={pages[idx][0]:i+1 for i,idx in enumerate(ranking)}
                results['char'+str(n)]=dict(target_rank=pos.get(target),top5=[(pages[i][0],round(sc[i],6)) for i in ranking[:5]])
            matches=[SequenceMatcher(None,q,h,autojunk=False).find_longest_match().size for h in ds]
            results.update(max_exact_words=max(matches),target_exact_words=next((v for (p,z),v in zip(pages,matches) if p==target),None),
                           count_windows_top=matches.count(max(matches)),n_words=len(q))
            obs['with_cross' if cross else 'letters']=results
        out[k]=dict(expected=target,findings=obs)
    counts={p:t.count('+') for p,t in pages}
    words=[x for _,t in pages for x in t if x!='+']
    triples=Counter()
    for p,t in pages:
        plain=[v for v in t if v!='+']
        for i in range(len(plain)-2):
            end=plain[i][-2:]
            if len(end)==2 and all(z.endswith(end) for z in plain[i:i+3]):triples[end]+=1
    return dict(n_sides=183,n_blocks=len(pages),block_plus_counts=counts,total_plus=sum(counts.values()),blocks_with_plus=sum(k>0 for k in counts.values()),
       triple_common_endings=triples,ix_endings=Counter(x for x in words if x.endswith('ix')),queries=out)
if __name__=='__main__':
    r,roots=table();print('totals',r['tag_counts'],r['n_end'],r['n_comparison'])
    r['bridge']=b=test_queries(roots)
    print('plus signs',b['total_plus'],b['blocks_with_plus'],b['ix_endings'])
    for k,v in b['queries'].items():
        r1=v['findings']['letters'];print(k,[r1['char'+str(j)]['target_rank'] for j in [3,4,5]],r1['max_exact_words'],r1['char4']['top5'][:2])
    (HOME/'evidence.json').write_text(json.dumps(r,indent=2)+'\n')

