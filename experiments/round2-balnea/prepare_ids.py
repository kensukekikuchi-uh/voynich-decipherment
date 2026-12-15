"""Extract numeric word-equality profiles. Raw edition and transcription not redistributed."""
import re,html,sys,os,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'structure'))
import structure as st
D=Path(os.environ.get('BALNEA_CACHE','/tmp/voy_balnea'))
latin={}
lines={}
for row in json.loads(Path('sources_BT.json').read_text()):
    n=int(re.findall(r'\d+',row['file'])[0])
    s=(D/row['file']).read_text()
    words=[html.unescape(t) for t in re.findall(r'<ul id="nav"><li><a [^>]*>(.*?)</a>',s)]
    tok=[z for w in words for z in re.findall(r'[a-zA-Z]+',w)]
    latin[n]=tok
    lines[n]=s.count('name=nn')
    assert 55<=len(tok)<=100 and lines[n]==(14 if n==20 else 12)
assert sorted(latin)==list(range(1,29))+[30,35]
latin={i:latin[i] for i in sorted(latin)}
def profile(d):
    book={}
    def g(w):
        if not w:return 0
        if w not in book:book[w]=1+len(book)
        return book[w]
    return {s:[g(w) for w in t] for s,t in d.items()}
def forms(d):
    return {'exact':profile(d),'prefix3':profile({i:[w[:3] for w in words] for i,words in d.items()})}
mm={i:[w.lower() for w in words] for i,words in latin.items()}
res={"edition":dict(forms(mm),case=profile(latin),lines=lines),"transcription_hashes":st.HASHES}
terms=[s.split()[1].rstrip('?') for s in Path('index.txt').read_text().splitlines() if s and not s.startswith('#')]
res['edition']['stem_presence']={h:[i for i,doc in mm.items() if h[:3] in {w[:3] for w in doc}] for h in terms}
for src,split in [('ZL',False),('ZL',True),('IT',False),('VT',False),('RF',False)]:
    v={f'f{i}{side}':[] for i in range(75,85) for side in 'rv' if (i,side)!=(76,'r')}
    for l in st.read(src,split=split,strict=True,compounds=True):
        if l.page in v:v[l.page].extend(l.words)
    assert all(v.values())
    res[src+('_split' if split else '')]=forms(v)
Path('token_ids.json').write_text(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
print({key:[len(v['exact']),sum(len(x) for x in v['exact'].values())] for key,v in res.items() if 'exact' in v})

