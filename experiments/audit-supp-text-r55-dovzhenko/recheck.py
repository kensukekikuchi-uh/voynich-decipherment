"""R55 source-order and denominator audit. Does not interpret authors' translations."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from html.parser import HTMLParser
import itertools
import json
from pathlib import Path
import re
import statistics

class PlainPreview(HTMLParser):
    """Read actual visible source preview; ignores embedded script and non-document HTML."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth=0
        self.seen=0
        self.chunks=[]
    def handle_starttag(self,tag,attrs):
        if tag=='div':
            if self.depth:self.depth+=1
            elif set(dict(attrs).get('class','').split())=={'plain','notranslate'}:
                self.depth=1;self.seen+=1
    def handle_endtag(self,tag):
        if tag=='div' and self.depth:self.depth-=1
    def handle_data(self,data):
        if self.depth:self.chunks.append(data)
    def checked(self,b,expected):
        assert sha256(b).hexdigest()==expected
        self.feed(b.decode('utf-8'))
        assert self.seen==1 and not self.depth
        return ''.join(self.chunks)

def content(f,hash):
    return PlainPreview().checked(Path(f).read_bytes(),hash)

p=argparse.ArgumentParser()
p.add_argument('part1');p.add_argument('part2');p.add_argument('zl');p.add_argument('it')
a=p.parse_args()
one=content(a.part1,'a72e62b7bfa6af0f45c9616919596e03116797207fb8fe9113421f752158f994')
two=content(a.part2,'2e4cdc1562b9638210fefc4e1ad439adf670fee7f9d559ebffe159214bb4da28')
lf=[' '.join(s.split()) for s in one.splitlines()]
anchors=[n for n,s in enumerate(lf) if s.startswith('COMPLETE DECRYPTION OF THE PAGE (Folio')]
assert [re.findall(r'1r|1v|58r',' '.join(lf[n:n+2])) for n in anchors]==[['1r'],['1v'],['58r']]
assert len(anchors)==3
slots=('f1r','f1v','f58r')

def mustwords(s):
    w=s.split()
    assert all(re.fullmatch('[a-z]+',v) for v in w) and w
    return w

def getcols(j):
    body=lf[anchors[j]:anchors[j+1] if j<2 else len(lf)]
    k1, k2, k3=[next(i for i,s in enumerate(body) if s.startswith(lab))
                  for lab in ('BLOCK 1 ORIGINAL','BLOCK 2 REVERSE','BLOCK 3 CYRILLIC')]
    return (mustwords(' '.join(body[k1+1:k2])),mustwords(' '.join(body[k2+1:k3])))
pub={f:getcols(i) for i,f in enumerate(slots)}
joined=' '.join(one.split())
short_source=mustwords(joined.split('Transliteration of the original:',1)[1].split('Option A',1)[0])
short_report=mustwords(joined.split('mirror reflection of the line and search for Slavic roots:',1)[1].split('Line-by-line reconstruction:',1)[0])
cluster_pat=re.compile('cth|ckh|cfh|cph|ch|sh|[a-z]')
def reverse(src,dst):
    rv=[w[::-1] for w in src]
    c=[''.join(cluster_pat.findall(w)[::-1]) for w in src]
    assert len(src)==len(dst)
    d=Counter((x,y) for x,y in zip(rv,dst) if x!=y)
    def cnt(listed):return sum(x==y for x,y in zip(listed,dst))
    digest=lambda w:sha256((' '.join(w)+'\n').encode()).hexdigest()
    return dict(n=len(src),same_same_word_order=cnt(rv),same_reverse_word_order=cnt(rv[::-1]),
        same_cluster_internal_reverse=cnt(c),same_cluster_and_word_order_reverse=cnt(c[::-1]),
        mismatches=[[x,y,n] for (x,y),n in sorted(d.items())],
        input_hash=digest(src),printed_reverse_hash=digest(dst))

def contiguous(left,right):
    idx=defaultdict(list)
    for j,w in enumerate(right):
        idx[w].append(j)
    best=0
    found=[]
    for i,w in enumerate(left):
        for j in idx[w]:
            k=1
            while i+k<len(left) and j+k<len(right) and left[i+k]==right[j+k]:
                k+=1
            if k>best: best,found=k,[]
            if k==best:found.append((i+1,j+1))
    return {'longest':best,'start_1_based_first8':found[:8],
        'left_slots':len(left),'right_slots':len(right),
        'multiset_intersection':sum((Counter(left)&Counter(right)).values())}

def pairs(collection):
    return {p+' x '+q:contiguous(collection[p],collection[q])
               for p,q in itertools.combinations(slots,2)}

def parse_lines(path,expected):
    b=Path(path).read_bytes()
    assert sha256(b).hexdigest()==expected
    meta={}
    rows=defaultdict(dict)
    for s in b.decode('utf-8').splitlines():
        if not s.startswith('<f'): continue
        head,sep,v=s[1:].partition('>')
        if not sep:continue
        if ',' in head:
            key,last=head.split(',',1)
            leaf,n=key.split('.')
            assert last[1:] and int(n) not in rows[leaf]
            rows[leaf][int(n)]=(last[1:],v.lstrip())
        elif '.' not in head:
            meta[head]=dict(re.findall(r'\$([A-Z])=(\w+)',v))
    return meta,rows

def clean(s):
    s=re.sub(r'<-[^<>]*>','.',s)
    return re.sub(r'<[^<>]*>','',s).replace('!','').strip()

def row_words(s,split_or_merge='retain'):
    s=clean(s)
    s=re.sub(r'\[[^\[\]]*\]',lambda m:m[0].replace('.',':').replace(',',':'),s)
    if split_or_merge=='split': s=s.replace(',','.')
    if split_or_merge=='joined': s=s.replace(',','')
    return [t for t in s.split('.') if t]

def numeric(f):
    m=re.match(r'^f(\d+)',f)
    return int(m[1]) if m else 0

def soft(s):
    # Additional sensitivity, never called definite reading. Retain only ordinary known
    # letter runs, take first explicit reading of [a:b], drop @declared special code,
    # and retain normal letters from {ligature}. Neither copy candidate letters nor replace '?'.
    s=clean(s)
    s=re.sub(r'\[([^\[\]]+)\]',lambda m:m[1].split(':')[0],s)
    s=re.sub(r'@\d+;','#',s)
    s=s.replace('{','').replace('}','')
    return re.findall('[a-z]+',s)

def frqs(meta,rows,eligible,method,rowscope):
    allc=Counter()
    by=defaultdict(Counter)
    discarded=0
    terminal_n=terminal_y=0
    for f,rs in rows.items():
        m=meta.get(f,{})
        if not eligible(numeric(f),m):continue
        for no,(t,s) in rs.items():
            if rowscope=='P0' and t!='P0':continue
            w=row_words(s)
            discarded+=sum(not re.fullmatch('[a-z]+',v) for v in w)
            keep=[v for v in w if re.fullmatch('[a-z]+',v)]
            terminal_n+=len(keep)
            terminal_y+=sum(x.endswith('y') for x in keep)
            if method=='cluster': b=[g for x in keep for g in cluster_pat.findall(x)]
            elif method=='partial-known+first-alt':b=list(''.join(soft(s)))
            else: b=list(''.join(keep))
            allc.update(b)
            by[str(numeric(f)) if numeric(f) else f].update(b)
    n=sum(allc.values())
    bases=sorted(by)
    med={c:statistics.median(by[k][c]/sum(by[k].values()) for k in bases if sum(by[k].values())) for c in 'dy'}
    return {'units':n,'strict_word_terminal_y':[terminal_y,terminal_n],'excluded_from_strict':discarded,'counts':{c:allc[c] for c in 'dypof'},
        'frequency':{c:allc[c]/n for c in 'dypof'},'combined':sum(allc[c] for c in 'dypof')/n,
        'per_base_median':med, 'base_leaf_or_rosette_count':len(bases),'per_base_d_y_n':{
            k:[by[k]['d'],by[k]['y'],sum(by[k].values())] for k in bases}}

bath=lambda f,m:75<=f<=84
pharma=lambda f,m:87<=f<=102
b2=lambda f,m:(m.get('L'),m.get('H'))==('B','2')
onlyp=lambda f,m:pharma(f,m) and m.get('I')=='P'
forms=('dary','dapa','dapo','pora','chodano','day')
held=('f8r','f24v','f55r','f73r','f84v','f88r','f104v','f108r')

def handle(path,expected):
    meta,rows=parse_lines(path,expected)
    part={'target':{},'editorial_approx_gap_loci':[f'{f}.{n}' for f,rr in rows.items() for n,(k,s) in rr.items() if '<~>' in s]}
    # Sorted coordinates are used on the three ordinary single surfaces; don't
    # assume a dict traversal of all codex surfaces matches a single logical text.
    def on(f, mode='retain', subset='para'):
        rs=[(i,s) for i,(t,s) in sorted(rows[f].items()) if subset=='any' or t in ('P0','Pt','Pb')]
        if subset=='first36': rs=rs[:36]
        return [w for i,s in rs for w in row_words(s,mode)]
    for f in slots:
        d={'counts':dict(Counter(t for t in (q[0] for q in rows[f].values()))),'comparisons':{}}
        for delim,scope in itertools.product(('retain','split','joined'),('para','first36','any') if f=='f58r' else ('para','any')):
            d['comparisons'][delim+'_'+scope]=contiguous(pub[f][0], on(f,delim,scope))
        d['ms_first_3']=on(f)[:3]
        d['f1r_first_line_words']=len(row_words(rows[f][1][1])) if f=='f1r' else None
        strict_exact=Counter(on(f))
        d['same_surface_claim_forms']={w:strict_exact[w] for w in forms}
        part['target'][f]=d
    part['cross_ms_page_paragraph']=pairs({f:on(f) for f in slots})
    part['cross_ms_page_any_locus']=pairs({f:on(f,subset='any') for f in slots})
    part['transfers']={}
    for typ in ('P0','all'):
        count=0
        locs=defaultdict(list)
        size={}
        for f in sorted(rows):
            for n,(kind,s) in sorted(rows[f].items()):
                if typ=='P0' and kind!='P0':continue
                for j,w in enumerate(row_words(s),1):
                    if f in held: count+=1;size[f]=size.get(f,0)+1
                    if w in forms:locs[w].append((f,n,j))
        part['transfers'][typ]={'held_slots':count,'held_slots_by_leaf':{f:size.get(f,0) for f in held},
            'held_hits':{w:[q for q in locs[w] if q[0] in held] for w in forms},
            'all_counts':{w:len(locs[w]) for w in forms}, 'all_day_loci':locs['day']}
    groups={'all':lambda f,m:True,'bath':bath,'other_than_bath':lambda f,m:not bath(f,m),
      'bath_B2':lambda f,m:bath(f,m) and b2(f,m),'other_B2':lambda f,m:not bath(f,m) and b2(f,m),
      'pharma':pharma,'other_than_pharma':lambda f,m:not pharma(f,m),
      'pharma_B':lambda f,m:pharma(f,m) and m.get('L')=='B',
      'other_B':lambda f,m:not pharma(f,m) and m.get('L')=='B',
      'only_pharma_label':onlyp,'non_pharma_label':lambda f,m:not onlyp(f,m),
      'only_pharma_A1':lambda f,m:onlyp(f,m) and (m.get('L'),m.get('H'))==('A','1'),
      'non_pharma_label_A1':lambda f,m:not onlyp(f,m) and (m.get('L'),m.get('H'))==('A','1')}
    part['frequencies']={}
    for gr,flt in groups.items():
        part['frequencies'][gr]={}
        methods= ('strict','cluster','partial-known+first-alt') if gr=='all' else ('strict',)
        for md in methods:
            for scope in ('all','P0'):
                res=frqs(meta,rows,flt,md,scope)
                if gr!='all' or md!='strict':
                    del res['per_base_d_y_n']
                part['frequencies'][gr][md+'_'+scope]=res
    return part

claim_text=re.search(r'QUANTITATIVE & STATISTICAL EVIDENCE(.*?)LINGUISTIC SUBSTITUTION EXAMPLES',two,re.S)[1]
claim={s:int(n.replace(',','')) for s,n in re.findall(r'Symbol\s+(9|0|8|4|P)[\s\S]*?~([\d,]+) occurrences',claim_text)}
assert set(claim)==set('9084P')
total=int(re.search(r'([\d,]+)-character corpus',claim_text)[1].replace(',',''))
claim_total=sum(claim.values())
result={'public_block_internal':{f:reverse(*v) for f,v in pub.items()},
    'public_short':reverse(short_source,short_report),
    'public_groups_pairs':pairs({f:v[0] for f,v in pub.items()}),
    'pub_claim_frequency':dict(claims=claim,sum=claim_total,denom=total,fraction=claim_total/total),
    'editions':{'ZL':handle(a.zl,'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
                'IT':handle(a.it,'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}}
assert result['public_groups_pairs']['f1r x f58r']['longest']==184
assert [result['public_block_internal'][f]['n'] for f in slots]==[195,80,290]
assert claim_total==27900 and total==170000
for v in result['editions'].values():
    assert [d['longest'] for d in v['cross_ms_page_paragraph'].values()]==[1,1,1]
print(json.dumps(result,ensure_ascii=False,indent=2))
