"""R58: one published two-part rubric conjecture.  Standard library, no network.
Run from this directory. Source names, checksums and links in sources.json.
Only the external data files listed below are opened; images are manual checks.
"""
import hashlib, os, re, gzip, json
from pathlib import Path
from collections import Counter
from itertools import product
SRC=json.loads(Path('sources.json').read_text(encoding='utf-8'))
BASE=Path(os.environ.get('VOY_MARG_DATA','inputs'))
def get(n):
    p=BASE/n
    if n=='geometry.json' and not p.exists():
        p=Path(SRC[n]['url'])
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=SRC[n]['sha256']:
        raise ValueError('Checksum: '+n)
    return b
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha('PLAN.md')=='afd4a70167a03a22cefc87ca123f69872c3854822d22a704068a94892ee5882f'
geo={k:v['set'] for k,v in json.loads(get('geometry.json'))['data'].items()}
assert set(k for k in geo if geo[k]=='half')=={'f71v','f72r1','f70v1','f71r'}
assert Counter(geo.values())=={'half':4,'full':8}
def source_record(s):
    # Classify source identifiers, not literal words.
    if not s.startswith('<f') or ',' not in s.split('>',1)[0]:return None
    ma=re.fullmatch(r'<(f\w+)\.(\d+),(\S\w\w)>\s*(.*)',s)
    if not ma:raise ValueError(s[:40])
    f,num,tag,w=ma.groups()
    return f,f+'.'+num,tag,w
def visible(raw):
    # Retain unknowns, alternatives, and extended EVA as opaque blockers.
    # Mark interruptions and embedded editorial comments as barriers, never glue across them.
    s=re.sub(r'^(?:<[^>]+>\s*)+','',raw.strip())
    return re.sub(r'<[^>]+>','|',s).strip('|')
def split(s,weak):
    return [w for w in re.split(r'[.,|\s]+' if weak else r'[.|\s]+',s) if w]
def compact(s):return re.sub(r'[.,\s]','',s)
targets=('osheo','tosheo')
def ivtff(n):
    all_rows=[m for r in get(n).decode('latin-1').splitlines() if (m:=source_record(r))]
    removed=[id for f,id,t,w in all_rows if id=='f89v2.26' and t=='!Lf']
    rows=[(f,id,t,visible(raw)) for f,id,t,raw in all_rows if id not in removed]
    heads=[id for f,id,t,w in all_rows if f=='f89v1' and t.endswith('P0') and '<%>' in w]
    selected={}
    for f,id,t,w in rows:
        if f in geo and t=='@Cc':
            selected.setdefault(f,(id,w))
    assert set(selected)==set(geo)
    byid={id:w for f,id,t,w in rows}
    def one(weak):
        a={f:split(s,weak) for f,(id,s) in selected.items()}
        scope={'cal':['f71v'],'sameSign':['f72r1'],'otherSplitSign':['f70v1','f71r'],
               'full':[f for f in geo if geo[f]=='full']}
        wherering={k:{q:[(f,i+1) for f in members for i,w in enumerate(a[f]) if w==q] for q in targets}
                   for k,members in scope.items()}
        anywhere={q:[(id,i+1) for f,id,t,s in rows for i,w in enumerate(split(s,weak)) if w==q] for q in targets}
        return {'sample':{k:split(byid[k],weak)[:2] for k in ('f71v.1','f89v1.11','f89v1.13')},
                'first_by_panel':{f:w[0] for f,w in a.items()},
                'outer_exact_positions':wherering,'all_exact_positions':anywhere}
    return {'record_count':len(all_rows),'removed_nonlabel':removed,
            'f89v1_para_codes':heads,'first_circle_loci':[id for id,s in selected.values()],
            'dot_or_comma':one(True),'dot_only':one(False),
            'outer_unspaced_loci':{q:[id for id,s in selected.values() if q in compact(s)] for q in targets},
            'all_unspaced_loci':{q:[id for f,id,t,s in rows if q in compact(s)] for q in targets}}
def stolfi():
    # §3.3, ref. 6. In this interlinear format, ! and % are alignment fill,
    # NOT Hamidullin's symbols. Do not infer that every R1 is the outermost ring.
    raw=gzip.decompress(get('text16e6.evt.gz')).decode('latin-1').splitlines()
    sample={}
    for r in raw:
        m=re.match(r'<(f71v\.R1\.1|f89v1\.P1\.(?:7a?|9));(.)>\s*(.*)',r)
        if m:
            loc,ed,b=m.groups()
            if loc.endswith('.7a'):
                sample[loc+';'+ed]={'prev_end':b.endswith('=')}
            else:
                sample[loc+';'+ed]={'first_two':b.split('.')[:2],'dealign_first_two':re.sub(r'[!%]','',b).split('.')[:2]}
    return sample
def table():
    # Local NECESSARY conditions only, not a general decoder. R can also give rr.
    # s is not a suffix in pasar. Latin u counts as consonant, V can also give vowel-like u/y.
    V=('b','v','u','y'); M=('n','m'); R=('r','rr'); P=('p','f'); C=('g','c','x')
    T=('t','c')
    paths={'osheo':[V,P,R,T,V],'tosheo':[M,M,V,P,R,T,V],'pasar':[P,C,R],'parar':[P,R,R]}
    def pset(e):return {''.join(p) for p in product(*paths[e])}
    def skel(s):return re.sub('[aāeēiīoōh ]','',s)
    checks=[('osheo','bipartīva'),('tosheo','nōn bipartīva'),('pasar','pāgār'),('parar','pāgār'),
            ('osheo','bipartīta'),('osheo','bipartītum')]
    return {'necessary_not_sufficient':[
          {'eva':e,'latin':w,'skeleton':skel(w),'compatible_relaxed':skel(w) in pset(e)} for e,w in checks],
          't_vowel_probe':{'printed_vowel':'ō','permitted_if_only_short_open_in_plus':('ō' in 'aeio'),
                           'n_before_second_n_written':False,
                           'caveat':'A short, open pronunciation or a special contraction would differ from the literal marked form.'}}
def lexicon():
    rows=[r for r in get('m38whitaker.txt').decode('latin1').splitlines() if r.startswith(('bipart','bipert'))]
    inf=[r.split('--',1)[0].split() for r in get('m38inflect.txt').decode('latin1').splitlines()]
    v=[r for r in inf if len(r)>=11 and r[0]=='V' and r[1] in ('0','3') and r[2] in ('0','4') and r[8]=='3']
    a=[r for r in inf if len(r)>=10 and r[0]=='ADJ' and r[1] in ('1','0') and r[2] in ('0','1') and r[6]=='POS' and r[7]=='2' and r[9]=='a']
    assert any(r.split()[:7]==['biparti','bipart','bipartiv','bipartit','V','3','4'] for r in rows)
    assert any(r.split()[:5]==['bipartit','bipartit','ADJ','1','1'] for r in rows)
    return {'part1_or_2_bipartiv':[r.split()[0] for r in rows if 'bipartiv' in r.split()[:2]],
            'part3_verb_3_4_or_generic_ending_count':len(v),
            'part3_verb_3_4_or_generic_with_a':sum(r[10]=='a' for r in v),
            'bipartit_plus_a_adj_1_1_or_generic':[' '.join(r[3:6]) for r in a]}
def ud(n):
    total=0;found=[];sent=None
    for l in get(n).decode('utf8').splitlines():
        if l.startswith('# sent_id = '):sent=l.split(' = ',1)[1]
        c=l.split('\t')
        if len(c)!=10 or not c[0].isdigit():continue
        total+=1
        if re.match('bip[ae]rti',c[1].lower()):found.append([sent,c[0],c[1],c[2],c[3]])
    return {'integer_word_ids':total,'series':found}
def main():
    dep={n:ud(n) for n,t in SRC.items() if t['kind']=='UD'}
    assert len(dep)==10
    contrasts=['bipartiva','bipartiua','bipartita','bipertita']
    literal={q:sum(x[2].lower()==q for n in dep.values() for x in n['series']) for q in contrasts}
    print(json.dumps({'geometry':geo,'ivtff':{n:ivtff(n) for n,t in SRC.items() if t['kind']=='ivtff'},
                      'original_interlinear':stolfi(),'table':table(),'Whitaker':lexicon(),
                      'UD':dep,'UD_literal':literal,'UD_word_total':sum(v['integer_word_ids'] for v in dep.values())},
                     ensure_ascii=False,indent=2))
if __name__=='__main__':main()
