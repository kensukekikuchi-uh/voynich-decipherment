"""Additional witnesses and name calibration. No candidate Voynich word fit."""
import json, itertools
from math import ceil
from statistics import mean
from test_order import ROOT, codes, windows, scale, dist, fraction

for fname in ('yale_lily','egerton_lily','sloane_lily','carrara_codes','bnf_codes'):
    x=json.loads((ROOT/(fname+'.json')).read_text())
    codes.update({k:set(v[0]) for k,v in x.items()})

# Each pair specifies only neighbors, never the candidate itself.
v1,v1f,e1,s1=[[x for i,x in enumerate(windows[k].split()) if i!=4] for k in ('V','Vfold','E','S')]
v2='V1v V2r V3r V3v V4r V4v V5r V5v'.split()
v2f='V8v V2r V7r V7v V3r V3v V6r V6v'.split()
e2='E66vR E67rL E67vL E67vR E68rL E68rR E68vL E68vR'.split()
s2='S64rR S64vL S65rL S65rR S65v S66r S66vL S66vR'.split()
c1='C31r C31v C32r C33r C45r C46r C48r C50v'.split()
c2='C5v C6r C8r C11r C11v C12v C14r C14v'.split()
p1='P59r P59v P60rL P60v P61rL P61rR P61v'.split()
p1b='P59r P59v P60rL P60v P61rL P61v P62rL'.split()
# Independent readable captions or title-plus-initial prose; spelling normalized.
# Read after inspecting photos. A descriptive calibration, not a blind experiment.
caption_pairs=[
 ('E37rL','S38vL','Ebulus'),
 ('E66vR','S64rR','Nasturcium (non-agreste)'),
 ('E67rL','S64vL','Nasturcium agreste'),
 ('E67vL','S66vL','Nux muscata'),
 ('E67vR','S66r','Nux indica'),
 ('E68vL','S65rR','Nigella'),
 ('E68vR','S64rL','Narcisus')]

def test(X,Y):
    n=len(X)
    assert n==len(Y)<=8
    vals=[[dist(x,y) for y in Y] for x in X]
    obs=sum(vals[i][i] for i in range(n))
    scores=sorted(sum(vals[i][j] for i,j in enumerate(o)) for o in itertools.permutations(range(n)))
    tail=sum(t>=obs for t in scores)
    score=lambda t:fraction(t/n)
    diag=[]
    for i,x in enumerate(X):
        m=vals[i][i]
        diag.append(dict(x=x,y=Y[i],jaccard=fraction(m),
                         y_rank_for_x=1+sum(k>m for k in vals[i]),
                         x_rank_for_y=1+sum(row[i]>m for row in vals),
                         y_ties_for_x=vals[i].count(m),
                         x_ties_for_y=sum(row[i]==m for row in vals)))
    return dict(rows=X,columns=Y,ordered=diag,matrix=[[fraction(t) for t in row] for row in vals],
        observed=score(obs),null_mean=score(mean(scores)),null_q99=score(scores[ceil(.99*len(scores))-1]),
        greater_or_equal=tail,permutations=len(scores),raw_p=round(tail/len(scores),9))

def run():
    output={'caption_pairs':caption_pairs,'comparisons':{}}
    def compare(name,x,y):
        r=output['comparisons'][name]=test(x,y)
        print(name,*[r[i] for i in ['observed','null_mean','null_q99','greater_or_equal','permutations','raw_p']])
    for a,b in [('V',v1),('Vfold',v1f)]:
        for ref,seq in [('E',e1),('S',s1),('C',c1),('P',p1),('P_skip_landscape',p1b)]:
            compare('ivy_'+a+'_'+ref,b[-len(seq):],seq)
    for a,b in [('V',v2),('Vfold',v2f)]:
        for ref,seq in [('E',e2),('S',s2),('C',c2)]:
            compare('lily_'+a+'_'+ref,b,seq)
    compare('ivy_E_S',e1,s1)
    compare('lily_E_S',e2,s2)
    a,b,_=map(list,zip(*caption_pairs))
    compare('captions_E_S_no_anchors',a,b)
    compare('captions_E_S_no_anchors_N_only',a[1:],b[1:])
    # The 14 V-order hypotheses excluding optional sensitivity variants;
    # all include geometrically preselected pairs, excluded from each score.
    for k,r in output['comparisons'].items():
        if '_V' in k and 'skip_' not in k:
            r['bonferroni_14']=min(1,14*r['greater_or_equal']/r['permutations'])
    (ROOT/'comparisons.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
    run()
