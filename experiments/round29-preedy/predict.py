"""Only the two IVTFF editions and published key identities are used here."""
import json,sys,re,hashlib
from pathlib import Path
from collections import defaultdict
VMS = {
    'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    'IT':('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
}
HOLD = ['f16v'] + ['f'+str(i)+side for i in range(17,23) for side in 'rv'][:-1]
GATES='yodn'
PLANETS='fqkpt'
ALPH=GATES+PLANETS
def checked(p,h):
    p=Path(p);data=p.read_bytes()
    if hashlib.sha256(data).hexdigest()!=h: raise ValueError('Version differs: '+str(p))
    return data.decode('utf-8-sig')
def proj(s):
    return ''.join(c for c in s.lower() if c in ALPH+'?')
def clean(s):
    s=re.sub(r'<[^>]*>', '', s.replace('<->','.').replace('<%>','').replace('<$>','')).strip()
    uncertain="'" in s or bool(re.search(r'[\[?@]',s))
    sigs=re.sub(r'\[([^:\]]+):[^\]]*\]',r'\1',s)
    sigs=re.sub(r'@\d+;','?',sigs).replace('{','').replace('}','').replace('!','').replace(' ','').replace("'","")
    if re.search('[^a-zA-Z.,?]',sigs):
        raise ValueError('Unparsed IVTFF punctuation: '+str(set(re.sub('[a-zA-Z.,?]','',sigs))))
    return sigs.lower(),uncertain
def predict(p='..'):
    out=defaultdict(dict)
    for e,(name,h) in VMS.items():
        f=Path(p)/name
        if not f.is_file(): f=Path(p)/'structure'/name
        src=checked(f,h)
        for line in src.splitlines():
            m=re.match(r'^<(f\d+[rv])\.(\d+),.P.>\s+(.+)',line)
            if not m: continue
            fol,num,tx=m.groups()
            if not (fol in HOLD or (fol=='f58r' and int(num)<=3) or fol=='f1v' or (fol=='f16r' and num=='10')):continue
            i=fol+'.'+num
            if e in out[i]:raise ValueError('Duplicate source')
            raw,unc=clean(tx)
            events=proj(raw)
            flags=[]
            for pat in ('fy','qy','yf','yq'):
                for x in re.finditer(pat,events):
                    joined=any(pat in proj(b) for b in re.split('[.,]',raw))
                    flags.append([pat,x.start()+1,'one-or-more-in-block' if joined else 'only-across'])
            out[i][e]={'events':events,'uncertain':unc,'screen':flags}
    return out
if __name__=='__main__':
    print(json.dumps(predict(*sys.argv[1:]),sort_keys=True,ensure_ascii=False,indent=1))
