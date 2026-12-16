#!/usr/bin/env python3
"""R54 non-author source reconstruction and alternate window audit."""
import argparse,ast,csv,itertools,json,math,random,re,string
from collections import Counter,defaultdict
from decimal import Decimal,localcontext,ROUND_FLOOR
from functools import lru_cache
from hashlib import sha1,sha256
from pathlib import Path

ACCEPTED=set(string.ascii_letters)
LIT=set(string.ascii_lowercase)
COMMIT='7489d4fdc2371fa391b2ccb527a7bde9d1445d9c'
FROZEN='5bed402220c381e99da47666ee5a1f98e573a99da4c8765ce8fba36a4d949c8c'
source_file={
 169:'54attack169_visual_twin_plants_herbal_to_pharma',
 115:'54attack115_pharmaceutical_register_row_decomposition'}
F99={'TWIN-12-published':tuple(range(41,51)), 'third-prose':tuple(range(41,45)),
     'fourth-reg':tuple(range(45,53)), 'fourth-prose':tuple(range(47,53)), 'absent-end':(51,52)}
class Corpus:
    def __init__(self,path):
        self.path=path
        self.rows=defaultdict(dict)
        self.page={}
        self.notes={}
        last=None
        for line_no,line in enumerate(path.read_text('utf-8-sig').splitlines(),1):
            if line.startswith('# Same '):
                if re.match('# Same (plant|root) as ',line):
                    self.notes[last]=(line_no,line[2:])
                continue
            if not line.startswith('<'):continue
            mark,_,raw=line[1:].partition('>')
            if '.' not in mark:
                if re.fullmatch(r'f\d+[rv]\d*',mark):
                    last=mark
                    data={}
                    for part in raw.split():
                        if re.match(r'^\$[A-Z]=[A-Za-z0-9]+',part):
                            data[part[1]]=re.match(r'^\$[A-Z]=([A-Za-z0-9]+)',part).group(1)
                    self.page[last]=data
                continue
            if last is None or not raw.strip():continue
            panel,_,detail=mark.partition('.')
            no,_,loc=detail.partition(',')
            if not detail or not loc: continue
            self.rows[panel][int(no) if no.isdecimal() else no]=(loc,raw.strip(),line_no)

def strip_marks(raw,mode='orig'):
    # Public parser treats explicit drawing <-> as a separator only; stricter diagnostic leaves both.
    z=re.sub(r'<![^>]*>','',raw)
    if mode=='orig':
        return z.replace('<%>','').replace('<$>','').replace('<->','.')
    return re.sub(r'<[^>]*>',lambda m: '.' if m[0] in ('<->','<~>') else '',z)

@lru_cache(maxsize=None)
def tokens(raw,mode='orig',comma=True):
    z=strip_marks(raw,mode)
    if not comma:z=z.replace(',','')
    ws=re.split(r'[.,\s]+',z)
    if mode=='orig':
        def remove(w):
            z=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',w)
            z=re.sub(r'@\d+;','',z)
            return ''.join(c.lower() for c in z if c in ACCEPTED)
        return tuple(y for w in ws if (y:=remove(w)))
    return tuple(w for w in ws if w and set(w)<=LIT)

@lru_cache(maxsize=None)
def st(w):
    for a,b in (('ch','C'),('sh','S'),('ckh','K'),('cth','T'),('cph','P'),('cfh','F')):
        w=w.replace(a,b)
    c=[]
    for a in w:
        if c and c[-1]==a and a in 'ie':continue
        c.append(a)
    z=''.join(c)
    prefixes=['qo','o','y','d','s']
    pred=next((p for p in prefixes if z.startswith(p) and len(z)-len(p)>=2),'')
    z=z[len(pred):]
    endings=['aiin','ain','iin','in','edy','ody','ey','dy','ol','or','al','ar','am','y','m','s']
    e=next((p for p in endings if z.endswith(p) and len(z)-len(p)>=2),'')
    if e:z=z[:-len(e)]
    for a,b in (('C','ch'),('S','sh'),('K','kh'),('T','th'),('P','ph'),('F','fh')):
        z=z.replace(a,b)
    return z

def pool(corp,key,ids=None,kind=None,mode='orig',split=True):
    return [w for n,(label,raw,row) in corp.rows[key].items()
            if (ids is None or n in ids) and (kind is None or kind in label)
            for w in tokens(raw,mode,split)]

def get_base(corp,mode='orig',split=True):
    w={f:pool(corp,f,mode=mode,split=split) for f in corp.rows}
    return {f:v for f,v in w.items() if v}

def roots(w):
    return {st(x) for x in w if len(st(x))>=2}

def given_pairs(p):
    tree=ast.parse(p.read_text('utf-8'),filename=str(p),mode='exec')
    a=next(n.value for n in tree.body if isinstance(n,ast.Assign) and
                        any(isinstance(t,ast.Name) and t.id=='VISUAL_TWIN_PAIRS' for t in n.targets))
    return ast.literal_eval(a)

def known_sources(frozen,root,auth,data,photo,tsv):
    pin=json.loads((frozen/'SOURCES.json').read_text())
    meta=json.loads((data/'m47head.json').read_text())
    tree=json.loads((data/'m47tree.json').read_text())
    man=json.loads((root/'calendar/yale-manifest.json').read_text())
    by_name={t['path']:t['sha'] for t in tree['tree']}
    by_image={a['id'].split('/')[-1]:a for a in man['items']}
    from PIL import Image
    res=[]
    for k,v in pin.items():
        base,_,rel=k.partition(':')
        fil=dict(C=auth,D=data,R=root,P=photo)[base]/rel
        z=fil.read_bytes()
        h=sha256(z).hexdigest()
        assert h==v['sha256'],k
        kind='response'
        if 'git_blob' in v:
            name=v['url'].split(COMMIT+'/')[1]
            own=sha1(f'blob {len(z)}\0'.encode()+z).hexdigest()
            assert by_name[name]==v['git_blob']==own,k
            kind='fixed-commit git blob'
        elif 'pixels' in v:
            ref=v['object_viewer'].split('=')[-1]
            a=by_image[ref]
            ix=Image.open(fil).size
            assert list(ix)==v['pixels'] and a['label']['none']==v['label']
            assert a['items'][0]['items'][0]['body']['id'].split('/full/',1)[0]==v['url'].split('/full/',1)[0]
            if ref=='1006245':
                assert ix==(555,718) and (a['width'],a['height'])!=ix
                kind='manifest image + preview'
            else:
                assert (a['width'],a['height'])==ix
                kind='manifest image + full resolution'
        res.append((k,h,kind,v['url']))
    assert meta['sha']==tree['sha']==COMMIT
    assert meta['commit']['author']==dict(name='d2kx',email=meta['commit']['author']['email'],date='2026-10-14T02:17:42Z')
    assert len(res)==22
    write(tsv,'key sha256 kind source',res)

def qa_prose(corp,spec):
    # Read explicit public ranges, then reconstruct masks via separately marked paragraphs.
    unique={}
    for x in spec['registers']:
        f=x['folio']
        a,b=map(int,re.findall(r'\d+',x['line_span']))
        ix=set(range(a,b+1))
        assert all(corp.rows[f][i][0][1]=='P' for i in ix)
        for k in ('paired_lc_jar_labels','paired_lf_plant_labels'):
            for s in x[k]:
                ff,i,tag=re.fullmatch(r'(f[^.]+)\.(\d+),([^>]+)',s['loc']).groups()
                assert f==ff and corp.rows[f][int(i)][0]==tag
                ix.add(int(i))
        unique[x['register_id']]=(f,tuple(sorted(ix)))
    separated={}
    for f,v in corp.rows.items():
        if corp.page.get(f,{}).get('I')!='P':continue
        parts=[]; pending=[]
        for i,(tag,raw,source) in v.items():
            if not tokens(raw):continue
            if tag[1]=='L':
                pending.append(i)
            elif tag[1]=='P':
                if not parts or '<%>' in raw:
                    parts.append(pending);pending=[]
                parts[-1].append(i)
            else: raise AssertionError((f,i,tag))
        assert parts
        parts[-1]+=pending
        for r,m in enumerate(parts,1):
            separated[f+'.Reg'+str(r)]=(f,tuple(sorted(m)))
    assert len(unique)==44 and unique==separated
    return unique

def rare_df(w,df):
    return sorted(df[x] for x in w if 0<df[x]<=45)

def score(ds,N):
    return math.fsum(math.log(N/d)**2 for d in ds)

def public_checks(corp,cases,dataset,fols,df,out):
    n=len(fols); sparse=[]; published=[]
    loop=list(itertools.zip_longest(cases,dataset['twin_pairs']))
    assert len(loop)==12 and all(a and b for a,b in loop)
    for q,ans in loop:
        assert all(ans[k]==v for k,v in q.items())
        h,g=q['herbal_folio'],q['pharma_folio']; ns=tuple(map(int,q['pharma_register_lines']))
        lt,rt,r=fols[h],fols[g],pool(corp,g,ns)
        share=set(lt)&set(r);share_full=sorted(set(lt)&set(rt))
        st_r=sorted(roots(lt)&roots(r)); st_folio=roots(lt)&roots(rt)
        bridge=[]
        for k in st_r[:10]:
            a=sorted(x for x in set(lt) if st(x)==k)[:4]
            b=sorted(x for x in set(r) if st(x)==k)[:4]
            bridge.append(dict(stem=k,herbal_words=a,pharma_reg_words=b))
        def prefix(x,y):return round(100*sum(w.startswith(y) for w in x)/len(x),2)
        d={
          'herbal_word_count':len(lt),'pharma_folio_word_count':len(rt),'pharma_register_word_count':len(r),
          'pharma_register_labels':pool(corp,g,ns,'L'),
          'exact_folio_shared_words':share_full,'exact_register_shared_words':sorted(share),
          'stem_folio_shared_count':len(st_folio),'stem_register_shared_count':len(st_r),'stem_register_shared':st_r,
          'concrete_stem_bridges':bridge,
          'herbal_qo_rate':prefix(lt,'qo'),'pharma_reg_qo_rate':prefix(r,'qo'),'herbal_o_rate':prefix(lt,'o'),'pharma_reg_o_rate':prefix(r,'o'),
          'rare_diagnostic_register_words':[dict(word=w,manuscript_folio_df=df[w]) for w in sorted(sorted(share),key=df.__getitem__) if df[w]<=45]}
        assert len(d)==15 and (q|d)==ans,(q['pair_id'],[k for k in d if d[k]!=ans[k]])
        y={}
        for typ in ('Lf','Lc','P'):
            o=set(pool(corp,g,ns,typ))&share
            y[typ]=len(o)
        published.append((q['pair_id'],h,g,''.join([corp.page[h]['I'],corp.page[g]['I']]),len(ns),
                          ';'.join(str(i) for i in ns if not pool(corp,g,(i,))),len(r),len(share),len(st_r),
                          len(d['rare_diagnostic_register_words']),round(score(rare_df(share,df),n),9),
                          y['P'],y['Lf'],y['Lc'],','.join(sorted(share))))
        sparse.append(d)
    cs=[f for f in fols if re.fullmatch(r'f([1-9]|[1-5][0-9]|6[0-6])[rv]',f)]
    assert len(cs)==118
    hist=Counter(corp.page[f]['I'] for f in cs)
    bench=[]
    lefts=[]
    for q in cases:
        h=q['herbal_folio'];g=q['pharma_folio'];idx=list(map(int,q['pharma_register_lines']))
        x=set(pool(corp,g,idx))
        bench.append([score(rare_df(set(fols[i])&x,df),n) for i in cs])
        lefts.append(score(rare_df(set(fols[h])&x,df),n))
    obs=math.fsum(lefts)
    # Maintain the public sequence of draws with replacement; numbers on identical slots still separately drawn.
    gen=random.Random(169)
    sims=[sum(gen.choice(reg) for reg in bench) for _ in range(1000)]
    avg=math.fsum(sims)/len(sims); sd=math.sqrt(math.fsum((v-avg)**2 for v in sims)/len(sims))
    total=lambda k:sum(t[k] for t in sparse)
    exact_f=lambda k:sum(map(lambda t:len(t[k]),sparse))
    mz=total('herbal_qo_rate')/12;mp=total('pharma_reg_qo_rate')/12
    fields=dict(total_visual_twin_pairs=12,
      folio_level_exact_word_pair_hit_rate_pct=100*sum(bool(t['exact_folio_shared_words']) for t in sparse)/12,
      register_level_exact_word_pair_hit_rate_pct=100*sum(bool(t['exact_register_shared_words']) for t in sparse)/12,
      register_level_stem_pair_hit_rate_pct=100*sum(bool(t['stem_register_shared']) for t in sparse)/12,
      total_exact_folio_shared_word_instances=exact_f('exact_folio_shared_words'),
      total_stem_folio_shared_instances=total('stem_folio_shared_count'),
      observed_register_shared_stems=total('stem_register_shared_count'),
      observed_rare_word_idf_score=round(obs,2),null_rare_word_idf_mean=round(avg,2),null_rare_word_idf_sd=round(sd,2),
      rare_word_specificity_z_score=round((obs-avg)/sd,2),mean_herbal_qo_active_verb_rate_pct=round(mz,2),
      mean_pharma_register_qo_active_verb_rate_pct=round(mp,2),pharma_vs_herbal_qo_verb_surge_ratio=round(mp/mz,2))
    assert len(fields)==14 and fields==dataset['summary']
    write(out/'public-overlap.tsv','id left right image_types n_loci missing n_tokens n_shared n_stems n_rare idf shared_P shared_Lf shared_Lc shared',published)
    write(out/'public-baseline.tsv','comparisons repetitions source_panels source_type_H source_type_T source_type_S source_type_C observed mean sd z n_at_least published_field_count summary_count',
          [('with-replacement',1000,len(cs),*[hist[k] for k in ('H','T','S','C')],obs,avg,sd,(obs-avg)/sd,sum(x+1e-9>=obs for x in sims),180,14)])
    assert sum(len(set(t['exact_register_shared_words'])) for t in sparse)==75
    assert len(set(x for t in sparse for x in t['exact_register_shared_words']))==44

def matrix(corp,left,right,fols,df,mode='orig',split=True):
    L=[set(fols[h]) for h in left]
    R=[set(pool(corp,p,ns,mode=mode,split=split)) for p,ns in right]
    a=[roots(x) for x in L];b=[roots(x) for x in R]
    return [[[len(h&r),len(g&s),len(h&set(fols[p])),rare_df(h&r,df)] for r,s,(p,_) in zip(R,b,right)]
             for h,g in zip(L,a)]

def diagram_audit(corp,public,stolfi,out):
    # Meet the source on its own glyph identities and layout versions. No semantic subject classification.
    text=stolfi.read_text('utf-8')
    subjects=defaultdict(list)
    cur='?'
    for line in text.splitlines():
        m=re.search(r'<a name="s([^"]+)"><h2>([^<]+)',line)
        if m:cur=m[2]
        m=re.findall(r'<a href="images/([^"]+\.jpg)">\s*<img',line)
        if len(m)==2:subjects[m[0][:-4]].append((m[1][:-4],cur))
    outrows=[]
    for slot in public:
        f=slot['herbal_folio']; n,comment=corp.notes[f]
        proposed=subjects.get(f,[])
        original=slot['pharma_locus']
        role='within-register-only'
        if f=='f39r':role='H->H partner, not P'
        if f=='f48v':role='catalogue panel mismatch RZ f89v2 row1 #54; f89v1 has only 3'
        if f=='f48r':role='RZ f89v2 row3 #61; historical f89v3 name'
        if f=='f23r':role='RZ fragment 213 = row3 second; 212 first for f18v'
        if f=='f19r':role='RZ row2 second #240; Stolfi file ends 2:3, not presumed same figure'
        if f=='f96v':role='RZ #94 = fifth visual row, fourth prose register'
        outrows.append((slot['pair_id'],f,original,slot['authority'],n,int('?' in comment),comment,
                        ';'.join(u[0]for u in proposed),';'.join(u[1]for u in proposed),role))
    for f in ('f90v1','f3v'):
        n,comment=corp.notes[f]; a=subjects.get(f,[])
        outrows.append(('unenrolled',f,'-', '-',n,int('?' in comment),comment,';'.join(i[0] for i in a),
                        ';'.join(i[1]for i in a),'same-root and uncertain note not author-designated cases'))
    assert len(corp.notes)==14 and sum(int(x[5]) for x in outrows if x[0]!='unenrolled')==9
    write(out,'pair left publication_target publication_authority ZL_comment_line query ZL_comment Stolfi_filename Stolfi_scope geometry_scope',outrows)

def local_checks(corp,reference_df,photos,root,frozen):
    ww=['chckhy','ckhey','cheom','checkhey','daiin','sar']
    ret={}; local=[]; oc=[]; altfull=[]
    for v,q in corp.items():
        ret[v]={}
        for mode,split in itertools.product(('orig','literal'),(True,False)):
            text=get_base(q,mode,split)
            ds={w:sum(w in bag for bag in text.values()) for w in ww}
            for w in ww:
                kind=Counter()
                for f,r in q.rows.items():
                    if f not in text:continue
                    for i,(tag,b,p) in r.items():
                        if w in tokens(b,mode,split):
                            kind[tag[1]]+=tokens(b,mode,split).count(w)
                oc.append((v,mode,int(split),len(text),w,ds[w],sum(kind.values()),kind['L'],kind['P'],reference_df[w]))
                if w=='chckhy' and mode=='orig' and split and v=='ZL':
                    assert len(text)==227 and ds[w]==77 and sum(kind.values())==140 and kind['L']==0
            L=set(pool(q,'f96v',mode=mode,split=split))
            for scope,ns in F99.items():
                Y=set(pool(q,'f99r',ns,mode=mode,split=split));common=sorted(L&Y)
                d=[w for w in common if 0<reference_df[w]<=45]
                c=[w for w in common if reference_df[w]==0]
                local.append((v,mode,int(split),scope,len(ns),len(Y),len(common),len(d),
                              ','.join(common),','.join(w+':'+str(reference_df[w]) for w in d),
                              score(rare_df(common,reference_df),227),','.join(c)))
                if mode=='orig' and scope in ('TWIN-12-published','third-prose','fourth-reg'):
                    mapping={'TWIN-12-published':'169','third-prose':'prior','fourth-reg':'fourth'}
                    ed={'ZL':'ZL3b-n.txt','IT':'IT2a-n.txt','RF':'RF1b-er.txt'}[v]
                    t=photos['local'][ed]['comma_split' if split else 'comma_join'][mapping[scope]]
                    assert t==dict(shared=common,rare_in_169_ZL=d,unknown_in_ZL=c)
        for f,locs in [('f32v',[3]),('f102r2',[1,6]),('f96v',[2]),('f99r',list(range(41,53)))]:
            for i in locs:
                k=q.rows[f].get(i)
                if not k:
                    altfull.append((v,f,i,'absent','',''))
                    continue
                t,b,_=k
                w=tokens(b)
                tags=[f'{x}:{j+1}' for j,x in enumerate(w) if x in ww]
                altfull.append((v,f,i,t,'/'.join(tags),','.join(re.findall(r'[.,]|<[%$~-]>',b))))
    # Exact replay of the original numerical-locus, no token sanitization sensitivity.
    q=corp['ZL']; counts=[]
    for comma in (True,False):
        forms=[(f,i) for f,r in q.rows.items() for i,(k,b,_) in r.items() if isinstance(i,int)
               and re.fullmatch(r'f\d+[rv]\d*',f)
               for x in re.split(r'[.,\s]+' if comma else r'[.\s]+', strip_marks(b))
               if x=='chckhy']
        count=(len(forms),len({f for f,i in forms}))
        old=photos['special']['unclean_split' if comma else 'unclean_unsplit']
        assert count==(old['count'],old['panels'])
        counts.append(('fixed_original_numeric_only',int(comma),*count))
    write(root/'strict-original-word.tsv','mode split count panels',counts)
    write(root/'word-df.tsv','version normalization split n_panels word df n_occurs label_occurs prose_occurs R54_reference_ZL_df',oc)
    write(root/'f99r-sensitivity.tsv','version normalization split scope printed_loci types_in_window n_shared n_rare shared rare_and_ZLpaneldf idf_ZL_threshold unknown_ZL',local)
    write(root/'source-sites.tsv','version panel locus role marked_target_word_positions visible_format_separators',altfull)

def recover(corp,public,folios,df,orig,cgroups,out):
    slots=[(x['pharma_folio'],tuple(map(int,x['pharma_register_lines']))) for x in public]
    L=[x['herbal_folio'] for x in public]
    classes=[corp.page[x]['L'] for x in L]
    old=matrix(corp,L,slots,folios,df)
    eq=[slots.index(w) for w in slots]
    expected=dict(N=len(folios),matrix=old,equiv=eq,classes=classes,omit=6)
    assert expected==orig
    print('Independent matrix 144/144+metadata; min shared',min(c[0]for row in old for c in row),min(c[1]for row in old for c in row))
    masks=[]
    for x,(f,t) in zip(public,slots):
        k=re.search(r'\[(\d+),',x['pharma_locus'])
        if not k: masks.append(None);continue
        g=f+'.Reg'+k[1]; pf,ii=cgroups[g]
        assert pf==f
        masks.append((f,ii))
    p=[i for i in range(12) if i!=6]
    m_original=[z for z in slots]
    m_115=[masks[i] if i!=6 else slots[i] for i in range(12)]
    # A single predeclared textual window change; not an invented plant match.
    a=m_original.copy(); a[9]=cgroups['f89v2.Reg1']
    b=m_115.copy(); b[9]=cgroups['f89v2.Reg1']
    cfg=[
        ('original12',m_original,list(range(12)),False),
        ('originalP11',m_original,p,False),('originalP11_class',m_original,p,True),
        ('R115P11',m_115,p,False),('R115P11_class',m_115,p,True),
        ('panel_10_alone_P11',a,p,False),('panel_10_alone_P11_class',a,p,True),
        ('both_R115_and_panel10_P11',b,p,False),('both_R115_and_panel10_P11_class',b,p,True)]
    scenarios=[];outsets=[]
    for name,x,ids,res in cfg:
        y=matrix(corp,L,x,folios,df)
        # Index originals by same known panel and line list in EACH calibration universe.
        e=[x.index(w) for w in x]
        d=dict(name=name,ids=ids,restricted=res,matrix=y,equiv=e,classes=classes,
               window=[(f,t) for f,t in x])
        scenarios.append(d)
        for i in ids:
            h=L[i];g,t=x[i]
            ns=set(pool(corp,g,t))
            ww=sorted(set(folios[h])&ns)
            lab=set(pool(corp,g,t,'Lf'))&set(ww)
            sections={kind:len({j for j in ids if y[i][j][kind] > 0}) for kind in (0,1)}
            outsets.append((name,public[i]['pair_id'],h,g,','.join(str(t) for t in t),len(ns),
                            y[i][i][0],y[i][i][1],score(y[i][i][3],len(folios)),sections[0],sections[1],
                            ','.join(ww),','.join(f'{w}:{df[w]}' for w in ww if df[w]<=45),','.join(sorted(lab))))
    with (out/'matrix-variants.json').open('w') as f:json.dump(dict(N=len(folios),scenarios=scenarios),f,separators=(',',':'))
    write(out/'window-comparisons.tsv',
          'variant slot left right loci distinct_tokens shared_words shared_stems rare_idf n_positive_other_words n_positive_other_stems words rare_ZL_df shared_Lf',
          outsets)

def holdout(corp,groups,folios,df,frozen,out):
    rr=json.loads((frozen/'rows115.json').read_text())
    assert {k:[v[0],list(v[1])] for k,v in groups.items()}==rr['masks']
    hh=[]
    for h,loc,pred in [('f90v1','f100r.Reg1',rr['holdout'][0]),('f3v','f100v.Reg1',rr['holdout'][1]),('f90v2','f100r.Reg1',rr['same_leaf_exposed'])]:
        s=set(folios[h]);rs={}
        for k,(f,ix) in groups.items():
            w=set(pool(corp,f,ix))&s
            rare=rare_df(w,df)
            a=(len(w),score(rare,len(folios)),w,rare,len(set(pool(corp,f,ix,'Lf'))&w))
            rs[k]=a
            assert a[0]==pred['scores'][k]['exact'] and rare==pred['scores'][k]['df']
        v=rs[loc]
        for j,name in ((0,'exact'),(1,'idf')):
            lo=1+sum(w[j]>v[j] for w in rs.values())
            hi=sum(w[j]>=v[j] for w in rs.values())
            assert (lo,hi)==(pred['rank'][name]['first'],pred['rank'][name]['last'])
            hh.append((h,loc,len(rs),name,v[j],lo,hi,v[-1]))
    write(out,'left right n_places measure score min_rank max_rank plant_label_share',hh)

def add_literal_variant(corp,sc,fols,df,pub,out):
    # Stricter evidence uses no spelling normalization; do not silently redefine official numerator.
    z=get_base(corp,'literal',False)
    q=[(p['pharma_folio'],tuple(map(int,p['pharma_register_lines']))) for p in pub]
    x=[w['herbal_folio'] for w in pub]
    data=[]
    for mode,split in itertools.product(('orig','literal'),(True,False)):
        if mode=='literal' and not split:v=z
        else:v=get_base(corp,mode,split)
        d=Counter(w for f,b in v.items() for w in set(b))
        for name,lefts,rs in [('original12',x,q),('originalP11',x[:6]+x[7:],q[:6]+q[7:])]:
            m=matrix(corp,lefts,rs,v,d,mode,split)
            k=len(m)
            data.append((mode,int(split),name,len(v),sum(bool(row[j][0]) for i,row in enumerate(m)for j in range(k)),
                         sum(bool(row[j][1]) for i,row in enumerate(m)for j in range(k)),k*k,
                         sum(len(row[i][3]) for i,row in enumerate(m)),score([d for i,row in enumerate(m)for d in row[i][3]],len(v))))
    write(out,'normalization split scope n_panels positive_terms positive_stems n_cells n_diagonal_rare rare_score_by_edition_mode',data)

def write(path,header,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(header.split());w.writerows(rows)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('repo',type=Path);p.add_argument('author',type=Path);p.add_argument('data',type=Path)
    p.add_argument('photos',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=True)
    frozen=a.repo/'round54-visual-twins'
    assert sha256((frozen/'SHA256SUMS').read_bytes()).hexdigest()==FROZEN
    known_sources(frozen,a.repo,a.author,a.data,a.photos,out/'provenance.tsv')
    channels={'ZL':a.repo/'ZL3b-n.txt','IT':a.repo/'calendar/IT2a-n.txt','RF':a.repo/'calendar/RF1b-er.txt'}
    ch={v:Corpus(f) for v,f in channels.items()}
    z=ch['ZL']
    fols=get_base(z)
    df=Counter(w for f,v in fols.items() for w in set(v))
    assert len(fols)==227 and sum(map(len,fols.values()))==38977 and len(df)==8168
    ata=lambda k:json.loads((a.author/(source_file[k]+'.json')).read_text())
    public=given_pairs(a.author/(source_file[169]+'.py'))
    public_checks(z,public,ata(169),fols,df,out)
    groups=qa_prose(z,ata(115))
    recover(z,public,fols,df,json.loads((frozen/'neutral.json').read_text()),groups,out)
    local_checks(ch,df,json.loads((frozen/'sensitivity.json').read_text()),out,frozen)
    diagram_audit(z,public,a.author/'54stolfi.html',out/'annotated-origins.tsv')
    holdout(z,groups,fols,df,frozen,out/'holdout.tsv')
    add_literal_variant(z,None,fols,df,public,out/'literal-saturation.tsv')

if __name__=='__main__':
    main()
