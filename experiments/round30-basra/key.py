"""Clean-room static-rule reimplementation. No author module import or eval.
Source logic Basra V2/V3 scripts/{h12,v14,v15,v16,v17}_decoder.py.
'standalone': decoder default, no glosses. 'released': dictionaries passed by
scripts/translate_book_v17.py. See README for limitations and tests."""
import re
from functools import lru_cache as cache
W='u uc ugala ugura ugæna ula ura uradena urula uta'.split()
T=str.maketrans('ēæī','eei')
V={'a':'a','y':'a','e':'e','i':'i','o':'u'}
C={'f':'c', 't':'t', 'p':'p','s':'s','r':'r','l':'l','n':'n'}
def h12(w):
    # greedy scan; marker 'X' separates a consonant from any following vowel
    # but is itself deleted, and does not count as a new syllable onset.
    items=[]; initial=True
    while w:
        n=1
        if w[:3]=='aii': tag,x,n='V','e',3
        elif w[:2]=='sh': tag,x,n='C','m',2
        elif w[:2]=='ch':
            f=w[2:3]
            # Historical code checks membership in a Python string: even
            # zero-length f counts, emitting the inherent vowel on final ch.
            if f and f not in 'dktps': w=w[2:]; continue
            tag,x,n='C',f,3
        elif w[0]=='c' and w[1:2] in set('fsktp'):
            tag,x,n='C',{'f':'ch','s':'s','k':'kh','t':'th','p':'ph'}[w[1]],2
        elif w[0] in 'kd': tag,x='C',('k' if initial else 'g') if w[0]=='k' else ('g' if initial else 'd')
        elif w[0] in V: tag,x='V',V[w[0]]
        elif w[0] in C: tag,x='C',C[w[0]]
        elif w[0] in 'qh': w=w[1:]; continue
        elif w[0] in 'mg': tag,x='X',''
        else: tag,x='?',w[0]
        if tag!='X': initial=False
        items.append((tag,x)); w=w[n:]
    tags=''.join(i[0] for i in items)+'#'
    v=''.join(x+('a' if k=='C' and tags[i+1]!='V' else '') for i,(k,x) in enumerate(items))
    v=v.replace('ee','ē').replace('ii','ī').replace('ai','æ')
    if v.endswith('u') and v!='u' and not v.endswith(('utu','ulu','thu')): v=v[:-1]+'a'
    return v

def subparts(w):
    for n in range(5,min(12,1+len(w)//2)):
        for a in range(1+len(w)-2*n):
            x=w[a:a+n]
            if w[a+n:a+2*n]!=x: continue
            todo=w; out=[]
            while len(todo)>=n:
                one=x if todo.startswith(x) else todo[0]
                out.append(one); todo=todo[len(one):]
            if len(out)>=3:return out
    return [w]

def key(z=None):
    assigned=set(); lex=set()
    if z is not None:
        lex={x.strip().lower() for x in z.read('data/sinhala_dictionary.txt').decode().splitlines() if x.strip()}
        for row in z.read('data/decoded_vocabulary.tsv').decode().split('\n')[1:]:
            c=[x.strip() for x in row.strip().split('\t')]
            if len(c)<12 or not c[2] or not c[10] or c[11] not in ('LOCKED','HIGH'):continue
            if not c[10].startswith(('(in dictionary','(unknown','{dict}')):assigned.update((c[2],c[2].translate(T)))
    def norm(s):return s.translate(T).replace('eu','u')
    def grade(s):return 1 if s in assigned else (2 if s in lex else 4)
    def raw(w):
        base=h12(w)
        if w.startswith(('o','qo')):
            if base in W or base.translate(T) in W: return norm(base)
            w=w[2 if w[0]=='q' else 1:]
            if not w:return norm(base)
        b=h12(w)
        if w.startswith('che') and b.translate(T) not in assigned:
            rest=w[4 if w.startswith('chee') else 3:]
            if rest:b=h12(rest)
        return norm(b)
    def v15(w):
        a=raw(w)
        if len(w)<3:return a
        r=w[:1]
        for j,c in enumerate(w[1:],1):
            if c=='o' and not r.endswith(('e','ch')) and j+1<len(w) and w[j+1] in 'cdfklmnprst':continue
            r+=c
        if r==w:return a
        b=raw(r)
        return b if grade(b)<grade(a) else a
    @cache(maxsize=None)
    def v17(w):
        w=w.strip().lower()
        if not w:return ''
        if len(w)==1:
            return '' if w in 'hqcgxv' else V.get(w,C.get(w,w))
        noisy='v' in w or 'x' in w
        lead='q-' if w[0]=='q' else ('ch-' if len(w)>2 and w.startswith('ch') and w[2] in 'aeiouy' else '')
        if noisy and len(w)>15:
            atoms=[p for p in re.split('[vx]+',w) if p]
            chunks=[s for p in atoms for s in (subparts(p) if len(p)>15 else [p])] if len(atoms)>1 else subparts(w)
            return ' / '.join(v15(s) if len(s)>=2 and not re.search('[vx]',s) else s for s in chunks)
        if noisy:b=v15(w.replace('v','').replace('x',''))
        elif len(w)>18 and len(parts:=subparts(w))>1:b=' / '.join(v15(s) for s in parts if len(s)>=2)
        else:b=v15(w)
        return lead+{'geina':'gena','udeina':'udena'}.get(b,b)
    v17.vocab=(len(lex),len(assigned))
    return v17
