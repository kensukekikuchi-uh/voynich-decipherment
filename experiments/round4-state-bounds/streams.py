"""Frozen lexical masks and exact inventory normalizations. Public editions only."""
from pathlib import Path
from collections import Counter
import sys,os,json,re,hashlib
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',HERE.parent))
E=Path(os.environ.get('VM_EDITION',ROOT/'editions'))
LAT=Path(os.environ.get('VM_LATIN',ROOT/'cipher'))
def sha(data):return hashlib.sha256(data).hexdigest()
def check(p,h):
    assert sha(p.read_bytes())==h,str(p)
    return p
def put(x,name):(HERE/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert __debug__ and sys.version_info[:2]>=(3,11)
check(HERE/'PLAN.txt','85509c5a5f0e2cf7c8dcd80122a38e8f818ba13740175b07e42346b4e5cdad37')
check(HERE/'toy.json','2d30b9734686137bcc2f5ccdf471d67d2b50c5f8f082f279aea5aab404b76e19')
check(ROOT/'round3-q-marker'/'codec.py','42d52902d287843e8391d1768f51b154cfc0ab1703aa31bdf47031e5911c794c')
check(ROOT/'round2-abbreviation'/'prepare.py','906dfc24286f9e35470d18acc1a195492d2c227a3bd8b056bbc0c7e11053d674')
sys.path[:0]=[str(ROOT/'round3-q-marker'),str(ROOT/'round2-abbreviation')]
from codec import read
import prepare as src
def filled(tag):
    return check(E/(tag+'.xml'),{
        'F120':'3eb0482fe320e8d6649c12ad6454cf6b0bde27010918d1c020fa55e0965a7c91',
        'F001':'0120ea8bebf44b371805150c9d48369641a77a43903ac642a7f09c386af698c9',
        'F167':'75cfc001be7c2fa1eaeddf78dc9324e76efd5d03e89076e136afc3c8c03a3563',
        'F292':'0210231ec110bc66593f0817fadf746c8925075c413036ca6eca249b4c0d1b49'}[tag])
def refs(tag):
    if tag.startswith('F') and tag!='French':
        data,_=src.german(filled(tag),tag=='F120')
    elif tag=='French':
        data,_=src.french(check(E/'French.zip','ab2a8a36aaad5c11ffaf3722c1eb6b3c23cb378a4a48ccf599710c2f3260b575'))
    else:
        data,_=src.ppea(check(E/(tag+'-text.xml'),{
            'PPEA-F':'e93dde703c208fa4890c4d6295f9418bf4176d30edba190f014584071d3ab9e7',
            'PPEA-L':'040290528274286604802242d9a4b5bc95832265b9104a0b669c2bf1dbd6a827'}[tag]))
    return [[list(r.get(k))for r in data]for k in(1,0)]
def latin(tag):
    p=check(LAT/(tag+'.txt'),{'udante':'6ae19fe68c46e359d2e9c8292af7f28da2cf9d0c4ad58f8e7460a5329d003fd7',
                         'ittb':'d454ed570874c2194b4248de361d48a96ee7153eb76fdc00bdb35b1fcb83e228'}[tag])
    out=[]
    for r in p.read_text().splitlines():
        if not r.startswith('# text = '):continue
        words=[src.norm(s)for s in r[9:].split()]
        if any(words):out.append([w for w in words if w])
    assert len(out)>100
    return out
def groups(tag,merged):
    out={k:[] for k in 'OMT'}
    for line in read(tag):
        bucket=out[line.block];cur=[]
        for i,word in enumerate(line.words):
            if not word or (i>0 and line.marks[i-1]!='.'):
                if cur:bucket.append(cur);cur=[]
            if word:
                if merged:word=re.sub('^qo(?=[a-z])','Q',word).replace('ch','C').replace('sh','S')
                cur.append(word)
        if cur:bucket.append(cur)
    return out
def sample_info(rows):
    return dict(segments=len(rows),words=sum(map(len,rows)),signs=sum(len(w)for r in rows for w in r),
             symbols=''.join(sorted(set(''.join(''.join(r)for r in rows)))),
             sha256=sha('\n'.join(' '.join(r)for r in rows).encode()))
def pack(words):
    assert words and all(words)
    stream=''.join(words);gaps=''.join('0'*(len(w)-1)+'1'for w in words)[:-1]
    assert len(stream)==len(gaps)+1
    return stream,gaps
def modal(c):
    return min(c,key=lambda x:(-c[x],x))
def triggers(rows):
    c=[Counter(),Counter()]
    for r in rows:
        text,b=pack(r)
        for ch,edge in zip(text,b):c[int(edge)][ch]+=1
    return dict(trigger=[modal(h)for h in c],fit=sample_info(rows),counts=c)
def plantkey(rows):
    entry=triggers(rows);exclude=set(entry['trigger'])
    a=Counter(w[0]for r in rows for w in r if w[0]not in exclude)
    m=modal(a)
    b=Counter(k for r in rows for w in r for k in w if k not in exclude|{m})
    y=min(b,key=lambda k:(b[k],k))
    entry['transposition']=[m,y]
    return entry
def fit():
    return {'vms':{tag:{name:triggers(groups(tag,name=='grouped')['O'])for name in ('raw','grouped')}for tag in ('ZL','IT','RF')},
            'control':plantkey(refs('F120')[0])}
if __name__=='__main__':
    out=fit()
    print('control',out['control']['trigger'],out['control']['transposition'])
    for t,g in out['vms'].items():print(t,[r['trigger']for a,r in g.items()])
    put(out,'fixed.json')
