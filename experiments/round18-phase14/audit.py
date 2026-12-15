"""Phase 14 / 19 input audit; no vendor code, vocabulary or interpretation model."""
from pathlib import Path
import sys,re,hashlib,json
from collections import Counter,defaultdict
from fetch import fetch
ROOT=Path(sys.argv[1])
fetch(ROOT)
plan=Path('PLAN.md').read_bytes()
assert hashlib.sha256(plan).hexdigest()=='1765640f2a01127c09e7a5a30271f3b205cae5bd0c6cb5a8d10425faefc94ebb'
Q={key:re.findall('[a-z]+',body.split(' (')[0]) for key,body in re.findall(r'^(f[0-9a-z]+): (.+)$',plan.decode(),re.M)}
assert list(map(len,Q.values()))==[7,5,5,4]
Q['f70v2']=Q['f67r1']
pair=Q['f25v'][:2]
quartet=Q['f25v'][:4]
def parse(f):
    rows={}
    for line in f.read_text('latin1').splitlines():
        loc=re.fullmatch(r'<([^.> ]+)\.([^,>]+),.(..)>\s*(.*)',line)
        if loc:
            pg,n,t,s=loc.groups()
            key=pg+'.'+n
            if key in rows:raise ValueError(key)
            # Comments denoting exceptional gaps mark an unresolved region.
            s=re.sub(r'<![^>]*(?:gap|hole)[^>]*>', '.|.',s)
            s=re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>','',s)
            s=re.sub('<[~-]>','.',s)
            assert '<' not in s and '>' not in s
            rows[key]=(pg,t,s)
    return rows
def tokens(s,mode):
    if mode=='split':s=s.replace(',','.')
    elif mode=='join':s=s.replace(',','')
    elif mode=='strict':s=s.replace(',',',.,')
    else:raise ValueError(mode)
    return [w for w in re.split(r'[\s.]+',s) if w]
def flat(s):
    # Curly brackets may mark ligatures. Keep the letters, not the braces.
    return re.sub(r'[.,\s{}]','',re.sub(r'@\d+;','?',s))
def sure(s):
    return re.sub('[^a-z]','?',re.sub(r'\[[^]]*]','?',flat(s)))
def windows(words,pattern,wrap):
    m,n=len(pattern),len(words)
    if m>n:return []
    if wrap:words=words+words[:m-1]
    return [i for i in range(len(words)-m+1) if words[i:i+m]==pattern]
def distance(t,p,whole=False):
    # cost to any certain substring; '?'s are barriers, not ignored
    if not whole and '?' in t:return min(distance(r,p) for r in t.split('?'))
    row=list(range(len(t)+1)) if whole else [0]*(len(t)+1)
    for j,b in enumerate(p):
        nxt=[j+1]
        for i,a in enumerate(t):
            nxt.append(min(nxt[-1]+1,row[i+1]+1,row[i]+(a!=b)))
        row=nxt
    return row[-1] if whole else min(row)
def plausible(s,p):
    """Exact substring with bracket alternatives: any unknown = 0 or 1 letter, never fill full gaps.
    Code uses sets of attained prefix lengths. A match through a choice is a possibility only."""
    states={0}
    for chunk in re.findall(r'\[[^]]*]|.',flat(s)):
        result=set()
        for route in (chunk[1:-1].split(':') if chunk.startswith('[') else [chunk]):
            who=states.copy()
            for c in route:
                if c=='|':who={0}
                elif 'a'<=c<='z':who={0}|{i+1 for i in who if p[i]==c}
                else:who=who|{i+1 for i in who}
                if len(p) in who:return True
            result.update(who)
        states=result
    return False
def stats(rows,pattern):
    # Return eligible lines, component matches and exact-phrase locations.
    p=''.join(pattern)
    s=''.join(r[2] for r in rows.values())
    t=sure(s)
    assert t==''.join(sure(v[2]) for v in rows.values())
    out=dict(n=len(rows),categories=Counter(r[1] for r in rows.values()),
             clear_letters=len(t)-t.count('?'),barriers=t.count('?'))
    for mode in ('strict','split','join'):
        words={k:tokens(r[2],mode) for k,r in rows.items()}
        out[mode]=dict(components={w:sum(v.count(w) for v in words.values()) for w in sorted(set(pattern))},
            exact={k:[i+1 for i in a] for k,v in words.items() if (a:=windows(v,pattern,rows[k][1]=='Cc'))})
    wraps=[(k,v[2]) for k,v in rows.items() if v[1]=='Cc']
    out['joined']=dict(
        line_hits=[k for k,r in rows.items() if p in sure(r[2])],
        face_hits=t.count(p),
        circular_line_hits=[k for k,z in wraps if windows(sure(z),p,True)],
        face_loop=bool(windows(t,p,True)),
        possible_any=plausible(s+s,p) or any(plausible(z+z,p) for k,z in wraps),
        min_edits_clear_anywhere=distance(t,p),
        min_edits_one_line=min(distance(sure(v[2]),p) for v in rows.values()),
        min_edits_circular=min([distance(t+t[:2*len(p)],p)]+[distance(sure(z)*2,p) for k,z in wraps]))
    return out
def labelstats(rows,pattern):
    # Labels are unordered; do not concatenate all four claims into a sentence.
    char={k:sure(v[2]) for k,v in rows.items()}
    out={'n':len(rows),'categories':Counter(v[1] for v in rows.values())}
    for w in pattern:
        d={}
        d['exact_label']=[k for k,v in char.items() if v==w]
        for mode in ('strict','split','join'):
            d[mode]=[k for k,v in rows.items() if w in tokens(v[2],mode)]
        d['anywhere']=[k for k,v in char.items() if w in v]
        d['possible_anywhere']=[k for k,v in rows.items() if plausible(v[2],w)]
        d['diagnostic_across_rows']=w in ''.join(char.values())
        d['min_clear_substring']=min(distance(c,w) for c in char.values())
        d['min_clear_label']=min(distance(c,w,True) for c in char.values() if '?' not in c)
        out[w]=d
    return out

def corpus(rows):
    joined=defaultdict(str); byline={}
    for k,(pg,t,s) in rows.items():
        joined[pg]+=s
        byline[k]=s
    out={}
    for tag,pattern in [('quartet',quartet),('full',Q['f25v'])]:
        p=''.join(pattern)
        out[tag]={mode:[k for k,(pg,t,s) in rows.items() if windows(tokens(s,mode),pattern,t=='Cc')]
                  for mode in ('strict','split','join')}
        out[tag].update(clear_line=[k for k,s in byline.items() if p in sure(s)],
                        clear_face=[pg for pg,s in joined.items() if p in sure(s)],
                        possible_face_loop=[pg for pg,s in joined.items() if plausible(s+s,p)],
                        possible_cc_loop=[k for k,(pg,t,s) in rows.items() if t=='Cc' and plausible(s+s,p)])
    for mode in ('strict','split','join'):
        acc=[];counts=Counter()
        for k,(pg,t,s) in rows.items():
            w=tokens(s,mode)
            for i in windows(w,pair,False):
                remain=w[i+2:i+4]
                ok=len(remain)==2 and all(re.fullmatch('[a-z]+',e) for e in remain)
                after='.'.join(remain) if ok else None
                acc.append([k,i+1,after])
                if ok:counts[after]+=1
        out[mode]={'total':len(acc),'with_2_clear':sum(counts.values()),
                   'n_contexts':len(counts),'contexts':counts,'occurrences':acc}
    return out
def selftest():
    assert tokens('a.b,c.d<->e'.replace('<->','.'),'strict')==['a','b,',',c','d','e']
    assert distance('xxab?cxx','abc')==1 and distance('xxabcxx','abc')==0
    assert distance('abc','abc',True)==0 and distance('abdc','abc',True)==1
    assert plausible('a[e:b]c','abc') and plausible('a[x:]bc','abc')
    assert plausible('a?c','abc') and plausible('ab?c','abc') and not plausible('a|c','abc')
    assert not plausible('ab[x:y]c','abc') and not plausible('a[x:bc]d','abxd')
    assert windows(['a','b','c'],['c','a'],True)==[2] and not windows(['a','b','c'],['c','a'],False)
    assert windows('aaab','aa',False)==[0,1]
    faux={'g.1':('g','P0','.'.join(Q['f25v']))}
    assert stats(faux,Q['f25v'])['strict']['exact']=={'g.1':[1]}
    assert corpus(faux)['quartet']['clear_line']==['g.1']
    faux={'h.1':('h','Lt',Q['f77v'][0])}
    assert labelstats(faux,Q['f77v'])[Q['f77v'][0]]['exact_label']==['h.1']
selftest()
all_results={}
for code in ['IT2a','VT0e','ZL3b']:
    rows=parse(ROOT/(code+'-n.txt'))
    rec={'n_rows':len(rows),'n_faces':len({r[0] for r in rows.values()})}
    for pg,p in Q.items():
        sub={k:r for k,r in rows.items() if r[0]==pg}
        if pg=='f77v':
            for role in ('Lt','L','all'):
                rec[pg+'_'+role]=labelstats({k:r for k,r in sub.items() if role=='all' or r[1].startswith(role)},p)
        else:
            rec[pg]=stats(sub,p)
            if pg=='f25v':rec['f25v_4']=stats(sub,p[:4]);rec['f25v_2']=stats(sub,p[:2])
            if pg in ('f67r1','f70v2'):
                rec[pg+'_Cc']=stats({k:r for k,r in sub.items() if r[1]=='Cc'},p)
    rec['all']=corpus(rows)
    assert ['f77r.19',4,'qokar.qokeey'] in rec['all']['strict']['occurrences']
    all_results[code]=rec
    print(code,rec['n_rows'],rec['n_faces'])
    for key,a in rec.items():
        if key.startswith('f77v'):
            print(key,a['n'],{w:[len(a[w]['strict']),len(a[w]['possible_anywhere']),a[w]['min_clear_label']] for w in Q['f77v']})
        elif key.startswith('f'):
            z=a['joined']
            print(key,a['n'],list(a['strict']['components'].values()),z['min_edits_clear_anywhere'],z['min_edits_circular'],z['possible_any'])
    g=rec['all']
    print('entire corpus',g['quartet'],g['full'])
    print('doublets',[(mode,g[mode]['total'],g[mode]['with_2_clear'],g[mode]['n_contexts']) for mode in ['strict','split','join']])
Path('results.json').write_text(json.dumps(all_results,indent=1,sort_keys=True)+'\n')
