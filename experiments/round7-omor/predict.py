"""Zero expanded keys. Run python predict.py folder-with-ZL3b-n-and-IT2a-n."""
from pathlib import Path
import re,sys,json,hashlib
from collections import Counter
files={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
sources={k:'https://www.voynich.nu/data/'+k for k in files}
keys=('otol','okol','otor')
suffixes=('','dchdy','ol','dy','cfhy','chol')
excluded=re.compile(r'^f(?:19[rv]|23[rv]|53[rv]|77[rv]|85[rv]|86[rv]|Ros)')
def read(d,f):
    raw=(Path(d)/f).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==files[f]
    out={}
    for line in raw.decode('latin1').splitlines():
        if not line.startswith('<') or '.' not in line.split('>')[0]:continue
        m=re.match(r'<([^,]+),([^>]+)>\s*(.*?)\s*$',line); assert m,line
        locus,kind,word=m.groups()
        # Editorial comments, paragraph tags and hand tags are not letters.
        # A physical interruption <-> is NOT silently joined.
        word=re.sub(r'<![^>]*>|<[%$]>|<@[^>]*>','',word).replace('<->','|')
        word=re.sub(r'\[[^]]*\]|\{[^}]*\}','?',word)
        assert locus not in out,locus
        out[locus]=kind,word
    return out
def count(line,key,suffix=''):
    target=key+('.'+suffix if suffix else '')
    hard=len(re.findall(r'(?:^|[.])'+re.escape(target)+r'(?=[.]|$)',line))
    # includes exact, counts overlaps; do not drop interrupt markers or uncertainty.
    raw=len(re.findall(r'(?='+key+suffix+r')',re.sub('[.,]','',line)))
    assert hard<=raw
    return hard,raw
def run(root):
    stats={}; forecasts=['source\tlocus\tkind\totol\tokol\totor\totol_raw\tokol_raw\totor_raw']
    ad=['source\tlocus\tkind\totol\tokol\totor\totol_raw\tokol_raw\totor_raw']
    for f in files:
        lines=read(root,f)
        subset={l:q for l,(s,q) in lines.items() if not excluded.search(l)}
        stats[f]={'total':len(lines),'opportunities':len(subset),'phrases':{}}
        for k in keys:
            for suffix in suffixes:
                hits=[count(q,k,suffix) for q in subset.values()]
                stats[f]['phrases'][k+(' '+suffix if suffix else '')]=dict(
                    hard_n=sum(h for h,r in hits), hard_lines=sum(bool(h) for h,r in hits),
                    raw_n=sum(r for h,r in hits),raw_lines=sum(bool(r) for h,r in hits))
        for locus,(kind,line) in lines.items():
            a=[count(line,k) for k in keys]
            rec=[f,locus,kind]+[str(a[j][i]) for i in (0,1) for j in range(3)]
            if locus in subset: forecasts.append('\t'.join(rec))
            elif locus in ('f53r.5','f53r.9','f23v.1','f77r.5','f77r.6','fRos.45'):
                ad.append('\t'.join(rec))
    Path('forecasts.tsv').write_text('\n'.join(forecasts)+'\n');Path('advertised.tsv').write_text('\n'.join(ad)+'\n')
    Path('residual.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':
    assert count('x.otol.ol','otol','ol')==(1,1)
    assert count('x.otol,ol','otol','ol')==(0,1)
    assert count('x.otol|ol','otol','ol')==(0,0)
    assert count('x.otoldy','otol','dy')==(0,1)
    assert count('x.otol?ol','otol','ol')==(0,0)
    run(sys.argv[1])
