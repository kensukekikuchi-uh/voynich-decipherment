"""Publish interval numbers and derived measurements for a small independent audit.
The source glyphs are read from the pinned external transcription, not embedded here.
"""
from probe import *
import gzip
if __name__=='__main__':
    train,test=fix();a,sheet,_,_=givens()
    out=[]
    names=['i','train','sheet','page','no','k','j','kind','band','loc','exact','interior','whole','strong','it','rf']
    for r in train+test:
        t=a[r['i']];entry=[r[k]for k in names]
        if not r['train']:
            measures=[round(float(t[f]),7)for f in ('h','dice','raw_gap','dark_gap','light_gap')]
            tails=[int(t[f])for f in ('raw_bridge','dark_bridge','light_bridge','xc','xd')]
            entry.append(measures+tails)
        out.append(entry)
    data=(json.dumps(dict(names=names,additional_test=['h','dice','raw_gap','dark_gap','light_gap','raw_bridge','dark_bridge','light_bridge','xc','xd'],slots=out),separators=(',',':'))+'\n').encode()
    with open(D/'slots.json.gz','wb')as f:
        with gzip.GzipFile(fileobj=f,mode='wb',filename='',mtime=0)as g:g.write(data)
    print(sha(data),len(data))
