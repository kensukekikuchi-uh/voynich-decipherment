"""Bounds and controls for synchronous stateful alphabets; no semantic/key assignment."""
from streams import *
import math,random
BUDGET={p:7500 if '1'not in p else 3000 for p in ('00','01','10','000','001','010','100')}
def rn(v):return round(float(v),9)
def entropy(ct):
    n=sum(ct)
    return math.log2(n)-math.fsum(i*math.log2(i)for i in ct if i)/n
def profile(segments):
    starts=Counter();first=Counter();seq=Counter();s=Counter()
    for (state,word),n in segments.items():
        starts[state,word[0]]+=n;first[word[0]]+=n;seq[word]+=n;s[state]+=n
    E=entropy(seq.values())-entropy(first.values())
    HsY=entropy(starts.values())
    known=entropy(segments.values())-HsY
    # Relabel the most frequent state-specific symbols onto each other,
    # padding with zero counts for mismatched observed inventories.
    nword=len(first)
    u=[sorted((starts[j,x]for x in first),reverse=True) for j in (0,1)]
    m=[a+b for a,b in zip(*u)]
    max_unc=HsY-entropy(m)
    assert -1e-7<=max_unc<=entropy(s.values())+1e-7 and max_unc<=1.0000001
    assert -1e-7<=E-known<=1.0000001
    assert max_unc+known+1e-7>=E
    return dict(empirical=rn(E),general_upper=rn(E+1),start_one=s[1],sharp_upper=rn(known+max_unc),
        conditional_given_state=rn(known),max_Hs_given_first=rn(max_unc),I_given_first=rn(E-known),n_first=nword)
def recode(text,B,trig,swap,inverse):
    a,b=swap
    x=[];s=0;ss=[]
    for j,w in enumerate(text):
        ss.append(s)
        y=(a if w==b else b if w==a else w) if s else w
        x.append(y)
        if j<len(B):
            emitted=w if inverse else y
            s=int(emitted==trig[int(B[j])])
    return ''.join(x),ss
def build(rows,trig=None,swap=None):
    sets={b:[] for b in BUDGET};total=changed=d0=d1=0
    for r in rows:
        txt,gaps=pack(r);total+=len(txt)
        if swap:
            y,ss=recode(txt,gaps,trig,swap,False)
            assert recode(y,gaps,trig,swap,True)==(txt,ss)
            for i,(a,b)in enumerate(zip(txt,y)):
                if a!=b:
                    changed+=1
                    if gaps[i-1]=='1':d1+=1
                    else:d0+=1
        else:
            y=txt
            ss=[0]+[int(w==trig[int(g)])for w,g in zip(y,gaps)] if trig else [0]*len(txt)
        for i in range(len(txt)-2):
            for j in (2,3):
                if i+j>=len(txt):continue
                k=gaps[i:i+j]
                if k in sets:sets[k].append((ss[i],y[i:i+j+1],txt[i:i+j+1] if swap else None))
    return sets,dict(n=total,changed=changed,changed_inside=d0,changed_after_gap=d1)
def scores(rows,trig=None,swap=None):
    sets,mod=build(rows,trig,swap)
    out=dict(mask=sample_info(rows),mode='plant'if swap else'cipher'if trig else'reference',
             conditions={},modified=mod)
    for p,limit in BUDGET.items():
        data=sets[p];series=[]
        row=out['conditions'][p]=dict(n_available=len(data),required=limit,draws=series)
        if len(data)<limit:continue
        for j in range(12):
            idx=random.Random(910332+100*j+int('1'+p,2)).sample(range(len(data)),limit)
            ct=Counter((data[i][0],data[i][1]) for i in idx)
            vals=profile(ct)
            if not trig:vals=dict(empirical=vals['empirical'])
            if swap:
                actual=profile(Counter((data[i][0],data[i][2]) for i in idx))
                assert abs(actual['conditional_given_state']-vals['conditional_given_state'])<1e-7
                assert abs(actual['empirical']-vals['empirical'])<=1+1e-7
                assert actual['empirical']<=vals['sharp_upper']+1e-7
                vals['original_H']=actual['empirical']
                vals['change']=rn(vals['empirical']-actual['empirical'])
            vals['selected_index_sha']=sha(','.join(map(str,idx)).encode())
            series.append(vals)
        if trig and not swap:
            row['all_occurrences_not_sample_matched']=profile(Counter((s,t)for s,t,w in data))
    return out
def compact(name,x):
    print(name, {k:r['draws'][0]['empirical'] if r['draws']else '-'for k,r in x['conditions'].items()},flush=True)
def cipher():
    f=json.loads((HERE/'fixed.json').read_text())
    out={}
    for tag,gp in f['vms'].items():
        for form,e in gp.items():
            g=groups(tag,form=='grouped');assert triggers(g['O'])==e
            for block in ('M','T'):
                key='-'.join((tag,form,block))
                out[key]=scores(g[block],e['trigger']);compact(key,out[key])
    put(out,'cipher_profiles.json')
def reference():
    entry=json.loads((HERE/'fixed.json').read_text())['control']
    assert plantkey(refs('F120')[0])==entry
    out={};sim={}
    for tag in ('F001','F292','F167','PPEA-F','PPEA-L','French'):
        a,b=refs(tag)
        if tag in('F292','F167'):
            sim[tag]=scores(a,entry['trigger'],entry['transposition'])
            print('control',tag,sim[tag]['modified'],flush=True)
        for form,rows in (('mark',a),('expand',b)):
            name=tag+'-'+form
            out[name]=scores(rows);compact(name,out[name])
            if tag in sim and form=='mark':
                for k,v in out[name]['conditions'].items():
                    for d,z in zip(v['draws'],sim[tag]['conditions'][k]['draws']):
                        assert d['empirical']==z['original_H'] and d['selected_index_sha']==z['selected_index_sha']
    for tag in ('udante','ittb'):
        out[tag]=scores(latin(tag));compact(tag,out[tag])
    put(out,'reference_profiles.json');put(sim,'planted_profiles.json')
if __name__=='__main__':
    if sys.argv[1:] == ['public']:reference()
    elif sys.argv[1:] == ['cipher']:cipher()
    else:raise ValueError('Use public or cipher')
