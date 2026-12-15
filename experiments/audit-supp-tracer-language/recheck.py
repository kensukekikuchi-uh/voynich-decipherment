"""Independent R46 audit, stdlib, no published program execution, no original changes."""
import argparse
import hashlib
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json, re
from collections import Counter,defaultdict
from itertools import combinations,pairwise
from math import log2
from statistics import median

BAD={'f1r#1','f104v#1'}
WANTED=('ytedy','yt','daiin')
CAL={'f100r#1','f26r#2'}
SPANS=re.compile(r'<[^>]*>|\{[^}]*\}|\[[^\]]*\]')
FLAG=re.compile(r'^<(f\d+[rv]\d*|fRos)\.(\d+),.([^>]+)>\s*(.*)$')
HEADER=re.compile(r'^<f(?:\d+[rv]\d*|Ros)>\s*<!')
CODE=re.compile(r'@\d{3};')
FIGURES={'f26r#2':('f26r.2','138'),'f100r#1':('f100r.12','168')}
SOURCES={'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-e.txt','ER':'calendar/RF1b-er.txt'}
INPUT_HASH={
    'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'calendar/IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'calendar/RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
    'calendar/RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
    'round3-star-geometry/lines.json':'9494babd0998c404ee29e285b2e7f9cfeb67ccec5fedf4fba5c0010f9b068c1b',
    'round3-star-geometry/margins.json':'7f6ab29bcdd758aedaec4e45cc9e356b6e1253ae1a39decc3467662874c4f3f6',
}

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def readsrc(path):
    tag=None
    out=[]
    for ln in path.read_text().splitlines():
        if HEADER.match(ln):
            tag=re.search(r'\$I=([^ >]+)',ln)[1]
            continue
        if not (m:=FLAG.match(ln)):
            assert not ln.startswith(('<f','/')),ln
            continue
        page,i,part,raw=m.groups()
        out.append((page,i,part,tag,raw))
    return out

class SpansOnly(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active=None
        self.gap=''
        self.result=[]
    def handle_starttag(self,tag,attrs):
        if tag!='span':return
        cls=dict(attrs).get('class')
        assert self.active is None
        self.active=[str(cls),'',self.gap]
        self.gap=''
    def handle_endtag(self,tag):
        if tag=='span' and self.active is not None:
            cls,value,gap=self.active
            self.result.append((cls,value.strip().strip('[]{}()').strip(),gap))
            self.active=None
    def handle_data(self,value):
        if self.active is not None:
            self.active[1]+=value
        else:
            self.gap+=value

def web(data):
    d={}
    for card in data.split('<div class="page-card">')[1:]:
        face=re.search(r'<span class="page-num">([^<]+)</span>',card)[1].strip()
        for i,row in enumerate(card.split('<div class="page-row">')[1:],1):
            var=re.search(r'<div class="vm">([^<]+)</div>',row)[1].split()
            dec=re.search(r'<div class="dec">(.*?)</div>',row,flags=re.S)[1]
            parser=SpansOnly()
            parser.feed(dec);parser.close()
            d[f'{face}#{i}']=(var,parser.result)
    book=data.split('<section id="key">',1)[1].split('</section>',1)[0]
    tbs=re.findall(r'<table class="key-table">(.*?)</table>',book,flags=re.S)
    kv=defaultdict(set)
    counts=[]
    for section in tbs:
        r=re.findall(r'<tr><td class="(.*?)">([^<]+)</td><td class="(.*?)">([^<]+)</td></tr>',section)
        counts.append(len(r))
        for c,w,cc,z in r:
            assert c==cc
            kv[w.strip()].add((f'{cc}:{unescape(z).split(chr(8594),1)[1].strip()}',))
    return d,kv,counts

def norm(s,mode='brackets'):
    if mode=='literal':
        return re.findall(r'[a-z]+|[0-9]+',s)
    if mode=='gap_only_minus':s=s.replace('<->',' ')
    if mode=='gap_both':s=re.sub(r'<[-~]>',' ',s)
    if mode=='brace_retained':s=s.replace('{','').replace('}','')
    if mode=='preferred_unknown_removed':
        s=re.sub(r'\[([^:\]]+)(?::[^\]]*)?\]',r'\1',s).replace('?','')
    return re.findall(r'[a-z0-9]+',SPANS.sub('',s))

def source_comparison(allweb,src):
    rows=defaultdict(list)
    for f,i,k,_,raw in src:
        if k=='P0':
            rows[re.sub(r'\d+$','',f)].append((f+'.'+i,raw))
    results={}
    for mode in ('literal','brackets','gap_only_minus','gap_both','brace_retained','preferred_unknown_removed'):
        summary={a:[0,0,0,0]for a in ('pilot','hold','other10')}
        anchors={}
        for q,(want,_) in allweb.items():
            f,i=q.split('#'); j=int(i)-1
            pars=rows[f]
            s=[norm(row,mode)for _,row in pars]
            equal=j<len(s) and s[j]==want
            found=[pars[k][0]for k in range(len(s))if s[k]==want]
            shift=bool(s and s[(j+1)%len(s)]==want)
            sample=['pilot']if q in CAL else ['hold']+(['other10']if f not in ('f26r','f100r')else[])
            for label in sample:
                summary[label]=[a+b for a,b in zip(summary[label],(1,equal,bool(found),shift))]
            if q in CAL:
                anchors[q]={'ordinal':pars[j][0],'match':equal,'on_face':found,
                            'codes':CODE.findall(pars[j][1]),
                            'is_expected_decimal':FIGURES[q][1] in s[j]}
        results[mode]={'summary':summary,'anchors':anchors}
    values=Counter()
    no56=0
    for f,i,k,_,raw in src:
        raw=re.sub(r'<[^>]*>',' ',raw)
        values.update(CODE.findall(raw))
        no56+=int('56' in re.findall(r'[a-z0-9]+',CODE.sub('?',raw)))
    return {'comparison':results,'rare_codes':{x:values[x]for x in ('@138;','@168;')},'literal_token_56_loci':no56}

def words(raw,new=False,gap=','):
    signal=r'<([-~%$])>' if new else r'<([-%$])>'
    # use a boundary sentinel before deleting other comments
    raw=re.sub(signal,'\u001f',raw)
    raw=SPANS.sub(lambda m:'?' if m[0][0] in '[{' else '',raw)
    raw=CODE.sub('?',raw)
    if gap==',':raw=raw.replace(',','.')
    else:raw=raw.replace(',','')
    return [x for s in raw.split('\u001f') if (x:=re.findall(r'[^.\s]+',s))]

def markers(arr):
    n=0; e=0; near=0; edge_base=0; base=0; forms=Counter()
    for s in arr:
        base+=len(s)
        edge_base+=min(2,len(s))
        for i,w in enumerate(s):
            if w not in WANTED:continue
            forms[w]+=1
            n+=1
            dist=min(i,len(s)-i-1)
            e+=dist==0
            near+=dist<=1
    return {'markers':n,'edge':e,'one_word':near,'wordgroups':base,'edge_wordgroups':edge_base,'forms':forms,'additions_needed_for_gt_80':n*4//5+1-e if n else None}

def report_p2(pages,unknown):
    groups={}
    for name,drop in [('all',False),('exclude_demo_leaves',True)]:
        rows=[r for r in pages if r[2]=='P0' and (not drop or re.match(r'(f\d+)',r[0])[1]not in unknown)]
        groups[name]={'P0_rows':len(rows),'tilde_loci':[f'{r[0]}.{r[1]}'for r in rows if '<~>' in r[-1]]}
        for new in [False,True]:
            for gap in [',','']:
                src=[s for r in rows for s in words(r[-1],new,gap)]
                groups[name][('both'if new else 'original')+('_split'if gap else '_join')]=markers(src)
    return groups

def h(seq):
    s=sum(seq.values())
    return -sum(n/s*log2(n/s)for n in seq.values())
def ent(token_seqs):
    fullts=[''.join(g)for g in token_seqs if g]
    spaces=[' '.join(g)for g in token_seqs if g]
    variants={'stream':[''.join(fullts)],'row':fullts,'word':[x for y in token_seqs for x in y],
              'row_with_spaces':spaces}
    r={}
    for key,seq in variants.items():
        letters=Counter(x for b in seq for x in b)
        rev=Counter(x for b in reversed(seq) for x in b[::-1])
        assert letters==rev
        p=[(a,b)for s in seq for a,b in pairwise(s)]
        f=Counter(p); lf=Counter(a for a,b in p); rf=Counter(b for a,b in p)
        conditional_f=h(f)-h(lf)
        conditional_rev=h(Counter((b,a)for a,b in p))-h(rf)
        assert abs(conditional_f - conditional_rev - (h(rf)-h(lf)))<1e-12
        r[key]={'units':sum(letters.values()),'H0':round(h(letters),10),'H0_drop':round(h(letters)-h(rev),10),
                'pairs':len(p),'conditional_drop':round(conditional_f-conditional_rev,10)}
    return r
def report_p3(rows):
    out={}
    for label in ('P0','all'):
        picked=[a for a in rows if a[3]=='P' and (label=='all' or a[2]==label)]
        seq=[]
        for r in picked:
            seq.append([t for g in words(r[-1],True)for w in g if (t:=''.join(re.findall('[a-z]+',w)))])
        out[label]={'panels':len(set(a[0]for a in picked)),'lines':len(seq),'values':ent(seq)}
    return out
def histogram_add(a,b):
    out=Counter()
    for i,x in a.items():
        for j,y in b.items():
            out[i+j]+=x*y
    return out

def geom(r3,rows):
    heights=json.loads((r3/'lines.json').read_text())['lines']
    points=json.loads((r3/'margins.json').read_text())
    pages={}; htotal=Counter({0:1}); whole=Counter()
    for f in [f'f{i}{x}'for i in (105,106,113,114)for x in 'rv']:
        ys=heights[f]; src=[a for a in rows if a[0]==f and a[2]=='P0']
        assert [int(a[1]) for a in src]==[row[0]for row in ys]
        ds=median(b[1]-a[1]for a,b in pairwise(ys) if a[1] and b[1] and b[1]>a[1])
        hits={}
        for y in points[f]:
            diff,j=min((abs(y-q[1]),k)for k,q in enumerate(ys)if q[1])
            if diff<=ds*.60 and (j not in hits or diff<hits[j]):hits[j]=diff
        ls=[[t for x in words(a[-1],True)for t in x]for a in src]
        patt=[(i,j,len(y))for i,y in enumerate(ls)for j,t in enumerate(y)if t in WANTED]
        def local_score(selected):
            near={q for p in selected for q in range(max(0,p-1),min(len(src),p+2))}
            return {'markers':len(patt),'same_first':sum(i in selected and j==0 for i,j,k in patt),
                    'same_edge':sum(i in selected and j in (0,k-1)for i,j,k in patt),
                    'near_edge':sum(i in near and j in (0,k-1)for i,j,k in patt),
                    'near_all':sum(i in near for i,j,k in patt)}
        c=local_score(hits)
        c.update(lines=len(src),groups=sum(map(len,ls)),stars=len(points[f]),mapped=len(hits),
                 mapped_tag=sum(bool(ys[k][4]) for k in hits),
                 mapped_near_tag=sum(any(ys[j][4]for j in range(max(0,k-1),min(len(src),k+2)))for k in hits),
                 mapped_with_marker=sum(any(x in WANTED for x in ls[k])for k in hits),
                 mapped_near_marker=sum(any(x in WANTED for j in range(max(0,k-1),min(len(src),k+2))for x in ls[j])for k in hits))
        k=len(points[f])-len(hits)
        upp=[local_score(set(hits)|set(q))for q in combinations(sorted(set(range(len(src)))-set(hits)),k)]
        c.update(near_edge_upper=max(x['near_edge']for x in upp),near_all_upper=max(x['near_all']for x in upp))
        score=Counter(local_score({(p+d)%len(src) for p in hits})['near_edge']for d in range(len(src)))
        htotal=histogram_add(htotal,score)
        pages[f]=c; whole.update(c)
    n=sum(htotal.values()); p=sum(y for x,y in htotal.items()if x>=whole['near_edge'])/n
    return {'by_face':pages,'total':whole,'exact_phase_expectation':round(sum(x*y for x,y in htotal.items())/n,8),'exact_phase_upper_tail':round(p,10)}

def no_mismatch(triples,grouped,lower):
    output=[]
    for cls,v,gap in triples:
        z=v.casefold() if lower else f'{cls}:{v}'
        if grouped and output and not gap.isspace():
            output[-1]+='|'+z
        else:
            output.append(z)
    return output

def possible(tokens,outputs,domains):
    is_constrained=any(k in domains for k in tokens)
    if len(outputs)<len(tokens):return (False,[],is_constrained)
    loose=False;solved=[]
    for ends in combinations(range(1,len(outputs)),len(tokens)-1):
        cuts=(0,)+ends+(len(outputs),)
        assignments=[tuple(outputs[i:j])for i,j in pairwise(cuts)]
        if any(k in domains and val not in domains[k]for k,val in zip(tokens,assignments)):continue
        loose=True
        r=dict(zip(tokens,assignments))
        if all(val==r[k]for k,val in zip(tokens,assignments)):
            solved.append(r)
    return loose,solved,is_constrained
def joint_satisfiable(rows):
    if not rows:return True
    use=Counter(w for solutions in rows for w in solutions[0])
    r=[]
    for solutions in rows:
        r.append({frozenset((w,z)for w,z in d.items()if use[w]>1)for d in solutions})
    def solve(left,existing):
        if not left:return True
        compatible=[{assignment for assignment in opts if all(w not in existing or existing[w]==z for w,z in assignment)}for opts in left]
        if any(not q for q in compatible):return False
        idx=min(range(len(compatible)),key=lambda i:len(compatible[i]))
        return any(solve(compatible[:idx]+compatible[idx+1:],existing|dict(a))for a in compatible[idx])
    return solve(r,{})
def codebook(d,known):
    modes={}
    for group,clean,lower in [(False,False,False),(False,True,False),(True,True,False),(True,True,True)]:
        occupancy=defaultdict(Counter)
        occurrences=defaultdict(list)
        units={k:(v,no_mismatch(z,group,lower))for k,(v,z)in d.items()if not clean or k not in BAD}
        n=p=0
        for tag,(w,z) in units.items():
            if len(w)!=len(z):continue
            n+=1; p+=len(w)
            for a,b in zip(w,z):
                occupancy[a][(b,)]+=1
                occurrences[a].append((re.match(r'f\d+',tag)[0],(b,)))
        collisions={w:sum(q.values())-max(q.values()) for w,q in occupancy.items() if len(q)>1}
        pred=[(b,{xx for ff,xx in vals if ff!=f})for vals in occurrences.values()for f,b in vals]
        pred=[(v,u)for v,u in pred if len(u)==1]
        t=Counter();sols=[]
        for k,(v,z) in units.items():
            if len(v)==len(z):continue
            loose,sol,_=possible(v,z,occupancy)
            t.update({'tested':1,'groups':len(v),'known_groups':sum(w in occupancy for w in v),
                      'singleton_groups':sum(len(occupancy.get(w,{}))==1 for w in v),
                      'loose':int(loose),'strict':int(bool(sol))})
            if sol:sols+= [sol]
        key_known=({w:{tuple(x.split(':',1)[-1].casefold()for x in val) for val in vv}for w,vv in known.items()}if lower else known)
        q=Counter();feasible=[]
        for k,(v,z) in units.items():
            a,b,c=possible(v,z,key_known)
            q.update({'tested':1,'known_rows':int(c),'known_groups':sum(w in key_known for w in v),'groups':len(v),
                      'strict':int(bool(b)),'strict_with_constraint':int(bool(b) and c)})
            if b:feasible+=[b]
        modes[str((group,clean,lower))]={'equal_rows':n,'equal_positions':p,'equal_types':len(occupancy),
               'colliding_types':len(collisions),'min_changes':sum(collisions.values()),'cross_leaf_unique_total':len(pred),
               'cross_leaf_equal':sum(v in u for v,u in pred),'transfer_counts':t,'transfer_joint':joint_satisfiable(sols),
               'public_key':q,'public_key_joint':joint_satisfiable(feasible),
               'f26r_3_length':list(map(len,units['f26r#3']))}
    return modes

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('root',type=Path);p.add_argument('html',type=Path)
    x=p.parse_args()
    assert sha(x.html)=='8683ea411c2acb5aed58b1e706439cb5e5ef97c1730b5de8b5d57c09d719ba51'
    for item,expect in INPUT_HASH.items():
        assert sha(x.root/item)==expect, item
    data,kv,counts=web(x.html.read_text())
    src={k:readsrc(x.root/v)for k,v in SOURCES.items()}
    demo_leaves={re.match(r'f\d+',k)[0]for k in data}
    mkey={'ytedy':'BEGIN_STEP','yt':'STEP','daiin':'PROCEED'}
    directly_aligned=Counter()
    for v,spans in data.values():
        if len(v)!=len(spans):continue
        for w,(c,value,_)in zip(v,spans):
            if w in mkey:
                directly_aligned['opportunities']+=1
                directly_aligned['correct']+=int(c=='marker' and value==mkey[w])
    nums=[(q,i+1,x)for q,(v,_) in data.items()for i,x in enumerate(v)if re.fullmatch('[0-9]+',x)]
    r={'web':{'faces':len({k.split('#')[0]for k in data}),'leaves':len(demo_leaves),'rows':len(data),
           'groups':sum(len(v)for v,_ in data.values()),'keys_by_table':counts,'key_types':len(kv),
           'ambiguous_key_types':sorted(k for k,v in kv.items()if len(v)>1),'decimal':nums,
           'colored_numeric_spans':sum(c=='num'for v,t in data.values()for c,_,_ in t),
           'marker_edges':markers(v for v,_ in data.values()),'marker_slots':directly_aligned},
       'fingerprint':{k:source_comparison(data,v)for k,v in src.items()},
       'P2':{k:report_p2(src[k],demo_leaves)for k in ('ZL','IT')},
       'P2_geometry':geom(x.root/'round3-star-geometry',src['ZL']),
       'P3':{k:report_p3(src[k])for k in ('IT','ZL')},
       'codebook':codebook(data,kv)}
    print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2))
