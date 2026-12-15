#!/usr/bin/env python3
"""Exploratory transfer of all surviving homophone cribs. See transfer-plan.md."""
import sys
sys.dont_write_bytecode=True
import rubrics as R
from collections import Counter,defaultdict
from pathlib import Path
from urllib.request import urlopen
import itertools,math,hashlib,html,random,os,re,unicodedata,json,statistics
P=Path(os.environ.get('VOY_LATIN',R.D))
P.mkdir(exist_ok=True,parents=True)
URL={'physica.html':'https://monumenta.ch/latein/text.php?inframe=1&links=1&rumpfid=Hildegardis+Abbatissa%2C+Physica&tabelle=Hildegardis_Abbatissa'}
URL.update({str(i)+'_.html':'https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Celsus/'+str(i)+'*.html' for i in range(1,9)})
def get():
    out={}
    for f,u in URL.items():
        if '--fetch' in sys.argv and not (P/f).exists():
            print('fetch',u,flush=True)
            (P/f).write_bytes(urlopen(u,timeout=120).read())
        b=(P/f).read_bytes()
        out[f]={'url':u,'n':len(b),'sha256':hashlib.sha256(b).hexdigest()}
    return out
def norm(x):
    x=html.unescape(x).lower().replace('œ','oe').replace('æ','ae').replace('ß','ss').replace('ſ','s').replace('ʒ','z')
    x=unicodedata.normalize('NFKD',x)
    return re.sub('[^a-z]','',x).replace('j','i').replace('v','u')
def physica():
    s=(P/'physica.html').read_text(encoding='utf8')
    rows=re.findall(r'<a name="\d+" class="satznummer"[^>]*?&id=Hildegardis Abbatissa, Physica,\s*(\d+),\s*(\d+),\s*(\d+).*?</td><td>(.*?)</td></tr>',s,re.S)
    by=[]
    for book,ch,no,txt in rows:
        if int(ch)==0:continue
        stripped=html.unescape(re.sub('<[^>]*>',' ',txt))
        stripped=re.sub(r'\[.*?\]',' ',stripped)
        by.extend(t for v in re.findall(r'[^\W\d_]+',stripped) if (t:=norm(v)))
    return by
def celsus(i):
    h=(P/(str(i)+'_.html')).read_text(encoding='utf8')
    h=h.split('</H1>',1)[1].split('<HR CLASS="start"',1)[0].split('<HR CLASS="endnotes">',1)[0]
    h=re.sub(r'<!--.*?-->',' ',h,flags=re.S)
    h=re.sub(r'<A CLASS="(?:sec|subsec|chapter)"[^>]*>.*?</A>|<SPAN CLASS="pagenum">.*?</SPAN>|<FONT CLASS="pagenum">.*?</FONT>',' ',h,flags=re.S)
    h=html.unescape(re.sub('<[^>]+>',' ',h))
    return [s for v in re.findall(r'[^\W\d_]+',h) if (s:=norm(v))]
def grams(word):
    seq='^'+word+'$'
    return [seq[i:i+3] for i in range(len(word))]
def metric(words,ref,g,missing):
    hits=sum(n for w,n in words.items() if w in ref)
    counts=Counter()
    for w,n in words.items():
        for z in grams(w):counts[z]+=n
    t=sum(n*g.get(z,missing) for z,n in counts.items())/max(1,sum(counts.values()))
    return hits,t
def trial(plain,ref,g,missing,keys,randoms):
    nm=sum(plain.values())
    if nm==0:return dict(n=0)
    w0,t0=metric(plain,ref,g,missing)
    w=[];t=[]
    for tab in randoms:
        a=Counter({word.translate(tab):n for word,n in plain.items()})
        sc,tc=metric(a,ref,g,missing);w.append(sc);t.append(tc)
    return dict(n=nm,n_types=len(plain),in_reference=w0,
           lexical=round(w0/nm,6),lexical_control_mean=round(statistics.mean(w)/nm,6),
           lexical_p=(1+sum(z>=w0 for z in w))/1000,
           trigram=round(t0,6),trigram_control_mean=round(statistics.mean(t),6),
           trigram_p=(1+sum(z>=t0-1e-10 for z in t))/1000)
def main():
    files=get();ref=Counter(physica())
    assert sum(ref.values())>30000
    h=Counter()
    for w,n in ref.items():
        for z in grams(w):h[z]+=n
    den=sum(h.values())+.1*28**3;miss=math.log(.1/den)
    g={x:math.log((n+.1)/den) for x,n in h.items()}
    ctl={i:Counter(celsus(i)) for i in range(1,9)}
    a=R.parse(R.TRANS[0],False)
    candidates=json.loads((R.H/'crosscheck.json').read_text())['tests']['split0_unit2_bi0_skip0']['end']['consistent']
    assert len(candidates)==4
    held={103,116,105,114,108,111}
    selected=Counter()
    for name,(p,begin,end,words) in a.items():
        if p=='f116v' or int(p[1:-1]) not in held:continue
        selected.update(z for w in words if '?' not in w and len(z:=R.eva(w,2))>=3)
    out=dict(files=files,n_reference=sum(ref.values()),ref_types=len(ref),
             n_celsus={i:sum(s.values()) for i,s in ctl.items()},n_held_eligible=sum(selected.values()),results=[])
    for idx,(one,two,x,y,phr,table) in enumerate(candidates):
        key=dict(table)
        assert one in a and two in a and not any(int(a[row][0][1:-1]) in held for row in [one,two])
        def decode(w):
            return ''.join(key[z] for z in w)
        assert all(' '.join(decode(v) for v in text.split())==phr for text in (x,y))
        plain=Counter()
        for w,n in selected.items():
            if set(w)<=key.keys():plain[decode(w)]+=n
        letters=sorted(set(key.values()))
        rng=random.Random(149201+idx)
        tabs=[str.maketrans(''.join(letters),''.join(rng.sample(letters,len(letters)))) for _ in range(999)]
        apply=lambda p:trial(p,ref,g,miss,key,tabs)
        test=apply(plain)
        test['top_predictions']=[(k,n,k in ref) for k,n in plain.most_common(10)]
        def control(which):
            words=sum((ctl[j] for j in which),Counter())
            true=Counter({k:v for k,v in words.items() if len(k)>=3 and set(k)<=set(letters)})
            alt={c:sorted(x for x,y in key.items() if y==c) for c in letters}
            for w,n in true.items():
                for _ in range(n):assert decode(''.join(rng.choice(alt[c]) for c in w))==w
            return apply(true)
        data=dict(target=phr,rows=[one,two],values=letters,observed=test,control_56=control([5,6]),control_all=control(range(1,9)))
        out['results'].append(data)
        print(phr,[(k,data[k].get('n'),data[k].get('in_reference'),data[k].get('lexical_p'),data[k].get('trigram_p')) for k in ['observed','control_56','control_all']],test['top_predictions'][:3])
    return out
if __name__=='__main__':
    (R.H/'transfer.json').write_text(json.dumps(main(),indent=2)+'\n')

