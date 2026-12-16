#!/usr/bin/env python3
"""Independent, never imports the frozen experiment. Source format: IVTFF 2.0.2 §§6.3–6.10."""
import argparse, csv, itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import re

NAMES={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
       'IT':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
       'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')}
OLD='c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5'
BODY={'P0','P1','Pc','Pr'}
VALID=frozenset('abcdefghijklmnopqrstuvwxyz')
FOCAL={'ol_or':('ol','or'), 'aiin_daiin':('aiin','daiin')}
MARG=('ol','or','aiin','daiin','al','ar')
BROAD=('lk','sa','ra')
GAPNAME={'.':'period', ',':'comma', '^':'drawing', '=':'anomalous'}

@dataclass(frozen=True)
class Row:
    page:str
    n:int
    loc:str
    typ:str
    lang:str
    quire:str
    raw:str
    para:int

@dataclass
class Edge:
    l:Row
    r:Row
    i:int
    j:int
    lc:int
    rc:int
    a:str
    b:str
    sep:str
    isolated:bool
    @property
    def inner(self):
        return self.l==self.r and self.i>1 and self.j<self.lc

def lines(p,want):
    assert sha256(p.read_bytes()).hexdigest()==want, p
    out=[]
    page,d,para=None,{},0
    for raw in p.read_text(encoding='utf-8-sig').splitlines():
        if raw.startswith('#') or not raw: continue
        assert not raw.startswith('/'), 'wrapped input needs its own handling'
        assert raw.startswith('<') and '>' in raw,raw
        meta,body=raw[1:].split('>',1)
        body=body.strip()
        if ',' not in meta:
            assert re.fullmatch(r'f[0-9]+[rv][0-9]?|f[0-9]+v\+[0-9]+r|fRos',meta),meta
            page,d,para=meta,{},0
            for k,v in re.findall(r'\$([A-Z])=([^ />]+)',body):
                d[k]=v
            continue
        f,_,tail=meta.partition('.')
        n,_,typ=tail.partition(',')
        assert page==f and len(typ)==3 and n.isdecimal(),meta
        for k,v in re.findall(r'<@([A-Z])=([^>]+)>',body):
            d[k]=v
        if '<%>' in body: para+=1
        out.append(Row(f,int(n),typ[0],typ[1:],d.get('L','X'),d.get('Q','X'),body,para))
    return out

def scan(src,merge=False,regularize=False,omitapos=False):
    # One pass; nothing in comments or alternative readings is an actual boundary.
    s=[]
    n=0
    while n<len(src):
        c=src[n]
        if c=='<':
            j=src.index('>',n+1)
            if src[n+1:j] in ('-','~'): s.append('^')
            n=j+1
        elif c in '[{':
            j=src.index(']' if c=='[' else '}',n+1)
            if regularize:
                t=src[n+1:j].split(':',1)[0] if c=='[' else src[n+1:j]
                s.extend(x for x in t if not x.isspace() and not(x=="'" and omitapos))
            else:s.append('?')
            n=j+1
        else:
            if not c.isspace() and not(c==',' and merge) and not(c=="'" and omitapos):
                s.append(c)
            n+=1
    return ''.join(s)

def token_cells(z):
    cs=[['','']]
    for c in z:
        if c in GAPNAME:
            cs[-1][1]=c
            cs.append(['',''])
        else:cs[-1][0]+=c
    ts=[(v or '?',cs[i-1][1] if i else '',g) for i,(v,g) in enumerate(cs)
        if v or (0<i<len(cs)-1)]
    return ts

def clean(w):
    return bool(w) and VALID.issuperset(w)

def adj(rows, keep, merge=False):
    prev=None
    marg=defaultdict(Counter)
    ee=[]
    for row in rows:
        if row.typ not in keep:
            prev=None
            continue
        words=token_cells(scan(row.raw,merge))
        for w,*_ in words:
            if clean(w):marg[row.lang][w]+=1
        for i,(a,b) in enumerate(zip(words,words[1:]),1):
            if not(clean(a[0]) and clean(b[0]) and a[2] and a[2]==b[1]):continue
            ee.append(Edge(row,row,i,i+1,len(words),len(words),a[0],b[0],GAPNAME[a[2]],',' not in a[1:]+b[1:]))
        if prev and words and prev[1]:
            p,w=prev
            if (row.page==p.page and row.n==p.n+1 and row.lang==p.lang and row.loc=='+' and
                row.typ==p.typ and '<$>' not in p.raw and '<%>' not in row.raw and
                not ({'<->','<~>'}&set(re.findall(r'<[^>]*>',row.raw+p.raw))) and
                clean(w[-1][0]) and clean(words[0][0])):
                ee.append(Edge(p,row,len(w),1,len(w),len(words),w[-1][0],words[0][0],'turn',
                               ',' not in w[-1][1:]+words[0][1:]))
        prev=(row,words)
    return ee,marg

def pick(e,tag):
    if tag=='ol_or':
        if e.a not in FOCAL[tag]:return
        return e.a,e.b[0] if e.b[0] in 'kt' else 'other',''
    if e.b not in FOCAL[tag]:return
    return (e.b,'s' if e.a[-1]=='s' else 'rl' if e.a[-1] in 'rl' else 'other',
            'single-s' if e.a=='s' else 'multisign-s' if e.a[-1]=='s' else '')

def labels(e):
    return (['turn_only'] if e.sep=='turn' else ['all_lines']
            + (['drawing_only'] if e.sep=='drawing' else ['period_or_comma','comma_only'] if e.sep=='comma'
            else ['clear_period','period_or_comma','clear_or_join']
            + (['clear_inner'] if e.inner else [])+(['clear_isolated'] if e.isolated else [])
            if e.sep=='period' else []))

def std_count(config):
    den,n,words=Counter(),Counter(),{}
    rows=[]
    for (v,mode,meas),(edges,ts) in config.items():
        for L in {e.l.lang for e in edges} & {'A','B'}:
            key=v,mode,meas,L
            for w in MARG:words[key+('aiin_daiin' if w in ('aiin','daiin') else 'ol_or',w)]=ts[L][w]
        for e in edges:
            if e.l.lang not in ('A','B'):continue
            key=v,mode,meas,e.l.lang
            for lv in labels(e):den[key+(lv,)]+=1
            for tag in FOCAL:
                row=pick(e,tag)
                if not row:continue
                w,ctx,k=row
                for lv in labels(e):
                    n[key+(tag,lv,ctx,w,'all')]+=1
                    if k:n[key+(tag,lv,ctx,w,k)]+=1
                if mode=='split' and meas=='strict' and (ctx in ('k','s') or e.sep=='turn'):
                    rows.append((v,e.l.lang,e.l.quire,tag,f'{e.l.page}.{e.l.n}',f'{e.r.page}.{e.r.n}',e.sep,
                                 int(e.isolated),int(e.inner),e.i,e.j,e.lc,e.rc,e.a,e.b,w,ctx,k))
    return den,n,words,rows

def native_units(x):
    n=i=0
    while i<len(x):
        if len(x)>i+2 and x[i]=='c' and x[i+1] in 'kfpt' and x[i+2]=='h':i+=3
        elif x[i:i+2] in ('ch','sh'):i+=2
        else:i+=1
        n+=1
    return n

def family_set(marg):
    ans={}
    for init,m in marg['B'].items():
        if init.startswith('a') and init!='aiin' and native_units(init)>=2 and min(m,marg['B']['d'+init])>=5:
            ans[('aiin_daiin',init,'d'+init)]=(m,marg['B']['d'+init])
        if init.endswith('l') and native_units(init[:-1])>=2 and min(m,marg['B'][init[:-1]+'r'])>=5:
            ans[('ol_or',init,init[:-1]+'r')]=(m,marg['B'][init[:-1]+'r'])
    return ans

def ctx_form(e,tag):
    if tag=='ol_or':
        return e.a,{'k':'hit','t':'comparison'}.get(e.b[0],'background')
    return e.b,('hit' if e.a[-1]=='s' else 'comparison' if e.a[-1] in 'rl' else 'background')

def event_table(cells,e, families,lookup,stratum):
    for tag in FOCAL:
        f,ct=ctx_form(e,tag)
        if f not in lookup.get(tag,{}):continue
        family=lookup[tag][f]
        cells[(tag,*family,stratum)][(f,ct)]+=1

def family_lookup(families):
    d=defaultdict(dict)
    for tag,a,b in families:
        for w in a,b:
            assert w not in d[tag],(tag,w)
            d[tag][w]=(a,b)
    return d

def four(c,a,b,main,other):
    return [c[a,main],c[b,main],c[a,other],c[b,other]]

def expect(x,y,d,e):
    return Fraction((x+y)*(x+d),x+y+d+e) if (x+y+d+e) else Fraction()

def original_families(cfg,ff):
    lut=family_lookup(ff)
    per=[]; summary=[]
    for v in NAMES:
        cells=defaultdict(Counter)
        for e in cfg[v,'split','strict'][0]:
            if e.l.lang=='B' and e.sep=='period' and e.isolated:event_table(cells,e,ff,lut,'B')
        for tag in FOCAL:
            these=sorted(k for k in ff if k[0]==tag)
            for main in ('hit','comparison'):
                support=nt=a_total=plus=minus=ties=two=0
                exp=Fraction()
                for k in these:
                    _,a,b=k
                    x,y,d,e=four(cells[tag,a,b,'B'],a,b,main,'background')
                    h=expect(x,y,d,e)
                    per.append((v,tag,main,a,b,*ff[k],x,y,d,e,float(h),float(x-h)))
                    if x+y==0 or d+e==0:continue
                    support+=1; nt+=x+y; a_total+=x; exp+=h
                    plus+=x>h; minus+=x<h; ties+=x==h; two+=bool(x and y)
                summary.append((v,tag,main,len(these),support,nt,a_total,float(exp),float(a_total-exp),plus,minus,ties,two))
    return per,summary

def block_checks(cfg,ff):
    # Use a common denominator for a direct hit v comparison, unlike separate hit v background.
    out=[]
    for v in NAMES:
        for family_name,families in [('focal',{(t,*pair):True for t,pair in FOCAL.items()}),('longer',ff)]:
            lut=family_lookup(families)
            for stratum in ('pooled','quire','page','line'):
                for interior in (False,True):
                    cells=defaultdict(Counter)
                    for e in cfg[v,'split','strict'][0]:
                        if e.l.lang!='B' or e.sep!='period' or not e.isolated or (interior and not e.inner):continue
                        key={'pooled':'B','quire':e.l.quire,'page':e.l.page,'line':(e.l.page,e.l.n)}[stratum]
                        event_table(cells,e,families,lut,key)
                    for focus in FOCAL:
                        these=[(tag,a,b,grp) for tag,a,b,grp in cells if tag==focus]
                        for main,other in [('hit','comparison'),('hit','background'),('comparison','background')]:
                            opp=cnt=otheropp=a_hit=pp=mm=ee=nondeg=0; expected=Fraction()
                            nonempty_main=sum(cells[k][k[1],main]+cells[k][k[2],main] for k in these)
                            for k in these:
                                a,b=k[1:3]
                                x,y,d,e=four(cells[k],a,b,main,other)
                                if not ((x+y) and (d+e)):continue
                                h=expect(x,y,d,e)
                                cnt+=1; opp+=x+y; otheropp+=d+e; a_hit+=x; expected+=h
                                nondeg+=bool((x+d) and (y+e)); pp+=x>h; mm+=x<h; ee+=x==h
                            out.append((v,family_name,focus,stratum,int(interior),main,other,nonempty_main,
                                        cnt,nondeg,opp,otheropp,a_hit,float(expected),float(a_hit-expected),pp,mm,ee))
    return out

def independent_sensitivity(r3,r2):
    base=[]; added=[]
    for v,rr in [('ZL3b',r3),('ZL2b',r2)]:
        rr=[row for row in rr if row.lang=='B' and row.typ in BODY|{'Pt','Pb'}]
        pre={(a,b):[(row,token_cells(scan(row.raw,regularize=a,omitapos=b))) for row in rr]
             for a,b in itertools.product((False,True),repeat=2)}
        for regular,apo,edge,draw,pt,pb,wash,cap in itertools.product((False,True),repeat=8):
            keep=BODY|({'Pt'} if pt else set())|({'Pb'} if pb else set())
            c=Counter()
            for row,cells in pre[regular,apo]:
                if row.typ not in keep:continue
                if cap:
                    remaining=23000-c['seen']
                    if remaining<=0:break
                    cells=cells[:remaining]
                c['seen']+=len(cells)
                def focalform(w):
                    if wash:
                        stripped=''.join(x for x in w if x in VALID)
                        if stripped in MARG and '?' not in w:return stripped
                    return w
                for w,*_ in cells:c[focalform(w)]+=1
                for (a,_,d),(b,_,_) in zip(cells,cells[1:]):
                    if d not in ('.',',') and not(draw and d=='^'):continue
                    af,bf=focalform(a),focalform(b)
                    if b.startswith('k') and (edge or clean(b)) and af in ('ol','or','al','ar'):c[(af,'k')]+=1
                    if a.endswith('s') and (edge or clean(a)) and bf in ('aiin','daiin'):c[('s',bf)]+=1
            answers=(*[c[w] for w in MARG],*[c[(w,'k')] for w in ('ol','or','al','ar')],
                     *[c[('s',w)] for w in ('aiin','daiin')])
            if not (pb or wash or cap):base.append((v,*map(int,[regular,apo,edge,draw,pt]),*answers))
            added.append((v,*map(int,[regular,apo,edge,draw,pt,pb,wash,cap]),c['seen'],*answers))
    return base,added

def broaden(cfg):
    out=[]
    for (v,mode,meas),(edges,_) in cfg.items():
        c=Counter()
        for e in edges:
            if e.l.lang not in ('A','B') or e.sep not in ('period','comma','turn','drawing'):continue
            c[e.l.lang,'all',e.sep]+=1
            pair=e.a[-1]+e.b[0]
            if pair in BROAD:c[e.l.lang,pair,e.sep]+=1
        for key in sorted(c):out.append((v,mode,meas,*key,c[key]))
    return out

def pb_addenda(rows):
    # A plausible published-scope check, not author und1 loader reconstruction.
    result=[]
    for v,rr in rows.items():
        for scope,typ in [('canonical',BODY),('include_Pb',BODY|{'Pb'}),('all_P',BODY|{'Pb','Pt'})]:
            for m in (False,True):
                es,_=adj(rr,typ,m)
                for family,nom,lab in [('ol_or',('ol','or'),'k'),('aiin_daiin',('aiin','daiin'),'s')]:
                    c=Counter()
                    for e in es:
                        if e.l.lang!='B':continue
                        match=pick(e,family)
                        if not match or match[1]!=lab:continue
                        c[e.sep,match[0]]+=1
                    result.append((v,scope,'join' if m else 'split',family,*[c[sep,k] for sep in ('period','comma','drawing','turn') for k in nom]))
    return result

def row_turn_diagnostics(rows):
    out=[];detail=[]
    for v,a in rows.items():
        may=[]
        pages_with_mark={x.page for x in a if '<%>' in x.raw}
        for p,q in zip(a,a[1:]):
            if p.page!=q.page or p.lang!=q.lang or q.n!=p.n+1 or p.typ not in BODY or q.typ not in BODY:continue
            z=token_cells(scan(p.raw));w=token_cells(scan(q.raw))
            if not(z and w and clean(z[-1][0]) and clean(w[0][0])):continue
            n1,n2=z[-1][0],w[0][0]
            is_draw=any(ch in p.raw or ch in q.raw for ch in ('<->','<~>'))
            within_para=('<%>' not in q.raw and '<$>' not in p.raw)
            same_marked=p.page in pages_with_mark and p.para==q.para and p.para>0 and within_para
            for k,pass_ in [('canonical',q.loc=='+' and q.typ==p.typ and not is_draw and within_para),
                            ('equal_subtype_not_required',q.loc=='+' and not is_draw and within_para),
                            ('drawing_in_line_not_disqualifying',q.loc=='+' and q.typ==p.typ and within_para),
                            ('within_marked_paragraph_only',q.loc=='+' and q.typ==p.typ and not is_draw and same_marked),
                            ('+_or_*_locator',q.loc in '+*' and q.typ==p.typ and not is_draw and within_para),
                            ('allow_paragraph_boundary',q.loc=='+' and q.typ==p.typ and not is_draw)]:
                if not pass_ or p.lang!='B':continue
                hitK='ol' if n1=='ol' and n2.startswith('k') else 'or' if n1=='or' and n2.startswith('k') else ''
                hitS=n2 if n1.endswith('s') and n2 in FOCAL['aiin_daiin'] else ''
                may.append((k,hitK,hitS))
                if hitK or hitS:
                    detail.append((v,k,p.page,p.n,q.n,p.typ,q.typ,q.loc,int(within_para),
                                   p.para,q.para,n1,n2,hitK,hitS))
        for k in sorted({x[0] for x in may}):
            subset=[(y,z) for x,y,z in may if x==k]
            out.append((v,k,len(subset),sum(y=='ol' for y,z in subset),sum(y=='or' for y,z in subset),
                        sum(z=='aiin' for y,z in subset),sum(z=='daiin' for y,z in subset)))
    return out,detail

def read(p):
    with p.open(newline='',encoding='utf-8') as f:
        reader=csv.reader(f,delimiter='\t')
        header=next(reader)
        return header,[tuple(x) for x in reader]

def write(p,header,data):
    rows=[tuple(map(str,x)) for x in data]
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(header.split() if isinstance(header,str) else header);w.writerows(rows)

def match(a,b,out,name,data):
    hdr,orig=read(b/name)
    ours=[tuple(map(str,x)) for x in data]
    assert Counter(ours)==Counter(orig),(name,len(ours),len(orig),list((Counter(ours)-Counter(orig)).items())[:3],
                                                 list((Counter(orig)-Counter(ours)).items())[:3])
    a.append((name,len(ours),'independent row multiset equal'))
    write(out/('independent-'+name),hdr,sorted(ours))

def site_table(rr,coords):
    out=[]
    for version,data in rr.items():
        for r in coords:
            f,n=r['locus'].split('.')
            rows=[x for x in data if x.page==f and x.n==int(n)]
            assert len(rows)==1,(version,f,n)
            row,=rows
            cs=token_cells(scan(row.raw))
            desired={'K1':('ol','keeol'),'K2':('ol','keodar'),'K3':('ol','kor'),
                     'K4':('or/ar','kaiin'),'K5':('ol','tedy'),'S1':('oeeos','aiin'),
                     'S2':('oteeos','aiin'),'S3':('dal','daiin'),'S4':('s','aiin'),
                     'S5':('ches','daiin'),'LC1':('os',''),'LC2':('','daiin')}
            aa,bb=desired[r['name']]
            cells=[]
            for i,((a,_,k),(b,_,_)) in enumerate(zip(cs,cs[1:]),1):
                if (a in aa.split('/') and b==bb) or (r['name']=='S4' and b=='saiin'):
                    cells.append(f'{i}:{a}{k}{b}')
            if r['name']=='LC1':cells=[f'{len(cs)}:{cs[-1][0]}']
            if r['name']=='LC2':cells=[f'1:{cs[0][0]}']
            out.append((version,r['name'],r['locus'],row.lang,row.loc+row.typ,len(cs),';'.join(cells) or 'no_exact'))
    return sorted(out,key=lambda x:(x[1],x[0]))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('repo',type=Path);p.add_argument('old',type=Path);p.add_argument('out',type=Path)
    args=p.parse_args()
    r=args.repo/'round77-baratz-junction-forms';t=r/'tables'
    args.out.mkdir(parents=True,exist_ok=True)
    rr={v:lines(args.repo/n,h) for v,(n,h) in NAMES.items()}; old=lines(args.old,OLD)
    cfg={(v,mode,meas):adj(rows,BODY|inc,mode=='join')
         for v,rows in rr.items() for mode in ('split','join') for meas,inc in [('strict',set()),('include-title',{'Pt'})]}
    den,counts,marg,rows=std_count(cfg)
    full=[]
    for name,obs in [('denominators.tsv',[(v+(n,)) for v,n in den.items()]),('edge-counts.tsv',[(v+(n,)) for v,n in counts.items()]),
                     ('marginal-words.tsv',[(v+(n,)) for v,n in marg.items()]),('qualifying-sites.tsv',rows)]:
        match(full,t,args.out,name,obs)
    f=family_set(cfg['ZL','split','strict'][1])
    detail,summ=original_families(cfg,f)
    match(full,t,args.out,'longer-families.tsv',detail);match(full,t,args.out,'longer-summary.tsv',summ)
    ag=[]
    for tag,word in [('ol_or','ol'),('aiin_daiin','aiin')]:
        sets=[]
        for version in NAMES:
            c=Counter((e.l.page,e.l.n,e.a,e.b) for e in cfg[version,'split','strict'][0]
                      if e.l.lang=='B' and e.sep=='period' and (a:=pick(e,tag)) and
                         a[0]==word and a[1]==('k' if tag=='ol_or' else 's'))
            sets.append({x for x,v in c.items() if v==1})
        z,i,r0=sets
        ag.append((tag,len(z),len(i),len(r0),len(z&i&r0),len(z&i),len(z&r0)))
    match(full,t,args.out,'agreement.tsv',ag)
    base,extra=independent_sensitivity(rr['ZL'],old)
    match(full,t,args.out,'author-method-sensitivity.tsv',base)
    write(args.out/'checks.tsv','file n check',full)
    hdr,_=read(t/'author-method-sensitivity.tsv')
    write(args.out/'scope-diagnostics.tsv',hdr[:6]+['with_Pb','wash_focal_only','first_23000_groups','groups_scanned']+hdr[6:],extra)
    write(args.out/'broader-edges.tsv','version comma_policy sensitivity language broad_clean_pair separator n',broaden(cfg))
    policy,the_turns=row_turn_diagnostics(rr)
    write(args.out/'turn-policy.tsv','version policy eligible ol_k or_k s_aiin s_daiin',policy)
    write(args.out/'turn-positive-loci.tsv','version policy page prior next type1 type2 loc no_para_break mark1 mark2 left right K S',the_turns)
    write(args.out/'family-block-diagnostics.tsv',
          'version family_scope family block inner_only focus compare focal_rows_all comparable_blocks contrast_blocks focal_n comp_n a_focal exp_a delta positive negative equal',
          block_checks(cfg,f))
    with (r/'coordinates.tsv').open(newline='',encoding='utf-8') as src:
        coord=list(csv.DictReader(src,delimiter='\t'))
    write(args.out/'photo-token-sites.tsv','version mark locus L ltype line_tokens relevant_pair',site_table(rr,coord))
    write(args.out/'extra-linear-loci.tsv','version set comma_policy family winning_period alternate_period winning_comma alternate_comma winning_drawing alternate_drawing winning_turn alternate_turn',pb_addenda(rr))

if __name__=='__main__':
    main()
