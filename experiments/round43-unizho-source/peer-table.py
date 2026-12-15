"""Independent checking of two published word tables against the fixed 169 rows.
No third-party scripts or result files are used. Use the previously fixed HTML extraction.
"""
import argparse, csv, gzip
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import json, re

base={}
src=Path(__file__).with_name('peer.py').read_text()
exec(src.split('api=Path',1)[0],base)
WANT=base['WANT']
files={'Corpora':'6b5f4e698940d8d18e32f1bb0f21990af2ea45fee73b60cd71b2e0fcaef153f0',
       'R-code':'e65d24743bbc736134d2d42069578e400556d6ba80f1561af3f660c66d81f0de'}
def pin(path, digest):
    b=path.read_bytes()
    assert sha256(b).hexdigest()==digest,path
    return b

def stream(path, *, h=False, dedup=True):
    ans=defaultdict(list);seen=set()
    with path.open(encoding='utf-8',newline='') as f:
        for r in csv.DictReader(f, delimiter='\t',quotechar='"'):
            face,n,p,t=(r[k] for k in ('folio','line_number','line_initial','word'))
            if face not in WANT or not re.fullmatch(r'[0-9]+',n) or not t or (h and r['transcriber']!='H'):
                continue
            key=(face,n,p,t)
            if dedup and key in seen:
                continue
            seen.add(key)
            ans[(face,int(n))].append(t)
    return ans

def matches(inp,out,star):
    rr=r'\[[a-z*]+\]' if star else r'\[[a-z]+\]'
    if len(inp)!=len(out):
        return 'length'
    if any(x!=y[1:-1] for x,y in zip(inp,out) if re.fullmatch(rr,y)):
        return 'literal'
    return 'pass'

def trainmap(inp,out,star=True):
    words=defaultdict(set)
    subset=[(k,line) for k,line in out.items() if k[0]=='f75r' and 1<=k[1]<=6]
    assert len(subset)==6
    fails=[k[1] for k,line in subset if matches(inp.get(k,[]),line,star)!='pass']
    if fails:
        return {},{'all_six_match':False,'nonmatching_calibration_lines':fails,'forms':None,'ambiguous_forms':None}
    for k,line in subset:
        for w,v in zip(inp[k],line):
            words[w].add(v)
    return {w:next(iter(vals)) for w,vals in words.items() if len(vals)==1},{
        'all_six_match':True,'forms':len(words),'ambiguous_forms':sum(len(v)!=1 for v in words.values())}

def score(inp, out, ref):
    learned, t=trainmap(inp,out)
    t['same_as_locked_EVT_81']=learned==ref
    def per(rows, star):
        detail={}
        for k,o in sorted(rows.items()):
            s=matches(inp.get(k,[]),o,star)
            detail[k]=s
        good=sum(s=='pass' for s in detail.values())
        rr=r'\[[a-z*]+\]' if star else r'\[[a-z]+\]'
        inf={k for k,o in rows.items() if any(re.fullmatch(rr,x) for x in o)}
        cmp=[]
        for k,o in sorted(rows.items()):
            if detail[k]=='pass':
                for j,(w,x) in enumerate(zip(inp[k],o),1):
                    if w in ref:
                        cmp.append((k,j,ref[w]==x))
        return dict(n=len(rows),pass_=good,informative_total=len(inf),
                    informative_pass=sum(detail[k]=='pass' for k in inf),
                    form_map_eligible_on_passing_rows=len(cmp),
                    form_map_agree_on_passing_rows=sum(ok for k,j,ok in cmp),
                    form_map_mismatch=[(k[0],k[1],j) for k,j,ok in cmp if not ok],
                    nonmatching=[(k[0],k[1],s,len(inp.get(k,[])),len(rows[k])) for k,s in detail.items() if s!='pass'])
    ans={'calibration':t,'tables':{}}
    for star in (True,False):
        ans['tables']['exact_bracket_star' if star else 'ignore_bracket_star']={}
        for face in (*WANT,'all','holdout_76r_78r'):
            subset={k:v for k,v in out.items() if face=='all' or face==k[0] or face=='holdout_76r_78r' and k[0] in WANT[2:]}
            ans['tables']['exact_bracket_star' if star else 'ignore_bracket_star'][face]=per(subset,star)
    return ans

def main():
    ap=argparse.ArgumentParser()
    for n in ('article','evt','corpora','rcode'):
        ap.add_argument(n,type=Path)
    a=ap.parse_args()
    art=json.loads(pin(a.article,base['HI']))['article']['body_html']
    assert sha256(art.encode()).hexdigest()==base['HI_PART']
    out,_=base['pub'](art); assert len(out)==169,len(out)
    frozen=base['transcriptions'](gzip.decompress(pin(a.evt,base['TX'])).decode('iso8859-1'),'locked')
    ref,refinfo=trainmap(frozen,out)
    assert refinfo['forms']==81 and not refinfo['ambiguous_forms']
    result={}
    for (nm,dig),path in zip(files.items(),[a.corpora,a.rcode]):
        pin(path,dig)
        result[nm]={mode:score(stream(path,h=h,dedup=dd),out,ref) for mode,h,dd in (('dedup',False,True),('H-dedup',True,True),('no-dedup',False,False))}
    print(json.dumps(result,ensure_ascii=False,indent=1))
if __name__=='__main__':
    main()
