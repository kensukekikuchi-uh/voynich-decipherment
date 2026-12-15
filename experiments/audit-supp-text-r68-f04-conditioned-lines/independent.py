"""Independent exact recomputation and declared audit sensitivities. Python stdlib + numpy.
python -B independent.py ZL3b-n.txt IT2a-n.txt F001.xml F120.xml HTR.zip frozen/RESULTS.json
Reads pinned input only, writes summarized JSON to stdout. No text tokens emitted.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import chain
from pathlib import Path
from zipfile import ZipFile
import hashlib, json, re, sys, unicodedata
from xml.etree import ElementTree as ET
import numpy as np

PINS = ('bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
        '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
        '0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9',
        '3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
        'aa49ea8bd247c0f423df99dcb8fa9407094ad2df39f6d45430556df11a86b1de')
LATIN = 'abcdefghijklmnopqrstuvwxyz'
DIGRAPHS = dict.fromkeys(['ckh','cfh','cph','cth','ch','sh'])
@dataclass(frozen=True)
class Row:
    surf: str
    ix: int
    fst: bool | None
    last: bool | None
    size: tuple
    drawing: tuple = ()

def size_word(word, collapsed):
    if not collapsed: return len(word)
    k=0
    count=0
    while k<len(word):
        count+=1
        k+=3 if word[k:k+3] in DIGRAPHS else 2 if word[k:k+2] in DIGRAPHS else 1
    return count

def ivt(p, mode):
    out=[]; notes=Counter()
    for line in p.read_text(encoding='utf-8').splitlines():
        if line.startswith('/') or line.endswith('/'):
            notes['wrapped_input']+=1
        a,remainder,b=line.partition('>')
        if not line.startswith('<') or not remainder or ',' not in a: continue
        lineid,mark=a[1:].split(',',1)
        if len(mark)<2 or mark[1]!='P' or '.' not in lineid: continue
        surf,ordno=lineid.rsplit('.',1)
        ordno=int(ordno) if ordno.isascii() and ordno.isdigit() else None
        body=b.strip()
        notes['P']+=1
        if surf=='fRos': notes['Ros_loci']+=1
        mark1='<%>' in body; mark2='<$>' in body
        if mark[0]=='@' and not mark1: notes['first_page_P_no_para_mark']+=1
        if mark1 and not body.startswith('<%>'): notes['start_not_first']+=1
        for special in ('<->','<~>',',','[','{','?','@'):
            if special in body: notes['rows_raw_'+special]+=1
        body=re.sub(r'<(?:!|@)[^>]*>|<%>|<\$>','',body).strip()
        if mode=='certain':
            candidates=body.split('.')
            if not all(s and all(c in LATIN for c in s) for s in candidates):
                notes['dropped']+=1
                continue
            chunks=candidates; diagram=[]
        else:
            body=body.replace('<->','|').replace('<~>','|')
            body=re.sub('<[^<>]*>','',body)
            # First alternative, with editorial inline marks stripped in source order.
            body=re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]',lambda m:m[1],body)
            body=re.sub(r'@([0-9]+);',lambda m:chr(0xE000+int(m[1])),body)
            chunks=[];diagram=[]
            for s in body.replace(',','.').split('|'):
                n0=len(chunks)
                for word in s.split('.'):
                    c=''.join(ch for ch in word if ch in LATIN+'?I' or 0xE000<=ord(ch)<=0xE3FF)
                    if c: chunks.append(c)
                if len(chunks)>n0: diagram.append(len(chunks)-1)
            diagram=diagram[:-1]
            if not chunks:
                notes['dropped']+=1;continue
        lens=tuple(size_word(w,mode=='collapse6') for w in chunks)
        if surf=='fRos': notes['Ros_words']+=len(lens)
        out.append(Row(surf,ordno,mark1,mark2,lens,tuple(diagram)))
    return out,dict(notes)

def letterlen(x):
    return sum(1 for c in unicodedata.normalize('NFC',x) if c.isalpha())

def historical_ref(p,diplomatic=False):
    root=ET.parse(p).getroot()
    physical=[]; ids_byline={}
    for event in root.find('layoutinfo'):
        if event.tag=='page': pg=event.get('id'); part=event.get('no')+event.get('side','')
        if event.tag=='column': ck=event.get('id'); ln=0
        if event.tag=='line':
            ln+=1
            then=event.get('range').split('..')
            k=(part,pg,ck,ln)
            physical.append(k)
            ids_byline[then[0]]=k
    maplens=defaultdict(list)
    omission=Counter()
    for tok in root.findall('.//token'):
        inlines=set()
        for d in tok.findall('tok_dipl'):
            k=ids_byline.get(d.get('id'),k)
            inlines.add(k)
        if len(inlines)!=1:
            omission['straddles' if inlines else 'nodipl']+=1
            continue
        if root.get('id')=='F120' and k[0][:3] in ('055','056'):
            omission['excluded_leaves']+=1
            continue
        words=[''.join(d.get('utf','') for d in tok.findall('tok_dipl'))] if diplomatic else [
            a.get('utf','') for a in tok.findall('tok_anno')]
        for w in words:
            if root.get('id')=='F120' and w.casefold() in ('o','c\u0301'):
                omission['excluded_fragments']+=1
                continue
            n=letterlen(w)
            if n: maplens[k].append(n)
    rows=[Row(':'.join(k[:3]),k[3],None,None,tuple(maplens[k])) for k in physical if maplens[k]]
    return rows,dict(omission)

def historical_htr(p, cod, no_explicit_marginalia=False):
    rows=[]; regions=Counter(); pg_count=0
    with ZipFile(p) as z:
        for n in sorted(z.namelist()):
            if '/'+cod+'/final/' not in n or not n.endswith('.xml'): continue
            pg_count+=1
            page=ET.fromstring(z.read(n)).find('{*}Page')
            for reg in page.findall('{*}TextRegion'):
                if reg.findall('{*}TextLine'):
                    txttype=re.search(r'structure\s*\{\s*type\s*:\s*([^;}]+)', reg.get('custom',''))
                    rt=txttype[1].strip() if txttype else '(untyped)'
                    regions[rt]+=1
                    if no_explicit_marginalia and rt=='marginalia': continue
                for ordinal,line in enumerate(reg.findall('{*}TextLine')):
                    match=re.search(r'index\s*:\s*(\d+)',line.get('custom',''))
                    lsize=tuple(filter(None,map(letterlen,line.findtext('{*}TextEquiv/{*}Unicode','').split())))
                    if lsize:
                        rows.append(Row(Path(n).stem+':'+reg.attrib['id'],int(match[1]) if match else ordinal,None,None,lsize))
    return sorted(rows,key=lambda r:(r.surf,r.ix)),{'page_xml':pg_count,'typed_regions':dict(regions)}

def block_select(rows, b):
    for r in rows:
        m=re.fullmatch('f([0-9]+)[vr][0-9]*',r.surf)
        if not m: continue
        k=int(m[1])
        block='Q13' if 75<=k<=84 else 'Q20' if 103<=k<=116 else 'rest'
        if b=='all' or b==block: yield r

def stats(rows):
    n,s,ss=0,0,0
    for x in chain.from_iterable(r.size for r in rows):
        n+=1;s+=x;ss+=x*x
    m=Q(s,n)
    return n,m,Q(ss,n)-m*m

def within(rows, loc, omit_fig=False, offset_pairing=0):
    _,mean,var=stats(rows)
    bins=defaultdict(list); tally=Counter()
    for row in rows:
        if len(row.size)>=5:
            bins[row.surf,len(row.size),row.fst].append(row)
    observed_mul,sim_mul,adjacent_sum=0,Q(),0
    start=1 if loc=='body' else 0
    for (_,n,_),rs in bins.items():
        valid=range(start,n-1-start)
        tally['eligible_lines']+=len(rs)
        tally['all_possible_edges']+=len(rs)*len(valid)
        for j in range(offset_pairing,len(rs)-1,2):
            r,s=rs[j:j+2]
            tally['pairs']+=1
            tally['possible_edges_in_pairs']+=2*len(valid)
            a,b=r.size,s.size
            types=[tuple(sorted(x)) for x in zip(a,b)]
            totals=Counter(types)
            tA=Counter(types[k] for k in range(n) if a[k]<b[k])
            switches={c for c,k in tA.items() if k<totals[c]}
            tally['switchable_classes']+=len(switches)
            if not switches: continue
            counted=[k for k in valid if (types[k] in switches or types[k+1] in switches)]
            if omit_fig:
                tally['omitted_figure_cross_pairs']+=sum(k in r.drawing or k in s.drawing for k in counted)
                counted=[k for k in counted if k not in r.drawing and k not in s.drawing]
            if not counted: continue
            tally['pairs_with_exposure']+=1
            tally['exposed_edges']+=2*len(counted)

            def means(q):
                pair=types[q]
                if pair not in switches: return a[q],b[q]
                lo,hi=pair
                k=tA[pair]; d=totals[pair]
                return Q(k*lo+(d-k)*hi,d),Q((d-k)*lo+k*hi,d)
            for k in counted:
                adjacent_sum+=a[k]+a[k+1]+b[k]+b[k+1]
                observed_mul+=a[k]*a[k+1]+b[k]*b[k+1]
                c=types[k]
                if c==types[k+1] and c in switches:
                    lo,hi=c
                    l=tA[c];h=totals[c]-l; d=l+h
                    same=Q(l*(l-1)+h*(h-1),d*(d-1))
                    sim_mul+=same*(lo*lo+hi*hi)+(1-same)*2*lo*hi
                else:
                    xa,xb=means(k)
                    ya,yb=means(k+1)
                    sim_mul+=xa*ya+xb*yb
    d=tally['exposed_edges']
    if d:
        center=-mean*adjacent_sum+d*mean*mean
        return {**tally,'I_obs':float((observed_mul+center)/(var*d)),
                'I_null_exact':float((sim_mul+center)/(var*d)),'excess':float((observed_mul-sim_mul)/(var*d))}
    return dict(tally)

def cross(rows,slice_, restrict=None, drop_ends=False, parity=None, draws=None):
    _,mean,var=stats(rows)
    bins=defaultdict(list); counts=Counter()
    for a,b in zip(rows,rows[1:]):
        if a.surf!=b.surf:continue
        counts['adjacent_retained_same_surface_rows']+=1
        if a.ix is None or b.ix is None or b.ix!=a.ix+1:continue
        counts['strict_ordinal_returns']+=1
        st='unknown' if b.fst is None else 'start' if b.fst else 'nonstart'
        if slice_!='all' and st!=slice_:continue
        if restrict is not None and (a.surf,a.ix) not in restrict:continue
        if parity is not None and a.ix%2!=parity:continue
        if drop_ends and a.last and not b.fst:continue
        counts['eligible_returns']+=1
        if st=='nonstart' and a.last:
            counts['preceding_marked_end_in_nonstart']+=1
        bins[a.surf,len(a.size),len(b.size),st].append((a.size[-1],b.size[0]))
    obs,exp,fixed=0,Q(),0
    rng=np.random.default_rng(682247)
    cloud=np.zeros(draws,dtype=np.int64) if draws else None
    for xs in bins.values():
        counts['strata']+=1
        n=len(xs)
        if n<2:
            counts['stratum_size1_returns']+=1
            continue
        a,b=zip(*xs)
        if min(len(set(a)),len(set(b)))<2:
            counts['one_end_constant_returns']+=n
            continue
        counts['active_strata']+=1
        counts['exposed_returns']+=n
        fixed+=sum(a)+sum(b)
        obs+=sum(x*y for x,y in xs)
        exp+=Q(sum(a)*sum(b),n)
        if draws:
            b=np.array(b);a=np.array(a)
            ix=rng.random((draws,n)).argsort(axis=1)
            cloud+=(a[None,:]*b[ix]).sum(axis=1)
    n=counts['exposed_returns']
    out=dict(counts)
    if n:
        center=-mean*fixed+n*mean**2
        out.update(I_obs=float((obs+center)/(var*n)),I_null_exact=float((exp+center)/(var*n)),excess=float((obs-exp)/(var*n)))
        if draws:
            hit=int(np.count_nonzero(np.abs(cloud-float(exp))>=abs(float(obs-exp))-1e-10))
            out.update(draws=draws,tails=hit,p_plus_one=(hit+1)/(draws+1))
    return out

def coords(rows):
    out={}
    for a,b in zip(rows,rows[1:]):
        if a.surf==b.surf and a.ix is not None and b.ix==a.ix+1:
            key=a.surf,a.ix
            assert key not in out, key
            out[key]=(len(a.size),len(b.size),a.fst,b.fst,a.last,a.size[-1],b.size[0])
    return out

def main(z,i,r1,r120,htr,orig):
    q=[Path(p) for p in (z,i,r1,r120,htr)]
    for p,h in zip(q,PINS): assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
    datasets={};notes={}
    for p,name in zip(q[:2],('ZL','IT')):
        for mode in ('r3','collapse6','certain'):
            ds=name+'_'+mode
            datasets[ds],notes[ds]=ivt(p,mode)
    for p,name in zip(q[2:4],('F001','F120')):
        datasets[name],notes[name]=historical_ref(p)
    for name in ('ONB_4135','ONB_4680'):
        datasets[name],notes[name]=historical_htr(q[4],name)
    baseline=json.loads(Path(orig).read_text())['results']; check=Counter()
    for t in baseline:
        ds,b,loc,side=[t[k] for k in ('dataset','block','scope','geometry')]
        rows=datasets[ds]
        if ds.startswith(('ZL_','IT_')): rows=list(block_select(rows,b))
        v=within(rows,side) if loc=='within' else cross(rows,side)
        for k,x in v.items():
            y=t.get(k,0)
            assert abs(x-y)<1e-11,(ds,b,loc,side,k,x,y)
        for k,x in t.items():
            if k in ('eligible_lines','all_possible_edges','pairs','possible_edges_in_pairs','switchable_classes',
                     'pairs_with_exposure','exposed_edges','adjacent_retained_same_surface_rows','strict_ordinal_returns',
                     'eligible_returns','preceding_marked_end_in_nonstart','strata','stratum_size1_returns',
                     'one_end_constant_returns','active_strata','exposed_returns'):
                assert x==v.get(k,0),(ds,b,loc,side,k,x,v.get(k,0))
        if loc=='within':
            assert t['lines']==len(rows) and t['surfaces']==len(set(r.surf for r in rows)) and t['tokens']==sum(len(r.size) for r in rows), (ds,b)
        check[loc]+=1

    zz=list(block_select(datasets['ZL_r3'],'all')); ii=list(block_select(datasets['IT_r3'],'all'))
    A,B=map(coords,(zz,ii))
    cc=set(A)&set(B); same={k for k in cc if A[k][:4]==B[k][:4]}
    def take(r): return {k:r[k] for k in ('pairs','omitted_figure_cross_pairs','eligible_returns','all_possible_edges',
                    'exposed_edges','exposed_returns','I_obs','I_null_exact','excess','draws','tails','p_plus_one') if k in r}
    extra={}
    for ds,rows in zip(('ZL','IT'),(zz,ii)):
        extra[ds]={'within_skip_both_drawings':take(within(rows,'body',omit_fig=True)),
                   'within_offset_one_pairing':take(within(rows,'body',offset_pairing=1)),
                   'cross_rerun19999':take(cross(rows,'all',draws=19999)),
                   'cross_nonstart_remove_preceding_end':take(cross(rows,'nonstart',drop_ends=True,draws=19999)),
                   'cross_exact_same_size_start_candidates':take(cross(rows,'all',restrict=same,draws=19999)),
                   'cross_disjoint_even':take(cross(rows,'all',parity=0,draws=19999)),
                   'cross_disjoint_odd':take(cross(rows,'all',parity=1,draws=19999)),
                   'cross_Q13_pt':take(cross(list(block_select(rows,'Q13')),'all')),
                   'cross_Q20_pt':take(cross(list(block_select(rows,'Q20')),'all'))}
    extra_hist={}
    for p,name in zip(q[2:4],('F001','F120')):
        rows=historical_ref(p,diplomatic=True)[0]
        extra_hist[name]={'extraction':'tok_dipl UTF pieces recombined per in-line token (a separate spelling/unit rule)',
                          'lines':len(rows),'tokens':sum(len(r.size) for r in rows),'within':take(within(rows,'body'))}
    for name in ('ONB_4135','ONB_4680'):
        rows=historical_htr(q[4],name,no_explicit_marginalia=True)[0]
        extra_hist[name]={'extraction':'explicit marginalia regions removed (untyped regions kept)',
                          'lines':len(rows),'tokens':sum(len(r.size) for r in rows),'within':take(within(rows,'body'))}
    study=[Row('demo',0,False,False,(3,3,3,3,8,8,8,8)),
           Row('demo',1,False,False,(8,8,8,8,3,3,3,3))]
    result={'exact_agreement_rows':dict(check),'parser_metadata':notes,
            'strict_ordinal_coordinates':{'ZL':len(A),'IT':len(B),'both':len(cc),'equal_line_sizes_and_start_flags_on_both':len(same),
                'both_equal_start_flags_on_both_lines':sum(A[k][2:4]==B[k][2:4] for k in cc),
                'both_equal_incoming_start_only':sum(A[k][3]==B[k][3] for k in cc),
                'strict_same_matched_also_same_endpoint_sizes':sum(A[k][5:]==B[k][5:] for k in same)},
            'audit_sensitivity_not_part_of_prior_lock':extra,
            'historical_extraction_sensitivity_also_post_lock':extra_hist,
            'illustrative_not_fit_latent_two_zones_opposite_rows':within(study,'body')}
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=='__main__': main(*sys.argv[1:])
