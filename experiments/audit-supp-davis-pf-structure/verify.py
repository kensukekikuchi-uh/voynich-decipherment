"""Independent P0 counts and leave-one-quire comparisons for R69. No network."""
import argparse
from collections import Counter,defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import re
from typing import NamedTuple

cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument('--data',required=True,type=Path)
cli.add_argument('--frozen',default=Path('../round69-davis-pf-expansion'),type=Path)
cli.add_argument('--historical',type=Path,help='Optional original local journal PDF and Huntington JPG names')
cli.add_argument('--htr',type=Path,help='Optional Vienna transcription ZIP')
opt=cli.parse_args()

def sha(data):return hashlib.sha256(data).hexdigest()
fixed=opt.frozen/'SHA256SUMS'
assert sha(fixed.read_bytes())=='2057757478aa587e6b8c25d1d1d3a97c87d046fc79f53bedb3eba95fd305bef9'
for line in fixed.read_text().splitlines():
    h,p=line.split(None,1)
    assert sha((opt.frozen/p).read_bytes())==h, p

with (opt.frozen/'INPUTS.tsv').open() as f:
    provenance={r['name']:r for r in csv.DictReader(f,delimiter='\t')}
files=dict(ZL='ZL3b-n.txt',IT='IT2a-n.txt',RF='RF1b-er.txt',VT='VT0e-n.txt')
src={}
for n,p in files.items():
    data=(opt.data/p).read_bytes()
    assert sha(data)==provenance[p]['sha256']
    src[n]=data.decode('utf-8','replace').splitlines()

D=opt.historical
if D:
    check={'davis2022.pdf':'CEUR Lisa Fagin Davis 2022 keynote2.pdf',
           'stafford2022.pdf':'CEUR Tavi Stafford 2022 paper13.pdf',
           'HM58316-f1r-1600.jpg':'Huntington HM 58316 folio 1r width 1600'}
    for p,k in check.items():assert sha((D/p).read_bytes())==provenance[k]['sha256'],p
if opt.htr:
    k='HTR github only topology check; this ZIP has line markup and LFS pointers rather than bytes for some images'
    assert sha(opt.htr.read_bytes())==provenance[k]['sha256']

G=('p','f','k','t','cph','cfh','ckh','cth')
tall=set(G); bench=set(G[4:]); bars={'ch','sh'}|bench
fields={}
base_par={}
def heading(line):
    if not line.startswith('<f'):return None
    pre,cut,txt=line[1:].partition('>')
    if not cut:return None
    if '.' not in pre:
        return (pre, txt, None, None)
    key,comma,rs=pre.partition(',')
    if not comma or len(rs)<2:return None
    f,p=key.split('.',1)
    return (f,p,rs[1:],txt)
for line in src['ZL']:
    h=heading(line)
    if h is None:continue
    f,n,role,t=h
    if role is None:
        fq=re.search(r'\$Q=([A-Z])(?=[\s<>]|$)',n)
        la=re.search(r'\$L=([^<>\s]+)',n)
        fields[f]=(ord(fq[1])-64 if fq else 0,la[1] if la else '?')
    elif role.startswith('P'):
        base_par[f,n]='<%>' in t

class Tok(NamedTuple):
    fol:str; locus:str; role:str; index:int; q:int; lang:str; pos:str; raw:str; atoms:tuple

decors=re.compile(r'<(?:![^>]*|[$%]|@[^>]*)>')
def split_token(w):
    i=0;a=[]
    while i<len(w):
        prefix=next((z for z in (w[i:i+3],w[i:i+2]) if z in bars),w[i])
        a.append(prefix)
        i+=len(prefix)
    assert ''.join(a)==w
    return tuple(a)
def getrows(n, protect=False):
    for line in src[n]:
        h=heading(line)
        if h is None:continue
        f,k,role,txt=h
        if role is None:continue
        q,lang=fields.get(f,(0,'?'))
        new_par=('<%>' in txt) if n in ('ZL','IT') else base_par.get((f,k))
        line=decors.sub('.' if protect else '',txt).replace('<->','.').replace('<~>','.').strip()
        for j,s in enumerate(line.split('.'),1):
            if not re.fullmatch('[a-z]+',s):continue
            pp=('initial' if j==1 else 'top_other') if new_par else ('regular_first' if j==1 else 'regular_other')
            if new_par is None:pp='unknown_first' if j==1 else 'unknown_other'
            if role!='P0' and not new_par:pp='unspecified'
            yield Tok(f,k,role,j,q,lang,pp,s,split_token(s))
def next_after(a,i):return a[i+1] if i+1<len(a) else '$'
def prior_to(a,i):return a[i-1] if i>0 else '#'
def strict_count(seq, include_other=False):
    tab=defaultdict(Counter); triples=[]
    for w in seq:
        if not include_other and w.role!='P0':continue
        a=w.atoms
        for i,x in enumerate(a):
            if x not in tall:continue
            y=next_after(a,i)
            tab[w.pos,x][y]+=1
            tab['all',x][y]+=1
            if x in list('pfkt') and y=='e' and i+2<len(a) and a[i+2] in tall:
                triples.append([w.fol,w.locus,w.index,w.raw,x,a[i+2]])
    return tab,triples

with (opt.frozen/'COUNTS.tsv').open() as f:
    ref={}
    for z in csv.DictReader(f,delimiter='\t'):
        if z['policy']!='strict' or z['unit']!='glyph' or z['scope'] not in ('all','P0'):continue
        if z['stratum']!='all' and not z['stratum'].startswith('pos:'):continue
        ref[z['edition'],z['scope'],z['stratum'].removeprefix('pos:'),z['symbol']]=tuple(
            int(z[a]) for a in ('e','eligible_successors','terminal','total_symbol_count'))
tab_result={}; tokens={}
for n in files:
    tokens[n]=list(getrows(n))
    protect=list(getrows(n,True))
    oldsrc=Counter((a.fol,a.locus,a.role,a.raw) for a in tokens[n])
    new=Counter((a.fol,a.locus,a.role,a.raw) for a in protect)
    assert oldsrc==new, 'An editorial comment would change accepted tokens: '+n
    for scope in ('all','P0'):
        count,tris=strict_count(tokens[n],scope=='all')
        for (st,g),ct in count.items():
            k=(n,scope,st,g)
            assert ref[k]==(ct['e'],sum(ct.values())-ct['$'],ct['$'],sum(ct.values())),k
        if scope=='P0':
            group=lambda a:[sum(count['all',g][j] for g in a) if j!='$' else sum(count['all',g]['$'] for g in a) for j in ('e','$')]
            eligible=lambda a:sum(sum(count['all',g].values())-count['all',g]['$'] for g in a)
            bypos={st:[sum(count[st,g]['e'] for g in 'pf'),
                       sum(sum(count[st,g].values())-count[st,g]['$'] for g in 'pf')] for st in sorted({k[0] for k in count})}
            tab_result[n]={'all_pf_all_roles':sum(strict_count(tokens[n],True)[0]['all',g]['e'] for g in 'pf'),
                           'joined_vs_barrier_strict_raw_token_delta':len(oldsrc-new)+len(new-oldsrc),
                           'main':{g:[group(a)[0],eligible(a),group(a)[1]] for g,a in
                                   [('p',['p']),('f',['f']),('p/f',['p','f']),('k/t',['k','t']),('bench p/f',['cph','cfh'])]},
                           'by_paragraph_position_pf_next':bypos,
                           'pd_fd':[count['all',g]['d'] for g in 'pf'],'strict_tall_e_tall':tris}
assert {n:v['main']['p/f'][:2] for n,v in tab_result.items()}=={'ZL':[2,1357],'IT':[9,1595],'RF':[7,1557],'VT':[9,1598]}

models={
    'direct_e':{'p':'ke','f':'te'},'reverse_e':{'p':'te','f':'ke'},
    'direct_plain':{'p':'k','f':'t'},'reverse_plain':{'p':'t','f':'k'},
    'pooled_e':{'p':'ke/te','f':'ke/te'},'agnostic_plain':{'p':'k/t','f':'k/t'}}
with (opt.frozen/'EXPANSIONS.tsv').open() as f:
    expected={(x['edition'],int(x['held_quire']),x['mask'],x['mapping']):x for x in csv.DictReader(f,delimiter='\t')}
def make_bags(words,keep):
    models_bags=defaultdict(lambda:defaultdict(Counter))
    for w in words:
        a=w.atoms
        for i,x in enumerate(a):
            if x not in ('k','t'):continue
            before=prior_to(a,i)
            ctx=w.lang,w.pos,before
            b=next_after(a,i)
            if b not in keep:
                models_bags[x][ctx][b]+=1
                models_bags['k/t'][ctx][b]+=1
            if b=='e':
                c=next_after(a,i+1)
                if c not in keep:
                    models_bags[x+'e'][ctx][c]+=1
                    models_bags['ke/te'][ctx][c]+=1
    return models_bags
def equal_exposure(bags):
    reduced=defaultdict(lambda:defaultdict(Counter))
    for plain in 'kt':
        apt=plain+'e'
        for ctx in sorted(bags[plain].keys() & bags[apt].keys()):
            a,b=(sum(bags[name][ctx].values()) for name in (plain,apt))
            if not a or not b:continue
            for label,n in ((plain,a),(apt,b)):
                z=reduced[label][ctx]
                frac=min(a,b)/n
                for x,k in bags[label][ctx].items():z[x]+=k*frac
    return reduced
def global_counts(bags):
    total={}
    for tag,slices in bags.items():
        counts=Counter()
        for c in slices.values():counts.update(c)
        total[tag]=counts
    return total
def predict(outcome,label,where,mask,bags,totals):
    array=bags[label][where]; global_=totals.get(label,Counter())
    categories=26+len(bars)+1-len(mask)
    prob=(global_[outcome]+0.5)/(sum(global_.values())+0.5*categories)
    return (array[outcome]+10*prob)/(sum(array.values())+10)

details={};fold_summ={}
for n,seq in tokens.items():
    Q=defaultdict(list)
    for w in seq:
        if w.role=='P0' and w.q:Q[w.q].append(w)
    summary=defaultdict(Counter)
    for q,group in Q.items():
        target=[]
        for w in group:
            inds=[i for i,c in enumerate(w.atoms) if c in tall]
            if len(inds)==1 and w.atoms[inds[0]] in ('p','f'):target.append((w,inds[0]))
        if not target:continue
        train=[w for qq,z in Q.items() if qq!=q for w in z]
        outside=set(w.raw for w in train)
        for label,mask in (('full',set()),('exclude_e_d',set('ed'))):
            bags=make_bags(train,mask);totals=global_counts(bags)
            tgt=[(w,i) for w,i in target if next_after(w.atoms,i) not in mask]
            r={}; tiebreak={}
            for key,rule in models.items():
                scores=[]; hits=0; source_types=set(); hittypes=set()
                tok_checkable='/' not in rule['p']
                for w,i in tgt:
                    raw=w.atoms[i]
                    transform=rule[raw]
                    after=next_after(w.atoms,i); where=w.lang,w.pos,prior_to(w.atoms,i)
                    score=predict(after,transform,where,mask,bags,totals)
                    scores.append(-math.log2(score));source_types.add(w.raw)
                    if tok_checkable:
                        next_raw=''.join(w.atoms[:i]+(transform,)+w.atoms[i+1:])
                        if next_raw in outside:hits+=1;hittypes.add(w.raw)
                avg=math.fsum(scores)/len(tgt)
                expected_row=expected[n,q,label,key]
                assert len(tgt)==int(expected_row['targets']) and len(source_types)==int(expected_row['source_types'])
                assert abs(avg-float(expected_row['bits_per_target']))<1e-10,(n,q,label,key,avg)
                if tok_checkable:assert hits==int(expected_row['attested_tokens']) and len(hittypes)==int(expected_row['attested_source_types'])
                r[key]=[hits if tok_checkable else None,round(avg,9)]
            summary[label]['folds']+=1
            summary[label]['direct_e_more_attestation_vs_swap_e']+=r['direct_e'][0]>r['reverse_e'][0]
            summary[label]['direct_e_lower_loss_vs_swap_e']+=r['direct_e'][1]<r['reverse_e'][1]
            summary[label]['direct_e_lower_loss_vs_direct_plain']+=r['direct_e'][1]<r['direct_plain'][1]
            summary[label]['direct_e_more_attestation_vs_direct_plain']+=r['direct_e'][0]>r['direct_plain'][0]
            if q not in (13,20):continue
            if n=='IT':
                balanced=equal_exposure(bags);merged=global_counts(balanced)
                for k,x in models.items():
                    if '/' in x['p']:continue
                    all_bits=[]
                    for w,i in tgt:
                        a=w.atoms;xform=x[a[i]];loc=w.lang,w.pos,prior_to(a,i)
                        all_bits.append(-math.log2(predict(next_after(a,i),xform,loc,mask,balanced,merged)))
                    tiebreak[k]=round(math.fsum(all_bits)/len(tgt),9)
            ids=[f'Q{q:02d}',n,label]
            details['/'.join(ids)]={'n':len(tgt),'no_next':sum(next_after(w.atoms,i)=='$' for w,i in tgt),
                                   'fixed':[r[k] for k in models],'matched_counts_it':tiebreak}
    fold_summ[n]=summary

with (opt.frozen/'READERS.tsv').open() as f:votes=list(csv.DictReader(f,delimiter='\t'))
assert Counter(z['arm'] for z in votes)=={'exception':10,'p/f alternative control':3,'ordinary-ke/te':3}
agree={arm:[z['anonymous_id'] for z in votes if z['arm']==arm and z['reader_A']==z['reader_B']=='A']
       for arm in ('exception','p/f alternative control','ordinary-ke/te')}
assert agree=={'exception':['02','04','05','06','08','15'],'p/f alternative control':[],'ordinary-ke/te':['01','09','14']}
print(json.dumps({'counts':tab_result,'expansion_fold_totals':fold_summ,'detail_model_order':list(models),
                  'Q13_Q20':details,'reader_A_A':agree},indent=2,sort_keys=True))
