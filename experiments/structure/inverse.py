#!/usr/bin/env python3
"""Can simple boundary masks hide real Latin? Can the same search unwrap actual text?
The experiment encodes Latin we already know. No actual Voynich plaintext is assumed."""
from positional import *
import random,string
def latin(ls):
    ensuredata()
    fn=next(DATA.glob('pliny*part.4*.tess'))
    text=fn.read_text().lower()
    text=re.sub(r'<[^>]*>','',text)
    stream=iter(re.findall('[a-z]+',text))
    return [replace(l,words=tuple(next(stream) if w else _blank(stream) for w in l.words)) for l in ls]
def _blank(stream):
    next(stream);return ''
def toy(ls,seed=29813):
    """Fixed alphabet permutation plus ignorable one-sign framing.
    A 73/27 split consciously builds about .16 bits, not a fit to the full corpus.
    Separate opener transition, margin curl and interrupted-line choices are engineered,
    not inferences about medieval practice."""
    rng=random.Random(seed);alpha=string.ascii_lowercase
    enc=str.maketrans(alpha,alpha[7:]+alpha[:7]);dec=str.maketrans(alpha[7:]+alpha[:7],alpha)
    def opener(last):
        pool='dqysot';cycle={'d':'q','q':'y','y':'d'};prev={v:k for k,v in cycle.items()}
        weights=[5 if a==last else 13 if a==cycle.get(last) else 8 if a==prev.get(last) else 10 for a in pool]
        return rng.choices(pool,weights)[0]
    out=[];prev=None;L=None
    for l in ls:
        last=None;ws=[]
        L=opener(L if prev and cross(prev,l) else None)
        for i,w in enumerate(l.words):
            if not w:ws.append('');last=None;continue
            if i==0:pref=L
            elif last is None or l.seps[i-1]!='.':pref=rng.choice('qd')
            else:pref='q' if rng.random()<(.73 if last=='y' else .27) else 'd'
            suff=rng.choice('yn')
            if rng.random() < (1/6 if i==len(l.words)-1 else .01):suff='m' if suff=='y' else 'g'
            ws.append(pref+w.translate(enc)+suff)
            last=suff
        out.append(replace(l,words=tuple(ws)));prev=l
    assert [[w[1:-1].translate(dec) for w in l.words] for l in out]==[list(l.words) for l in ls]
    return out

def transform_set(which):
    if which=='left':
        return {
         'surface':lambda x:x[-1],
         'minus1':lambda x:x[-2] if len(x)>1 else '?',
         'minus2':lambda x:x[-3] if len(x)>2 else '?',
         'minus3':lambda x:x[-4] if len(x)>3 else '?',
         'strip_mg':lambda x:x[-2] if len(x)>1 and x[-1] in 'mg' else x[-1],
         'm_r_g_n':lambda x:dict(m='r',g='n').get(x[-1],x[-1]),
         'm_l_g_n':lambda x:dict(m='l',g='n').get(x[-1],x[-1]),
         'strip_y':lambda x:x[-2] if len(x)>1 and x[-1]=='y' else x[-1],
         'strip_coda':lambda x:(re.sub('(?:i+n|[rlmgsy])$','',x) or '?')[-1],
         'mirror':lambda x:x[0],
        }
    return {
      'surface':lambda x:x[0],
      'minus1':lambda x:x[1] if len(x)>1 else '?',
      'minus2':lambda x:x[2] if len(x)>2 else '?',
      'minus3':lambda x:x[3] if len(x)>3 else '?',
      'strip_q':lambda x:x[1] if len(x)>1 and x[0]=='q' else x[0],
      'strip_qo':lambda x:x[2] if len(x)>2 and x.startswith('qo') else x[0],
      'strip_ydq':lambda x:x[1] if len(x)>1 and x[0] in 'ydq' else x[0],
      'strip_ydos':lambda x:x[1] if len(x)>1 and x[0] in 'ydos' else x[0],
      'strip_head':lambda x:(re.sub('^(qo|ch|sh|[oqydsl])','',x) or '?')[0],
      'mirror':lambda x:x[-1],
    }
def prepare(rr):
    a=pairarray(rr)
    left={name:np.array([code(f(w)) if f(w)!='?' else 0 for _,w,v in rr]) for name,f in transform_set('left').items()}
    right={name:np.array([code(f(v)) if f(v)!='?' else 0 for _,w,v in rr]) for name,f in transform_set('right').items()}
    return a,left,right
def compare(rows):
    # predefined computational split by folio mod 5; corpus-level descriptive analyses are not blind.
    # scores = observed log2 pair transfer minus expected transfer under page/hand shuffle.
    normal=prepare(rows['within']);wrap=prepare(rows['line'])
    train=normal[0]['f']%5<3
    val=wrap[0]['f']%5==3;test=wrap[0]['f']%5==4
    rng=np.random.default_rng(38631)
    def score(rows,ix,a,b,tab,perm):
        ar,x,y=rows
        ar=ar[ix].copy();ar['x']=x[a][ix];ar['y']=y[b][ix]
        return evalrows(ar,{k:tab for k in range(5)},rng,nperm=perm)
    def model(a,b):
        ar=normal[0][train].copy();ar['x']=normal[1][a][train];ar['y']=normal[2][b][train]
        return table(ar,alpha=50)
    candidates=[]
    for a,b in itertools.product(normal[1],normal[2]):
        t=model(a,b)
        candidates.append((score(wrap,val,a,b,t,0)['delta'],a,b))
    candidates.sort(reverse=True);best=candidates[0][1:]
    res={'train_n':int(train.sum()),'selection_n':int(val.sum()),'test_n':int(test.sum()),'selection_top':candidates[:5]}
    # fixed toy inverse and untouched surfaces are prespecified comparisons, not part of an adaptive search.
    for label,(a,b) in [('selected',best),('surface',('surface','surface')),('drop_one_both',('minus1','minus1'))]:
        t=model(a,b)
        res[label]={'boundary':score(wrap,test,a,b,t,1999),'within':score(normal,normal[0]['f']%5==4,a,b,t,499)}
    return res
def experiments():
    ls=align();lat=latin(ls);art=toy(lat)
    result={}
    for name,L in [('ZL',ls),('IT',align('IT')),('Latin',lat),('FramedLatin',art)]:
        r={};result[name]=r;pp=pairs(L);rng=np.random.default_rng(42158)
        r['words']=sum(bool(w) for l in L for w in l.words)
        r['normalized_input_hash']=hashlib.sha256('\n'.join('.'.join(l.words) for l in L).encode()).hexdigest()
        for k in ('within','line'):
            r[k]=MI(pp[k],499,rng=rng)
            if name in ('Latin','FramedLatin','ZL'):
                r[k+'_unframed']=MI(pp[k],499,get=lambda x,y:((x[-2] if len(x)>=2 else '?'),(y[1] if len(y)>=2 else '?')),rng=rng)
        r['opener']=vertical(L,nperm=499)
        r['search']=compare(pp)
        print(name, 'within',r['within']['delta'],'line',r['line']['delta'],'opener',r['opener']['repeat']['obs'],r['opener']['cycle']['share']['obs'],'selection',r['search']['selection_top'][0],r['search']['selected']['boundary'])
        (HERE/'inverse.json').write_text(json.dumps(result,indent=2)+'\n')
    # The marked body has a fixed alphabet permutation; stripped pair MI must exactly equal the Latin control under same seeds.
    for k in ('within','line'):assert result['FramedLatin'][k+'_unframed']['observed']==result['Latin'][k]['observed']
if __name__=='__main__':experiments()
