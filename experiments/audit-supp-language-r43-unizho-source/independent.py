#!/usr/bin/env python3
"""Non-author recount from pinned bytes. Does not import the previous auditors or run R."""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha1, sha256
from html.parser import HTMLParser
from io import StringIO
from itertools import product
import json
from math import prod
from pathlib import Path
import re
import subprocess

FACES = ('f75r', 'f75v', 'f76r', 'f78r')
PREFIX = '概念マッピング:'
OPEN, CLOSE = chr(1), chr(2)
HASHES = {
 '42japi.json': '6d24acd00e2fdeb5c7947bc5287221916fc7f8c34078c02ab1987d5f3f2e55fd',
 '42j.htm': '6cef5652da95e65baa400ccdfaf47b13a8a65f17e88d055d57007c791b08becb',
 'text16e6.evt.gz': 'd29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da',
 '43pubwords.txt': '6b5f4e698940d8d18e32f1bb0f21990af2ea45fee73b60cd71b2e0fcaef153f0',
 '43words.txt': 'e65d24743bbc736134d2d42069578e400556d6ba80f1561af3f660c66d81f0de',
 '43r.evt': '309e717d0dcc13115eace006eb40ece6c0ac89faab48f1569dcb9732d26b02f0',
 '43code0.Rmd': '7fac8c3f2b8f94fdc13337c20411bf5e3796a1c4707af0e9a965bacc40d55508',
 '43code1.Rmd': '8bdb08016ac604a66d8b42c95960ce5df2324a556e7195e55b8646776bcced6f',
}
BLOBS = {
 '43pubwords.txt':'1147be62aa4aac48ee29f4e277a8d9e55a083342', '43words.txt':'d681f28e3dd3b562010f61459f7f153b67a11cf5',
 '43r.evt':'1bf963868c0c0e9a241241b4711c253eacd0744b', '43code0.Rmd':'d9470b982df16d181ed40ee7c337239eb31671e3',
 '43code1.Rmd':'06cc5eed46771f4962ac53cbae0c47a103d9a65a',
}


def assert_hash(path, name):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == HASHES[name], path
    if name in BLOBS:
        assert sha1(('blob '+str(len(data))+chr(0)).encode() + data).hexdigest() == BLOBS[name], path
    return data


class Events(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.items = []

    def handle_starttag(self, tag, attrs):
        if tag in ('h2','h3','li'):
            self.stack.append((tag, []))
        elif tag == 'em' and self.stack:
            self.stack[-1][1].append(OPEN)

    def handle_data(self, data):
        if self.stack:
            self.stack[-1][1].append(data)

    def handle_endtag(self, tag):
        if tag == 'em' and self.stack:
            self.stack[-1][1].append(CLOSE)
        if self.stack and tag == self.stack[-1][0]:
            _, buf = self.stack.pop()
            self.items.append((tag, ''.join(buf).strip()))


def events(txt):
    thing = Events()
    thing.feed(txt)
    thing.close()
    return thing.items


def rows(raw):
    numbered = {}
    empty = {}
    face = number = None
    for t,s in events(raw):
        if t=='h2':
            m = re.search(r'\bf7\d[vr]\b', s)
            face = m[0] if m and m[0] in FACES else None
            number = None
        elif t=='h3':
            m=re.fullmatch(r'Line\s+([0-9]+)',s)
            number=int(m[1]) if m else None
        elif face and number is not None:
            k=(face,number)
            if s.startswith(PREFIX):
                assert k not in numbered
                numbered[k]=s[len(PREFIX):].strip()
            if s.startswith('EVA原本:'):
                assert k not in empty
                empty[k]=s[len('EVA原本:'):].strip()
    return numbered,empty


def restore(s,glyph):
    return s.replace(OPEN,glyph).replace(CLOSE,glyph)


def words(article,glyph='*', keep=False):
    return {k:[w if keep else w.strip('*') for w in restore(s,glyph).split()] for k,s in article.items()}


def compare_display(reconstructed, mark):
    matches=[]
    for f in FACES:
        expected=[v for k,v in reconstructed.items() if k[0]==f]
        payload=''.join('- **'+PREFIX+'** '+restore(s,mark)+'\n' for s in expected)
        result=subprocess.run(['pandoc','-f','commonmark','-t','html','--sandbox','--wrap=none'],input=payload.encode(),
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        htmls=[z[len(PREFIX):].strip() for t,z in events(result.stdout.decode()) if t=='li' and z.startswith(PREFIX)]
        assert len(expected)==len(htmls)
        matches.extend(a==b for a,b in zip(expected,htmls))
    return sum(matches)


def read_tsv(data):
    csvfile=csv.DictReader(StringIO(data.decode('utf8'),newline=''),delimiter='\t')
    records=[]
    whole=0
    for d in csvfile:
        whole+=1
        if d['folio'] in FACES:
            records.append((csvfile.line_num,d))
    return whole, records, csvfile.fieldnames


def combine(records, *, h=False, unique=True, place=False, field='word'):
    out=defaultdict(list);seen=set()
    for ln,r in records:
        f,n,pos,w=(r[k] for k in ('folio','line_number','line_initial',field))
        if not re.fullmatch('[0-9]+',n) or not w or h and r['transcriber']!='H':
            continue
        key=(f,int(n))
        id=key+(int(pos),w)+( (r['placement'],) if place else () )
        if unique and id in seen:continue
        seen.add(id)
        out[key].append(w)
    return out


def old_evt(data):
    out=defaultdict(list);d=defaultdict(set)
    for s in gzip.decompress(data).decode('latin-1').splitlines():
        m=re.match(r'^<(f\d+[rv])\.[^.]+\.([0-9]+);[^>]+>\s*(.*)',s)
        if not m or m[1] not in FACES:continue
        key=(m[1],int(m[2]))
        txt=re.sub(r'\{([^{}]*)\}',lambda q:'.'+q[1][6:]+'.' if q[1].startswith('label:') else '',m[3])
        txt=re.sub(r'[^a-z.,= -]','',txt)
        parts=[q for q in re.split(r'[.,= -]+',txt) if q]
        for i,q in enumerate(parts,1):
            if (i,q) not in d[key]:
                d[key].add((i,q));out[key].append(q)
    return out


def literal(w):
    return w[1:-1] if w.startswith('[') and w.endswith(']') else None


def fits(x,y):
    return len(x)==len(y) and all(literal(z) is None or a==literal(z) for a,z in zip(x,y))


def tag(k):
    return k[0]+'.'+str(k[1])


def count(table, targets, pilot):
    keys=list(targets)
    scores={}
    for f in (*FACES,'later_two','all'):
        k2=[k for k in keys if f=='all' or k[0]==f or f=='later_two' and k[0] in FACES[2:]]
        ok=[k for k in k2 if fits(table.get(k,[]),targets[k])]
        paired=[(a,b)for k in ok for a,b in zip(table[k],targets[k])]
        seen=[(a,b)for a,b in paired if a in pilot]
        scores[f]={'rows':len(k2),'length_only':sum(len(table.get(k,[]))==len(targets[k]) for k in k2),
                   'literal_ok':len(ok),'informative_ok':sum(any(literal(y) is not None for y in targets[k]) for k in ok),
                   'aligned_slots':len(paired),'bracketed_slots':sum(literal(b) is not None for a,b in paired),
                   'calibration_types_eligible':len(seen),'calibration_form_displays':sum(literal(b) is not None for a,b in seen),
                   'calibration_wrong_display':sum(pilot[a]!=b for a,b in seen),'misses':[tag(k)for k in k2 if k not in ok]}
    return scores


def build(t,z,m=None):
    if len(t)!=len(z):return None
    out={} if m is None else m.copy()
    for a,b in zip(t,z):
        if literal(b) is not None and literal(b)!=a:return None
        if a in out and out[a]!=b:return None
        out[a]=b
    return out


def cut(x,i):
    return x[:i-1]+x[i:]


def residual(tsv, visible, marked, pilot):
    train=[k for k,y in marked.items() if len(tsv.get(k,[]))==len(y)]
    extra=[k for k,y in marked.items() if len(tsv.get(k,[]))==len(y)+1]
    beyond=[tag(k)for k in marked if k not in train+extra]
    assert len(train)==158 and len(extra)==10 and beyond==['f75v.99']
    prior={}
    for k in train:
        prior=build(tsv[k],marked[k],prior)
        assert prior is not None
    # The same fixed six rows were graded without exterior stars in the original score.
    def pilot_only(x,y):
        return fits(x,y) and all(a not in pilot or pilot[a]==b for a,b in zip(x,y))
    pilot_loose={k:[j for j in range(1,len(tsv[k])+1) if pilot_only(cut(tsv[k],j),visible[k])] for k in extra}
    pilot_row_function={k:[j for j in pilot_loose[k] if build(cut(tsv[k],j),visible[k],pilot) is not None] for k in extra}
    local={k:[j for j in pilot_loose[k] if build(cut(tsv[k],j),marked[k],prior) is not None] for k in extra}
    good=[]
    for ix in product(*local.values()):
        pool=prior.copy()
        for k,n in zip(extra,ix):
            pool=build(cut(tsv[k],n),marked[k],pool)
            if pool is None:break
        if pool is not None:good.append(ix)
    stars={}
    for k in extra:
        p=[j for j,x in enumerate(tsv[k],1)if x.startswith('*')]
        assert len(p)==1
        stars[k]=p[0]
    return {'calibration_only_product':prod(map(len,pilot_loose.values())),
            'calibration_plus_within_one_row_function_product':prod(map(len,pilot_row_function.values())),
            'independent_fullrow_constraints_product':prod(map(len,local.values())),
            'joint_compatible_vectors':len(good),'modelled_rows':len(train),'known_types':len(prior),
            'opaque_display_values':len(set(prior.values())),'recurrent_types':sum(v>1 for v in Counter(x for k in train for x in tsv[k]).values()),
            'matched_rows_with_star_initial':sum(any(x.startswith('*')for x in tsv[k]) for k in train),
            'uncounted_always_cut_star_vector_exists':tuple(stars.values()) in good,'unmapped':beyond,
            'forced_star':[tag(k) for j,k in enumerate(extra)if {p[j]for p in good}=={stars[k]}],
            'all_vector_positions':{tag(k):sorted({p[j]for p in good})for j,k in enumerate(extra)},
            'histogram_chosen_star':dict(sorted(Counter(sum(j==s for j,s in zip(p,stars.values()))for p in good).items())),
            'vectors_sha':sha256(json.dumps(good).encode()).hexdigest()}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('archive',type=Path);p.add_argument('evt_dir',type=Path)
    a=p.parse_args()
    raw={n:assert_hash((a.evt_dir if n.endswith('.gz') else a.archive)/n,n)for n in HASHES}
    response=json.loads(raw['42japi.json'])['article']; body=response['body_html']
    assert sha256(body.encode()).hexdigest()=='046975aaf2f2596f036936fc75d46a2c9d9b05c354c4896923dd2b8f1677faba'
    art,blank=rows(body)
    assert (art,blank)==rows(raw['42j.htm'].decode('utf8'))
    assert len(art)==169 and art.keys()==blank.keys() and not any(blank.values())
    assert gzip.decompress(raw['text16e6.evt.gz'])==raw['43r.evt']
    assert 'transcriber == \'H\'' in raw['43code1.Rmd'].decode('utf8')
    visible=words(art,'')
    fixed=words(art,'*')
    prev=old_evt(raw['text16e6.evt.gz'])
    pilot={}
    for i in range(1,7):
        k=('f75r',i);pilot=build(prev[k],visible[k],pilot);assert pilot is not None
    assert len(pilot)==81
    n1,t1,cols1=read_tsv(raw['43pubwords.txt'])
    n2,t2,cols2=read_tsv(raw['43words.txt'])
    assert cols1==cols2 and len(cols1)==17
    a=combine(t1);b=combine(t2);assert a==b
    controls={}
    for name,tab in [('H only',combine(t1,h=True)),('no dedup',combine(t1,unique=False)),
                     ('dedup retains placement',combine(t1,place=True)),('complex_word',combine(t1,field='complex_word'))]:
        controls[name]={'visible_all':count(tab,visible,pilot)['all']['literal_ok'],
                        'restored_all':count(tab,fixed,pilot)['all']['literal_ok'],
                        'different_article_rows':sum(a.get(k,[])!=tab.get(k,[])for k in art)}
        if name=='dedup retains placement':
            controls[name]['different_article_rows_locations']=[[tag(k),len(a.get(k,[])),len(tab.get(k,[]))] for k in art if a.get(k,[])!=tab.get(k,[])]
    groups=defaultdict(list)
    for n,r in t1:
        if r['folio']=='f75v' and r['line_number'] in ('30','31') and r['word']:
            groups[r['line_number'],r['line_initial'],r['word']].append([n,r['placement'],r['transcriber']])
    controls['dedup retains placement']['cross_placement_duplicates']=[
        [list(k),v] for k,v in groups.items() if len({z[1]for z in v})>1]
    l0=count(prev,visible,pilot)
    l1=count(a,visible,pilot)
    l2=count(a,fixed,pilot)
    assert (l0['all']['literal_ok'],l1['all']['literal_ok'],l2['all']['literal_ok'])==(148,148,158)
    assert (l0['later_two']['literal_ok'],l1['later_two']['literal_ok'],l2['later_two']['literal_ok'])==(84,82,86)
    rescued=sorted(set(l1['all']['misses'])-set(l2['all']['misses']))
    assert len(rescued)==10
    changes=[{'k':tag(k),'slot':i,'was':v,'now':z,'source':a[k][i-1]}
             for k in art if tag(k) in rescued for i,(v,z) in enumerate(zip(visible[k],fixed[k]),1)
             if v!=z and literal(z) is not None]
    assert len(changes)==10 and all(x['now']=='['+x['source']+']' and '*' in x['source'] for x in changes)
    outs={
      'total_records':[n1,n2],'four_face_records':[len(t1),len(t2)],
      'columns_differing_on_four_faces':[c for c in cols1 if [r[c] for _,r in t1]!=[r[c]for _,r in t2]],
      'excluded_on_four_faces':{'nondecimal':sum(not r['line_number'].isdigit() for _,r in t1),
                                'empty_after_numeric_only':sum(r['line_number'].isdigit() and not r['word'] for _,r in t1)},
      'counts_by_face':dict(Counter(k[0]for k in art)),'empty_eva':len(blank),
      'render_rows_with_em':sum(OPEN in w for w in art.values()),'em_pairs':sum(s.count(OPEN)for s in art.values()),
      'em_html_roundtrip':{m:compare_display(art,t)for m,t in [('star','*'),('underscore','_'),('visible','')]},
      'raw_html_intraword_example': '[e</em>ckhydy]' in body,
      'two_examples_have_star_in_original_evt':{pat:any(li.startswith(pat) and text in li for li in raw['43r.evt'].decode('latin-1').splitlines()) for pat,text in {'<f75r.P.10;C>':'e*ckhy!dy','<f78r.P.35;F>':'she*'}.items()},
      'first_row_f78r_matching_label_slots':[[i,w]for i,w in enumerate(a[('f78r',1)],1)if w in ('okchdldlo','okchdldyo')],
      'old_visible':l0,'new_visible':l1,'new_restored':l2,'controls':controls,'changed_star_echoes':changes,
      'with_exterior_marks':residual(a,fixed,words(art,'*',True),pilot),'without_exterior_marks':residual(a,fixed,fixed,pilot),
      'f75v_4a':[(n,r['transcriber'],r['placement'],r['line_initial'],r['word'],fixed[('f75v',99)]==['['+r['word']+']'])
                 for n,r in t1 if r['folio']=='f75v' and r['line_number']=='4a'],
      'f78r_labels':[(n,r['line_number'],r['transcriber'],r['line_initial'],r['word'])
                     for n,r in t1 if r['folio']=='f78r' and r['placement']=='X' and r['line_number'] in ('1','2')]}
    assert outs['with_exterior_marks']['calibration_only_product']==1440
    assert outs['with_exterior_marks']['joint_compatible_vectors']==180
    assert outs['without_exterior_marks']['joint_compatible_vectors']==252
    print(json.dumps(outs,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
