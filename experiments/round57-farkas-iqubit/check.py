#!/usr/bin/env python3
"""Process only published parameters; unavailable states raise no fabricated predictions."""
from pathlib import Path
from collections import Counter
import argparse, cmath, hashlib, json, math, re
from itertools import pairwise

EVA='o a i ch k t d s y l r sh e cth f p ckh cfh cph n m g q x v b j w z'.split()
VI={a:i for i,a in enumerate(EVA,1)}
SHA={
 'LSI-H':'3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa',
 'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
}
HELD=('f31v','f94r','f76v')
# Numerical entries from §§2.2, 4.1; do not impute any of the other 111.
DATA={('o','I'):(72.5,285.,1.82),('o','M1'):(69.8,280.,1.65),
      ('o','M2'):(74.2,290.,1.78),('o','F'):(71.0,275.,1.91),
      ('f','I'):(58.,190.,2.00),('a','M1'):(158.5,348.,1.88),
      ('ch','M1'):(42.2,122.,2.22),('y','M2'):(81.2,287.,1.72),
      ('s','F'):(64.,95.,1.58)}
PEN={('F','I'):.5,('M1','M1'):0.,('M1','M2'):.1,('M2','M2'):0.,('M2','F'):0.}
PEN_IMPL={**PEN,('I','M1'):0.}
ILLUSTRATED={'Fokhagyma':13.5,'Farkasalma':14.2,'Fekete bodza':15.8}
MODEL_LINE='fachys ykal ar ataiin shol shory cthres y kor sholdy'
RX=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),.P0(?:;([A-Z]))?>\s+(.+)$')

def segments(word):
    word=word.translate(str.maketrans('','','!*?'))
    i=0
    out=[]
    while i<len(word):
        x=next((word[i:i+n] for n in (3,2,1) if i+n<=len(word) and word[i:i+n] in VI),None)
        if x is None:
            out.append('#');i+=1
        else:
            out.append(x);i+=len(x)
    return out

def ctx(n,i,tie='M2'):
    if i==0:return 'I'
    if i==n-1:return 'F'
    if i<n-1-i:return 'M1'
    if i>n-1-i:return 'M2'
    return tie

def qstate(theta,phi):
    r=math.radians(theta/2)
    return math.cos(r),cmath.rect(math.sin(r),math.radians(phi))

def score(w,tie='M2', penalty=PEN_IMPL):
    glyphs=segments(w)
    z=[(g,ctx(len(glyphs),i,tie)) for i,g in enumerate(glyphs)]
    missing=[x for x in z if x not in DATA]
    if missing or not z:
        return {'stations':z,'missing':missing,'E':None}
    es=[DATA[p][2] for p in z]
    aa=[qstate(*DATA[p][:2]) for p in z]
    affinities=[abs(sum(x.conjugate()*y for x,y in zip(a,b))) for a,b in pairwise(aa)]
    costs=[penalty.get((a[1],b[1]),.2) for a,b in pairwise(z)]
    terms=[a*(1-c) for a,c in zip(affinities,costs)]
    total=sum(es)+sum(terms)
    return {'stations':z,'missing':[], 'E':round(total,8),'glyph_sum':round(sum(es),8),
            'consecutive_affinities':[round(i,8) for i in affinities],
            'weighted_terms':[round(i,8) for i in terms], 'first_coordinate_modulus':[round(abs(i),8) for i in aa[0]],
            'ranking_against_only_three_reported_scores':sorted((round(abs(total-v),8),k) for k,v in ILLUSTRATED.items())}

def read(s,hand=None):
    for line in s.splitlines():
        m=RX.match(line)
        if not m:continue
        f,n,h,b=m.groups()
        if h!=hand or f not in ('f1r',*HELD):continue
        strip=re.sub(r'<-[^<>]*>','.',b)
        strip=re.sub(r'<[^<>]*>','',strip)
        yield f,int(n),b.strip(),[g for g in re.split(r'[\s.,]+',strip) if g]

def examine(text,hand):
    rows=list(read(text,hand)); results={}
    for f in ('f1r',*HELD):
        a=sorted((x for x in rows if x[0]==f),key=lambda x:x[1]);first=a[0] if a else None
        wordsets=[x[3] for x in a];modes={}
        for strict in (True,False):
            cases=[]
            for r in wordsets:
                if strict:
                    cases.extend((w for w in r if re.fullmatch('[a-z]+',w)))
                else:
                    cases.extend((w for w in r if re.fullmatch('[a-z!?*]+',w) and re.search('[a-z]',w)))
            for tie in ('M2','M1'):
                ready=[]; missing=Counter(); known=0
                for w in cases:
                    q=score(w,tie=tie)
                    if q['E'] is None:
                        if q['missing']:missing[tuple(q['missing'][0])]+=1
                    else:ready.append(w)
                    known+=sum(x in DATA for x in map(tuple,q['stations']))
                modes[('strict' if strict else 'author_erasure')+'_'+tie]={
                     'eligible':len(cases),'omitted':sum(map(len,wordsets))-len(cases),'distinct':len(set(cases)),
                     'scorable':len(ready),'scorable_forms':dict(sorted(Counter(ready).items())),
                     'first_missing_state':[[g,p,n] for (g,p),n in sorted(missing.items())],
                     'known_state_instances':known,
                     'total_state_instances':sum(len(segments(w)) for w in cases)}
        results[f]={'p0_loci':len(a),'first_P0':None if first is None else {'position':first[1],
                'raw_groups':first[3], 'strict_first_line_scored':[[w,score(w)] for w in first[3] if re.fullmatch('[a-z]+',w)]},
                'all_P0':modes}
    return results

def main():
    ap=argparse.ArgumentParser();ap.add_argument('legacy',type=Path)
    ap.add_argument('--voynich',type=Path,default=Path(__file__).resolve().parents[1]);a=ap.parse_args()
    r={'public_numeric_state_rows':len(DATA),'full_matrix_states':30*4,
       'example':{'IDs_expected':[f'V{VI[c]:02}' for c in segments('fachys')],
        'as_code':score('fachys'),'tie_as_printed_early_penalty':score('fachys','M1',PEN),
        'tie_as_printed_implementation_penalty':score('fachys','M1',PEN_IMPL),
        'read_from_printed_pair_terms_E':sum([2.,1.88,2.22,1.72,1.58,.68,.52,.55,.75]),
        'space_separated_author_example_inputs':len(MODEL_LINE.split('.')),
        'space_separated_token_v30_count':segments(MODEL_LINE).count('#'),
        'corrected_period_example_inputs':len(MODEL_LINE.replace(' ','.').split('.'))},
       'illustrations_for_only_the_three_reported_dictionary_scores':{w:score(w) for w in ('o','oo','ooo','oos','ooys','foys','fooys','foaoys')},
       'corpora':{}}
    for name,path,hand in (('LSI-H',a.legacy,'H'),('ZL3b',a.voynich/'ZL3b-n.txt',None),('IT2a',a.voynich/'calendar/IT2a-n.txt',None)):
        b=path.read_bytes()
        if hashlib.sha256(b).hexdigest()!=SHA[name]:raise SystemExit('hash mismatch: '+name)
        r['corpora'][name]=examine(b.decode('latin-1' if hand else 'utf-8'),hand)
    print(json.dumps(r,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
