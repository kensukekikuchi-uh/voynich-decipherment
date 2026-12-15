"""Post-hoc backward consistency, never scored as translation or independent validation."""
from study import *
old=D.parent/'round10-named-labels'
assert sha(old/'fixed.py')=='d58dd4aba0c429a6b4967bb4725338cdd4cdb4592ffc08622da0b9a043859d0a'
sys.path.insert(0,str(old))
import fixed
def check(s):
 n,a,b=s
 split=tuple(c for part in a.split()for c in parse(part))
 assert split==parse(a.replace(' ',''))
 vals=outputs(split)
 return dict(id=n,source=a,target=b,normalized=vals,with_diacritics=outputs(split,J),missing=sorted(set(split)-set(T)),compatible=b in vals if vals else None)
def run():
 freeze();fixed.checkplan()
 rr=[check(v)for v in fixed.TRAIN+fixed.TEST];ax=[check(v)for v in fixed.EXTRA]
 assert [r['id']for r in rr if r['compatible']]==['4','28','min','11','7','5']
 assert [r['id']for r in rr if r['compatible']is False]==['fish']
 assert [r['id']for r in rr if r['compatible']is None]==['8','2','14']
 assert all(len(r['normalized'])>1 for r in rr if r['id']in ('4','28','11','5'))
 save(dict(main=rr,other= ax),'chronology.json')
 print('2013 via visible 2018:',len(rr),'covered',sum(bool(v['normalized'])for v in rr),'match',sum(v['compatible']is True for v in rr),'unique match',sum(v['compatible']is True and len(v['normalized'])==1 for v in rr))
if __name__=='__main__':run()
