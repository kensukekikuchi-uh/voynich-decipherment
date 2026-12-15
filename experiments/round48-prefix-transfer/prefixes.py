"""Read static publisher tables, reproduce the reported form statistic and separately test transfer."""
import os,json,hashlib,re
from pathlib import Path
from zipfile import ZipFile
D=Path(os.environ.get('VOY_MARG_DATA','.'))
def source(name,digest):
    f=D/name;assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
    return f
published=json.loads(source("m47p37.json","478b63926aecb9669daf435602ce9c8dce400e76184227949da0c6cdd86c6438").read_text())['f49v_acrostic_and_key_analysis']
source('m47p37.py','9a1d0b398978d03b8812677d117e2f0bc65f5902feb8ddf2e9c262c7f02534ea')
z=ZipFile(source('m43repo.zip','19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870'))
def clean(s):
    s=re.sub('<!--?[^>]*>','',s).split('.')[0]
    s=re.sub('<[^>]*>','',s)
    s=re.sub(r'\[([^]:]+):[^]]+\]',r'\1',s)
    return s.translate(str.maketrans('','','[]?!*,\'')).strip()
def cls(t):
    return next((a+'-' for a in ('qo','ch','sh','o','d','y') if t.startswith(a)),'G-' if t[0] in 'ktpf' else 'OTHER')
def equal(a,b):
    assert len(a)==len(b)
    return [int(x==y) for x,y in zip(a,b)]
results={}
for f in ('ZL3b-n','IT2a-n','RF1b-e'):
    b=z.read(next(s for s in z.namelist() if s.endswith('/data/corpus/'+f+'.txt'))).decode('latin1')
    yy=re.findall(r'^<f49v\.(\d+),.P.>[ \t]*([^\r\n]+)',b,re.M)
    assert [int(i) for i,w in yy]==list(range(2,53,2))
    literal=[w.split('.')[0].replace('<%>','') for i,w in yy]
    a=[clean(w) for i,w in yy]; c=list(map(cls,a))
    if f=='ZL3b-n':
        assert [p['w1'] for p in published['pairs']]==a
        assert published['w1_onset_sequence']==c
    occ=equal(c[1:],c[:-1]);lag=equal(c[3:],c[:-3]);p3=c[17:]
    fit=['qo-','ch-','o-']*3
    assert p3[:4]==fit[:4]
    actualprefix=[equal(c[j:j+4],fit[:4]) for j in [2,10]]
    actualword=[equal(a[j:j+4],a[17:21]) for j in [2,10]]
    h=['ch-','o-','qo-']*2
    blocks=[c[j:j+6] for j in (0,8,15)]
    results[f]={'sample':{'n':len(c),'slot2-6':literal[1:6],'slot10-14':literal[9:14],'slot17-21':literal[16:21]},
        'classes':c,'n_adj_same':sum(occ),'n_lag_three_same':sum(lag),'p3_is_periodic':equal(p3,fit),
        'p3_lag3':equal(p3[:6],p3[3:]),'p3_exact6_8check':a[17:],
        'transfer_class':actualprefix,'transfer_word':actualword,
        'exclude_r':sum(actualprefix[0][1:])+sum(actualprefix[1]),
        'phase0_1_2_all_blocks':[[sum(equal(group,h[k:]+h[:k])) for k in range(3)] for group in blocks],
        'phase_from_first_three':equal(c[9:14],fit[:5])}
print(json.dumps(results,indent=1))
