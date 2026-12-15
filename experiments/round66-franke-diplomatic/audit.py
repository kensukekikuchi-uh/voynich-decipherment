"""Check the claimed diplomatic loci of the published FDM, not senses or procedures.
Requires lxml only to parse the frozen public HTML. Nothing from those pages runs."""
from argparse import ArgumentParser
from collections import defaultdict,Counter,deque
import csv, json, hashlib, re
from functools import lru_cache
from pathlib import Path
from string import ascii_lowercase
from typing import NamedTuple
from lxml import html

def H(v):
    if isinstance(v,str):v=v.encode()
    return hashlib.sha256(v).hexdigest()

def load(p,allow_wrappers=False):
    here=Path(__file__).resolve().parent
    result={}
    for r in csv.DictReader((here/'SOURCES.tsv').read_text().splitlines(),delimiter='\t'):
        try:b=(p/r['path']).read_bytes()
        except FileNotFoundError:
            if r['scope']=='image':continue
            raise
        assert H(b)==r['sha256'] or (allow_wrappers and r['scope']=='published'),r['path']
        result[r['input']]=b
    return result

TOK=re.compile(r'[a-z]+')
FOL=re.compile(r'f\s*\.?\s*(\d+)\s*([rv])\s*(\d*)')

def short(s):
    return ' '.join(s.split())

def tree(b):
    return html.fromstring(b)

def cell(e):
    return short(e.text_content())

class Example(NamedTuple):
    sub:str
    folio:str
    line:int
    eva:tuple

class Primary(NamedTuple):
    id:str
    sub:str
    aliases:tuple
    refs:str

def option_words(s):
    v=tuple(sorted({tuple(x.strip().split())for x in re.split(r'\s*/\s*',s)}))
    assert all(TOK.fullmatch(a)for xs in v for a in xs),(s,v)
    return v

def parse(b):
    tr=tree(b);examples=[];lemmas=[];reversals=[];five={}
    title=''
    assert 'Diplomatic EVA Transcription' in tr.text_content()
    five_section=False
    for n in tr.xpath('//h1|//h2|//h3|//h4|//table|//p'):
        t=cell(n)if n.tag.startswith('h') or n.tag=='p'else ''
        s=re.match(r'(\d+\.\d+)(?:\.\d+)*\s+',t)
        if s and n.tag in {'h2','h3','h4'}:
            title=t
            five_section=s[1]=='5.2'
        if n.tag=='p' and five_section:
            a=re.fullmatch(r'Line\s+(\d+)\s*:\s*([a-z ][a-z ]+)',t)
            if a:five[int(a[1])]=tuple(a[2].split())
        if n.tag!='table':continue
        R=[r.xpath('./th|./td')for r in n.xpath('.//tr')]
        if not R:continue
        hh=tuple(map(cell,R[0]))
        sect=re.match(r'(\d+\.\d+)',title)
        if hh[:2]==('Line','Diplomatic EVA Transcription'):
            f=re.match(r'(6\.\d+)\s+Folio\s+((?:\d+[rv]\d*))\b',title)
            assert f,title
            for r in R[1:]:
                line=re.fullmatch(r'L\.\s*(\d+)',cell(r[0]));assert line
                txt=tuple(cell(r[1]).split())
                assert all(TOK.fullmatch(x)for x in txt), f
                examples.append(Example(f[1],'f'+f[2],int(line[1]),txt))
        elif hh[0]=='EVA Lemma':
            assert sect and sect[1] in {f'4.{i}'for i in range(2,17)}
            for r in R[1:]:
                lemmas.append(Primary('L'+str(len(lemmas)+1),sect[1],option_words(cell(r[0])),cell(r[-1])))
        elif hh[0]=='English Technical Term':
            assert sect and sect[1]=='4.17'
            for r in R[1:]:
                if re.search(r'\(>\s*[\d,]+x\)',cell(r[-1])):
                    reversals.append(Primary('R'+str(len(reversals)+1),sect[1],option_words(cell(r[1])),cell(r[-1])))
    assert len(examples)==22, len(examples)
    assert len(set((v.folio,v.line)for v in examples))==len(examples)
    return examples,lemmas,reversals,five

class L(NamedTuple):
    panel:str
    ix:int
    role:str
    text:str

def bases(f):
    if f=='fRos':return f
    return re.sub(r'([rv])\d+$',r'\1',f)

def rank(f):
    if f=='fRos':return (85,1)
    m=FOL.fullmatch(f);assert m,f
    return (int(m[1]),m[2]=='v')

def corpus(b):
    by=defaultdict(list)
    for line in b.decode('latin1').splitlines():
        x=re.match(r'^<(f(?:\d+[rv]\d*|Ros))\.(\d+),.(\w+)>\s*(.*)$',line)
        if not x:continue
        f,i,k,t=x.groups()
        t=re.sub(r'<[-~]>','.',t)
        t=re.sub(r'<[^>]*>','',t).strip()
        by[bases(f)].append(L(f,int(i),k,t))
    return dict(by)

def candidates(book,f,mode='generous'):
    if FOL.fullmatch(f)[3]:
        return [r for r in book.get(bases(f),[])if r.panel==f]
    if bases(f) in book:return book[bases(f)]
    if mode=='generous' and f in {'f85v','f86r'}:return book.get('fRos',[])
    return []

def split(s,mode,both=False):
    pat=r'[.,]' if mode=='split'else r'\.'
    q=tuple(x if mode=='split'else x.replace(',','') for x in re.split(pat,s) if x)
    if both:return q
    return tuple(x if TOK.fullmatch(x)else None for x in q)

@lru_cache(None)
def sizes(seq,k):
    if not k:return 0
    return max(0,len(seq)-k+1)

def ticks(t):
    a=re.sub(r'@[0-9]+;','?',t)
    a=re.sub(r"[.,{}']", '', a)
    assert not re.sub(r'\[[^\]]*\]|[a-z?I]','',a), a[:250]
    for m in re.finditer(r'\[([^\]]*)\]|([a-z?I])',a):
        b,c=m.groups()
        if b is not None:yield tuple(x.replace('I','?') for x in b.split(':'))
        else:yield ('?' if c=='I'else c,)

@lru_cache(None)
def word_pattern(p):
    if TOK.fullmatch(p):return p
    a=[]
    for q in ticks(p):
        term=[''.join('[a-z]'if x=='?'else x for x in y)for y in q]
        a.append(term[0]if len(term)==1 else '(?:'+'|'.join(term)+')')
    return ''.join(a)

def complete(w,r,mode):
    a=split(r.text,mode)
    return bool(a==w)

def contiguous(w,r,mode):
    a=split(r.text,mode)
    return any(a[i:i+len(w)]==w for i in range(sizes(a,len(w))))

def variant_words(w,r,mode):
    a=split(r.text,mode,True)
    return any(all(re.fullmatch(word_pattern(v),z)for v,z in zip(a[i:i+len(w)],w)) for i in range(sizes(a,len(w))))

class Aho:
    def __init__(self,items):
        self.go=[{}];self.fail=[0];self.out=[set()]
        for t in sorted(set(items)):
            p=0
            for c in t:
                if c not in self.go[p]:
                    self.go[p][c]=len(self.go);self.go.append({});self.fail.append(0);self.out.append(set())
                p=self.go[p][c]
            self.out[p].add(t)
        seq=deque(self.go[0].values())
        while seq:
            i=seq.popleft()
            for c,q in self.go[i].items():
                self.fail[q]=self.step(self.fail[i],c)
                self.out[q].update(self.out[self.fail[q]])
                seq.append(q)
    @lru_cache(None)
    def step(self,s,c):
        while s and c not in self.go[s]:s=self.fail[s]
        return self.go[s].get(c,0)
    @lru_cache(None)
    def wild(self,s):
        return frozenset(self.step(s,c)for c in ascii_lowercase)
    def scan(self,text):
        Q={0};ans=set()
        for v in ticks(text):
            opts=set()
            for alt in v:
                S=Q
                for c in alt:
                    S=set().union(*(self.wild(i)for i in S))if c=='?'else {self.step(i,c)for i in S}
                    for i in S:ans.update(self.out[i])
                opts.update(S)
            Q=opts
        return ans

def line_result(rows,p):
    body=[r for r in rows if r.role in {'P0','Pt','P1'}]
    p0=[r for r in rows if r.role=='P0']
    nom=[r for r in rows if r.ix==p.line]
    b1=p0[p.line-1:p.line]
    b2=body[p.line-1:p.line]
    w=p.eva
    checks={}
    for name,rr in [('nominal',nom),('p0_order',b1),('body_order',b2),('face',rows)]:
        checks[name]= {'lines':[f'{r.panel}.{r.ix}/{r.role}'for r in rr]}
        if name=='face':
            vocab={z for r in rr for m in ('split','join')for z in split(r.text,m)if z}
            checks[name]['each_word']=sum(z in vocab for z in set(w))
            checks[name]['n_types']=len(set(w))
            checks[name]['some_words']=sum(z in vocab for z in w)
            checks[name]['all']=all(z in vocab for z in w)
        checks[name].update({
            'available':bool(rr),
            'full':any(complete(w,r,m)for r in rr for m in ('split','join')),
            'contiguous':any(contiguous(w,r,m)for r in rr for m in ('split','join')),
            'edition_alts':any(variant_words(w,r,m)for r in rr for m in ('split','join')),
        })
        if name=='face':checks[name].pop('lines')
    return checks

def control(ex,docs):
    choices=[]
    for p in ex:
        rr=[r for r in candidates(docs['ZL'],p.folio)if r.role=='P0']
        k=len(p.eva)
        if len(rr)<p.line:continue
        # Prefer the actual nth P0 locus; report and count only a real available window.
        r=rr[p.line-1]
        a=split(r.text,'split')
        q=[(H(f'FDM66|{p.sub}|{p.line}|{r.panel}.{r.ix}|{i+1}'), a[i:i+k])
           for i in range(sizes(a,k))if None not in a[i:i+k]]
        if q:choices.append((p,r,min(q)[1]))
    ans={}
    for name,bk in docs.items():
        good=bad=goodface=0
        for j,(p,r,q)in enumerate(choices):
            R=[r2 for r2 in candidates(bk,p.folio)if r2.panel==r.panel and r2.ix==r.ix]
            good+=any(contiguous(q,t,m)for t in R for m in ('split','join'))
            goodface+=any(contiguous(q,t,m)for t in candidates(bk,p.folio)for m in ('split','join'))
            other=next(choices[(j+i)%len(choices)][0].folio for i in range(1,len(choices))if choices[(j+i)%len(choices)][0].folio!=p.folio)
            bad+=any(contiguous(q,t,m)for t in candidates(bk,other)for m in ('split','join'))
        ans[name]={'n_with_ZL_control':len(choices),'same_nominal':good,'same_face':goodface,'next_wrong_face':bad}
    return ans

def refparts(s):
    F=[('f'+m[1]+m[2]+m[3],m.start(),m.end())for m in FOL.finditer(s)]
    if not F:return (),None,None
    n=re.search(r'\(>\s*([\d,]+)x\)',s)
    cut=int(n[1].replace(',',''))if n else None
    if len(F)==2 and re.fullmatch(r'\s*[-–—]\s*',s[F[0][2]:F[1][1]]):
        return (), (F[0][0],F[1][0]),cut
    assert cut is None, (s,cut)
    return tuple(dict.fromkeys(f for f,_,_ in F)),None,None

@lru_cache(None)
def raw_wordre(t):
    return re.compile(word_pattern(t))

def count_lines(ali,rr):
    alias_by_n=defaultdict(set)
    for x in ali:alias_by_n[len(x)].add(x)
    exact=uncertain=substring=flat=prefix=0
    for r in rr:
        for ln,vv in alias_by_n.items():
            a=split(r.text,'split',True)
            b=split(r.text,'join',True)
            # Alternative boundary analyses are counted separately elsewhere;
            # here strict is period+comma split, and their ability to match is an OR per whole locus.
            for j in range(sizes(a,ln)):
                z=a[j:j+ln]
                have=z in vv
                exact+=have
                prefix+=any(all(t.startswith(w)for t,w in zip(z,u))for u in vv)
                substring+=any(all(w in t for t,w in zip(z,u))for u in vv)
                uncertain+=have or any(all(raw_wordre(t).fullmatch(w) for t,w in zip(z,u))for u in vv)
            if b:
                # Existence range may contain a word joined over editorial uncertainty.
                flat+=any(any(b[j:j+ln]==u for j in range(sizes(b,ln)))for u in vv)
    return {'exact':exact,'word_any_one_glyph':uncertain,'prefix':prefix,'substring':substring,'join_exists':bool(flat)}

def lexical(lem,rev,docs,scanned):
    out=[];thresholds=[];seen=set()
    for p in [*lem,*rev]:
        face,interval,n=refparts(p.refs)
        if (p.aliases,face,interval,n)in seen:continue
        seen.add((p.aliases,face,interval,n))
        if p.id[0]=='L':
            for j,f in enumerate(face):
                a={'id':p.id,'sub':p.sub,'face':f,'arm':'first'if not j else 'later','forms_hash':H('|'.join(' '.join(t)for t in p.aliases))}
                for k,bk in docs.items():
                    rr=candidates(bk,f)
                    c=count_lines(p.aliases,rr)
                    fulls=scanned[k].get(bases(f),set())if f not in {'f85v','f86r'} or f in bk else scanned[k].get('fRos',set())
                    c.update(available=bool(rr),face_boundaryless=any(''.join(w) in fulls for w in p.aliases) if not FOL.fullmatch(f)[3] else any(''.join(w) in Aho([''.join(v)for v in p.aliases]).scan(''.join(r.text for r in rr)) for w in p.aliases))
                    a[k]=c
                out.append(a)
        if interval:
            a={'id':p.id,'sub':p.sub,'interval':interval,'gt':n,'forms_hash':H('|'.join(' '.join(t)for t in p.aliases))}
            if n is not None:
                a['nonoperational_EVA']=tuple(' '.join(t)for t in p.aliases)
            for k,bk in docs.items():
                l,r=map(rank,interval)
                rr=[x for f,s in bk.items() if l<=rank(f)<=r for x in s]
                c=count_lines(p.aliases,rr)
                c.update(n_faces=sum(l<=rank(f)<=r for f in bk),pass_gt=None if n is None else c['exact']>n)
                a[k]=c
            thresholds.append(a)
    return out,thresholds

def structure_checks(docs,scanned,w):
    def row_runs(ws):
        c=Counter()
        i=0
        while i<len(ws):
            j=i+1
            while j<len(ws) and ws[i]==ws[j]:j+=1
            if ws[i]:
                c[ws[i],j-i]+=1
            i=j
        return c
    out={}
    for k,bk in docs.items():
        r0={}
        for mode in ('split','join'):
            alls=Counter();expanded=Counter();face_counts=Counter();f78r=[];rare=[]
            for f,rr in bk.items():
                panels=defaultdict(list)
                for r in rr:
                    if r.role!='P0':continue
                    a=split(r.text,mode)
                    seen=row_runs(a)
                    rare.extend([f'{r.panel}.{r.ix}',j,n] for (x,j),n in sorted(seen.items())if x=='qokedy' and j>=3)
                    alls+=seen;panels[r.panel].extend(a)
                    if contiguous(w,r,mode):
                        face_counts[f]+=1
                        if f=='f78r':
                            f78r.append(f'{r.panel}.{r.ix}')
                for a in panels.values(): expanded+=row_runs(a)
            r0[mode]=dict(
                direct_P0={f:n for f,n in sorted(face_counts.items())},
                same_face_f78r_loci=f78r, qokedy_ge3_loci=rare,
                qokedy_runs_by_line={j:n for (x,j),n in sorted(alls.items())if x=='qokedy'},
                qokedy_runs_by_panel={j:n for (x,j),n in sorted(expanded.items())if x=='qokedy'},
                other_written_type_lengths={j:len({x for x,v in alls if v==j and x!='qokedy'})
                                            for j in sorted({j for _,j in alls if j>1})})
        out[k]={'word_runs':r0,
                'boundaryless_one_unknown_faces':[f for f,s in sorted(scanned[k].items())if ''.join(w) in s]}
    return out

def main():
    a=ArgumentParser()
    a.add_argument('source_cache',type=Path)
    a.add_argument('--same-source-tables',action='store_true',help='Allow HTML wrapper changes only after comparing all analysis-bearing fields against frozen projection digest')
    a.add_argument('--print-source-projection',action='store_true')
    o=a.parse_args()
    bins=load(o.source_cache,o.same_source_tables)
    monograph=bins['monograph']
    ex,le,rv,dup=parse(monograph)
    P=lambda z:(z.sub,z.folio,z.line,H(' '.join(z.eva)))
    founddup=[(p.folio,p.line)for p in ex if p.folio=='f1r'and p.line in dup and p.eva==dup[p.line]]
    if 'hildesheim'in bins:
        t=tree(bins['hildesheim'])
        codes={tuple(cell(e).split()) for e in t.xpath('//code|//pre')}
        hild_ref=[z.line for z in ex if z.folio=='f1r'and z.eva in codes]
    else:hild_ref=None
    validation_text=re.sub(r'\s+',' ',tree(bins['validation']).text_content())
    validation_markers=['4.2 Direct Test','5.3 Example: f78r','qokedy × 2 – dal – qokedy × 2','6.3 Negative Finding']
    assert all(x in validation_text for x in validation_markers)
    projection=H(json.dumps(dict(ex=ex,lex=le,reverse=rv,example5=dup,hild=hild_ref,r=validation_markers),ensure_ascii=False,sort_keys=True))
    if o.print_source_projection:
        print(projection); return
    expected=Path(__file__).resolve().with_name('CANONICAL_PUBLIC_INPUT.sha256').read_text().strip()
    assert projection==expected,(projection,expected)
    docs={k:corpus(bins[k])for k in ('ZL','IT','RF')}
    # Same source print, viewed once. Chapter5 repetitions never become extra trials.
    target=defaultdict(set)
    schema=('qokedy','qokedy','dal','qokedy','qokedy')
    target['validation'].add(''.join(schema))
    checks={}
    for p in ex:target['chapter6'].add(''.join(p.eva))
    for x in [*le,*rv]:
        for q in x.aliases:target['lexicon'].add(''.join(q))
    assert Aho(['cab','ab','abb']).scan('c[a:d]b')=={'cab','ab'}
    assert Aho(['xab','ab','aab','bba']).scan('a.?b')=={'ab','aab'}
    allm=Aho(set().union(*target.values()))
    scanned={k:{f:allm.scan(''.join(r.text for r in rows))for f,rows in bk.items()}for k,bk in docs.items()}
    for p in ex:
        data={}
        for k,bk in docs.items():
            rr=candidates(bk,p.folio)
            data[k]=line_result(rr,p)
            t=''.join(p.eva); f=bases(p.folio)
            data[k]['face_join_boundaryless_one_unknown']=t in scanned[k].get(f,set())
            data[k]['all_book_join_boundaryless_one_unknown']=any(t in v for v in scanned[k].values())
        checks[p.sub+':'+str(p.line)]={
            'folio':p.folio, 'n_words':len(p.eva), 'sequence_sha':H(' '.join(p.eva)), 'editions':data,
        }
    ra,th=lexical(le,rv,docs,scanned)
    ranges=[x for x in th if x['gt']is None]
    assert all(x['id'][0]=='L'for x in ra)
    reports={'public_input_projection_sha':projection,'n_chapter6':len(ex),'n_lemma_records':len(le),'chapter5_f1r_repeats':founddup,'chapter6_hash':H(json.dumps([P(p)for p in ex])),
        'hildesheim_same_lines':hild_ref, 'chapter6':checks, 'controls':control(ex,docs),'lexical_faces':ra,'lexical_ranges':ranges, 'r2_r3_structure': structure_checks(docs,scanned,schema),
        'lexical_frequency_claims': [x for x in th if x['gt']is not None],
    }
    print(json.dumps(reports,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=='__main__':main()
