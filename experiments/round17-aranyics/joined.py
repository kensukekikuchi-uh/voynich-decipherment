"""Corrected RVM reading: ignore spaces in one selected line; AM/OM only delimit sentences."""
import collections,itertools,re,json,statistics,sys,math
from functools import lru_cache
from pathlib import Path
import xml.etree.ElementTree as ET
import fetch,decode as D,corpus

MARK={'am','om'}
def direct(s):
    # Every regulatory pair counts, whether or not chosen in leftmost parsing.
    return [m.end() for m in re.finditer('[ao]m',s)]
def collapsed(raw):
    return ''.join(D.tokens(raw,True))
def permitted(s):
    return bool(re.fullmatch('[a-z]+',s)) and D.greedy(s) is not None
def display(s):
    """One handful of diagnostic sequences only."""
    return [{x:D.KEY[x]} for x in D.greedy(s)]
def dp(s):
    """All maximal dimer placements, not just maximum-cardinality placements.
    Return #paths, #tokenizations, min/max #internal AM/OM seals, plus possible terminal flags."""
    assert permitted(s)
    @lru_cache(None)
    def solve(i,after_single):
        if i==len(s):return (1,1,0,0,{False})
        choices=[]
        for n in (1,2):
            if i+n>len(s):continue
            x=s[i:i+n]
            if x not in D.KEY:continue
            if n==1 and after_single and s[i-1:i+1] in D.KEY:continue
            paths,parses,lo,hi,ends=solve(i+n,n==1)
            mark=int(i+n<len(s) and x in MARK)
            choices.append((paths*len(D.KEY[x]),parses,lo+mark,hi+mark,{x in MARK} if i+n==len(s) else ends))
        if not choices:return (0,0,math.inf,-math.inf,set())
        return (sum(x[0] for x in choices),sum(x[1] for x in choices),min(x[2] for x in choices),
                max(x[3] for x in choices),set.union(*(x[4] for x in choices)))
    return solve(0,False)
def brute(s):
    # Independent enumerator: filter all sets of allowed edges on a path.
    inds=[i for i in range(len(s)-1) if s[i:i+2] in D.KEY]
    for n in range(len(inds)+1):
        for a in itertools.combinations(inds,n):
            if any(x+1==y for x,y in zip(a,a[1:])):continue
            unavailable={y+d for y in a for d in (-1,0,1)}
            if not unavailable.issuperset(inds):continue
            out=tuple(s[i:i+2] if i in a else s[i] for i in range(len(s)) if i-1 not in a)
            if all(t in D.KEY for t in out):yield out
def checks(editions):
    words={w for db in editions for _,_,raw in db.values() for b in (True,False) for w in D.tokens(raw,b)
           if re.fullmatch('[a-z]+',w)}
    words.update('fam pom am om m dy fafo ech txy amody amo amomt qu u qus'.split())
    for w in sorted(words):
        rows=list(brute(w))
        assert set(rows)==set(D.parses(w)),w
        assert bool(rows)==permitted(w)
        if not rows:continue
        nums=[sum(g in MARK for g in a[:-1]) for a in rows]
        v=dp(w)
        dec=D.decode(w)
        assert v==(dec['paths'],len(rows),min(nums),max(nums),{a[-1] in MARK for a in rows}),(w,v)
    assert collapsed('<%>f.a,m<$>')=='fam' and dp('fam')[-1]=={True,False}
    assert dp('tomdy')[2:4]==(1,1) and dp('om')[-1]=={True}
    assert direct('amom')==[2,4] and direct('mm')==[]
    assert set(''.join(D.KEY))-set(D.KEY)=={'u'}
    assert permitted('qu') and not permitted('u') and not any(k.endswith('q') and len(k)==2 for k in D.KEY)
    return len(words)
def detail(db,blocks,ids):
    counts=collections.Counter();p0=collections.Counter();m=collections.Counter();bad=collections.Counter()
    every={};examples={};internal=[]
    for k,(q,tag,raw) in db.items():
        s=collapsed(raw);isP=tag=='P0'
        entries=[counts]+([p0] if isP else [])
        for cnt in entries:
            cnt['all']+=1
            if not re.fullmatch('[a-z]+',s):cnt['uncertain_or_nonbasic_or_empty']+=1
            elif not permitted(s):cnt['not_covered_basic']+=1
        if re.fullmatch('[a-z]+',s):bad.update(g for g in s.replace('qu','') if g not in D.KEY)
        if not permitted(s):
            every[k]=(None,None,len(s))
            continue
        paths,parses,low,high,ends=dp(s);g=D.greedy(s)
        opt=math.prod(len(D.KEY[x]) for x in g)
        assert opt<=paths and (g[-1] in MARK) in ends
        sep=tuple(x for w in D.tokens(raw,True) for x in D.greedy(w))
        for cnt in entries:
            cnt['fully_covered']+=1
            cnt['greedy_fixed']+=int(opt==1)
            cnt['fixed_path']+=int(paths==1)
            cnt['distinct_parses']+=int(parses>1)
            cnt['code_sequence_changed_on_join']+=int(g!=sep)
        if k in ('f1r.1','f2r.1','f1v.1','f103r.1'):
            examples[k]=dict(prefix=s[:18],codes=g[:10],words=[D.KEY[x] for x in g[:10]],greedy=opt,paths=paths,parses=parses)
        ra=direct(s);ga=[i for i,x in enumerate(g) if x in MARK]
        a=int(s[-2:] in MARK);b=int(g[-1] in MARK)
        every[k]=(a,b,len(s))
        if not isP:continue
        gi=len(ga)-b
        assert low<=gi<=high<=len(ra)-a
        m.update(glyphs=len(s),emitted_latin_words=len(g)+g.count('dy'),M_total=s.count('m'),raw_pairs=len(ra),
            literal_at_end=a,greedy_pairs=len(ga),greedy_at_end=b,
            minimal_internal=low,maximal_internal=high,
            terminal_pair_denied=int(True not in ends),terminal_pair_required=int(False not in ends),
            lines_any_literal=int(bool(ra)),lines_literal_internal=int(len(ra)>a),lines_greedy_internal=int(gi>0),
            lines_interior_even_minimum=int(low>0),lines_interior_possible=int(high>0),
            lines_ambiguous_end=int(len(ends)>1))
        if low:internal.append(k)
    def term(index):
        use=[(b[0],[(every[k][index],every[k][2]) for k in b]) for b in blocks if all(k in db and db[k][1]=='P0' for k in b)]
        return {q:D.endpoint([(k,rows) for k,rows in use if q=='all' or (db[k][0]=='T')==(q=='Q20')],False)
                for q in ('all','Q20','other')}
    lab={k:((collapsed(raw),) if collapsed(raw) else ()) for k,(q,tag,raw) in db.items() if tag in ('Lc','Lf')}
    result=dict(all=dict(counts),P0=dict(p0),not_in_table_in_lowercase_lines=dict(bad),markers=dict(m),literal=term(0),greedy=term(1),
                labels=D.labels(db,lab,False),examples=examples)
    if ids:result['forced_internal_loci']=internal
    return result
def gaps(databases,break_paragraph=False):
    base=databases[0]
    idxs=[{k:i for i,k in enumerate(db)} for db in databases]
    runs=[];cur=[];count=0
    def flush():
        if not cur:return
        s=''.join(w for k,w in cur)
        assert permitted(s) and not direct(s)
        bound=max(0,(len(s)-1)//2)
        assert bound==max(0,math.ceil((len(s)-2)/2))
        runs.append(dict(first=cur[0][0],last=cur[-1][0],lines=len(cur),glyphs=len(s),bound=bound))
        cur.clear()
    for k,(q,tag,raw) in base.items():
        s=collapsed(raw)
        if (tag!='P0' or not permitted(s) or direct(s) or
            not all(k in db and db[k][1]=='P0' and collapsed(db[k][2])==s for db in databases)):
            flush();continue
        count+=1
        if cur and (k.split('.')[0]!=cur[-1][0].split('.')[0] or
                    any(ix[k]!=ix[cur[-1][0]]+1 for ix in idxs) or
                    (break_paragraph and ('<%>' in raw or '<$>' in base[cur[-1][0]][2])) or
                    cur[-1][1][-1:]+s[:1] in MARK):
            flush()
        cur.append((k,s))
    flush()
    assert sum(v['lines'] for v in runs)==count
    return dict(lines_without_pair=count,runs=len(runs),runs_gt100=sum(y['bound']>100 for y in runs),
                longest=sorted(runs,key=lambda y:-y['glyphs'])[:5])
def clauses(DIR,source):
    if source=='eBible':
        t=fetch.usfm(DIR/'latin')['MAT']
        t=re.sub(r'\\f\s.*?\\f\*','',t,flags=re.S)
        t=re.sub(r'\\(?:q1|p|it)\*? *',' ',t)
        t=' '.join(re.findall(r'\\v \d+\s*(.*?)(?=\\[cv] \d+|\Z)',t,re.S))
        assert '\\' not in t
        vv=corpus.latin(DIR)
    else:
        t=' '.join((i.tail or '') for book in ET.parse(DIR/'xml').getroot().findall('book')
                   if book.get('id').strip()=='MAT' for i in book if i.tag=='v')
        vv=corpus.vul(DIR)
    tok=lambda x:re.findall('[^\\W\\d_]+',x.lower(),re.UNICODE)
    assert tok(t)==[x for k,l in vv.items() if k[0]=='MAT' for x in l]
    lengths=[len(tok(r)) for r in re.split('[.!?]+',t) if tok(r)]
    return dict(parts=len(lengths),median=statistics.median(lengths),longest=max(lengths),above100=sum(n>100 for n in lengths))
def main(P):
    fetch.run(P);D.setup(P)
    doc=fetch.article(P/'a1').split('\n')
    assert 'double characters "OM" or "AM"' in doc[261] and 'Spaces must be ignored' in doc[262]
    db=[D.edition(P/x) for x in ('IT2a-n.txt','VT0e-n.txt','ZL3b-n.txt')]
    result={'checked_types':checks(db),'editions':{},'gaps':{},'Matthew':{}}
    for i,key in enumerate(('IT','VT','ZL')):
        blocks=D.closed(db[0 if i==1 else i])[0]
        result['editions'][key]=detail(db[i],blocks,i==0)
        print(key,result['editions'][key]['P0'],result['editions'][key]['markers'])
    for n in [1,2,3]:
        h='IT+VT+ZL'.split('+')
        result['gaps']['+'.join(h[:n])]={br:gaps(db[:n],br=='paragraph') for br in ('face','paragraph')}
    for tag in ('eBible','VulSearch'):result['Matthew'][tag]=clauses(P,tag)
    (fetch.HERE/'joined.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(result['Matthew'])
if __name__=='__main__':main(Path(sys.argv[1]))
