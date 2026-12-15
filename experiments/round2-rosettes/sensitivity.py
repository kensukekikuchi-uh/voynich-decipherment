"""Post-score transcription sensitivity only. No independent confirmation claimed."""
from shared import *
from routes import CIRC, NODES, SPANS, labels, test
from itertools import product
RINGS=[2,20,35,87,133,122,94,47]
# Match the *same* visible labels as Placa, not extra tokens in a locus.
# Omit Placa 38:1 (two star-uncertain glyphs) in every edition, as in the main test.
LOCI=[[18,19],[31],[44,45,46],[92,93],[131,132],[120,121],[57,58,59,60,56,61],[12,13,14,15,16]]
def gather(data,loci):
    return [w for k in loci for w in data[k]['words'] if valid(w)]
def analysis(file,split):
    data=read(file,split=split)['fRos']
    rings=[gather(data,[i]) for i in RINGS]
    arcs=[gather(data,i) for i in LOCI]
    if file=='ZL3b-n.txt' and split:
        p=placa()
        assert arcs==[labels(p,g) for g in SPANS]
        # The reviewed ring locus alignment can tolerate editorial substitutions.
        check=[(len(a),len(labels(p,[i])),len(set(a)^set(labels(p,[i])))) for a,i in zip(rings,CIRC)]
    else:check=None
    exact=[dict(span=(NODES[i],NODES[(i+1)%8]),word=shown(w)) for i,edge in enumerate(arcs)
            for w in edge if w in rings[i] or w in rings[(i+1)%8]]
    scores={m:test(arcs,rings,m) for m in ('exact','exact4','similar')}
    return dict(overlap=exact,scores=scores,alignment_counts_ZL_Placa_symmetric_difference=check)
def run():
    out={}
    for file,split in product(['ZL3b-n.txt','RF1b-e.txt','RF1b-er.txt'],[True,False]):
        k=file+('/split' if split else '/join')
        out[k]=v=analysis(file,split)
        print(k,v['overlap'],v['scores']['similar']['observed'],v['scores']['similar']['D8']['ge_fraction'],
              v['scores']['similar']['S8']['ge_fraction'],v['scores']['similar']['training_winners'])
    save('sensitivity.json',out)
if __name__=='__main__':run()
