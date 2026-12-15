"""Compare with exactly the same thirty-two conditional replants as the old model."""
from diagnostic import *
for f,h in [('sensitivity.py','ea1c0881ebeac6ca7c23883a738f973b3848632a776ed225462e7e171877c3f5'),
         ('trial.py','da453d5ffe6707acd7cdd02a23c766dfb38e7ebde84af1fba933f0e0640bdd28'),
         ('plant.py','3297b6d6289b3edbec9f99107aa4d653b224a2747c609ecea721a682ce9acd32')]:
    assert digest(A/f)==h
from sensitivity import plan,reallocate
def pair():
    obs,_=entries(read('ZL'));g=plan(obs);dct={}
    L={k:CountLaw([r for r in obs if r.block==k]) for k in 'OMT'}
    for d in(1,4):
        records=[]
        for j in range(32):
            z=reallocate(obs,g,988114+j,d);h={k:sum(r.bit*flag(r) for r in z if r.block==k)-v.offset for k,v in L.items()}
            b=L['O'].coef(h['O'])
            keys={k:L[k].score(b,h[k])for k in 'MT'}
            keys['training_odds']=rn(math.exp(b));keys['seed']=988114+j
            records.append(keys)
        report={k:sum(t[k]['pass_rule']for t in records)for k in 'MT'}
        report['both']=sum(all(t[k]['pass_rule']for k in 'MT')for t in records)
        print(d,report);dct[d]=dict(summary=report,trials=records)
    put(dct,'paired.json')
if __name__=='__main__':pair()
