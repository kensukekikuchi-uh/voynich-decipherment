#!/usr/bin/env python3
"""Independent ZL adjacency recount. No word meanings and no historical medical instructions."""
import argparse,collections,csv,json,re
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('zl',type=Path);ap.add_argument('original_results',type=Path);ap.add_argument('orig_sensitivity',type=Path);ap.add_argument('out',type=Path)
a=ap.parse_args()
a.out.mkdir(exist_ok=True,parents=True)
txt=a.zl.read_text(encoding='utf-8-sig').splitlines()
orig=json.loads(a.original_results.read_text())
oldflex=json.loads(a.orig_sensitivity.read_text())['suffix']
d=collections.defaultdict(lambda:'?')
def get(weak,keepcut,strict_code):
    meta={}
    oo=[]
    for l in txt:
        if not l.startswith('<') or '>' not in l:continue
        hd,b=l[1:].split('>',1)
        if ',' not in hd:
            if b.lstrip().startswith('<!'):
                meta=dict(re.findall(r'\$([A-Z])=([^\s>]+)',b))
            continue
        loc,code=hd.rsplit(',',1)
        if not len(code)>1 or not loc.split('.')[-1].isdigit() or '.' not in loc: continue
        face=loc.split('.')[0]
        explicit_start='<%>' in b
        has_end='<$>' in b
        cleaned=re.sub(r'<![^>]*>|<@H=[^>]*>|<%>|<\$>','',b).strip()
        if weak:cleaned=cleaned.replace(',','.')
        # Turn picture separator into two runs only in extra sensitivity.
        r=[tuple(w.split('.')) for w in re.split(r'<->|<~>',cleaned)] if not keepcut else [tuple(cleaned.split('.'))]
        oo.append((face,loc,meta.get('Q','?'),code[1:],explicit_start or (strict_code and code[0]=='@'),has_end,r))
    return oo
def adjacency(lines,wrap,noinitial):
    valid=lambda s:len(s)>0 and all('a'<=k<='z' for k in s)
    for j,(fa,loc,q,k,sta,end,rs) in enumerate(lines):
        if k!='P0':continue
        u=1
        for r in rs:
            for m,w in enumerate(r):
                if noinitial and sta and u==1: u+=1; continue
                cand=None
                n=r[m+1] if m+1<len(r) else None
                within=m<len(r)-1
                # A word may only borrow successor across an unbroken P0 seam;
                # no joining across pictures inside either line.
                if not within and r is rs[-1] and wrap and j+1<len(lines) and not end:
                    fb,ll,qq,kk,start,ee,ns=lines[j+1]
                    if fa==fb and kk=='P0' and not start:
                        n=ns[0][0];within=False
                if n is not None and valid(w) and valid(n):
                    yield (w,n,loc,u,q,fa,within)
                u+=1
def facing(f,g):
    x=re.fullmatch(r'f(\d+)v',f); y=re.fullmatch(r'f(\d+)r',g)
    return bool(x and y and int(y[1])-int(x[1])==1)
def recount(rr,flex=False):
    left=collections.defaultdict(list);right=collections.defaultdict(list)
    for w,n,l,i,q,f,wi in rr:
        if len(w)>=4 and (flex or w.endswith('ol')):left[w[:-2]].append((n,l,i,q,f,w[-2:]))
        if len(w)>=6 and w.startswith('o') and (flex or w.endswith('ain')):right[w[1:-3]].append((n,l,i,q,f,w[-3:]))
    ct=collections.Counter();smays=collections.defaultdict(set);ty=collections.defaultdict(set); records=[]
    for c in sorted(left.keys()&right.keys()):
        for u in left[c]:
            for v in right[c]:
                if u[1:3]==v[1:3]:continue
                iseq=u[0]==v[0]
                for mask in ('all','pfkt','Q20','face','face_pfkt'):
                    if mask=='pfkt' and c[0] not in 'pfkt':continue
                    if mask=='Q20' and not u[3]==v[3]=='T':continue
                    if mask in ('face','face_pfkt') and not facing(u[4],v[4]):continue
                    if mask=='face_pfkt' and c[0] not in 'pfkt':continue
                    ct[mask,'pairs']+=1;smays[mask,'pairs'].add(c)
                    if iseq:
                        ct[mask,'equal']+=1;smays[mask,'equal'].add(c);ty[mask].add((u[5],v[5]))
                        if u[0]=='dar':ct[mask,'dar']+=1
                if iseq and (not flex or facing(u[4],v[4])):
                    records.append((c,u[5],v[5],u[0],u[1],u[2],v[1],v[2],int(facing(u[4],v[4]))))
    return ct,smays,ty,records

modes=[
    ('strong',False,True,True,False,False),
    ('no_wrap',False,True,False,False,False),
    ('no_paragraph_start',False,True,True,True,False),
    ('weak_split',True,True,True,False,False),
    ('explicit_or_IVTFF_at_starts',False,True,True,False,True),
    ('explicit_or_IVTFF_at_no_starts',False,True,True,True,True),
    ('picture_break_as_separate_runs',False,False,True,False,True),
    ('picture_break_as_separate_runs_no_starts',False,False,True,True,True),
]
def table(n,h,r):
    with (a.out/n).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(h);w.writerows(r)
stats=[];details=[]
for mode,weak,keep,w,ex,code in modes:
    rr=list(adjacency(get(weak,keep,code),w,ex))
    c,ss,ty,md=recount(rr)
    old=orig['controls'].get(mode)
    if old:
        for m,orig_m in [('all','all'),('Q20','both_Q20'),('face','v_to_next_r')]:
            dd=old['pair_stats'].get(orig_m,{})
            assert (c[m,'pairs'],c[m,'equal'])==(dd.get('pairs',0),dd.get('same',0)),(mode,m)
        assert old['successor_dar']['all']==[sum(v=='dar' for _,v,*_ in rr),len(rr)]
    stats.append([mode,len(rr),sum(v=='dar' for _,v,*_ in rr),sum(q=='T' for _,_,_,_,q,*_ in rr),sum(v=='dar' and q=='T' for _,v,_,_,q,*_ in rr),
      *[z for m in ('all','pfkt','Q20','face') for z in (len(ss[m,'pairs']),c[m,'pairs'],c[m,'equal'])]])
    for r in md: details.append([mode,*r])
    if mode=='strong':
        cc,st,ts,ds=recount(rr,True)
        nn=[]
        for m,key in [('all','all_any_flexible'),('pfkt','all_gallow_flexible'),('face','v_r_any_flexible'),('face_pfkt','v_r_gallow_flexible')]:
            old=oldflex['pairs'][key]
            assert (cc[m,'pairs'],cc[m,'equal'],cc[m,'dar'])==(old['pairs'],old['equal'],old.get('dar',0))
            assert len(ts[m])==oldflex['suffix_pair_types'][key]['equal']
            nn.append([m,cc[m,'pairs'],cc[m,'equal'],cc[m,'dar'],len(ts[m])])
        table('suffix-flexible.tsv',['scope','ordered_pairs','same_successor','dar_same','distinct_suffix_pairs_same'],nn)
        for r in ds: details.append(['strong-flexible-opposite-leaf',*r])
table('adjacency-counts.tsv',['mode','successor_positions','dar_positions','Q20_successor_positions','Q20_dar_positions',
  *[f'{m}_{f}' for m in ('all','pfkt','Q20','face') for f in ('C','pairs','same')]],stats)
table('shared-loci.tsv',['mode','C','left_suffix','right_suffix','literal_successor','left_locus','left_group_index','right_locus','right_group_index','facing'],details)
