"""Independent, frozen analysis of line length sequences (no external code/data execution)."""
from collections import defaultdict, Counter
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
from hashlib import sha256
from xml.etree import ElementTree as XML
from zipfile import ZipFile
import sys, re, unicodedata as ud, json
import numpy as np

HASHES = {
    'zl':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'it':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'ref1':'0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9',
    'ref120':'3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
    'htr':'aa49ea8bd247c0f423df99dcb8fa9407094ad2df39f6d45430556df11a86b1de',
}
NMC=999
SEED=681318
PAGE=re.compile(r'^<(?P<page>f[0-9A-Za-z]+)\.(?P<num>\w+),(?P<marker>.)(?P<kind>\w)[^>]*>\s*(?P<body>.*)$')
CERTAIN=re.compile(r'[a-z]+(?:\.[a-z]+)*')
FORMAT0=re.compile(r'<(?:![^>]*|[%$]|@[^>]*)>')
GLYPH=re.compile(r'c[kfpt]h|ch|sh')
PARA_END='<$>'
PARA_START='<%>'

@dataclass(frozen=True)
class Row:
    surface: str
    order: int|None
    starts: bool|None
    lengths: tuple[int,...]
    ends: bool|None=None

def check_file(p, key):
    p=Path(p)
    h=sha256(p.read_bytes()).hexdigest()
    if h!=HASHES[key]: raise ValueError(('wrong input version',key,h))
    return p

def ivtff_text(body, strict, collapse):
    body=FORMAT0.sub('', body).strip()
    if strict:
        if not CERTAIN.fullmatch(body): return ()
        words=body.split('.')
    else:
        for x in ('<->','<~>',','): body=body.replace(x,'.')
        body=re.sub(r'<[^>]*>','',body)
        body=re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]',r'\1',body)
        body=body.translate(str.maketrans('','','{}'+"'"))
        body=re.sub(r'@(\d+);',lambda m:chr(0xe000+int(m.group(1))),body)
        words=(re.sub(r'[^a-z?I\ue000-\ue3ff]','',w) for w in body.split('.'))
    return tuple(len(GLYPH.sub('X',w) if collapse else w) for w in words if w)

def vms(path, strict=False, collapse=False):
    rows=[]; info=Counter()
    for row in path.read_bytes().decode('utf-8',errors='replace').splitlines():
        m=PAGE.match(row)
        if not m or m['kind']!='P': continue
        page,num,body=m['page'],m['num'],m['body']
        info['input_P_loci']+=1
        lens=ivtff_text(body,strict,collapse)
        if not lens: info['dropped_P_loci']+=1; continue
        order=int(num) if num.isdecimal() else None
        if order is None: info['nonnumeric_retained_P_loci']+=1
        if m['marker']=='@' and PARA_START not in body: info['page_first_without_explicit_para']+=1
        starts=PARA_START in body
        if starts: info['para_start']+=1
        if PARA_END in body: info['para_end']+=1
        rows.append(Row(page,order,starts,lens,PARA_END in body))
    return rows,dict(info)

def numletters(s):
    return sum(ud.category(c).startswith('L') for c in ud.normalize('NFC',s))

def ref(p):
    root=XML.parse(p).getroot()
    info=Counter(); lstart={}; lrange={}; spans={}; seq=[]; keys=[]; tags=(root.findtext('header') or '').splitlines()
    meta=dict(x.split(': ',1) for x in tags if ': ' in x)
    for el in root.find('layoutinfo'):
        if el.tag=='page':
            part=f"{el.get('no')}{el.get('side','')}"; page=el.get('id')
        elif el.tag=='column':
            col=el.get('id'); number=0
        elif el.tag=='line':
            number+=1
            lead,_,tail=el.get('range').partition('..')
            key=(part,':'.join((page,col)),number)
            lstart[lead]=key; lrange[key]=(lead,tail or lead); keys.append(key)
    current=None; observed=defaultdict(list)
    for tok in root.iter('token'):
        chunks=[]
        for d in tok.findall('tok_dipl'):
            ident=d.get('id')
            current=lstart.get(ident,current)
            if current is None: raise ValueError('first token not within line range')
            chunks.append(current); observed[current].append(ident)
        seq.append((tok,chunks))
    assert set(observed)==set(lrange)
    for name, ids in observed.items():
        assert (ids[0],ids[-1])==lrange[name], (name,ids[0],ids[-1],lrange[name])
    for tok,chunks in seq:
        if not chunks: info['without_dipl']+=1; continue
        if len(set(chunks))>1: info['spanning_tok_omitted']+=1; continue
        key=chunks[0]
        if root.get('id')=='F120' and key[0][:3] in ('055','056'):
            info['excluded_tokens_leaves55_56']+=1; continue
        for anno in tok.findall('tok_anno'):
            word=anno.get('utf','')
            if root.get('id')=='F120' and word.lower() in ('o','c\u0301'):
                info['excluded_two_fragment_types']+=1; continue
            length=numletters(word)
            if length: spans.setdefault(key,[]).append(length)
    info['layout_lines']=len(keys)
    info['empty_or_excluded_layout_lines']=sum(key not in spans for key in keys)
    return [Row(f'{part}:{surface}',n,None,tuple(spans[(part,surface,n)]))
            for part,surface,n in keys if (part,surface,n) in spans], {
                **dict(info), **{k:meta.get(k) for k in ('text','library-shelfmark','date','edition')}
            }

def htr(p, cod):
    rows=[]; info=Counter()
    with ZipFile(p) as z:
        assert z.comment == b'9838dd19ea3ed872412d7fd9d80bc232dfdcca9b'
        for n in sorted(z.namelist()):
            if f'/{cod}/final/' not in n or not n.endswith('.xml'): continue
            info['image_xml']+=1
            root=XML.fromstring(z.read(n)); page=root.find('.//{*}Page')
            surface=Path(n).stem
            for reg in page.findall('{*}TextRegion'):
                lines=reg.findall('{*}TextLine')
                if not lines: continue
                region=reg.get('id')
                info['text_regions']+=1
                inds=[]
                for j, ln in enumerate(lines):
                    tags=ln.findall('{*}TextEquiv')
                    index=re.search(r'readingOrder\s*\{\s*index\s*:\s*(\d+)',ln.get('custom',''))
                    if not index: info['xml_order_unindexed_lines']+=1
                    i=int(index.group(1)) if index else j
                    inds.append(i)
                    if len(tags)!=1: info['other_count_of_TextEquiv']+=1
                    words=tags[0].findtext('{*}Unicode','').split() if tags else ()
                    lens=tuple(x for x in map(numletters,words) if x>0)
                    if lens: rows.append(Row(f'{surface}:{region}',i,None,lens))
                    else: info['empty_lines']+=1
                assert len(set(inds))==len(inds), (surface,region,inds)
    rows.sort(key=lambda r:(r.surface,r.order))
    return rows,dict(info)

def subset(r, name):
    if not re.match(r"f[0-9]+[rv][0-9]*$",r.surface): return False
    f=int(re.match(r'f(\d+)',r.surface).group(1))
    d='Q13' if 75<=f<=84 else ('Q20' if 103<=f<=116 else 'rest')
    return name=='all' or d==name

def sample_stats(rows):
    values=[x for r in rows for x in r.lengths]
    mu=float(np.mean(values))
    v=float(np.var(values))
    return {
        'surfaces':len({r.surface for r in rows}), 'lines':len(rows),'tokens':len(values),
        'len_mean':mu,'len_variance':v,
    }

def orbit(mat):
    """Disjoint binary exchanges: one class per unordered (rowA,rowB) pair."""
    positions=defaultdict(list)
    for j,(a,b) in enumerate(mat.T):
        if a!=b: positions[tuple(sorted((int(a),int(b))))].append(j)
    out=[]
    for (a,b),js in sorted(positions.items()):
        k=int(sum(mat[0,j]==a for j in js))
        if 0<k<len(js): out.append((tuple(js),a,b,k))
    return out

def theoretical(mat,groups):
    mean=mat.astype(float)
    cls={}
    for q, (ind,a,b,k) in enumerate(groups):
        p=k/len(ind)
        cov=-p*(1-p)*(a-b)**2/(len(ind)-1)
        for j in ind:
            mean[0,j]=p*a+(1-p)*b
            mean[1,j]=(1-p)*a+p*b
            cls[j]=(q,cov)
    return mean,cls

def draw(mat,groups,rng):
    A=np.broadcast_to(mat[0],(NMC,mat.shape[1])).copy()
    B=np.broadcast_to(mat[1],(NMC,mat.shape[1])).copy()
    for js,a,b,k in groups:
        ids=np.array(js)
        A[:,ids]=b
        B[:,ids]=a
        positions=rng.random((NMC,len(ids))).argpartition(k-1,axis=1)[:,:k]
        rr=np.arange(NMC)[:,None]
        A[rr,ids[positions]]=a
        B[rr,ids[positions]]=b
    return A,B

def within(rows, geometry, threshold):
    sd=sample_stats(rows); m=sd['len_mean']; v=sd['len_variance']; rng=np.random.default_rng(SEED)
    by=defaultdict(list); d=Counter()
    for r in rows:
        n=len(r.lengths)
        if n<5: continue
        by[(r.surface,n,r.starts)].append(r)
        d['eligible_lines']+=1
        d['all_possible_edges']+=n-(3 if geometry=='body' else 1)
    allsim=np.zeros(NMC)
    obs,exact=0.,0.
    for ids in by.values():
        for r,s in zip(ids[::2],ids[1::2]):
            n=len(r.lengths)
            d['pairs']+=1
            nedge=n-(3 if geometry=='body' else 1)
            d['possible_edges_in_pairs']+=2*nedge
            mat=np.array([r.lengths,s.lengths])
            groups=orbit(mat)
            d['switchable_classes']+=len(groups)
            if not groups: continue
            means,cls=theoretical(mat,groups)
            edges=[j for j in range(1,n-2) if (j in cls or j+1 in cls)] if geometry=='body' else [
                j for j in range(n-1) if (j in cls or j+1 in cls)]
            if not edges: continue
            d['pairs_with_exposure']+=1
            d['exposed_edges']+=2*len(edges)
            ii=np.array(edges)
            diff=mat-m
            obs+=float((diff[:,ii]*diff[:,ii+1]).sum())
            ms=means-m
            exact+=float((ms[:,ii]*ms[:,ii+1]).sum())
            exact+=2*sum(cls[j][1] for j in edges if j in cls and j+1 in cls and cls[j][0]==cls[j+1][0])
            A,B=draw(mat,groups,rng)
            for x in (A-m,B-m):
                allsim+=(x[:,ii]*x[:,ii+1]).sum(axis=1)
    n=d['exposed_edges']; possible=d['all_possible_edges']
    ret={**sd,**dict(d),'switch_fraction_all_edges':(n/possible if possible else None)}
    if not n: return {**ret,'adequate_exposure':False}
    den=n*v
    sim=allsim/den
    O,E=obs/den,exact/den
    return {**ret,'adequate_exposure':n>=threshold,'I_obs':O,'I_null_exact':E,'excess':O-E,
            'mc_avg':float(np.mean(sim)),'mc_sd':float(np.std(sim)),
            'p_ge_mc':float((1+np.count_nonzero(sim>=O-1e-12))/(1+NMC))}

def cross(rows, target, threshold):
    sd=sample_stats(rows); m=sd['len_mean']; v=sd['len_variance']; rng=np.random.default_rng(SEED)
    by=defaultdict(list); d=Counter()
    for r,s in zip(rows, rows[1:]):
        if r.surface!=s.surface: continue
        d['adjacent_retained_same_surface_rows']+=1
        if r.order is None or s.order is None or s.order!=r.order+1: continue
        d['strict_ordinal_returns']+=1
        state='unknown' if s.starts is None else ('start' if s.starts else 'nonstart')
        if target!='all' and state!=target: continue
        d['eligible_returns']+=1
        if state=='nonstart' and r.ends:
            d['preceding_marked_end_in_nonstart']+=1
        by[r.surface,len(r.lengths),len(s.lengths),state].append((r.lengths[-1],s.lengths[0]))
    S=np.zeros(NMC)
    obs,ex=0.,0.
    for xs in by.values():
        d['strata']+=1
        if len(xs)<2:
            d['stratum_size1_returns']+=1; continue
        a,b=(np.array(xs).T-m)
        if len(set(a))<2 or len(set(b))<2:
            d['one_end_constant_returns']+=len(xs); continue
        d['active_strata']+=1
        d['exposed_returns']+=len(xs)
        obs+=float((a*b).sum())
        ex+=float(len(xs)*a.mean()*b.mean())
        ix=rng.random((NMC,len(xs))).argsort(axis=1)
        S+=(a[None,:]*b[ix]).sum(axis=1)
    n=d['exposed_returns']
    ret={**dict(d), 'adequate_exposure':n>=threshold}
    if not n: return ret
    den=n*v
    O,E=obs/den,ex/den
    sim=S/den
    return {**ret,'I_obs':O,'I_null_exact':E,'excess':O-E, 'mc_avg':float(np.mean(sim)),
         'mc_sd':float(np.std(sim)),
         'p_abs_mc':float((1+np.count_nonzero(np.abs(sim-E)>=abs(O-E)-1e-12))/(1+NMC))}

def exact_fixture():
    mat=np.array([[2,4,2,4,2,3,3],[4,2,2,2,4,1,3]])
    groups=orbit(mat)
    assert len(groups)==1 and len(groups[0][0])==4 and groups[0][3]==2
    states=[]
    for select in product(*(list(combinations(js,k)) for js,a,b,k in groups)):
        x=mat.copy()
        for subset,(js,a,b,k) in zip(select,groups):
            for j in js: x[0,j],x[1,j]=(a,b) if j in subset else (b,a)
        np.testing.assert_array_equal(np.sort(x,axis=0),np.sort(mat,axis=0))
        np.testing.assert_array_equal(np.sort(x,axis=1),np.sort(mat,axis=1))
        states.append(x)
    rng=np.random.default_rng(SEED)
    A,B=draw(mat,groups,rng)
    for x,y in zip(A,B):
        z=np.array([x,y])
        np.testing.assert_array_equal(np.sort(z,axis=0),np.sort(mat,axis=0))
        np.testing.assert_array_equal(np.sort(z,axis=1),np.sort(mat,axis=1))
    means,cls=theoretical(mat,groups)
    expect=float((means[:,:-1]*means[:,1:]).sum()+2*sum(
        cls[i][1] for i in cls if i+1 in cls and cls[i][0]==cls[i+1][0]))
    enumerated=float(np.mean([np.sum(x[:,:-1]*x[:,1:]) for x in states]))
    assert abs(expect-enumerated)<1e-9
    return {'formula_unnormalized_all_adjacent':expect,
            'enumerated_unnormalized_all_adjacent':enumerated,'states':len(states),
            'invariant_draws_verified':len(A)}

def synthetic(positive):
    rng=np.random.default_rng(248913 if positive else 248912)
    rows=[]
    for jj in range(20):
        for z in range(30):
            base=int(rng.integers(1,4))
            position=np.array([2,2,1,1,1,1,0,0])
            noise=(np.repeat(rng.integers(0,4,size=4),2) if positive else rng.integers(0,4,size=8))
            arr=base+position+noise
            rows.append(Row(f'{jj}',z,None,tuple(map(int,arr))))
    stat=within(rows,'body',100)
    return stat

def compact(result, out):
    cols=('dataset', 'block', 'scope', 'geometry', 'surfaces','lines','tokens','len_mean','len_variance',
        'eligible_lines','pairs','all_possible_edges','possible_edges_in_pairs','switchable_classes',
        'pairs_with_exposure','exposed_edges','switch_fraction_all_edges','adjacent_retained_same_surface_rows',
        'strict_ordinal_returns','eligible_returns','preceding_marked_end_in_nonstart','strata',
        'stratum_size1_returns','one_end_constant_returns','active_strata','exposed_returns',
        'I_obs','I_null_exact','excess','mc_avg','mc_sd','p_ge_mc','p_abs_mc','adequate_exposure')
    with out.open('w') as f:
        f.write('\t'.join(cols)+'\n')
        for rec in result['results']:
            f.write('\t'.join(str(rec.get(c,'')) for c in cols)+'\n')

def run():
    if len(sys.argv)!=7: raise SystemExit('check.py ZL3b-n.txt IT2a-n.txt F001.xml F120.xml pinned-htr.zip OUTPUT_DIR')
    z,i,f,g,h=[check_file(p,k) for p,k in zip(sys.argv[1:6],('zl','it','ref1','ref120','htr'))]
    report={'schema':1,'seed':SEED,'NMC':NMC,'numpy':np.__version__,'python':sys.version.split()[0],
            'calibration':{'small_exact':exact_fixture(),
                'row_and_position_plus_independent_noise':synthetic(False),
                'planted_neighbor_state':synthetic(True)},'parsers':{},'results':[]}
    datasets={}
    for w,p in [('ZL',z),('IT',i)]:
        for strict,collapse,tag in [(False,False,'r3'),(False,True,'collapse6'),(True,False,'certain')]:
            key=f'{w}_{tag}'
            datasets[key],report['parsers'][key]=vms(p,strict,collapse)
    datasets['F001'],report['parsers']['F001']=ref(f)
    datasets['F120'],report['parsers']['F120']=ref(g)
    for c in ('ONB_4135','ONB_4680'):
        datasets[c],report['parsers'][c]=htr(h,c)
    zlab=sample_stats(datasets['ZL_r3'])
    assert (zlab['surfaces'], zlab['lines'], zlab['tokens'])==(207,4130,35075),zlab
    for nam, rows in datasets.items():
        manuscript=nam.startswith(('ZL_','IT_'))
        for block in (('all','rest','Q13','Q20') if manuscript else ('all',)):
            sr=[r for r in rows if not manuscript or subset(r,block)]
            threshold=60 if block in ('Q13','Q20') else 100
            for loc in ('body','all'):
                report['results'].append({'dataset':nam,'block':block,'scope':'within','geometry':loc,
                    **within(sr,loc,threshold)})
            for q in (('all','start','nonstart') if manuscript else ('unknown',)):
                report['results'].append({'dataset':nam,'block':block,'scope':'cross','geometry':q,
                    **cross(sr,q,threshold)})
    dest=Path(sys.argv[6]); dest.mkdir(exist_ok=True)
    (dest/'RESULTS.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    compact(report,dest/'RESULTS.tsv')

if __name__=='__main__': run()
