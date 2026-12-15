"""Panel coverage and local admissibility. This is not a language score."""
from rank import *
import math,platform
def panel(f,mode,tag):
    words=[]
    for l,t,s in lines(f):
        if not (l==tag or l.split('.')[0]==tag):continue
        for i,w in enumerate(splitwords(s,mode),1):
            record={'id':l,'i':i}
            if not re.fullmatch('[a-z]+',w):record['status']='mixed_or_uncertain'
            else:
                record['status']='lowercase'
                record['fails14']=sorted(set(split(w))-A.keys())
                record['fails15']=sorted(set(split(w))-BKEY.keys())
                record['output14']=evalword(w)
                record['output15']=evalword(w,key=BKEY)
                record['eval15_can_change']=any(x in D for x in [BKEY.get(v) for v in split(w)])
                if record['output15'] in (ONE,TWO):record['replay']=w
            words.append(record)
    return {'n':len(words),'regular':sum(w['status']=='lowercase' for w in words),
            'mapped14':sum(w.get('output14')!=None for w in words),
            'mapped15':sum(w.get('output15')!=None for w in words),'records':words}
def test():
    # Check 12 coded image comparison positions in each transcript. The 6th and
    # 13th lines have local disagreements beyond the controls, but the selected
    # letters still occupy the same positions after stripping visual markup.
    xy=json.loads(checked(P/'questions.json','20267ba7dc49124aac707ac9793507730f959833b36d98ea906aefc3bb0462df'))
    codes={}
    for f in FILES:
        loci={int(l.split('.')[1]):s for l,t,s in lines(f) if l.startswith('f57v.')}
        codes[f]=''.join(re.sub(r'[.,|]','',loci[row])[g-1] for k,x,y,row,g in xy)
    assert len({s[:2]+s[3:] for s in codes.values()})==1
    ans=['aooaoo?oaao?','aoo??o?oaa??']
    hidden=2
    return {'letters':codes,'reader_preferred':ans,
            'controls':[dict(agree=sum(v==q for j,(v,q) in enumerate(zip(s,codes[next(iter(FILES))])) if j!=hidden),
                           unknown=s.count('?'),target=s[hidden]) for s in ans]}
def rank_full(f,mode):
    c=Counter()
    for l,t,b in lines(f):
        for w in splitwords(b,mode):
            if not re.fullmatch('[a-z]+',w):continue
            c.update({'cth':'t','ckh':'k'}.get(v,v) for v in split(w))
    r=c.most_common()
    assert len({x[1] for x in r[:16]})==16
    return {'order':r[:16],'N_units':sum(c.values()),'row_matches':[i+1 for i,(x,y) in enumerate(zip(TABLE,r)) if y[0] in x[0].split('/')]}
if __name__=='__main__':
    data={'images':test()}
    for f in FILES:
        data[f]={mode:{**{tag:panel(f,mode,tag) for tag in ('f57v.1','f57v.2','f68v2','f77v.26')},
                       'full_rank':rank_full(f,mode)} for mode in ('split','join')}
    print(json.dumps(data,indent=2))
