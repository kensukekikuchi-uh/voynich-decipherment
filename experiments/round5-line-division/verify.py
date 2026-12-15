"""Local checks do not contact any service. Use with an already populated text cache."""
from power import *
from hashlib import sha256
def main(d):
    assert sha256((HERE/'PLAN.md').read_bytes()).hexdigest()=='e24f9329ff7bf5940abb95d2ecb812fc0b021cd2581cbe0d6f71ab2daf082f01'
    assert sha256((HERE/'COVERAGE.md').read_bytes()).hexdigest()=='951afaefb194becfa3245ef4be1831d67b7bb9f6505ee7f73ed0a5889d8e4d0f'
    test()
    rng=np.random.default_rng(508)
    for _ in range(120):
        sims=[];obs=0;g=[1]
        for n in [2,3,5,9]:
            M=rng.random((n,n))<rng.random()/3
            sims.append((n,tuple(np.flatnonzero(M))))
            g=polyprod(g,dist(M))
        for t in range(len(g)):
            if not g[t]:continue
            assert reject(sims,t)==(120*sum(g[t:])<sum(g))
    out=json.loads((HERE/'result.json').read_text())
    for a in ['F120','F167','F001','F292']:
        for k in ['marked','unmarked','distinct']:
            x=out[a]['test'][k];assert len(x['hits'])==x['observed']
            assert abs(sum(x['pmf'])-1.)<1e-10
            assert ((x['p']<.05)==(k!='distinct'))
    z=out['ZL3b-n.txt'];p=json.loads((HERE/'power.json').read_text())
    xy=json.loads((HERE/'locations.json').read_text())
    for phase in ['test','Q20']:
        for how,m in z[phase].items():
            assert m['p']>=.05/6
            assert p[phase][how]['n']==m['n']
            assert all(h['IT_same_seam_same_pieces_witness_line']for h in m['hits'])
            for h in m['hits']:
                a,b=h['seam'].split('+');b=a.split('.')[0]+'.'+b;c=h['witness'].split(':')[0]
                left=xy[a]['witness']
                assert (left if how=='none'else left.removesuffix(how))==h['left']
                assert xy[b]['witness']==h['right']and xy[c]['witness']==h['token']
    for f,h in {**GERMAN,**{k:v for k,v in IVTFF.items()if not k.startswith('RF')}}.items():check(d/f,h)
    assert json.loads(json.dumps(run(d)))==out
    print('OK: hashes, 56 exact enumeration checks, compact states, independent decisions, original seams, both transcriptions and registered links.')
if __name__=='__main__':main(Path(sys.argv[1]))
