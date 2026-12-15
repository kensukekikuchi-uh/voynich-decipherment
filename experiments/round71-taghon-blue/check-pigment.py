"""Post-hoc calibration from McCrone sample 4 (f26r) and 10 (f78r); never retrain."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import re,json
import numpy as np
from PIL import Image
from scipy.ndimage import label
P=ArgumentParser()
P.add_argument('repo',type=Path)
P.add_argument('f26r',type=Path)
P.add_argument('f78r',type=Path)
A=P.parse_args()
out={}
for f,p in [('f26r',A.f26r),('f78r',A.f78r)]:
    with Image.open(p) as im:
        w,h=im.size
        assert w==600
        v=np.asarray(im.convert('RGB').crop(tuple(map(int,(w*.03,h*.03,w*.97,h*.97)))).convert('HSV'))
    a,b,c=[v[:,:,k] for k in range(3)]
    m0=(a>=130)&(a<=184)&(b>=80)&(c>=60)
    bins=np.bincount(label(m0,np.ones((3,3),int))[0].reshape(-1))
    out[f]=dict(max_h_component=int(max(bins[1:],default=0)),blue_pixels=int(m0.sum()),
                sha256=sha256(p.read_bytes()).hexdigest(),pixels=[w,h],lexemes={})
    for k,v in {'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-e.txt'}.items():
        words=[]
        for l in (A.repo/v).read_text().splitlines():
            if not l.startswith('<'+f+'.'):continue
            z=l.split('>',1)[1].strip()
            for w in re.sub(r'<[^>]*>','',re.sub(r'<[-~]>','.',z)).split('.'):
                if re.fullmatch('[a-z]+',w):words.append(w)
        out[f]['lexemes'][k]={'clean_all_groups':len(words),'key':words.count('key')}
print(json.dumps(out,sort_keys=True,indent=2))
