"""Summarize physical observations separately from transcripts."""
from openers import *
a=json.loads(Path('readers.json').read_text())
wh=a['heldout']
assert len(wh)==8
wheels=[v for v in wh.values() if isinstance(v,list)]
assert len(wheels)==5
print('Wheels / held',len(wheels),len(wh))
print('23/22 classified',co.Counter(v[0] for v in wheels))
print('Cross first value, Arabic 3 counted separately',co.Counter(v[1] for v in wheels))
print('Full training vectors recovered',sum(v[1:] in a['locked_train'] for v in wheels))
print('Unique pad',len(set(tuple(v[1:]) for v in wheels)))
assert sorted(a['tiles'].keys())==['key','validator','witness']
for r in ['validator','witness']:
    pred=a['tiles'][r]
    assert len(pred)==12
    key=[s[-1].lower() if s.startswith('Q') else s[0].lower() for s in a['tiles']['key']]
    for cat in ['ring','body','target']:
        k=[i for i,s in enumerate(a['tiles']['key']) if ('target' if s=='X' else 'ring' if s.startswith('Q') else 'body')==cat]
        print(r,cat,len(k),sum(key[i]==pred[i] for i in k),dict(co.Counter(pred[i] for i in k)))
for strict in [False,True]:
    ts,p,n=scan(witness[0],strict)
    print('strict',strict)
    for fc in [True,False]:
        for single in [True,False]:
            g=[x for f,u,l,i,x in ts if (f=='f57v')==fc and (len(x)==1)==single]
            print('f57v' if fc else 'remainder','one literal ASCII character or punctuation' if single else 'longer',len(g),dict(co.Counter(x[0] for x in g if x[0].lower() in starts)))
t=scan(witness[0],False)[0]
print('Pooled corpus hits',dict(co.Counter((f,u,x) for f,u,l,i,x in t if x[0].lower() in starts and f=='f57v')))
print('Out of section arithmetic, convention conditional',prior())
h=co.Counter()
for w in witness[:-1]:
    t=scan(w,True)[0]
    h.update({(u,x) for f,u,l,i,x in t if x[0].lower() in starts and len(x)>1 and l[1]=='P' and f!='f57v'})
print('Earliest multichar P outside f57v common to all 5 EVA files:',next((u,x) for f,u,l,i,x in scan(witness[0],True)[0] if h[u,x]==5))

