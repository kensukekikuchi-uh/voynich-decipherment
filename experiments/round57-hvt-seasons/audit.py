"""Direct primary-source audit. No author's external code, fonts, or OCR. Python 3.12 and PyMuPDF 1.26.6."""
import json, hashlib, re, os, zipfile, itertools
from pathlib import Path
from fractions import Fraction
from difflib import SequenceMatcher
import fitz
from PIL import Image
data=Path(os.environ['VOY_MARG_DATA'])
inputs=json.loads(Path('sources.json').read_text())['inputs']
sha=lambda b:hashlib.sha256(b).hexdigest()
for k,v in inputs.items():
    assert sha((data/k).read_bytes())==v['sha256'], k
sg=json.loads((data/'m57sg.json').read_text())
meta={a['label']:a['value'] for a in sg['metadata']}
canv=next(c for c in sg['sequences'][0]['canvases'] if c['label']=='148')
assert Image.open(data/'m57sg1.jpg').size==(canv['width'],canv['height'])
assert 'csg-0248_148.jp2' in canv['images'][0]['resource']['@id']
out={'control':{k:meta[k] for k in ['Shelfmark','DOI','Date of Origin (English)']}|{'page':'148','region_xyxy':[1870,3070,3110,4400],'canvas':canv['@id']}, 'author':{},'notation':{}, 'crosswalk':{}, 'quartet':{}}
z=zipfile.ZipFile(data/'m57h.zip')
def doc(k):
    [f]=[p for p in z.namelist() if k in p and p.endswith('.pdf')]
    b=z.read(f);out['author'][f.split('/',1)[1]]=sha(b)
    return fitz.open(stream=b,filetype='pdf')
note=doc('HVT Notation Sheet')
normal=lambda s:' '.join(s.split())
ntext=normal(' '.join(p.get_text() for p in note))
paper=doc('Paper_Humoral')
layout=doc('85 Back')
title='Humoral Vector Theory'
assert title in paper[0].get_text()
assert all(a in ntext for a in ['o o Phlegm','b b Blood','g g Yellow Bile','r r Black Bile','c c Water','a a Air','e e Earth','f f Fire'])
B=layout[0].get_text("blocks")
def gather(x,w,ys,i):
    return ' '.join(normal(v) for a,b,c,d,v,*rest in B if x<=a<w and ys[i]<=b<ys[i+1])
dirs='NESW'
seasons=['Winter','Spring','Summer','Autumn']
cards=['Northern','Eastern','Southern','Western']
# HTT/S in the Notation Sheet is Adust; 'Death' is not freely folded into it.
D={"2":"Natural Spirit","3":"Animal Spirit","a":"Air","b":"Blood","c":"Water","d":"Animal Faculty","e":"Earth","f":"Fire","g":"Yellow Bile","h":"Radical Moisture","x":"Innate Heat","i":"One degree","j":"One degree","ij":"Two degrees","iij":"Three degrees","iiij":"Four degrees","o":"Phlegm","p":"Vital Faculty","q":"Aequalitas","r":"Black Bile","s":"Adust","n":"Natural Faculty","t":"Generative Faculty"}
assert all(k+' '+k+' '+w.lower() in ntext.lower() for k,w in D.items() if k!='i')
lettername=re.compile('|'.join(sorted(set(D.values())|{'Death','Vital Heat'},key=lambda x:(-len(x),x))))
V1={}; V2={}; T={}
trim=lambda s:''.join(s.split())
def runs(t,c='j'):
    return [len(m[0]) for m in re.finditer('i*'+c,t)]
def op(a,b):
    # For letter-level localized checks only: contiguous block diff, not a general minimum edit distance.
    return [dict(src_start0=j,src_end0=k,dest_start0=l,dest_end0=m,source=a[j:k],dest=b[l:m]) for tag,j,k,l,m in SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if tag!='equal']
stages={}
for i,side in enumerate(dirs):
    t=gather(1115,1440,[550,700,947,1145,1400],i)
    assert t==gather(874,1110,[550,700,947,1145,1400],i), 'font vs latin'
    u=gather(1445,1932,[550,700,947,1145,1400],i)
    v=gather(1935,2485,[740,960,1313,1530,1920],i)
    v=re.sub(r' (Spring|Summer|Autumn)$','',v)
    p1=normal(paper[72+(i//2)].get_text()).split(seasons[i]+' '+cards[i]+' Text ')[1]
    p2=normal(paper[75+(i//2)].get_text()).split(seasons[i]+' ')[1]
    assert p1.startswith(t+' '+u) and p2.startswith(v),side
    T[side]=t; V1[side]=u; V2[side]=v
    atoms=re.findall(r'i*j|[^\s]',t)
    predicted=[D.get(x,'?') for x in atoms]
    assert not re.sub(r'[,/\s]','',lettername.sub('',u))
    observed=lettername.findall(u)
    A=re.findall(r'i*j|i',t)
    implied=[len(a) for a in A]
    stated=[['One','Two','Three','Four'].index(a)+1 for a in re.findall(r'(\w+) degrees?',u)]
    literal=re.sub(r'\([^)]*\)','',v)
    assert re.fullmatch('[a-z0-9 ]+',literal)
    orids=[j for j,a in enumerate(t.split(),1) if a=='or']
    # Index a v-gloss by corresponding t span, allowing spaces but NOT arbitrary deletions.
    dest=trim(literal); source=trim(t)
    pairs={j+l:k+l for j,k,w in SequenceMatcher(None,source,dest,autojunk=False).get_matching_blocks() for l in range(w)}
    vspans={}; cursor=0
    for g in re.finditer(r'([a-z0-9]+)\(([^)]+)\)',v):
        a,b=g.groups();vspans[(cursor,cursor+len(a))]=(a,b);cursor+=len(a)
    assert cursor==len(dest)
    for j in orids:
        n=len(''.join(t.split()[:j-1]));k=pairs[n]
        assert pairs[n+1]==k+1 and vspans[(k,k+2)]==('or','congealing')
    groups=[]
    for (start,end),(frag,gloss) in vspans.items():
        if not re.search('[ij]',frag):continue
        groups.append(dict(htt=frag,with_j='j' in frag,degree_literal='degree' in gloss,
                           intensity=bool(re.search('intensity|strong|moderate|weakly',gloss))))
    stages[side]=dict(htt_words=len(t.split()),g1_slash_parts=len(u.split('/')),g2_spaces=len(literal.split()),first_stage_count=len(atoms), printed_count=len(observed),
       other_unlisted_letters=sorted(set(t)-set(' abcdefghijnopqrstx1234')),
       g1_label_diffs=op(predicted,observed), degree_source=implied, degree_english=stated,
       g1_j_values=runs(t), unanchored_i=t.count('i')-sum(x-1 for x in runs(t)),
       g2_j_values=runs(literal),g2_i_groups=groups, g2_edits_without_spaces=op(source,dest),
       g2_edits_with_spaces=op(t,literal),g2_or_words_congealing=orids)
    assert implied==stated
    assert sum(1 for x in observed if 'degree' in x)==len(A)
for g,k,orig,v2 in [('S',20,'qobaij','qob(feeding the crucible)aj(thin spirit)'),('W',7,'qobaij','qob(feeding the crucible)aij(balanced pneuma)')]:
    assert T[g].split()[k-1]==orig and v2 in V2[g]
    assert 'Aequalitas, Phlegm, Blood, Air, Two degrees' in V1[g]
out['notation']=stages
out['summary']={'degree_literal_matches':sum(len(d['degree_source']) for d in stages.values()),
                'htt_j_total':sum(len(d['g1_j_values']) for d in stages.values()),
                'g2_j_intensity':sum(x['intensity'] for d in stages.values() for x in d['g2_i_groups'] if x['with_j']),
                'n_number_words':sum(x['degree_literal'] for d in stages.values() for x in d['g2_i_groups'] if x['with_j']),
                'or_instances':sum(len(d['g2_or_words_congealing']) for d in stages.values())}
# Raw n-return sequence, with no substring edits/normalizing uncertain alternatives.
lines={'N':range(2,7),'E':range(7,12),'S':range(12,18),'W':range(18,24)}
for k in ['m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt']:
    raw={}
    for row in (data/k).read_text('latin1').splitlines():
        m=re.match(r'^<f85r2\.(\d+),.Pb>',row)
        if m:raw[int(m[1])]=re.sub('<[^>]+>','',row).strip()
    assert sorted(raw)==list(range(2,24))
    assert not any(re.search(r'\[[^\]]*[ni]|\{[^}]*[in]',r) for r in raw.values())
    seq={}
    for side,ids in lines.items():
        refs=[(h,len(x[0])) for h in ids for x in re.finditer('i*n',raw[h])]
        a=runs(T[side]);b=[n for h,n in refs]
        # Physical-order diagnostic. The 2nd candidate of line .20 ('ain') has a terminal r in HTT 'air', not j.
        hvt_loci={'N':[(2,1),(2,2),(3,1),(4,1),(4,2)], 'E':[(8,1),(9,1),(9,2),(11,1),(11,2)],
                    'S':[(12,1),(13,1),(14,1),(16,1),(16,2),(16,3),(17,1)],
                    'W':[(18,1),(19,1),(20,1),(21,1),(22,1)]}[side]
        assert len(hvt_loci)==len(a)
        aligned={loc:val for loc,val in zip(hvt_loci,a)}
        locations={}; mismatch=[]
        for h,vv in refs:
            locations[h]=locations.get(h,0)+1;loc=(h,locations[h])
            if aligned.get(loc)!=vv:
                mismatch.append(dict(line=h,occurrence=loc[1],hvt=aligned.get(loc),eva=vv))
        assert set(hvt_loci).issubset({(h,j+1) for h in locations for j in range(locations[h])})
        seq[side]=dict(hvt=a,eva_refs=refs,exact=a==b,unadjusted_positional_equal=sum(x==y for x,y in zip(a,b)),unadjusted_denominator=max(len(a),len(b)),physical_mismatches=mismatch)
    seq['anchors']={str(no):re.findall(r'[^.,]*n[^.,]*',raw[no]) for no in [12,13,16,19,20]}
    out['crosswalk'][k]=seq
# Exploratory supplement following HISTORIC.md, not used to assign labels to figure.
bindings=['co','ab','fg','er']
first={}; counts={}; props={}
for side,t in T.items():
    first[side]='';counts[side]={};props[side]={}
    for fam in ['cafe','obgr']:
        first[side]+=next(x for x in t if x in fam)
        n=sum(t.count(x) for x in fam)
        for x in fam:
            counts[side][x]=t.count(x)
            props[side][x]=Fraction(t.count(x),n)
def get(p):
    firsthits=[];maxhits=[]
    for side,pair in zip(dirs,p):
        for j,x in enumerate(pair):
            if x==first[side][j]: firsthits.append([side,x])
            if all(props[side][x]>props[other][x] for other in dirs if other!=side):maxhits.append([side,x])
    return firsthits,maxhits
hits=get(bindings)
comp=[list(map(len,get(p))) for p in itertools.permutations(bindings)]
out['quartet']=dict(prediction=bindings,observed_first=first,counts=counts,first_hits=hits[0],
                     concentration_hits=hits[1],at_least_out_of_24=[sum(x[j]>=len(hits[j]) for x in comp) for j in [0,1]])
print(json.dumps(out,ensure_ascii=False,indent=2))
