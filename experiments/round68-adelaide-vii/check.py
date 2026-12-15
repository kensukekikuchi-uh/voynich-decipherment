"""Reproduce R68 position/boundary tests using offline public evidence; no translation."""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from itertools import groupby
from pathlib import Path
import csv, hashlib, json, re

HERE = Path(__file__).resolve().parent
WORD = re.compile('[a-z]+\\Z')
ROW = re.compile(r'^<(f\d+[a-z]*[0-9]*)\.(\d+),(.)([A-Z][a-z0-9])>\s*(.*)$')
TTROW = re.compile(r'^<(f\d+[a-z]*[0-9]*)\.([^.;]+)\.(\d+[a-z]?);H>\s*(.*)$')
CLEAN = re.compile(r'<![^>]*>|<[%$]>|<@[A-Z]=[^>]*>')
BARRIER = re.compile(r'<[-~]>')
CAND = ('aii', 'aiii')
FILE = {
    'ZL3b': 'ZL3b-n.txt',
    'IT2a': 'calendar/IT2a-n.txt',
    'RF1b': 'calendar/RF1b-e.txt',
}

@dataclass(frozen=True)
class Entry:
    f: str
    n: str
    kind: str
    segment: int
    ordinal: int
    word: str

    @property
    def ref(self):
        return f'{self.f}.{self.n}'

    @property
    def late(self):
        return int(re.match(r'^f(\d+)', self.f).group(1)) >= 58

def ivt(data, spacing):
    for line in data.splitlines():
        if line.startswith('/'):
            raise ValueError(line)
        if not (m := ROW.fullmatch(line)):
            continue
        f,n,flag,kind,tt = m.groups()
        if flag == '!':
            continue
        tt = CLEAN.sub('',tt).strip()
        for i,seg in enumerate(BARRIER.split(tt), 1):
            if spacing == 'split':
                seg = seg.replace(',','.')
            if spacing == 'join':
                seg = seg.replace(',','')
            for j,w in enumerate(seg.split('.'), 1):
                if WORD.fullmatch(w):
                    yield Entry(f,n,kind,i,j,w)

def tt_records(data, cleaning='legible'):
    for line in data.splitlines():
        if not (m := TTROW.fullmatch(line)):
            if ';H' in line:
                raise ValueError(line)
            continue
        f,kind,n,row=m.groups()
        for j,w in enumerate(row.strip().split('.'),1):
            if cleaning=='include-star':
                if not re.fullmatch(r'[a-z*]+', w):
                    continue
            elif cleaning=='strip-star':
                w=w.replace('*','')
                if not WORD.fullmatch(w): continue
            elif cleaning=='legible':
                if not WORD.fullmatch(w): continue
            else:
                raise ValueError(cleaning)
            yield Entry(f,n,kind,1,j,w)

def classify(word, form):
    raw_n = sum(word.startswith(form,i) for i in range(len(word)))
    maxi = any(word.startswith(form,i) and (i+len(form)==len(word) or word[i+len(form)] != form[-1])
               for i in range(len(word)))
    return dict(exact=word==form, contains=bool(raw_n), raw_occurrences=raw_n,
           prefix=word.startswith(form), suffix=word.endswith(form),
           maximal=maxi, maximal_prefix=maxi and word.startswith(form) and (len(word)==len(form) or word[len(form)] != form[-1]))

def repeating(word, n, rule):
    if rule=='exact':
        chunks = [word] if len(word)==n+1 else []
    elif rule in ('prefix','maximal_prefix'):
        chunks = [word[:n+1]] if len(word)>=n+1 and (rule!='maximal_prefix' or len(word)==n+1 or word[n+1]!=word[n]) else []
    elif rule=='suffix':
        chunks = [word[-(n+1):]] if len(word)>=n+1 else []
    elif rule in ('contains','maximal'):
        chunks = [word[i:i+n+1] for i in range(len(word)-n)
                  if rule!='maximal' or i+n+1==len(word) or word[i+n+1]!=word[i+n]]
    else:
        raise ValueError(rule)
    return {c for c in chunks if WORD.fullmatch(c) and len(c)==n+1 and c[0]!=c[1] and len(set(c[1:]))==1}

def summarize(entries):
    words=Counter(e.word for e in entries)
    info={}
    for x in CAND:
        classes=Counter()
        internal=Counter()
        starts=Counter()
        right=Counter()
        for w,n in words.items():
            cls=classify(w,x)
            for k,v in cls.items():
                classes[k]+=int(v)*n
            if cls['contains'] and not cls['exact']:
                internal[w]+=n
            if cls['prefix']:
                starts[w]+=n
            if cls['maximal_prefix']:
                right[w[len(x):]]+=n
        candidates={}
        for rule in ('exact','contains','prefix','suffix','maximal','maximal_prefix'):
            freqs=Counter()
            for w,n in words.items():
                freqs.update({c:n for c in repeating(w,len(x)-1,rule)})
            data=sorted(freqs.items(),key=lambda z:(-z[1],z[0]))
            candidates[rule]=dict(forms=len(freqs), frequency=freqs[x], ordinal_if_ties_share=1+sum(k>freqs[x] for k in freqs.values()), top8=data[:8])
        info[x]=dict(counts=dict(classes),top_containing_longer=internal.most_common(10),
                     top_prefix_words=starts.most_common(10),top_maximal_prefix_right=right.most_common(10),among_repeat_classes=candidates)
    return dict(n=len(entries), unique=len(words), lexicographic_bytes=sum(len(x.word) for x in entries), faces=len({e.f for e in entries}), forms=info,
                top8=words.most_common(8))

def records_tsv(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def one_word(entries,rec):
    p=int(rec['position'])
    e=entries[p-1] if 1<=p<=len(entries) else None
    if e is None:
        return [p,None,None,{}]
    return [p,e.word,e.ref,classify(e.word,rec['form'])]

def recover_indices(spec,entries):
    candidates={}
    corpus_ranges={}
    for x in CAND:
        sam=[rec for rec in spec if rec['form']==x]
        seen=[one_word(entries,rec) for rec in sam]
        val={k:sum(item[3].get(k,False) for item in seen)
             for k in ('exact','contains','prefix','suffix','maximal','maximal_prefix')}
        for mode in ('exact','contains','prefix','maximal_prefix'):
            hits=[i for i,e in enumerate(entries,1) if classify(e.word,x)[mode]]
            corpus_ranges[mode]=dict(n=len(hits),first=hits[:4],last=hits[-4:])
        candidates[x]={'cited':len(sam),'recovered':val,'positions':seen,'entire_positions':corpus_ranges.copy()}
    return candidates

def star_retest(entries, reference, physical):
    byface={}
    for a in reference:
        if a['total']=='-':
            continue
        f=a['folio']
        e=[t for t in entries if t.f==f and t.kind[:1] in ('P','T')]
        score={}
        for v,form in zip((7,8),CAND):
            score[str(v)]={'exact':sum(t.word==form for t in e),
                'prefix':sum(t.word.startswith(form) for t in e),
                'contains':sum(form in t.word for t in e),
                'maximal_prefix':sum(classify(t.word,form)['maximal_prefix'] for t in e)}
        byface[f]=dict(n=len(e), total=int(a['total']), white=int(a['white']), coloured=int(a['coloured']),
            independent_total=(len(physical[f]) if f in physical else None), score=score)
    results={}
    for which in ('independent_total','total','white','coloured','any_colour_or_total'):
        possible={k:v for k,v in byface.items() if v['n'] and (k in physical if which=='independent_total' else True)}
        for z in (7,8):
            key=f'{which}_{z}'
            results[key]={}
            for rule in ('exact','contains','prefix','maximal_prefix'):
                yes=(lambda v:z in (v['white'],v['coloured'],v['total'])) if which=='any_colour_or_total' else (lambda v:v[which]==z)
                target=sorted(f for f,v in possible.items() if yes(v))
                no=[f for f,v in possible.items() if not yes(v)]
                matched=sorted(f for f in target if possible[f]['score'][str(z)][rule]>0)
                other=sorted(f for f in no if possible[f]['score'][str(z)][rule]>0)
                results[key][rule]=dict(target_faces=len(target), matched=len(matched),other_faces=len(no),other_present=len(other),target=target, hits=matched)
    return {'byface':byface,'coverage':results}

def select_common(eds):
    rows=[]
    for cmp in eds.values():
        data={}
        for et in cmp:
            if et.kind=='P0' and et.late:
                data.setdefault(et.ref,[]).append(et.word)
        rows.append(data)
    found={}
    for form in CAND:
        for purpose in ('exact','distinct_maximal_embedded'):
            hit=[]
            for loc in rows[0]:
                if any(loc not in xy for xy in rows[1:]): continue
                intersect=set.intersection(*(set(xy[loc]) for xy in rows))
                hit.extend((loc,w) for w in rows[0][loc] if w in intersect and (
                   w==form if purpose=='exact' else w!=form and classify(w,form)['maximal']))
                if hit: break
            found[form+'.'+purpose]=hit[:1]
    return found

def analyze(history, basedir):
    report={}
    eds={}
    reference=records_tsv(HERE/'a10.tsv')
    physical=json.loads((basedir/'round3-star-geometry/margins.json').read_text())
    spec=records_tsv(HERE/'indices.tsv')
    for label,fn in FILE.items():
        p=basedir/fn
        raw=p.read_bytes()
        folds={}
        for spacing in ('strict','split','join'):
            e=list(ivt(raw.decode(),spacing))
            if spacing=='strict': eds[label]=e
            p0=[t for t in e if t.kind=='P0']
            groups={'all':e}
            if spacing=='strict':
                groups.update({prefix:[t for t in e if t.kind.startswith(prefix)] for prefix in ('P','L','C','R')})
                groups.update({f'P0_{key}':[t for t in p0 if (t.late if key=='later' else not t.late)] for key in ('early','later')})
            folds[spacing]={k:summarize(v) for k,v in groups.items()}
        report[label]=dict(sha256=hashlib.sha256(raw).hexdigest(), studies=folds,
                           star_scope=star_retest(eds[label],reference,physical),
                           reported_index_checks={mode:recover_indices(spec,ee) for mode,ee in [
                                ('all_strict',eds[label]),('all_split',list(ivt(raw.decode(),'split'))),
                                ('all_join',list(ivt(raw.decode(),'join')))]})
    report['fixed_plate_selection']=select_common(eds)
    raw=history.read_bytes()
    report['TT_public_PagesH']={'sha256':hashlib.sha256(raw).hexdigest(),'cleaning':{}}
    for mode in ('legible','include-star','strip-star'):
        ee=list(tt_records(raw.decode(),mode))
        studies={label:summarize(x) for label,x in [('all',ee),('P_T',[t for t in ee if t.kind[0] in 'PT'])]}
        report['TT_public_PagesH']['cleaning'][mode]={'studies':studies,'published_index_checks':recover_indices(spec,ee),
                 'star_scope':star_retest(ee,reference,physical)}
    c=records_tsv(HERE/'w170.tsv')
    report['control_w170']={}
    for x in c:
        num=x['red_left_column_numerals_in_row_order'].split()
        report['control_w170'][x['folio']]={'red_numeral_fields':len(num),'ruled_rows':int(x['legible_ruled_row_count']),
                                  'VII_fields':num.count('vii'),'VIII_fields':num.count('viii'),
                                  'contains_vii':sum('vii'in w for w in num),'contains_viii':sum('viii'in w for w in num),
                                  'actual_non_exact_contains_vii':[w for w in num if 'vii'in w and w!='vii'],
                                  'actual_non_exact_contains_viii':[w for w in num if 'viii'in w and w!='viii']}
    report['r3_inventory_sha256']=hashlib.sha256((basedir/'round3-star-geometry/margins.json').read_bytes()).hexdigest()
    return report

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('tt',type=Path)
    p.add_argument('--basedir',type=Path,default=HERE.parent)
    p.add_argument('--out',type=Path)
    args=p.parse_args()
    result=json.dumps(analyze(args.tt,args.basedir),sort_keys=True,ensure_ascii=False,indent=2)+'\n'
    if args.out:
        args.out.write_text(result)
    else:
        print(result,end='')
