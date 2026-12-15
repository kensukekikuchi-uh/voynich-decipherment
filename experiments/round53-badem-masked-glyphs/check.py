#!/usr/bin/env python3
"""Compare literal published input, IVTFF and old variants. No automatic semantic completion."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from lxml import html
import csv
import json
import re
import sys

root=Path(sys.argv[1])
p=Path(__file__).resolve().parent
with (p/'sources.tsv').open() as f:
    for r in csv.DictReader(f,delimiter='\t'):
        if r['sha256'] and (r['required']=='yes' or (root/r['file']).exists()):
            if sha256((root/r['file']).read_bytes()).hexdigest()!=r['sha256']:
                raise ValueError((r['file'],r['sha256']))

def norm(s):
    return ' '.join(s.split())

d=html.fromstring((root/'badem-v3.html').read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
doc=d.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," plain ") and contains(.,"Original EVA Transcription")]')
assert len(doc)==1
s=norm(doc[0].text_content())
assert 'Version: 3' in s and 'November 6, 2026' in s
orig=s.split('Original EVA Transcription (Folio 39r, Paragraph 1)',1)[1].split('Masked Test Sequence',1)[0]
mask=s.split('Masked Test Sequence with Five Representative Gaps (?)',1)[1].split('How the Reconstruction Works',1)[0]
def rows(x):
    v=re.findall(r'\[L\.(\d)\]\s+([a-z?.]+)',x)
    assert [n for n,t in v]==list('12345')
    return [tuple(y.split('.')) for n,y in v]
A=rows(orig); M=rows(mask)
patches=[]
for i,(a,m) in enumerate(zip(A,M,strict=True),1):
    for j,(x,y) in enumerate(zip(a,m,strict=True),1):
        if x!=y:
            assert len(y)==len(x) and y.count('?')==1 and re.fullmatch(y.replace('?','[a-z]'),x)
            patches.append((i,j,x,y))
assert patches==[(1,4,'chdain','ch?ain'),(1,13,'dy','d?'),(2,6,'chckshy','chcksh?'),(3,4,'dar','d?r'),(5,3,'ykaiin','y?aiin')]
lo=s.index('Practical Application to Real Parchment Defects')
hi=s.index('The Primacy of Mechanics and Explicit Overall Falsification',lo)
r=s[lo:hi]
real=[(3,'olor','ytch?y','kaiin','ytchdy',8),(5,'ykor','ch?dy','shekody','chedy',2)]
for loc,left,pseudo,right,guess,j in real:
    assert re.search(re.escape(f'(<f43r.{loc}>)')+r'\s*(?:[.…]+\s*)?'+re.escape(f'{left} . {pseudo} . {right}'),r)
    assert re.search(r'\(→\s+'+re.escape(guess)+r'(?=[, )])',r)

variants={'ZL3b':'ZL3b-n.txt','IT2a':'IT2a-n.txt','RF1b-er':'RF1b-er.txt','VT0e':'VT0e-n.txt',
          'ZL2b':'ZL_ivtff_2b.txt','IT1a':'IT_ivtff_1a.txt'}
main_names=('ZL3b','IT2a','RF1b-er','VT0e')

def clean(s,weak=False,legacy=False):
    # Keep drawing interruptions as a censoring word; preserve alternative/readability markers.
    s=s.strip().replace('<->','.@@@@.')
    s=re.sub(r'<(?!!plant(?:[ >]))[^<>]+>', '',s)
    s=re.sub(r'<!plant[^<>]*>', '.@@@@.',s,flags=re.IGNORECASE)
    if legacy:
        s=s.rstrip('-=').replace('!','')
    return tuple(x for x in re.split(r'[.,]' if weak else r'\.',s) if x)

sources={}
for name,nm in variants.items():
    text=(root/nm).read_text(encoding='latin1')
    data={}
    for l in text.splitlines():
        z=re.match(r'^<(f[\da-z]+)\.(\d+),([@+*])P0>\s*(.*)$',l)
        if z:
            f,n,t,e=z.groups()
            data[(f,int(n))]=e
    sources[name]=data

geom={}
for f in ['f39r','f43r']:
    g=json.loads((root/(f+'-boxes.json')).read_text())
    assert g['folio']==f and g['release']=='1.3.1'
    geom[f]=g

def lineage_form(s,idx):
    t=clean(s,weak=True,legacy=True)
    if idx==8:
        hit=[(a,b,c) for a,b,c in zip(t,t[1:],t[2:]) if a.endswith('olor') and c=='kaiin']
        assert len(hit)==1,(t,hit)
        return hit[0]
    return tuple(t[idx-2:idx+1])

hist={}
for nm,pattern in [('LSI_ivtff_0d.txt',r'^<f43r\.([35]),\+P0;([CFHUG])>\s*(.*)$'),
                   ('interlinear16e6.evt',r'^<f43r\.P\.([35]);([CFHUG])>\s*(.*)$')]:
    hist[nm]={}
    for l in (root/nm).read_text(encoding='latin1').splitlines():
        m=re.match(pattern,l)
        if m:
            n,w,raw=m.groups()
            idx=8 if n=='3' else 2
            hist[nm].setdefault(n,{})[w]=lineage_form(raw,idx)
for pth,old_marks in [('LSI_ivtff_0d.txt',['ytch?y','ch?dy']),('interlinear16e6.evt',['ytch*y','ch*dy'])]:
    assert hist[pth]['3']['H'][1]==old_marks[0] and hist[pth]['5']['H'][1]==old_marks[1]
    assert hist[pth]['3']['F'][1]==hist[pth]['3']['U'][1]=='ytchdy'
    assert hist[pth]['5']['C'][1]==hist[pth]['5']['U'][1]=='chedy'

out39={}
out43={}
baseline={}
for name,src in sources.items():
    T=tuple(clean(src[('f39r',i)]) for i in (1,2,3,4,5))
    u={}; k=[]
    for i,j,x,y in patches:
        t=T[i-1]
        k.append({'locus':f'f39r.{i}','author_position':j,'pred':x,'at_position':t[j-1] if j<=len(t) else None,
                  'positions_literal':[n for n,w in enumerate(t,1) if w==x],
                  'positions_with_weak_boundaries':[n for n,w in enumerate(clean(src[('f39r',i)],weak=True),1) if w==x]})
    u['line_lengths']=[len(x) for x in T]
    u['exact_lines']=[i for i,(x,y) in enumerate(zip(A,T),1) if x==y]
    u['selected_positions']=k
    out39[name]=u
    rr={}
    for n,l,m,r,pred,j in real:
        t=clean(src[('f43r',n)]); q=tuple(t[j-2:j+1])
        ww=re.compile(m.replace('?','[a-z]')+r'\Z')
        kr={'locus_triplet':q,'position_center':j,'literal_gap_match':q==(l,m,r),'fully_resolved_triplet_match':q==(l,pred,r)}
        cnt=Counter(); poss=Counter(); occ=Counter()
        cnt43=Counter(); poss43=Counter(); occ43=Counter()
        for (folio,i),tx in src.items():
            z=clean(tx)
            for br in zip(z,z[1:],z[2:]):
                for sequence,k0,k1 in (((l,m,r),cnt,cnt43),((l,pred,r),cnt,cnt43)):
                    if br==sequence:
                        k0['.'.join(sequence)]+=1
                        if folio=='f43r': k1['.'.join(sequence)]+=1
                if br[0]==l and br[2]==r and ww.fullmatch(br[1]):
                    poss[br[1]]+=1
                    if folio=='f43r':poss43[br[1]]+=1
            for w in z:
                if ww.fullmatch(w) or w==m:
                    occ[w]+=1
                    if folio=='f43r':occ43[w]+=1
        kr.update(exact_triplets_all=cnt,regex_triplet_centers_all=poss,plain_or_quoted_gap_forms_all=occ,
                  exact_triplets_f43r=cnt43,regex_triplet_centers_f43r=poss43,plain_or_quoted_gap_forms_f43r=occ43)
        rr[str(n)]=kr
    out43[name]=rr
    if name not in main_names:
        continue
    freqs=Counter(); toks=0; lines_n=0; leaves=set()
    for (f,i),v in src.items():
        if f in {'f39r','f39v','f43r','f43v'}:
            continue
        w=[w for w in clean(v) if re.fullmatch('[a-z]+',w)]
        toks+=len(w); freqs.update(w); leaves.add(f); lines_n+=1
    samples=[]
    for n,l,r,m in patches+[(n,j,pred,m) for n,a,m,b,pred,j in real]:
        pat=re.compile(m.replace('?','[a-z]')+r'\Z')
        opts=sorted(((w,c) for w,c in freqs.items() if pat.fullmatch(w)),key=lambda v:(-v[1],v[0]))
        samples.append({'mask':m,'author_target':r,'eligible_type_count':len(opts),
                        'top_ties':[w for w,c in opts if c==opts[0][1]],'author_count':freqs[r],
                        'top_counts':opts[:8]})
    controls={}
    for f in ['f39r','f43r']:
        for (flake,n),v in sorted(src.items()):
            if flake!=f: continue
            t=clean(v)[:3]
            if len(t)!=3 or not all(re.fullmatch('[a-z]+',w) for w in t): continue
            w=t[1]; j=len(w)//2; artificial=w[:j]+'?'+w[j+1:]
            assert re.fullmatch(artificial.replace('?','[a-z]'),w)
            assert artificial.replace('?',w[j],1)==w
            controls[f]=n
            break
        assert f in controls
    baseline[name]=dict(eligible_plain_tokens=toks,eligible_P0_rows=lines_n,folios=len(leaves),mode='strict dots, remove only metadata, original forms',samples=samples,fixed_native_mask_parser_positive=controls)
assert out39['IT2a']['exact_lines']==out39['VT0e']['exact_lines']==[1,2,3,4,5]
assert all(out43['IT2a'][str(n)]['literal_gap_match'] for n in (3,5))
assert out43['RF1b-er']['3']['fully_resolved_triplet_match']
assert out43['ZL3b']['5']['locus_triplet']==('ykar','ch[e:i]dy','shekody')
assert out43['VT0e']['3']['locus_triplet'][1]=='ytchy'
assert out43['VT0e']['5']['locus_triplet'][1]=='chdy'
phys={}
for f,locs in [('f39r',['1.w4','1.w13','2.w6','3.w4','5.w3']),('f43r',['3.w8','5.w2'])]:
    G=geom[f]
    bounds={n[0]:n[2] for n in G['words'] if n[0] in [f+'.'+i for i in locs]}
    assert len(bounds)==len(locs)
    phys[f]={'iiif':G['service'],'release':G['release'],'dimensions':[G['width'],G['height']],'generator_word_boxes':bounds}

res={'source_locus':'Badem v3 §4.6, 53–56',
     'printed_f39r_rows_sha256':sha256(('\n'.join('.'.join(t) for t in A)+'\n').encode()).hexdigest(),
     'intact_f39r':out39,'real_disputed_f43r':out43,'historical_variants_f43r':hist,
     'posthoc_form_only_baseline':baseline,'physical_crosswalk':phys}
print(json.dumps(res,ensure_ascii=False,sort_keys=True,indent=2))
