#!/usr/bin/env python3
"""Descriptive edge counts and fixed transfer; no meaning or downloaded code."""
import argparse,csv,json,re
from collections import Counter,defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import median

FILES={
'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')}
MAIN={'P0','P1','Pc','Pr'}
K='ol_or';S='aiin_daiin'
SIMPLE=re.compile('[a-z]+').fullmatch
CHARS=re.compile('c[kfpt]h|ch|sh|.')
TAG=re.compile('<[^>]*>')
READS=re.compile(r'\[[^\[\]]*\]|\{[^{}]*\}')
WS=re.compile(r'\s+')
PAG=re.compile(r'f(?:[0-9]{1,3}[rv][0-9]?|[0-9]+v\+[0-9]+r|Ros)')
REG=(('strict',False),('include-title',True))
KINDS=['period','comma','drawing','turn']

@dataclass(frozen=True)
class Line:
    f:str
    q:str
    l:str
    n:str
    kind:str
    text:str

@dataclass(frozen=True)
class Token:
    text:str
    left:str
    right:str
    idx:int

@dataclass(frozen=True)
class Edge:
    f:str
    q:str
    l:str
    p:str
    nextp:str
    where:str
    code:str
    sep:str
    j:Token
    k:Token
    lw:int
    rw:int

    def isolated(self): return ',' not in (self.j.left,self.j.right,self.k.left,self.k.right)
    def inner(self): return self.j.idx>1 and self.k.idx<self.lw and self.p==self.nextp

def rows(src,expected):
    data=src.read_bytes()
    assert sha256(data).hexdigest()==expected
    q,l,z='X','X',''
    for line in data.decode('utf-8-sig').splitlines():
        if line.startswith('/'): raise ValueError('unsupported line wrap')
        if not line.startswith('<'):continue
        w=line.find('>')
        label,rest=line[1:w],line[w+1:].strip()
        if '.' not in label and PAG.fullmatch(label):
            q,l=(m.group(1) if (m:=re.search(r'\$'+c+r'=([^ >]+)',rest)) else 'X' for c in 'QL')
            z=label
            continue
        if ',' in label and '.' in label:
            f,k=label.split('.',1)
            n,cl=k.split(',',1)
            if f!=z:
                # Combined foldout or variant headers should never borrow another face's metadata.
                assert f==z,(str(src),f,label,z)
            g=re.search(r'<@L=([^>]+)>',rest)
            if g:l=g.group(1)
            yield Line(f,q,l,n,cl,rest)

def tokenize(s,mode):
    # Keep boundary classes through segmentation; punctuation outside markup only.
    z=TAG.sub(lambda t:'§' if t.group() in ('<->','<~>') else '',s)
    z=READS.sub('?',z)
    z=WS.sub('',z)
    if mode=='join':z=z.replace(',','')
    cells=re.split(r'([.,§=])',z)
    edge_labels={'.':'period',',':'comma','§':'drawing','=':'equals'}
    parts=[]
    for ix in range(0,len(cells),2):
        w=cells[ix]
        if not w:
            if 0<ix<len(cells)-1: # anomalous doubled separators never join clear words
                parts.append(Token('?',cells[ix-1],cells[ix+1],len(parts)+1))
            continue
        parts.append(Token(w,cells[ix-1] if ix>0 else '',cells[ix+1] if ix+1<len(cells) else '',len(parts)+1))
    return parts

def edges(rr,mode,inc):
    words=defaultdict(Counter)
    ee=[]; prev=None
    for row in rr:
        if row.kind[1:] not in MAIN and not (inc and row.kind[1:]=='Pt'):
            prev=None; continue
        tok=tokenize(row.text,mode)
        p=row.f+'.'+row.n
        for t in tok:
            if SIMPLE(t.text):words[row.l][t.text]+=1
        for a,b in zip(tok,tok[1:]):
            if not a.right==b.left or a.right not in '.,§=':continue
            sep={'.':'period',',':'comma','§':'drawing','=':'anomalous'}[a.right]
            if SIMPLE(a.text) and SIMPLE(b.text):
                ee.append(Edge(row.f,row.q,row.l,p,p,'within',row.kind,sep,a,b,len(tok),len(tok)))
        if tok and prev:
            r0,t0=prev
            # Require truly successive P loci by source order and number as well as explicit +.
            if (r0.f==row.f and r0.l==row.l and r0.n.isdigit() and row.n.isdigit()
                and int(row.n)==int(r0.n)+1 and row.kind.startswith('+')
                and row.kind[1:]==r0.kind[1:] and '<$>' not in r0.text
                and '<%>' not in row.text and not any(x in r0.text or x in row.text for x in ('<->','<~>'))
                and t0 and SIMPLE(t0[-1].text) and SIMPLE(tok[0].text)):
                pp=r0.f+'.'+r0.n
                ee.append(Edge(row.f,row.q,row.l,pp,p,'turn',row.kind,'turn',t0[-1],tok[0],len(t0),len(tok)))
        prev=(row,tok)
    return ee,words

def unitcount(s):return len(CHARS.findall(s))
def variants(e,tag):
    a,b=e.j.text,e.k.text
    if tag==K:
        if a not in ('ol','or'):return None
        v=('k' if b.startswith('k') else 't' if b.startswith('t') else 'other')
        return a,v,''
    if b not in ('aiin','daiin'):return None
    v=('s' if a.endswith('s') else 'rl' if a.endswith(('r','l')) else 'other')
    return b,v,'single-s' if a=='s' else 'multisign-s' if a.endswith('s') else ''

def line_key(e):
    return (e.p,e.j.text,e.k.text)
STRATA=['all_lines','clear_period','clear_inner','clear_isolated','period_or_comma','clear_or_join','drawing_only','comma_only','turn_only']
def level(e):
    if e.sep=='turn':return ['turn_only']
    z=['all_lines']
    if e.sep=='drawing':return z+['drawing_only']
    if e.sep=='comma':return z+['period_or_comma','comma_only']
    if e.sep=='period':
        return z+['clear_period','period_or_comma','clear_or_join']+(['clear_inner'] if e.inner() else [])+(['clear_isolated'] if e.isolated() else [])
    return z

def statistics(sets):
    counts=Counter(); family_word=Counter(); split_lines=Counter(); totals=Counter()
    cases=[]
    for (name,mode,reg),(ee,tt) in sets.items():
        ln={k for (k,t) in ((x.l,x) for x in ee)}
        for lang in sorted(ln):
            for tag,forms in ((K,['ol','or','al','ar']),(S,['aiin','daiin'])):
                for w in forms:family_word[(name,mode,reg,lang,tag,w)]=tt[lang][w]
        for e in ee:
            rec=None
            isclear=(e.sep=='period')
            for s in level(e):
                totals[(name,mode,reg,e.l,s)]+=1
            for tag in (K,S):
                u=variants(e,tag)
                if u is None:continue
                form,v,tag2=u
                for s in level(e):
                    counts[(name,mode,reg,e.l,tag,s,v,form,'all')]+=1
                    if tag2:counts[(name,mode,reg,e.l,tag,s,v,form,tag2)]+=1
                if mode=='split' and reg=='strict' and e.l in ('A','B') and (
                  v in ('k','s') or e.sep=='turn'):
                    cases.append([name,e.l,e.q,tag,e.p,e.nextp,e.sep,int(e.isolated()),int(e.inner()),
                                  e.j.idx,e.k.idx,e.lw,e.rw,e.j.text,e.k.text,form,v,tag2])
    return counts,totals,family_word,cases

def holdin(sets):
    st0=sets['ZL','split','strict'][1]['B']
    p={}
    for a in st0:
        if not a:continue
        if a.endswith('l') and len(a)>1:
            b=a[:-1]+'r'
            if min(st0[a],st0[b])>=5 and unitcount(a[:-1])>=2:p[(K,a,b)]=(st0[a],st0[b])
        if a.startswith('a') and unitcount(a)>=2 and a!='aiin':
            b='d'+a
            if min(st0[a],st0[b])>=5:p[(S,a,b)]=(st0[a],st0[b])
    ck=Counter()
    # Deliberately no geometry records for descriptive matched marginal counts.
    inv=defaultdict(list)
    for tag,a,b in p:
        inv[(tag,a)].append((a,b))
        inv[(tag,b)].append((a,b))
    for v in FILES:
        for e in sets[v,'split','strict'][0]:
            if e.l!='B' or e.sep!='period' or not e.isolated():continue
            aw,bw=e.j.text,e.k.text
            for tag,w,pred in [(K,aw,'hit' if bw.startswith('k') else 'comparison' if bw.startswith('t') else 'background'),
                              (S,bw,'hit' if aw.endswith('s') else 'comparison' if aw.endswith(('r','l')) else 'background')]:
                for a,b in inv[tag,w]:
                    ck[(v,tag,a,b,w,pred)]+=1
    rr=[]; ag=[]
    for v in FILES:
        for tag in (K,S):
            for con in ('hit','comparison'):
                summ=Counter()
                for tag0,a,b in sorted(p):
                    if tag!=tag0:continue
                    x,y=ck[v,tag,a,b,a,con],ck[v,tag,a,b,b,con]
                    d,e=ck[v,tag,a,b,a,'background'],ck[v,tag,a,b,b,'background']
                    # Compare each target or comparison to same non-k/t or non-s/r/l background.
                    total=x+y+d+e
                    expected=Fraction((x+y)*(x+d),total) if total else Fraction(0,1)
                    rr.append([v,tag,con,a,b,*p[tag,a,b],x,y,d,e,float(expected),float(x-expected)])
                    if x+y>0 and d+e>0:
                        summ['supported']+=1
                        summ['yields-both']+=bool(x and y)
                        summ['n']+=x+y
                        summ['a']+=x
                        summ['expect']+=expected
                        summ['pos']+=x>expected
                        summ['neg']+=x<expected
                        summ['eq']+=x==expected
                ag.append([v,tag,con,sum(t==tag for t,*_ in p),*[summ[k] for k in ('supported','n','a')],
                           float(summ['expect']),float(summ['a']-summ['expect']),
                           *[summ[k] for k in ('pos','neg','eq','yields-both')]])
    return rr,ag

def illustrative(sets):
    vv={v:sets[v,'split','strict'][0] for v in FILES}
    i={}
    for v,ee in vv.items():
        i[v]=Counter(line_key(e) for e in ee if e.sep!='turn')
    cp=[]
    for tag in (K,S):
        pool=defaultdict(list)
        for e in vv['ZL']:
            if e.l!='B' or e.sep not in ('period','comma'):continue
            x=variants(e,tag)
            if not x:continue
            form,v,_=x
            agreed=all(i[v0][line_key(e)]==1 for v0 in FILES)
            wanted={'ol','aiin'}
            trig=('k' if tag==K else 's')
            if agreed and e.sep=='period' and e.isolated() and v==trig and form in wanted:
                k='primary'
            elif agreed and e.sep=='period' and e.isolated() and ((tag==K and form=='or' and v=='t') or
                                                                (tag==S and form=='daiin' and v=='rl')):
                k='comparison'
            elif v==trig and (not agreed or e.sep=='comma'):
                k='uncertain'
            else:continue
            label=e.p+':'+e.j.text+':'+e.k.text+':'+str(e.j.idx)
            order=(e.p.split('.')[-1].rjust(3,'0'),e.j.idx) if k=='uncertain' else (sha256(label.encode()).hexdigest(),)
            pool[k].append((order,e))
        used=set()
        for k,num in [('primary',2),('comparison',1),('uncertain',1)]:
            n=0
            # Earliest means physical face/locus (source order) for ambiguous comparisons.
            seq=pool[k] if k=='uncertain' else sorted(pool[k],key=lambda v:v[0])
            for _,e in seq:
                if e.f in used:continue
                used.add(e.f); n+=1
                cp.append([tag,k,n,e.f,e.p,e.j.idx,e.k.idx,e.j.text,e.k.text,e.sep,
                           *[i[v][line_key(e)] for v in FILES]])
                if n>=num:break
    return cp

def save(out,name,header,rr):
    with (out/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(header.split()); w.writerows(rr)

def run():
    p=argparse.ArgumentParser()
    p.add_argument('repo',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    cfg={}
    for v,(name,dig) in FILES.items():
        rr=list(rows(a.repo/name,dig))
        for mode in ['split','join']:
            for reg,inc in REG:
                cfg[v,mode,reg]=edges(rr,mode,inc)
    n,t,w,cs=statistics(cfg)
    save(a.out,'edge-counts.tsv','version comma_policy sensitivity currier family scope context realization predecessor_subtype n',
         [(*k,n[k]) for k in sorted(n) if k[3] in ('A','B')])
    save(a.out,'denominators.tsv','version comma_policy sensitivity currier scope eligible_known_pairs',
         [(*k,t[k]) for k in sorted(t) if k[3] in ('A','B')])
    save(a.out,'marginal-words.tsv','version comma_policy sensitivity currier family word tokens',
         [(*k,w[k]) for k in sorted(w) if k[3] in ('A','B')])
    save(a.out,'qualifying-sites.tsv','version currier quire family left_locus right_locus separator isolated inner left_idx right_idx left_line_size right_line_size first second realization context predecessor_subtype',cs)
    rr,ag=holdin(cfg)
    save(a.out,'longer-families.tsv','version family context a b frozen_ZL_a frozen_ZL_b a_context b_context a_bg b_bg exp_a_context diff',rr)
    save(a.out,'longer-summary.tsv','version family context frozen_families supported_families context_total a_context marginal_expected diff positive_stems negative_stems equal_stems observed_context_both',ag)
    save(a.out,'illustrative-photo-lock.tsv','family class rank folio locus left_idx right_idx left_EVA right_EVA ZL_separator ZL_pair IT_pair RF_pair',illustrative(cfg))

if __name__=='__main__':run()

