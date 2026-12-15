#!/usr/bin/env python3
"""Independent bounded transcription, historical book and image-count audit."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
import re
from unicodedata import normalize
import xml.etree.ElementTree as ET
import zipfile


def pin(path, digest):
    data=path.read_bytes()
    assert sha256(data).hexdigest()==digest,(path,sha256(data).hexdigest())
    return data


def span(counts,c):
    if c not in counts: return None
    v=counts[c]
    return [1+sum(n>v for n in counts.values()),sum(n>=v for n in counts.values())]


def runs(fragment, lookup):
    """Min/max per requested target, summing over each comma-partition path."""
    segments=fragment.split(',')
    @lru_cache(None)
    def walk(i):
        if i==len(segments): return (0,0)
        options=[]
        prefix=''
        for j in range(i,len(segments)):
            prefix+=segments[j]
            lo,hi=walk(j+1)
            hit=int(prefix==lookup)
            options.append((hit+lo,hit+hi))
        return min(x[0] for x in options),max(x[1] for x in options)
    return walk(0)


def pieces(s,mode):
    for hard in re.split(r'[.=-]',s):
        if mode=='split': yield from (x for x in hard.split(',') if x)
        elif mode=='join':
            v=hard.replace(',','')
            if v: yield v
        elif mode=='strict':
            if hard and ',' not in hard: yield hard
        else: raise ValueError(mode)


def sample(rows,lookup):
    hits={k:[[l,j] for l,lin in rows for j,tok in enumerate(pieces(lin,k),1) if tok==lookup]
          for k in ('split','join','strict')}
    lo=hi=0
    for l,s in rows:
        for u in re.split(r'[.=-]',s):
            if lookup not in u.replace(',',''): continue
            a,b=runs(u,lookup);lo+=a;hi+=b
    return {k:len(v) for k,v in hits.items()}|{'minmax':[lo,hi],
        'raw_substrings':sum(s.count(lookup) for l,s in rows),
        'substring_after_join':sum(s.replace(',','').count(lookup) for l,s in rows),
        'split_positions':hits['split']}


def transcription(path):
    b=pin(path,'f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e')
    lines=[x.decode('iso8859-1') for x in b.split(b'\n') if x]
    rows=[]
    for line in lines:
        assert line[0]=='<' and line.count('>')==1
        label,txt=line.strip('\r')[1:].split('>',1)
        rows.append((label,txt))
    def count(seq):return Counter(x for s in seq for x in s if x not in '.?,=-\r\n')
    q=count(x for l,x in rows)
    qfold=count(''.join(c.lower() if ord(c)<128 else c for c in x) for l,x in rows)
    qloc=count(lines)
    sort=sorted(q,key=lambda x:(-q[x],x))
    kfive={key:{'count':q[key],'frequency_pct':q[key]*100/sum(q.values()),'rank':span(q,key),
          'case_fold_rank':span(qfold,key),'location_included_rank':span(qloc,key)} for key in 'ok1e4'}
    keys={'i':1,'e':2,'a':3,'u':4,'t':5,'s':6,'r':7,'n':8,'m':10,'c':11,'l':12,'p':13}
    want=['imtis','cimtis','immitis','cimmitis','imitis','inmitis']
    def inverse(t):
        v=''.join(sort[keys[c]-1] for c in t)
        assert all(span(q,g)==[keys[c]]*2 for g,c in zip(v,t))
        return v
    native={word:inverse(word) for word in want}
    frequency={w:sample(rows,v) for w,v in native.items()}
    nonpref=[]
    for l,s in rows:
        for offset,m in enumerate(re.finditer(r'[^.,=-]+',s),1):
            for loc in re.finditer('(?<!4)ok1oe',m.group()): nonpref.append([l,offset,m.group()])
    claimed={l:j for l,j in [('4r.3',1),('5v.5',4),('9r.5',8),('13r.5',7)]}
    def named_at(s,j):
        match=list(re.finditer(r'[^.,=-]+',s))[j-1]
        a,b=match.span()
        return {'split':match.group(),'join':list(pieces(s,'join'))[j-1],
                'strict':None if ',' in (s[a-1:a] if a else '',s[b:b+1]) else match.group()}
    locations={l:named_at(s,claimed[l]) for l,s in rows if l in claimed}
    def trans(rows,cutoff,style):
        if not cutoff:return rows
        ranks=set(sort[:cutoff])
        assert q[sort[cutoff-1]]>q[sort[cutoff]]
        if style=='separator':
            def f(s):return ''.join(c if c in ranks or c in '.,=-' else '.' for c in s)
        else:
            def f(s):return ''.join(c for c in s if c in ranks or c in '.,=-')
        return [(l,f(s)) for l,s in rows]
    removal={}
    for cut in (24,25):
        for mode in ('separator','deletion'):
            rws=trans(rows,cut,mode)
            removal[f'{cut}/{mode}']={t:sample(rws,v) for t,v in native.items()}
    supplements={}
    for face,terms in {'1r':['pire','rerer'],'1v':['tine','tue','mire','nis','nute'],'5r':['pire','imus','canal','inue']}.items():
        frows=[(l,s) for l,s in rows if l.split('.')[0]==face]
        variants={}
        for t in terms:
            v=inverse(t)
            variants[t]={'native':v,'Hu_applicable':'p' not in t,'plain':sample(frows,v),
                 **{f'{cut}/{mode}':sample(trans(frows,cut,mode),v) for cut in (24,25) for mode in ('separator','deletion')}}
        def narrative_order_possible(row_selection):
            groups=[(l,j,tok) for l,lin in row_selection for j,tok in enumerate(pieces(lin,'split'),1)]
            cursor=0;out=[]
            for t in terms:
                n=variants[t]['native']
                found=next((i for i,g in enumerate(groups[cursor:],cursor) if g[-1]==n),None)
                if found is None:return None
                out.append(groups[found][:2]);cursor=found+1
            return out
        supplements[face]={'forms':variants,'narrative_order_present':narrative_order_possible(frows)}
    # Descriptive only: identified by checking the already printed f1v forms.
    edges={}
    for t1,t2 in [('tue','mire'),('nis','nute')]:
        a,b=inverse(t1),inverse(t2)
        strict_dot=re.compile(r'(?<![^.\-,=])'+re.escape(a)+r'\.'+re.escape(b)+r'(?![^.\-,=])')
        edges[f'{t1}/{t2}']=[l for l,lin in rows if strict_dot.search(lin)]
    def edit_le_1(a,b):
        if len(a)==len(b): return sum(x!=y for x,y in zip(a,b))<=1
        if abs(len(a)-len(b))!=1:return False
        a,b=sorted((a,b),key=len)
        return any(a==b[:i]+b[i+1:] for i in range(len(b)))
    slots=[(l,j,w) for l,s in rows if l.startswith('5r.') for j,w in enumerate(pieces(s,'split'),1)]
    near=[(l,j,w) for l,j,w in slots if edit_le_1(w,inverse('imus'))]
    return {'rows':len(rows),'duplicate_labels':{l:n for l,n in Counter(l for l,s in rows).items() if n>1},
        'symbols':sum(q.values()),'types':len(q),'nonascii_symbols':sum(q[g] for g in q if ord(g)>=128),
        'nonascii_types':sum(ord(g)>=128 for g in q),'selected':kfive,'native_inverse':native,
        'counts':frequency,'literal_locations':locations,'prefix_diagnostic':{'n':len(nonpref),
        'longer_than_target':[[l,j] for l,j,g in nonpref if g!='ok1oe']},'cutoff_sensitivities':removal,
        'public_upadhyay':supplements,'posthoc_dot_pairs':edges,'f5r_edit_distance_1':near,'f5r_whole_tokens':len(slots),
        'imus_raw_substring_anywhere':sum(s.count(inverse('imus')) for l,s in rows)}


def classical(ho,canon):
    hxml=pin(ho,'ddac1805d6120b78db476ac94c4d88b066b1fcd7676cd520e6abd927360655dc')
    pin(canon,'6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1')
    with zipfile.ZipFile(canon) as zip:
        text=zip.read('alcorpus_0.4.0/Avic_Canon_la.xml')
    def name(e): return e.tag.split('}')[-1]
    def textify(e):
        n=name(e)
        if n in ('note','sic'):return ''
        if n=='choice':return textify(next(ch for ch in e if name(ch)=='corr'))
        if n=='lb':return '\uFFFF' if e.attrib.get('break')=='no' else ' '
        mid=(e.text or '')+''.join(textify(ch)+(ch.tail or '') for ch in e)
        return ' '+mid+' ' if n in ('head','p') else mid
    def lexical(s):return re.findall(r'[^\W\d_]+',normalize('NFKC',s).casefold())
    C=ET.fromstring(text);H=ET.fromstring(hxml)
    books=[e for e in C.iter() if name(e)=='div' and e.attrib.get('type')=='liber']
    assert len(books)==5
    cw=[lexical(re.sub(r'\s*\uFFFF\s*','',textify(e))) for e in books]
    verse=[e for e in H.iter() if name(e)=='div' and e.attrib.get('subtype')=='book']
    hw=[lexical(' '.join(''.join(ch.itertext()) for ch in e.iter() if name(ch)=='l')) for e in verse]
    token=list(cw+hw)
    vals=['imtis','immitis','cimtis','cimmitis','imitis','inmitis','pire','rerer','mire','nis','nute','tine','tue','imus','canal','inue']
    qq=[Counter(''.join(ts)) for ts in token]
    def rank_correct(a,b):
        return sum((r:=span(a,k)) is not None and r[0]==r[1] and span(b,k)==r
              and [k2 for k2 in b if span(b,k2)[0]<=r[0]<=span(b,k2)[1]]==[k] for k in 'imtsc')
    cref=sum(qq[:5],Counter())
    hdr=next(x for x in C if name(x)=='teiHeader')
    d=[]
    for e in hdr.iter():
        if name(e) in {'date','bibl'}:
            w=' '.join(''.join(e.itertext()).split())
            if '1507' in w:d.append(w)
    return {'source_edition_facts':d,'counts':[len(x) for x in token],
            'forms':[{k:Counter(x)[k] for k in vals} for x in token],
            'self_recovered': [rank_correct(a,a) for a in qq],
            'transfer':[rank_correct(a,cref-a if i<5 else cref) for i,a in enumerate(qq)]}


def image_scoring(frozen):
    j=lambda name:json.loads((frozen/(name+'.json')).read_text())
    rows,plates,votes=j('rows'),j('plates'),j('votes')
    index={loc:f'{i:02}' for i,loc in enumerate([r for p in plates for r in p['rows']],1)}
    assert len(index)==15
    active=[(loc,d) for loc,d in rows.items() if d['target']]
    leaves={}
    for loc,d in active: leaves.setdefault(d['leaf'],(loc,d))
    contexts={}
    for nav, entries in [('all',active),('leaf',list(leaves.values())),('width',list(leaves.values())),('interior',list(leaves.values()))]:
        s=[]
        for include_questions in (False,True):
            positive=[];total_targets=0;box_count=0;intersection=0
            for loc,d in entries:
                j0=index[loc]; positions=list(range(1,len(d['xy'])+1));target=d['target']
                if nav=='interior':
                    positions=positions[1:-1]
                    if len(positions)<2 or target not in positions:continue
                options=[(set(v['clear'].get(j0,[])),set(v['question'].get(j0,[]))) for v in votes.values()]
                opted=set.union(*(cl|qq for cl,qq in options)) if include_questions else set.intersection(*(cl for cl,qq in options))
                selected={int(x[1:]) for x in opted}&set(positions)
                weights={i:(d['xy'][i-1][2]-d['xy'][i-1][0]) if nav=='width' else 1 for i in positions}
                rate=Fraction(sum(weights[i] for i in selected),sum(weights.values()))
                if rate: positive.append([loc,len(positions),len(selected),str(rate),target in selected])
                intersection+=int(target in selected)
                total_targets+=1; box_count+=len(positions)
            # All qualifying loci nominated by these readers hit the target. Product gives the exact tail.
            assert intersection==len(positive)
            tail=Fraction(1)
            for *_,x,b in positive:tail*=Fraction(x)
            s.append({'rows':total_targets,'boxes_including_targets':box_count,'hits':intersection,'nonzero_rows':positive,'tail':str(tail)})
        contexts[nav]=s
    return {'mappable':len(active),'eligible_physical_leaves':len(leaves),'contexts':contexts,
        'no_box':[l for l,d in rows.items() if not d['target']]}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('v101',type=Path);p.add_argument('horace_xml',type=Path);p.add_argument('canon_zip',type=Path);p.add_argument('frozen',type=Path)
    a=p.parse_args()
    pin(a.frozen/'SHA256SUMS','daebfe1fed15cf24aa26037dbed449d16785209fa2d759451f10d002e3f04afb')
    t=transcription(a.v101)
    u=classical(a.horace_xml,a.canon_zip)
    geo=image_scoring(a.frozen)
    assert (t['rows'],t['symbols'],t['types'])==(4486,158863,169)
    assert [t['counts']['imtis'][k] for k in ('split','join','strict','minmax','raw_substrings')]==[27,26,25,[25,28],46]
    assert sum(u['counts'][:5])==960420 and u['self_recovered']==[5]*9
    assert u['transfer']==[4,4,4,5,5,1,2,2,3]
    assert geo['contexts']['leaf'][0]['tail']=='1/8' and geo['contexts']['leaf'][1]['tail']=='1/320'
    print(json.dumps({'v101':t,'latin':u,'image_scoring':geo},indent=1,ensure_ascii=False))
if __name__=='__main__':main()
