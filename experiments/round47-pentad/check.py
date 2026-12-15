"""R47 independent recalculation on data, no supplied code executed."""
import hashlib,json,gzip,os,re,random,math
from collections import Counter
from fractions import Fraction
from pathlib import Path
from zipfile import ZipFile
from itertools import permutations,product
D=Path(os.environ.get('VOY_MARG_DATA','.')); A=Path(os.environ.get('VOY_MARG_ARCH',str(D/'text16e6.evt.gz')))
def sha(b,h):
    assert hashlib.sha256(b).hexdigest()==h
    return b
def ver(fname,h):return sha((D/fname).read_bytes(),h)
zlt=ver('m47fixzl.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc')
ver('m47fix.md','a697b80b6a0ab823764866e9f5f3630f20f41c2a3c143526ce0cd6fd84b811b8')
ver('m47fixintro.md','3fede269e4665b64042e5a50b2c4bb545dab8b1c8ec469817611254862204d21')
j=json.loads(ver('m47p170.json','6864273e8f3837e5dbf91619c4780efcc30b83e9f0a49bbf276e55d2d4587de5'))['f49v_pentad_analysis']
k=json.loads(ver('m47p182.json','86bfb18f733e258f88516e942d55b3930f20c3043f14f6cb3975823b392ffa06'))
assert '8, 9, 2, 3, 6, 9' in json.dumps(k)
ver('m47p170.py','86fb9a3c7ae173d4883df973431ab79f73fb73e03c95582213c112658a7685be')
ver('m47p182.py','2984e27c3ec3b7dcda9ce9b95d37661cb5a72bb5b072b2694124f6aa8edbd2db')
ver('m43repo.zip','19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870')
alt=ZipFile(D/'m43repo.zip')
def get(e):return alt.read(next(s for s in alt.namelist() if s.endswith('/data/corpus/'+e+'.txt')))
assert get('ZL3b-n')==zlt
T=['o','r','y','e','@140;']; P=[2,10,17]; sig='892369'
def classify(vals):
    a=['r' if v=='@192;' else v for v in vals]
    return dict(literal=[i+1 for i in range(len(vals)) if vals[i:i+5]==T],
                r_group=[i+1 for i in range(len(vals)) if a[i:i+5]==T],
                per_cycle=[''.join('?' if y=='?' else '=' if y==x else '~' if y=='@192;' and x=='r' else '!' for x,y in zip(T,vals[i-1:i+4])) for i in P])
def probe(w):
    # Pure algebraic necessary-condition check if shapes *were* paired with the proposed digits.
    # There is no license to use an unpaired outline for two different readings.
    def stat(u):return {'two_r':u[2] in ('r','@192;'),'three_y':u[3]=='y','both_nines_identical':u[1]==u[5]}
    a={str(dr)+':'+str(i):stat([(w[(i+dr*j)%6]) for j in range(6)]) for dr in (1,-1) for i in range(6)}
    return {'forms':w,'if_parallel_start0':a['1:0'],'if_parallel_all_offsets':{k:sum(v[k] for v in a.values()) for k in a['1:0']},'if_parallel_all_pass':sum(all(x.values()) for x in a.values())}
out={}
for e in ['ZL3b-n','IT2a-n','RF1b-e']:
    h=get(e).decode('latin-1')
    col=[v for no,v in re.findall(r'^<f49v\.(\d+),.L0>\s*([^\r\n]+)',h,re.M)]
    rows=[int(n) for n in re.findall(r'^<f49v\.(\d+),.L0>',h,re.M)]
    assert len(col)==26 and rows==list(range(1,52,2))
    star=[re.sub(r'<!.*?>','',v) for no,v in re.findall(r'^<f69r\.(4[4-9]),.L0>\s*([^\r\n]+)',h,re.M)]
    assert len(star)==6
    out[e]=dict(raw=col,starts=[rows[p-1] for p in P],test=classify(col),f69_ivtff=probe(star),f69_top=probe(star[1:]+star[:1]))
a=gzip.decompress(sha(A.read_bytes(),'d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da')).decode('latin-1')
for witness in 'HUV':
    w=[re.sub(r'\{[^}]*\}|[!-]','',s).strip() for n,s in re.findall(r'^<f69r.W.([1-6]);'+witness+r'>\s*([^\r\n]+)',a,re.M)]
    assert len(w)==6
    out[witness]=probe(w)
s=out['ZL3b-n']['raw']
assert s==j['raw_sequence']
# The use of L as a placeholder for @140; is collision-free on these 26 entries only.
assert 'l' not in s
c={x:x.upper() for x in set(s)};c.update({'@192;':'R','@164;':'C','@140;':'L'})
w=''.join(c[x] for x in s)
assert w==j['canonical_sequence_string']
t=''.join(c[x] for x in T)
assert [m.start() for m in re.finditer(t,w)]==j['pentad_start_indices_0based']
seed=random.Random(170);y=list(w);dist=Counter()
for _ in range(10000):
    seed.shuffle(y)
    dist[''.join(y).count(t)]+=1
mean=sum(i*n for i,n in dist.items())/10000
sd=math.sqrt(sum((i-mean)**2*n for i,n in dist.items())/10000)
assert round((w.count(t)-mean)/sd,2)==j['pentad_z_score']
out['null_simulated']={'distribution':dict(dist),'mean':mean,'z':(w.count(t)-mean)/sd}
def exact(w,t):
    # For pairwise disjoint runs of fixed length m there are comb(n-(m-1)j,j)
    # unordered placement sets. No proper prefix=suffix; overlapping runs impossible.
    n=len(w);m=len(t)
    assert len(set(t))==m and all(t[:i]!=t[-i:] for i in range(1,m))
    maxk=min(w.count(g) for g in t)
    ec=[Fraction(math.comb(n-(m-1)*i,i)*math.prod(math.perm(w.count(g),i) for g in t),math.perm(n,m*i)) for i in range(maxk+1)]
    p=[sum((-1)**(j-i)*math.comb(j,i)*ec[j] for j in range(i,maxk+1)) for i in range(maxk+1)]
    assert sum(p)==1 and all(v>=0 for v in p)
    return p
def moments(p):
    m=sum(j*v for j,v in enumerate(p));sd=math.sqrt(float(sum((j-m)**2*v for j,v in enumerate(p))))
    return dict(counts_prob=[str(i) for i in p],pmax=float(p[-1]),mean=float(m),sd=sd,z_max=(len(p)-1-float(m))/sd)
for short,tt in [('ABCABC','ABC'),('ABABXX','AB'),('ACBBAABC','ABC')]:
    n=math.factorial(len(short));u=Counter(''.join(x).count(tt) for x in permutations(short))
    assert all(Fraction(u[i],n)==v for i,v in enumerate(exact(short,tt)))
out['exact_unconditional']=moments(exact(w,t))
assert w[1:6]==t
out['exact_fixed_first_six']=moments(exact(w[6:],t))
# Conditional on exactly the numbered slot rows 2-6 (row 1 is unnumbered).
# Site 1 cannot accommodate any extra disjoint copy. Exchange it with the tail;
# n=21 draws, only 20 consecutive slots eligible for the two additional copies.
rest=w[0]+w[6:]
prob=Fraction(math.comb(20-4*2,2)*math.prod(math.perm(rest.count(g),2) for g in t),math.perm(len(rest),10))
out['exact_fixed_numbered_only']={'p':str(prob),'decimal':float(prob)}
print(json.dumps(out,indent=2))
