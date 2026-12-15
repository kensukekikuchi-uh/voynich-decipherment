#!/usr/bin/env python3
"""Exploratory wrong-image control for corrections.py; shots already registered.
Use exactly the same registration and acceptance threshold on the lexicographically
next different photograph, cycling after the last. Not an independent accuracy estimate.
Cross-reference particular flagged letters only where the location is unambiguous."""
from corrections import *
import re
from prepare import transfile
def main():
    ref=json.loads((ROOT/'corrections.json').read_text())['candidates']
    tags=sorted(set(image_id(j) for j in M))
    out={}
    for name,sha in M.items():
        p=fetch(DATA/'prod'/'corr'/name,BASE+name,sha,100000)
        tag=tags[(tags.index(image_id(name))+1)%len(tags)]
        A=read(DATA/'raw'/(tag+'.jpg'));T=read(p)
        best,second,*_=sorted([refine(A,T,c) for c in coarse(A,T)],reverse=True)
        n,runner=best[0],second[0]
        out[name]=dict(wrong=tag,corr=round(n,6),other=round(runner,6),registered=(n>=.65 and n-runner>=.08))
    z=transfile('ZL3b-n.txt').read_text(encoding='latin1').splitlines()
    ids=[re.search(r'^<([^,>]+)',k)[1] for k in z if '<!corr?>' in k]
    erased=[re.search(r'^<([^,>]+)',k)[1] for k in z if '<!erased?>' in k]
    centres={name:[a['word'] for a in row['nearby_anchors'] if a['distance']==0.] for name,row in ref.items()}
    hits={name:[w for w in loc if w.rsplit('.',1)[0] in ids] for name,loc in centres.items()}
    result=dict(wrong=out,zl_queried_lines=ids,zl_erased_lines=erased,centered_boxes=centres,
                centered_boxes_on_queried_lines=hits)
    (ROOT/'wrong.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print(max(r['corr'] for r in out.values()),sum(r['registered'] for r in out.values()),len(ids),len(erased),
        sum(bool(a) for a in centres.values()),sum(bool(a) for a in hits.values()))
if __name__=='__main__':main()

