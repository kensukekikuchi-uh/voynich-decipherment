"""Independent IVTFF/author packet check, exact nulls, and frozen author-output comparison."""
import csv
import itertools as it
import json
import math
import re
import sys
from collections import Counter,defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import random
from lxml import html

DISC=(1,0,1,1,2)
TEST=(3,5,8)
NAMES=[('ZL','ZL3b-n.txt'),('IT','calendar/IT2a-n.txt'),('RF','calendar/RF1b-er.txt')]
FOLIOS={f'f{i}{side}' for i in range(75,85) for side in 'rv'}
MOVE=['<->','<~>']
DOTS=re.compile(r'[.,\s]+')

def digest(data):
    if isinstance(data,str):
        data=data.encode('utf-8')
    return sha256(data).hexdigest()

def take_author(path):
    # Only the five Raw lines and header association; no meanings or instruction text.
    doc=html.fromstring(path.read_bytes())
    s=doc.xpath('//div[contains(@class,"notranslate") and contains(@class,"plain")]')
    assert len(s)==1
    folios=s[0].text_content().split(chr(12))
    result=[]
    for row,ordinal in enumerate((106,108,110,112,114),1):
        text=folios[ordinal-1]
        assert f'# LINE {row} - BALN-f75r-{row:02d}' in text
        raw=text.split('**Raw:**',1)[1].split(chr(96),2)[1]
        seg=[a.strip() for a in raw.split('|')]
        sep=seg.index('<->')
        h=[flatten(''.join(half)) for half in (seg[:sep],seg[sep+1:])]
        result.append((ordinal,seg.count('qok'),h))
    return result

def lexfile(path):
    pages=defaultdict(list)
    for line in path.read_bytes().decode('latin-1').splitlines():
        key,end,raw=line.lstrip().partition('>')
        if not end or not key.startswith('<f') or '. ' in key:
            continue
        p,sep,num=key[1:].partition('.')
        if not sep or p not in FOLIOS: continue
        n,sep,k=num.partition(',')
        if not sep or not n.isdigit(): continue
        typ=k.split(';',1)[0][1:]
        sig=k[0]
        if not typ.startswith('P') or sig=='!':
            continue
        assert not raw.rstrip().endswith('/'), (p,n)
        pages[p].append((int(n),typ,raw.strip()))
    assert set(pages)==FOLIOS
    return pages

def standardize(s):
    for sep in MOVE:
        s=s.replace(sep,' ')
    s=re.sub('<[^>]*>','',s)
    return re.sub('@[0-9]{3};','!',s).translate(str.maketrans('','','{}'))

def versions(s):
    m=re.search(r'\[([^\[\]]*)\]',s)
    if not m:
        yield s
    else:
        for a in re.split(r'[:|]',m[1]):
            yield from versions(s[:m.start()]+a+s[m.end():])

def primary(s):
    return next(versions(standardize(s)))

def flatten(s):
    return DOTS.sub('',primary(s))

def observation(s):
    rs=list(versions(standardize(s)))
    a=rs[0]
    segmented=tuple(w for w in DOTS.split(a) if w)
    flat=[DOTS.sub('',k) for k in rs]
    flavor=lambda t: sum(t[i]=='q' and t[i+1] in 'oa' and t[i+2] in 'kt' for i in range(len(t)-2))
    return dict(plain=sum(x=='qok' for x in segmented),word_inside=sum(x.count('qok') for x in segmented),
                loosen_literal=max(t.count('qok') for t in flat),permissive=max(map(flavor,flat)),
                max_q=max(t.count('q') for t in flat),unknown=a.count('?'),rare=a.count('!'))

def compare_anchors(f75,author):
    candidates=[]
    for first in range(len(f75)-len(author)+1):
        comp=[]
        for offset,(_,_,halves) in enumerate(author):
            n,_,data=f75[first+offset]
            two=re.split(r'<[-~]>',data)
            if len(two)!=2:
                break
            for j,s in enumerate(two):
                y=flatten(s); goal=halves[j]
                if y==goal:
                    result='exact'
                else:
                    pos=[k+1 for k in range(len(y)+1) if y[:k]+'e'+y[k:]==goal]
                    result=pos if pos else None
                comp.append([n,"LR"[j],result])
        if len(comp)==10 and all(x[2] for x in comp): candidates.append(comp)
    return candidates

def window(s,n):
    return [tuple(s[i:i+n]) for i in range(len(s)-n+1)]

def recurrence(s):
    return all(a+b==c for a,b,c in zip(s,s[1:],s[2:]))

def counts(pages,drop_float=False):
    per={}
    five=[]
    eight=[]
    three=[]
    for f,rows in pages.items():
        vw=[observation(raw)['word_inside'] for _,kind,raw in rows if not (drop_float and kind=='Pb')]
        per[f]=vw
        five+=window(vw,5)
        eight+=window(vw,8)
        three+=window(vw,3)
    return dict(
        pages=len(per),lines=sum(map(len,per.values())),windows5=len(five),windows8=len(eight),windows3=len(three),
        disc=five.count(DISC),nonzero_recurrence=sum(x[:2]!=(0,0) and recurrence(x) for x in five),
        zero5=five.count((0,)*5),strict_tail_among_all3=three.count(TEST),
        strict_tail_among8=sum(x[-3:]==TEST for x in eight),strict8=eight.count(DISC+TEST),
        complete_first5_among8=sum(x[:5]==DISC for x in eight),six_equals_three=sum(x[5]==3 for x in eight),
        line_counts=per,
    )

def exact_occurrence(counts,pat=DISC):
    L=len(pat);n=sum(counts.values()); need=Counter(pat)
    assert not any(pat[:m]==pat[-m:] for m in range(1,L))
    upper=min(n//L,*[counts[x]//a for x,a in need.items()])
    ans=Q(0)
    for k in range(1,upper+1):
        num=math.comb(n-(L-1)*k,k)*math.prod(math.perm(counts[x],a*k) for x,a in need.items())
        p=Q(num,math.perm(n,L*k))
        ans+=p if k%2 else -p
    return ans

def controls_cpp(pages):
    # "cpp" here means Combined Probability of Pattern; not a C++ program.
    faces={}
    pzero=Q(1)
    for f,v in pages.items():
        hist=Counter(v)
        chance=exact_occurrence(hist)
        pzero*=1-chance
        faces[f]={'n':len(v),'histogram':dict(hist),'p_any_fixed_fraction':str(chance),'p_any_fixed':float(chance)}
    # bracket checks with small complete permutation enumeration.
    checks=[]
    for pat,multiset in [((0,1,2),(0,0,1,1,2,2)),(DISC,(0,0,1,1,1,1,2,2))]:
        poss=set(it.permutations(multiset))
        yes=sum(pat in window(a,len(pat)) for a in poss)
        q=exact_occurrence(Counter(multiset),pat)
        assert Q(yes,len(poss))==q
        checks.append(dict(pattern=pat,total=len(poss),hits=yes,match=str(q)))
    return {'expected': float(1-pzero),'frac':str(1-pzero),'faces':faces,'controls':checks}

def sim(pages):
    r=random.Random(75394)
    ret=Counter()
    vals=list(pages.values())
    for _ in range(10000):
        flags=set()
        for row in vals:
            a=row.copy()
            r.shuffle(a)
            five=window(a,5)
            eight=window(a,8)
            if DISC in five: flags.add('exact5')
            if any(w[:2]!=(0,0) and recurrence(w) for w in five): flags.add('nonzero5')
            if any(w[-3:]==TEST for w in eight): flags.add('tail8')
            if DISC+TEST in eight: flags.add('strict8')
        ret.update(flags)
    return {k:ret[k] for k in ('exact5','nonzero5','tail8','strict8')}

def iid():
    seq=list(it.product((0,1,2),repeat=5))
    allowed=[x for x in seq if recurrence(x)]
    f={
        'all_recurrences':Q(len(allowed),len(seq)),
        'nonzero_conditional':Q(len(allowed)-1,len(seq)-1),
        'fixed_sequence_only':Q(seq.count(DISC),len(seq)),
        'given_first_two':Q(sum(x[:2]==(1,0) for x in allowed),sum(x[:2]==(1,0) for x in seq)),
    }
    from scipy.stats import binom
    return {
        'solutions':allowed,
        'frac':{k:str(p) for k,p in f.items()},'p':{k:float(p) for k,p in f.items()},
        'bonf19_for_unconditional_and_nonzero':{k:float(f[k]*19) for k in ('all_recurrences','nonzero_conditional','fixed_sequence_only')},
        'simulation_100000_at_most_320_hits':{k:float(binom.cdf(320,100000,float(p))) for k,p in f.items() if k!='given_first_two'},
    }

def main():
    root,old,author_path,out=map(Path,sys.argv[1:5])
    frozen=json.loads((old/'output.json').read_text())
    auth=take_author(author_path)
    archived=list(csv.DictReader((old/'ANCHORS.tsv').open(),delimiter='\t'))
    independently=[]
    for page,j,halves in auth:
        for side,s in zip('LR',halves):
            independently.append((str(len(s)),digest(s)))
    assert independently==[(t['length'],t['author_normalized_SHA256']) for t in archived]
    result=dict(author_source_sha256=digest(author_path.read_bytes()),
                author_counts=[d[1] for d in auth],anchor_sha_confirmed=len(archived),
                numeric=iid(),versions={})
    for key,file in NAMES:
        p=root/file
        allrows=lexfile(p)
        focal=allrows.pop('f75r')
        obs={i:observation(raw) for i,_,raw in focal}
        per=counts(allrows); leave=counts(allrows,True)
        cv=frozen['versions'][key]
        for k,v in (('other19',per),('other19_normal_without_floating',leave)):
            u=cv[k]
            assert (v['pages'],v['lines'],v['windows5'],v['windows8'])==(u['pages'],u['lines'],u['n5'],u['n8'])
            assert (v['disc'],v['nonzero_recurrence'],v['strict_tail_among8'],v['strict8'])==tuple(len(u['statistic'][x]) for x in ('seed5','any5','tail3','seedPlusTail8'))
        rec={ 'sha256':digest(p.read_bytes()),'anchor_alignment':compare_anchors(focal,auth),
              'f75r_loci':len(focal),'f75r_P0':sum(ty=='P0' for _,ty,_ in focal),
              'max_q':max(o['max_q'] for o in obs.values()),
              'max_unk_first8':max(o['unknown'] for k,o in list(obs.items())[:8]),
              'max_unk_all':max(o['unknown'] for o in obs.values()),
              'max_values_screen':{k:max(o[k] for o in obs.values()) for k in ('word_inside','loosen_literal','permissive')},
              'first8':dict(it.islice(obs.items(),8)),
              'other_all':{k:v for k,v in per.items() if k!='line_counts'},
              'other_no_float':{k:v for k,v in leave.items() if k!='line_counts'}}
        for n,here in obs.items():
            orig=cv['f75r_all'][f'f75r.{n}']
            assert tuple(here[x] for x in ('plain','word_inside','loosen_literal','permissive','max_q'))==tuple(orig[x] for x in ('plain','in_word','no_spaces_high','permissive_flavor','q_high'))
        if key=='ZL':
            val=sim(per['line_counts'])
            assert list(val.values())==[cv['other19_shuffle_all']['hit_count'][m] for m in ('seed5','any5','tail3','seedPlusTail8')]
            rec['shuffle_same_setup']=val
            rec['shuffle_inclusion_exclusion']=controls_cpp(per['line_counts'])
            rec['shuffle_inclusion_exclusion_no_float']=controls_cpp(leave['line_counts'])
            rec['f75r_L6_pool']=dict(all_P=[sum(o['word_inside']==3 for i,o in list(obs.items())[5:]),len(obs)-5],
                strict_P0=[sum(obs[n]['word_inside']==3 for n,ty,_ in focal[5:] if ty=='P0'),sum(ty=='P0' for n,ty,_ in focal[5:])])
        result['versions'][key]=rec
    out.write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+'\n')

if __name__=='__main__': main()
