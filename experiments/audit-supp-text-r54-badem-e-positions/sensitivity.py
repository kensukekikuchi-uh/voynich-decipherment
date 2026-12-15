#!/usr/bin/env python3
"""Independent reproduction of literal e-run denominators and conditional local nulls."""
from collections import Counter
from pathlib import Path
from functools import lru_cache
from hashlib import sha256
from fractions import Fraction as Q
from lxml import html
import json,re,sys

FROZEN={'badem-v3.html':'96013a047ac523f238020d0a16302e89a01822b012e2ad520dad9535faa169d4',
 'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
 'VT0e-n.txt':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'}
BASE=set((1,2,3,6,10,39,43,72,73,86,104,108))|set(range(75,85))
P0=re.compile(r'^<(f(\d+)[rv][1-6]?)\.(\d+),([@+*=])P0>')
HDR=re.compile(r'^<(f(\d+)[rv][1-6]?)>')
CITE=re.compile(r'(?<![A-Z0-9])(?:F|FOLIOS?\s+|FOL\.\s*)([0-9]{1,3})[RV][1-6]?(?![A-Z0-9])',re.I)
CORE=set('a l y i o r k s p f d t e n q ckh cth cph cfh ch sh'.split())
START='qo cph cfh cth ckh k t p f ch sh r l o y'.split()
RECV='d y s r l k t cth p a ar aiin ain o'.split()
PREV=('al','ar','ol')

@lru_cache(None)
def letters(w):
    if w is None or not re.fullmatch('[a-z]+',w):return ()
    i=0; a=[]
    while i<len(w):
        k=next((w[i:i+q] for q in (3,2,1) if i+q<=len(w) and w[i:i+q] in CORE),None)
        if k is None:return ()
        a.append(k);i+=len(k)
    return tuple(a)
LEFT_CODES={letters(r) for r in START}; RIGHT_CODES={letters(r) for r in RECV}

def marked_blocks(raw):
    u=re.sub(r'<->|<!plant[^>]*>','\v',raw,flags=re.I)
    u=re.sub(r'<[$%]>','',u)
    def tag(m):
        return '#' if m.start()>0 and m.end()<len(u) and re.fullmatch('[a-z]',u[m.start()-1]) and re.fullmatch('[a-z]',u[m.end()]) else ''
    u=re.sub(r'<![^>]*>',tag,u)
    return [tuple(w.strip() for w in x.split('.') if w.strip()) for x in u.split('\v')]

def author_file(p):
    d=html.fromstring(p.read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
    units=[n.text_content() for n in d.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," plain ")]') if 'Syntactic Transition Formula' in n.text_content()]
    assert len(units)==1 and 'Version: 3' in units[0]
    s=' '.join(units[0].split());v=s.split('Syntactic Transition Formula of the Condenser Operator',1)[1].split('Formal Pre-Decision Rule',1)[0]
    assert '('+', '.join(START)+')' in v and '('+', '.join(RECV)+')' in v
    assert all('-'+u in v.split('Position Type B',1)[1] for u in PREV)
    hits={};
    for m in CITE.finditer(s): hits.setdefault(int(m[1]),set()).add(m[0])
    ends=[(int(m[1]),int(m[2])) for m in re.finditer(r'(?i)\b(?:f|folios?\s+|fol\.\s*)(\d{1,3})[rv][1-6]?\s*[–—-]\s*(?:f|folios?\s+)?(\d{1,3})[rv][1-6]?\b',s)]
    assert (103,116) in ends
    return {'numbers':sorted(hits),'other_than_22_predeclared':{k:sorted(v) for k,v in hits.items() if k not in BASE},
            'explicitly_found_ranges':ends,'union':sorted(BASE|set(hits))}

def segment_info(w,i,j,prev):
    l,r=w[:i],w[j:]; size=j-i
    if l:
        left=any(l.endswith(x) for x in START)
        left_tokens=any(letters(l)[-len(x):]==x for x in LEFT_CODES)
        kind='middle' if r else 'terminal'
    elif size==1:
        left=left_tokens=False; kind='initial_single'
    else:
        left=left_tokens=prev.endswith(PREV) if prev is not None and letters(prev) else None
        kind='initial_multi'
    right=any(r.startswith(x) for x in RECV)
    right_tokens=any(letters(r)[:len(x)]==x for x in RIGHT_CODES)
    return l,r,left,right,left_tokens,right_tokens,kind

def track(t,left,right):
    t['total']+=1
    if left is None:t['left_and_bilateral_unknown']+=1
    else:
        t['left_known']+=1
        t['left_gets_false' if not left else 'left_gets_true']+=1
        t['both_gets_true' if left and right else 'both_gets_false']+=1

def quantify(obs):
    n=len(obs);k=sum(a for a,p,k in obs);e=sum((p for a,p,k in obs),Q())
    return {'n':n,'observed':k,'expected_exact':str(e),'expected_rate':float(e/n) if n else None,
            'observed_rate':k/n if n else None,'available_slots':sum(k for a,p,k in obs)}

def inside_cases(l,r):
    u=letters(l);v=letters(r); z=u+v; want=len(u); allp=[]
    for i in range(1,len(z)):
        if z[i-1]=='e' or z[i]=='e':continue
        a,b=''.join(z[:i]),''.join(z[i:]);both=a.endswith(tuple(START)) and b.startswith(tuple(RECV));allp.append((i,both))
    here=next(q for i,q in allp if i==want)
    k=(2*want>len(z))-(2*want<len(z));half=[q for i,q in allp if (2*i>len(z))-(2*i<len(z))==k]
    return here,tuple(q for i,q in allp),tuple(half)

def analysis(file,excluded):
    E=set(excluded); T=Counter(); modes={n:Counter() for n in ('literal','both_edges_at_glyph_boundaries')};
    allheads=set(); have=set(); avail=set(); with_runs=set(); S=Counter(); A=[]; H=[]; B=[]; types={}; change={}
    for source in file.read_text(encoding='latin1').splitlines():
        h=HDR.match(source)
        if h:allheads.add(int(h[2]))
        m=P0.match(source)
        if not m:continue
        fol,num,ln,sty=m.groups(); num=int(num); ln=int(ln); have.add(num)
        if num in E:continue
        T['input_P0_rows']+=1; S[sty]+=1; avail.add(fol)
        for b in marked_blocks(source[m.end():]):
            for k,w in enumerate(b):
                if not letters(w):T['marked_or_noncore']+=1;continue
                T['core_words']+=1
                prev=b[k-1] if k>0 else None
                for z in re.finditer('e+',w):
                    i,j=z.span(); n=j-i
                    if n>3:T['runs_4_plus']+=1;continue
                    with_runs.add(fol)
                    l,r,x,y,xt,yt,kind=segment_info(w,i,j,prev)
                    track(modes['literal'],x,y); track(modes['both_edges_at_glyph_boundaries'],xt,yt)
                    if (x,y)!=(xt,yt):change[(l,r,kind)]=change.get((l,r,kind),0)+1
                    if kind=='middle':
                        o,p,h=inside_cases(l,r); assert o==(x and y)
                        if len(p)>=2:
                            e=(int(o),Q(sum(p),len(p)),len(p));A.append(e);types.setdefault((w,i),e)
                        if len(h)>=2:H.append((int(o),Q(sum(h),len(h)),len(h)))
                    elif kind=='initial_multi' and r and y and prev is not None and letters(prev):
                        candidates=[v for j,v in enumerate(b) if j!=k and letters(v)]
                        if len(candidates)>=2:
                            B.append((int(x),Q(sum(v.endswith(PREV) for v in candidates),len(candidates)),len(candidates)))
    q={'present_source_physical_leaves':len(allheads),'excluded_present_physical_leaves':len(E&allheads),
       'excluded_P0_physical_leaves':len(E&have),'excluded_without_any_p0':sorted(E-have),
       'eligible_input_physical_leaves':len(have-E),'eligible_input_surfaces':len(avail),
       'surfaces_with_counted_runs':len(with_runs),'physical_leaves_with_counted_runs':len({re.match(r'f(\d+)',f)[1] for f in with_runs}),
       'eligibility':dict(T),'layout_symbol_counts':dict(sorted(S.items())), 'counts':{n:dict(c) for n,c in modes.items()},
       'literal_vs_glyph_boundary_difference':{'total':sum(change.values()),'unique_prefix_suffix_position':len(change)},
       'conditional_A_primary':quantify(A),'conditional_A_each_word_shape_and_index_once':quantify(list(types.values())),
       'conditional_A_keep_original_half_of_moved_word_skeleton':quantify(H), 'conditional_B_primary':quantify(B)}
    return q

def main():
    p=Path(sys.argv[1])
    for n,c in FROZEN.items():assert sha256((p/n).read_bytes()).hexdigest()==c,n
    a=author_file(p/'badem-v3.html'); original=set(a['union'])
    # Observed after reading the article/first result: f101r is an external illustration.
    # The paper refers generically to a Voynich section f103r–f116v. Our scopes vary independently.
    scopes={'saved_literal_exclusion':sorted(original),
            'omit_external_caption_false_positive':sorted(original-{101}),
            'omit_external_caption_add_range_end_116':sorted((original-{101})|{116}),
            'omit_external_caption_exclude_full_named_range_103_116':sorted((original-{101})|set(range(103,117)))}
    results={k:{f:analysis(p/f,x) for f in FROZEN if f.endswith('.txt')} for k,x in scopes.items()}
    out={'applied_exclusions':a,'posthoc_scope_sensitivity':scopes,'each_modern_transcription_by_scope':results}
    print(json.dumps(out,indent=1,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':main()
