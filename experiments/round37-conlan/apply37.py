from codec37 import *
from random import Random
from collections import defaultdict,Counter
def held_score(pred,truth,offset):
    p,t=pred,truth
    assert len(p)==len(t)
    unequal=[]
    for i,(a,b)in enumerate(zip(p,t),offset):
        if a!=b:
            unequal.append({'row':i,'n_pred':len(a),'n_print':len(b),'edit':edit(a,b),'hash_pred':textdigest([a]),'hash_print':textdigest([b]),'equal_wo_spaces':''.join(a)==''.join(b)})
    return dict(predicted_sha=textdigest(p),target_sha=textdigest(t),
                exact_lines=score(p,t)[0],lines=len(p),
                exact_without_spaces=sum(''.join(a)==''.join(b)for a,b in zip(p,t)),
                word_edits=sum(row['edit'] for row in unequal),
                words_predict=sum(map(len,p)),words_target=sum(map(len,t)),
                same_position_words=sum(sum(s==r for s,r in zip(a,b))for a,b in zip(p,t)),
                same_position_den=sum(max(len(a),len(b))for a,b in zip(p,t)),
                unequal=unequal)
def check_winners(src,win,t,offset):
    pred=defaultdict(Counter)
    for n,orders in win['modes'].items():
        for order in orders:pred[dec(src[n],order)][n]+=1
    return [dict(score=held_score(q,t,offset),editions=dict(ct))for q,ct in pred.items()]
def flatten(a):return [w for line in a for w in line]
def metrics(t):
    w=flatten(t)
    u=[s for a in w for s in left(a)]
    return dict(words=len(w),chars=sum(map(len,w)),units=len(u),unit_types=len(set(u)),
                raw_types=len(set(''.join(w))),letters_only=len(re.sub('[^a-z]','',''.join(w))),
                marked_forms=sum(not re.fullmatch('[a-z]+',s) for s in w),
                unit_inventory=dict(sorted(Counter(u).items())))
def anchors(t):
    w=flatten(t); r={}
    for key in opts['root']:
        c=Counter()
        for ix,rr in enumerate(t,1):
            for jx,v in enumerate(rr,1):
                c['overlap_inside_words']+=sum(v.startswith(key,i)for i in range(len(v)))
                c['nonoverlap_inside_words']+=v.count(key)
                c['containing_words']+=key in v
                c['whole_words']+=v==key
        r[key]=dict(c)
    return {'root':r,'suffix':{a:sum(x.endswith(a)for x in w)for a in opts['suffix']},'prefix':{a:sum(x.startswith(a)for x in w)for a in opts['prefix']},
        'match_count_of_14':{mode:sum(r[k][mode]==count for k,count in opts['root'].items())for mode in r['dal']}}
def collision(src):
    pairs=defaultdict(Counter)
    for w in flatten(src):pairs[transform(w,'left')][w]+=1
    changes=[k for k in pairs if len(pairs[k])>1]
    return {'raw_types':len(set(flatten(src))),'pred_types':len(pairs),'collapsing_types':len(changes),'impacted_tokens':sum(sum(pairs[k].values())for k in changes),
           'witnesses':{k:dict(pairs[k])for k in changes[:3]}}
def boundaries(p,t):
    out=[]
    for n,(a,b)in enumerate(zip(p,t),1):
        if a==b:continue
        def pos(z):
            r=0;q=set()
            for w in z[:-1]:r+=len(w);q.add(r)
            return q
        a1,b1=pos(a),pos(b)
        out.append(dict(row=n,equal_letters=''.join(a)==''.join(b),extra_in_print=sorted(b1-a1),extra_in_pred=sorted(a1-b1)))
    return out
def shuffled(src):
    r=Random(580621);out=[]
    for line in src:
        z=list(line);r.shuffle(z);out.append(tuple(z))
    return tuple(out)
def main():
    src=get_sources(); tr=json.loads(Path('p1.json').read_text())
    assert all(sha(Path(n))==h for h,n in [s.split()for s in Path('TRAIN.sha').read_text().splitlines()])
    t=author(); p2=sub(src,15,25)
    planted=dec(p2['ITsplit'],'left'); null=shuffled(planted);null2=shuffled(t[15:25])
    assert list(map(Counter,planted))==list(map(Counter,null))
    assert list(map(Counter,t[15:25]))==list(map(Counter,null2))
    evals={
      'P2':check_winners(p2,tr['p1'],t[15:25],16),
      'P3_descriptive':check_winners(sub(src,25,41),tr['p1'],t[25:],26),
      'entire_descriptive':check_winners(src,tr['p1'],t,1),
      'control_P2':check_winners(p2,tr['planted_p1_ITsplit_left'],planted,16),
      'control_P2_shuffled':check_winners(p2,tr['planted_p1_ITsplit_left'],null,16),
      'printed_P2_shuffled':check_winners(p2,tr['p1'],null2,16)}
    for z in evals.values():
        assert sum(sum(a['editions'].values())for a in z)==2888
    samples={n:z for n,z in src.items() if n in tr['p1']['modes']}
    a={'eval':evals,'input':{n:metrics(v)for n,v in src.items()},
       'boundary_witnesses':{n:boundaries(dec(v,'left'),t)for n,v in samples.items()},
       'raw_anchors':{n:anchors(v)for n,v in samples.items()},
       'pred_anchors':{n:anchors(dec(v,'left'))for n,v in samples.items()},
       'printed_anchors':anchors(t),'printed_words':len(flatten(t)), 'printed_letters':sum(map(len,flatten(t))),
       'collisions':{n:collision(v)for n,v in samples.items()},
       'source_shalom':{n:[[i,j]for i,q in enumerate(v,1)for j,w in enumerate(q,1)if w=='shalom']for n,v in src.items()}}
    print(json.dumps(a,indent=2))
if __name__=='__main__':main()

