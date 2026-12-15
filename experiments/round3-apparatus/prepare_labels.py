"""Prepare anonymised records by locus ID for the 16 ZL $I=P reading units (all sources use the same panel set)."""
import re,os,hashlib,json
from pathlib import Path
# Fixed published digests. Optional raw files are deliberately not bundled.
base=Path(__file__).resolve().parent
meta=json.loads((base/'transcription_sources.json').read_text())
def locate(s):
    name=meta[s]['source']
    for p in [Path(os.environ.get('IVTFF_DIR',str(base)))/name,base.parent/name,base.parent/'structure'/name]:
        if p.exists():return p
    raise FileNotFoundError('Place '+name+' under IVTFF_DIR, available e.g. https://www.voynich.nu/data/'+name)

def read(s):
    p=locate(s)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==meta[s]['sha256']
    return p.read_text(encoding='latin1').splitlines()
P=[m[1] for t in read('ZL') if (m:=re.match(r'^<(f[^>]+)>\s*<!.*\$I=P ',t))]
assert len(P)==16
def norm(row):
    x=re.sub(r'<[^>]+>','',row.replace('<->','.').replace('<~>','?'))
    x=re.sub(r'\[[^\]]*\]','?',x)
    x=x.translate(str.maketrans('','',"{}', ")).strip()
    return [tok if re.fullmatch(r'[a-z]+',tok) else '' for tok in x.split('.')]
def blocks(s):
    q={k:dict(labels=[],text=[]) for k in P}
    for row in read(s):
        m=re.fullmatch(r'<(f[^.>]+)\.(\d+),(.)(Lc|Lf|P0)>\s*(.*)',row)
        if not m:continue
        panel,n,k,typ,line=m.groups()
        if panel not in q:continue
        z=norm(line)
        if typ=='P0':
            q[panel]['text'].extend([v for v in z if v]);continue
        labels=q[panel]['labels']
        if k=='+':
            assert labels[-1]['t']==typ
            labels[-1]['span'].append(int(n));labels[-1]['words'].extend(z)
        else:
            labels.append(dict(t=typ,span=[int(n)],words=z))
    ids={};pr={}
    def freq(d,t):return 0 if not t else d.setdefault(t,len(d)+1)
    # Numeric IDs retain within-source equality and length, not full text.
    def w(t):return [freq(ids,t),len(t),freq(pr,t[:3])]
    for panel,v in q.items():
        v['text']=[w(t) for t in v['text']]
        for label in v['labels']:
            label['words']=[w(t) for t in label['words']]
    return q
if __name__=='__main__':
 d={s:blocks(s) for s in meta}
 Path('loci.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
