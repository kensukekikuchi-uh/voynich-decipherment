"""Frozen inputs, import/normalization, common score. CPython standard library."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import hashlib, json, csv, re, subprocess, sys, io
from fractions import Fraction
BASE = Path(__file__).resolve().parent
HASHES = {
    'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
    'RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
    'tokens_f85v_86r.csv':'ff7b779e9ff2468ca04c0e07d0bd9999110d554a962faad1d78fc99c5e7e712d',
}
SOURCES={k:'https://www.voynich.nu/data/'+k if k.endswith('.txt') else
        'https://raw.githubusercontent.com/alessandroplaca-uro/voynich-spatial-data/main/rosettes/'+k for k in HASHES}
def source(name,fetch=False):
    p=next((d/name for d in [BASE,BASE.parent,BASE.parent/'calendar'] if (d/name).is_file()),BASE/name)
    if fetch and not p.is_file():
        raw=subprocess.check_output(['curl','-fsSL','--max-time','90','--retry','2',SOURCES[name]])
        if hashlib.sha256(raw).hexdigest()!=HASHES[name]:raise ValueError('changed upstream file: '+name)
        with p.open('xb') as f:f.write(raw)
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=HASHES[name]:raise ValueError('hash mismatch: '+p.name)
    return raw
def read(corpus,alt=0,split=True):
    out=defaultdict(dict)
    for row in source(corpus).decode('latin-1').splitlines():
        m=re.match(r'^<(fRos|f68v3)\.(\d+),(.)(..)(?:;.)?>\s*(.*)',row)
        if not m:continue
        f,n,lead,kind,orig=m.groups()
        raw=re.sub(r'<[^>]*>','',orig.replace('<->','.').replace('<~>','?'))
        text=re.sub(r'\[([^\]]*)\]',lambda m:m[1].split(':')[alt],raw)
        text=re.sub(r'@(\d+);',lambda m:chr(0xe000+int(m[1])),text)
        text=re.sub(r'[{}!\s]','',text)
        if not split:text=text.replace(',','')
        words=tuple(w for w in re.split(r'[.,]',text) if w)
        assert int(n) not in out[f]
        out[f][int(n)]={'lead':lead,'kind':kind,'words':words,'uncertain':'[' in raw or ',' in raw}
    return out
def valid(word):
    return bool(re.fullmatch('[a-z\ue000-\uefff]+',word))
def compact(w):
    for key,rep in zip(['ckh','cth','cph','cfh','ch','sh'],'KTPFCS'): w=w.replace(key,rep)
    return w
def shown(w):
    return ''.join('@'+str(ord(c)-0xe000)+';' if 0xe000<=ord(c)<=0xefff else c for c in w)
@lru_cache(None)
def sim(x,y):
    if x==y:return Fraction(1)
    a=list(range(len(y)+1))
    for i,c in enumerate(x,1):
        b=[i]
        for j,d in enumerate(y,1):
            b.append(min(b[-1]+1,a[j]+1,a[j-1]+(c!=d)))
        a=b
    return 1-Fraction(a[-1],max(len(x),len(y)))
def placa():
    # Coordinates and transliterations © Alessandro Placa (Uroboro), CC BY 4.0.
    # Text based on Zandbergen–Landini / Takahashi. See README for derivation.
    out=defaultdict(list)
    for r in csv.DictReader(io.StringIO(source('tokens_f85v_86r.csv').decode('utf-8'))):
        out[int(r['paragraph'])].append((r['token'],round(float(r['x_px'])),round(float(r['y_px']))))
    assert len(out[30])==3 and out[30][0][2]<out[30][1][2] and out[30][0][2]<out[30][2][2] and out[30][1][1]<out[30][2][1]
    return out
def save(name,obj):
    (BASE/name).write_text(json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    if '--manifest' in sys.argv:
        for name in HASHES:print(HASHES[name],SOURCES[name])
    else:
        for name in HASHES:source(name,fetch='--fetch' in sys.argv);print('OK',name)
