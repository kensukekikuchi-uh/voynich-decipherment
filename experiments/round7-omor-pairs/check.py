"""Python -B check.py IVTFF_DIR glyph.zip [tag=path ...]. Derives the physical opportunities; interpretations are manual, not labels inferred from EVA."""
import sys,json,hashlib,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'round7-omor'))
from audit import editions
from predict import count,excluded
from images import inventory
from fractions import Fraction
assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()=='de8394075243003faeca7d6af1a0101ae1180c0176575e88db4fb90055116e5b'
ranges=[('f5v','f5v.6',640,876,790,350,0),('f8v','f8v.1',1150,385,445,170,0),
 ('f10r','f10r.8',800,982,500,170,0),('f20v','f20v.2',1680,669,440,160,0),
 ('f21r','f21r.5',978,969,485,185,0),('f28v','f28v.5',829,763,455,170,0),
 ('f53r','f53r.9',225,2505,560,505,0)]
inventory(sys.argv[2],ranges,dict(x.split('=',1) for x in sys.argv[3:]))
data=editions(sys.argv[1])
result={}
for file,lines in data.items():
    loci=[l for l,(_,s) in lines.items() if count(s,'otol','chol')[0] and (l=='f53r.9' or not excluded.match(l))]
    assert loci==[x[1] for x in ranges],loci
    assert all(lines[l][1].startswith('otol.chol.') for l in ('f5v.6','f53r.9'))
    assert [l for l in lines if l.startswith('f5v.')]==[f'f5v.{n}' for n in range(1,7)]
    assert not any(count(lines[f'f5v.{n}'][1],'otol','chol')[0] for n in range(1,6))
    variants={}
    for k,v in [('otol','chol'),('okol','chol'),('otor','chol'),('chol','otol')]:
        variants[k+'.'+v]=[l for l,(_,s) in lines.items() if l.startswith('f5v.') and count(s,k,v)[0]]
    result[file]=dict(locked=loci,controls_same_side=variants)
# Manual coded author's numbered lines, NOT computed from EVA. No English glossary search.
s=list(csv.DictReader(Path('evidence.tsv').read_text().splitlines(),delimiter='\t'));assert len(s)==11
q=[r for r in s if r['status']=='readable'];assert len(q)==6
v=[r for r in q if r['locus']=='f5v.6'][0]
def hit(r,punc):
    x=r['local_A'].casefold()
    if punc:x=x.replace('’','')
    return x=='omor' and r['local_B'].casefold()=='éor'
assert hit(v,True) and not hit(v,False)
assert v['meaning_first']=='love' and v['meaning_second']=='sister'
m=sum(hit(r,True) for r in q);assert m==1
n=len(q)
result['human_reading']=dict(eligible=6,readable=1,unscored=5,semantic_matches=int(v['meaning_first'] in {'substance','essence'} and v['meaning_second']=='this'),
  normalized_punc_hits=m,exact_including_apostrophe=sum(hit(r,False) for r in q),same_face_uniform_line_upper_tail=str(Fraction(m,n)),
  inference='One parent document, one transferred 2-form position, different glosses. No corrected decipherment claim.')
Path('check.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
