#!/usr/bin/env python3
"""F116v–f104r text bridge audit. Python3.10+, Pillow and numpy.
Run python3 anchor.py --fetch. Never overwrites originals, no remote code.
All coordinates in unmodified Yale IIIF full JPEG, origin upper left, end exclusive.
"""
from pathlib import Path
from collections import Counter,defaultdict
from urllib.request import urlopen
from functools import lru_cache
import os,re,sys,json,hashlib,itertools
from PIL import Image
import numpy as np
HERE=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',HERE/'inputs'))
EVA=['ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt','VT0e-n.txt']
IVT=EVA+['RF1b-e.txt','GC2a-n.txt','FG2a-n.txt']
URLS={name:'https://www.voynich.nu/data/'+name for name in IVT}
YALE={'17r':1006106,'66r':1006192,'100r':1006248,'102v_part_1':1006252,'102v_part_2':1006253,'104r':1006256,'116r':1006276,'116v':1006277}
URLS.update({f'{i}.jpg':f'https://collections.library.yale.edu/iiif/2/{i}/full/full/0/default.jpg' for i in YALE.values()})
URLS.update({'d116.jpg':'https://manuscriptroadtrip.wordpress.com/wp-content/uploads/2024/09/screenshot-675.jpg',
'd698.png':'https://manuscriptroadtrip.wordpress.com/wp-content/uploads/2024/09/screenshot-698.png',
'bsb287.jpg':'https://api.digitale-sammlungen.de/iiif/image/v2/bsb00134046_00287/full/full/0/default.jpg'})
def files(urls):
    D.mkdir(parents=True,exist_ok=True)
    records={}
    for f,u in urls.items():
        p=D/f
        if '--fetch' in sys.argv and not p.exists():
            print('fetch',f,flush=True)
            p.write_bytes(urlopen(u,timeout=210).read())
        records[f]={'url':u,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    return records

def positions():
    # x is an inspected seed inside a particular interletter or interword space;
    # no resampling, no retouching. Reject isolated dark pixels in each column.
    B={'104r':(2023,2075,{'before aror':937,'aror-sheey':1070,'after sheey':1211,'within sheey after e':1170}),
        '116v':(550,609,{'oror-sheey':742,'after sheey':896,'within oror':686})}
    out={}
    for fol,(y0,y1,anchors) in B.items():
        a=np.asarray(Image.open(D/f'{YALE[fol]}.jpg'))[y0:y1,:,1]
        res=[]
        for th in [95,100,105,110]:
            dark=(a<th).sum(axis=0)>=2
            cells={}
            for name,x in anchors.items():
                l=x;r=x
                while l>0 and not dark[l-1]:l-=1
                while r<len(dark) and not dark[r]:r+=1
                if dark[x]: l=r=x
                cells[name]=[l,r,r-l]
            res.append(dict(green_below=th,pixel_intervals=cells))
        out[fol]=dict(y=[y0,y1],x=anchors,measurements=res)
    return out

def raw(fn):
    d={}
    for line in (D/fn).read_text(encoding='latin1').splitlines():
        match=re.match(r'^<(f[^.>]+\.\d+),[^>]?([^>]*)>\s*(.+)$',line)
        if match:d[match[1]]=(match[2],match[3])
    return d
def prep(x,divide):
    x=re.sub(r'<[^>]*>','',x.replace('<->','?'))
    x=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',x)
    x=re.sub(r'@\d+;','?',x)
    x=x.replace('{','').replace('}','').replace("'",'').replace(',','.' if divide else '')
    return [w if re.fullmatch('[a-z]+',w) else '?' for w in x.split('.') if w]
TARGETS=[('oror','sheey'),('aror','sheey'),('oteeeon','oiil'),('oteeeol','aim'),('otcheo','daiin'),('otcheo','daiin','chty'),('otcheo','daiin','chty','ykees','cheg')]
MARG={'f17r.13','f66r.82','f116v.1'}
def census(fn,divide):
    lines={k:prep(x,divide) for k,(typ,x) in raw(fn).items() if k not in MARG}
    freqs=Counter(w for a in lines.values() for w in a if w!='?')
    rows={k:''.join(a) for k,a in lines.items()}
    matches={}
    for target in TARGETS:
        q=''.join(target);n=len(target)
        matches['.'.join(target)]=dict(exact_words=[k for k,a in lines.items() if any(tuple(a[i:i+n])==target for i in range(len(a)-n+1))],
                ignore_spaces_as_substring=[k for k,x in rows.items() if q in x])
    hits=defaultdict(list)
    for k,x in rows.items():
        for i in range(len(x)-8):
            v=x[i:i+9]
            if '?' not in v and sum(a!=b for a,b in zip(v,'ororsheey'))<=1:
                hits[v].append([k,i])
    # This sensitivity calculation is not a p-value for the manuscript.
    # Draw one low-count 4-character a/o-initial ...r, then a frequent 5-character word.
    # Test against all attested consecutive character strings, keeping the rest fixed.
    # The initial a/o substitution keeps both first-letter variants in the query family.
    same_len={s[i:i+9] for s in rows.values() for i in range(len(s)-8) if '?' not in s[i:i+9]}
    def family(a,b):return a+b in same_len or ('a' if a[0]=='o' else 'o')+a[1:]+b in same_len
    def radius(a,b):return any((a+b)[:j]+c+(a+b)[j+1:] in same_len for j in range(9) for c in alphabet)
    alphabet=set(''.join(freqs.keys()))
    variants={}
    for last in ['', 'r']:
        left=[w for w,f in freqs.items() if len(w)==4 and w[0] in 'ao' and w.endswith(last) and f<=8]
        for end in ['','y']:
            right=[w for w,f in freqs.items() if len(w)==5 and f>=50 and w.endswith(end)]
            score=Counter()
            for a,b in itertools.product(left,right):
                weight=freqs[a]*freqs[b]
                score['all']+=weight
                score['exact']+=int(a+b in same_len)*weight
                score['ao']+=int(family(a,b))*weight
                score['hd1']+=int(radius(a,b))*weight
            variants[last+'_'+end]=dict(nleft=len(left),nright=len(right),weights=dict(score),
                                        ratios={k:round(score[k]/max(1,score['all']),6) for k in ['exact','ao','hd1']})
    return dict(lines=len(rows),tokens=sum(freqs.values()),margins_excluded=sorted(MARG),matches=matches,
       word_freq={k:freqs[k] for k in sorted(set(itertools.chain.from_iterable(TARGETS)))},
       all_hamming_le_1_ororsheey=hits,post_hoc_weighted_reference=variants)
def solutions(x,y,allow_empty=False):
    """Decide whether each ciphertext symbol can decode to one fixed arbitrary letter string.
       Extra flexibility: different symbols may decode to same output; no lexical prior.
       Symbols can emit null only in the explicitly permissive run.
    """
    key={}
    def dfs(i,w,z):
        if not w:
            if z:return None
            if i+1==len(x):return key.copy()
            return dfs(i+1,x[i+1],y[i+1])
        if len(z)<sum(len(key[c]) if c in key else int(not allow_empty) for c in w):return None
        c=w[0]
        if c in key:
            if z.startswith(key[c]):return dfs(i,w[1:],z[len(key[c]):])
            return None
        for k in range(int(not allow_empty),len(z)+1):
            key[c]=z[:k]
            r=dfs(i,w[1:],z[k:])
            del key[c]
            if r is not None:return r
        return None
    return dfs(0,x[0],y[0]) if len(x)==len(y) and x else None
def eva(s,kind):
    if kind>=1:s=s.replace('ch','C').replace('sh','S')
    if kind>=2:s=s.replace('ee','E').replace('ii','I')
    return s
def test_cont():
    # Test actual proposed strings, not the entire space of imagined languages.
    readings=[('valsch','vbren'),('ualsch','ubren'),('palden','pbren'),('valden','ubren'),('palsen','ubren'),('valsch','ubren')]
    # Keep weak and strong boundary choices in f104r after aror-sheey separately.
    families=sorted(set(tuple(prep(raw(f)['f104r.28'][1],v)) for f in EVA for v in (True,False)))
    contexts=sorted(set((tuple(a[:3]),tuple(a[4+(a[3]=='aror'):])) for a in families))
    assert all(a[-1]=='or' and b[:3]==('olkeechy','or','char') for a,b in contexts)
    # Independent of all later choices: preceding last two / next first three words
    x=contexts[0][1][:3]
    tests=[]
    for k in range(3):
      for zero in [False,True]:
        enc=[eva(v,k) for v in x]
        for a,b in readings:
          ys=[a,b,'so']
          tests.append(dict(cipher=enc,clear=ys,zero=zero,key=solutions(enc,ys,zero)))
    # loosening: no internal word boundaries, but still nonempty arbitrary strings per symbol.
    frees=[]
    for k in range(3):
      for a,b in readings:
          for tail in ['gasmich','geismilch','gafmich','ganicht']:
            y=a+b+'sonim'+tail
            found=[]
            for l,r in contexts:
              stream=eva(''.join(r),k)
              for n in range(1,min(len(y),len(stream))+1):
                if solutions([stream[:n]],[y]) is not None:found.append(n)
            frees.append(dict(kind=k,tgt=y,valid_lengths=sorted(set(found))))
    # Entire word equality, independent of symbol count, both directions around anchor.
    before=['maria','matia','rict'];after=sorted(set(r[1] for r in readings))
    # Unit tests: known solution, a true deletion, and a deliberately conflicting key.
    assert solutions(['ab','cb'],['gais','mais']) is not None
    assert solutions(['aa','b'],['','dog'],True) is not None
    assert solutions(['aa','b'],['','dog']) is None
    assert solutions(['ab','cb'],['gais','time']) is None
    # Direct proposed nouns/commands: regardless of segmentation variants or syllable lengths.
    direct=[]
    for a in ['aror','oror']:
      for b in ['sheey','Seey','SEy']:
        for p in [('gas','mich'),('geis','milch'),('gais','milch'),('geiss','milch'),('so','nim'),('pox','leber'),*readings]:
            direct.append(dict(anchor=[a,b],target=list(p),key=solutions([a,b],p)))
    return dict(contexts=contexts,word_key=dict(left=before,right=after,shared_word='or',intersection=sorted(set(before)&set(after))),
        post_experiments=tests,post_matches=sum(v['key'] is not None for v in tests),
        concatenate_nonempty=frees,concat_matches=sum(bool(v['valid_lengths']) for v in frees),
        direct=direct,direct_matches=sum(v['key'] is not None for v in direct))
if __name__=='__main__':
    f=files(URLS)
    report={'files':f,'all_sources':{n:{point:raw(n).get(point) for point in ('f17r.13','f66r.82','f104r.28','f116v.1')} for n in IVT},
      'pixel_measurements':positions(),'census':{n+('-split' if s else '-join'):census(n,s) for n in EVA for s in ([True,False] if n=='ZL3b-n.txt' else [True])},
      'keys':test_cont()}
    (HERE/'anchor.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(report['census']['ZL3b-n.txt-split'],ensure_ascii=False))
    print({k:v for k,v in report['keys'].items() if k.endswith('matches')})

