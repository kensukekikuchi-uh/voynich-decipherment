"""R67 diagnostics, requiring the same inputs as audit.py, no fitted thresholds."""
import json,html,sys,re
from pathlib import Path
from collections import Counter,defaultdict
from audit import parse,get,pairs,facing,src,digest
assert digest(Path('SENSITIVITY.md').read_bytes())=='d2422982174be72902d69a20fbc39c47cf6bcd68c277d143629b33879c0dac45'
def article_stats(q):
    from article import sample
    a=json.loads(Path('article.json').read_text())
    assert sample(q)==a
    stats=Counter();heads=Counter();tags={};types=defaultdict(set)
    for f,v in q.items():
        if len(v['c'])!=len(v['l']):continue
        d=defaultdict(list)
        for i,(c,l) in enumerate(zip(v['c'],v['l']),1):
            stats['aligned']+=1
            if c.startswith('@'):
                d['@'].append(i)
                heads[c[1]]+=1
                stats['@']+=1
            for a,b in [('ol','um'),('ain','ō')]:
                if c.endswith(a):
                    d[a].append(i)
                    types[a].add(c)
                    stats[a]+=1
                if l.endswith(b):
                    d[b].append(i)
                    stats[b]+=1
                if c.endswith(a) and l.endswith(b):stats[a+'_'+b]+=1
            if c in ('dar','qokol','oqokain','qokain','chey','eey'):
                d[c].append(i)
                stats[c]+=1
                types[c+'_equiv'].add(l.lower())
        tags[f]=d
    return {'totals':stats,'after_at':heads,'positions':tags,'distinct':{k:len(z) for k,z in types.items()}}
def flex(lines):
    l=defaultdict(list);r=defaultdict(list);ans={}
    for w,v,t,j,h,loc,q in pairs(lines):
        if len(w)>=4:l[w[:-2]].append((w[-2:],v,t,j,loc))
        if w.startswith('o') and len(w)>=6:r[w[1:-3]].append((w[-3:],v,t,j,loc))
    count=defaultdict(Counter);keys=defaultdict(lambda:defaultdict(set));examples=[]
    for c in sorted(l.keys()&r.keys()):
        for a in l[c]:
            for b in r[c]:
                # Both tokens may share a locus but cannot be the same field.
                if a[2:4]==b[2:4]:continue
                on=facing(a[2],b[2]);eq=a[1]==b[1]
                ordinary=c[0] in 'pfkt';specific=a[0]=='ol' and b[0]=='ain'
                if eq and on:examples.append([c,a,b])
                for band in ['all']+(['v_r'] if on else []):
                    for group in ['any']+(['gallow'] if ordinary else []):
                        for endings in ['flexible']+(['ol_ain'] if specific else []):
                            z=band+'_'+group+'_'+endings
                            for name in ['pairs']+(['equal'] if eq else [])+(['dar'] if eq and a[1]=='dar' else []):
                                count[z][name]+=1
                                keys[z][name].add((a[0],b[0]))
    return {'pairs':count,'suffix_pair_types':{k:{t:len(v) for t,v in d.items()} for k,d in keys.items()},
            'v_to_next_r_shared_examples':examples}
def alternatives():
    keys=['m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt','RF1b-er.txt','text16e6.evt.gz']
    out={}
    for k in keys:
        a={}
        for x,y,t,j,_,loc,_ in pairs(parse(k,False)):
            if y=='sar' and x in ('lchedy','olcheedy') or y=='chey' and x in ('qokol','oqokain','oqekain'):
                a.setdefault(x+'.'+y,[]).append([t,j,loc])
        out[k]=a
    return out
def cross():
    out={}
    for f in src:
        if not re.fullmatch('B[0-9]+t.html',f): continue
        s=get(f).decode()
        raw=[html.unescape(t) for t in re.findall(r'<ul id="nav"><li><a [^>]*>(.*?)</a>',s)]
        words=[z for w in raw for z in re.findall(r'[a-zA-Z]+',w)]
        hits=[(i+1,w) for i,w in enumerate(words) if re.search('hilar|petrol|ole(um|o)|olivum',w,re.I)]
        assert 55<=len(words)<=100
        out[f]={'anchors':len(raw),'n':len(words),'hits':hits}
    return {'recheck':out,'n':sum(x['n'] for x in out.values())}
if __name__=='__main__':
    if '--paper' in sys.argv:
        val=article_stats(json.load(sys.stdin))
    else:
        val={'suffix':flex(parse('m47fixzl.txt',False)),'navigator':cross(),'control_notes':alternatives()}
    print(json.dumps(val,ensure_ascii=False,indent=2,sort_keys=True))

