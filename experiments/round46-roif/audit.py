"""R46. Local data only; never execute any code from the zip."""
from zipfile import ZipFile
from pathlib import Path
import re,hashlib,json,os
from collections import defaultdict,Counter
D=Path(os.environ.get('VOY_MARG_DATA','.'))
C='59472f00905ad923258bf529ea1420b35694ffa3'
file=D/'m43repo.zip'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(file.read_bytes())=='19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870'
z=ZipFile(file)
targets={k:tuple(v.split()) for k,v in zip(
  'f1r f3v f16r f25r f33r f51r'.split(),
  ['qokey dair chedy','chol chor otchy','qokeedy dair shedy','dar dal otchy','shedy dair otchy','chol chor chedy'])}
vo=set(sum(targets.values(),()))
candidates=[set(c) for c in zip(*targets.values())]
def read(f):
    b=z.read(f'voynich-{C}/data/corpus/{f}.txt')
    result=[]
    for l in b.decode('latin1').splitlines():
        if not l.startswith('<') or ',' not in l.split('>')[0]:continue
        m=re.fullmatch(r'<(f(?:\d+[rv]\d?|Ros))\.(\d+),(.)(..)>[ \t]+(.*)',l)
        assert m,l[:34]
        p,n,loc,typ,s=m.groups()
        cut=('<%>' in s or loc in '@*')
        s=s.replace('<->','.').replace('<~>','.')
        s=re.sub('<[^>]*>','',s).replace('{','').replace('}','').strip()
        assert not re.search(r'\s',s),s[:25]
        result.append((p,n,loc,typ,s,cut))
    return sha(b),result
def prepare(rows,mode):
    h=defaultdict(list);starts=defaultdict(list); locations=defaultdict(list)
    for p,n,loc,typ,s,cut in rows:
        if mode not in ('joined','split'):s=re.sub(r'\[([^\[\]:]*):[^\]]*\]',r'\1',s)
        t=[x for x in s.replace(',','.' if mode.startswith('split') else '').split('.') if x]
        if not t:continue
        if cut or not h[p]:starts[p].append(len(h[p]))
        h[p].extend(t)
        locations[p].extend([p+'.'+n+':'+str(i+1) for i in range(len(t))])
    return h,starts,locations
def run(parsed):
    h,starts,id=parsed
    starts3,all3,pairs=defaultdict(list),defaultdict(list),defaultdict(list)
    corr={};count=Counter();nwindows=0;slot3=defaultdict(list);subhits=[]
    for p,t in h.items():
        count.update(t)
        for i in range(len(t)-1):
            pairs[tuple(t[i:i+2])].append(id[p][i])
        for i in range(len(t)-2):
            tri=tuple(t[i:i+3]); nwindows+=1; all3[tri].append(id[p][i])
            if i in starts[p]:starts3[tri].append(id[p][i])
            if all(tri[k] in candidates[k] for k in range(3)):slot3['/'.join(tri)].append(id[p][i])
        stream=''.join(t)
        for q,v in targets.items():
            if ''.join(v) in stream:subhits.append([q,p])
    for p,w in targets.items():
        t=h[p]
        corr[p]=dict(first=t[:3],hits=[int(a==b) for a,b in zip(t[:3],w)],occurrences=[t.count(x) for x in w],
                     any_own_start=sum(tuple(t[i:i+3])==w for i in starts[p]),
                     own_triples=sum(tuple(t[i:i+3])==w for i in range(len(t)-2)),any_starts=starts3[w],any_triples=all3[w],
                     own_pair=sum(tuple(t[i:i+2])==w[:2] for i in range(len(t)-1)),global_pair=len(pairs[w[:2]]))
    return dict(pages=len(h),marked_or_block_starts=sum(len(ls) for ls in starts.values()),tokens=sum(count.values()),windows=nwindows,
                word_counts={v:count[v] for v in sorted(vo)},named=corr,posthoc_slot3=dict(slot3),joined_substrings=subhits,
                matched_positions=sum(sum(x['hits']) for x in corr.values()),
                anywhere_own_positions=sum(sum(v>0 for v in x['occurrences']) for x in corr.values()))
d={}; first={}
for f in ('ZL3b-n','IT2a-n','RF1b-e'):
    fp,allrows=read(f)
    r=d[f]=dict(source_sha256=fp,all_loci=len(allrows))
    for scope,rows in [('P',[q for q in allrows if q[3][0]=='P']),('ALL',allrows)]:
        r[scope]={'rows':len(rows)}
        for m in ['joined','split','joined_primary','split_primary']:
            zdata=prepare(rows,m); rr=r[scope][m]=run(zdata)
            if scope=='P' and m=='joined':
                first[f]={p:tuple(zdata[0][p][:3]) for p in targets}
    r['controls']={p:first[f][p]==first['ZL3b-n'][p] for p in targets}
print(json.dumps(d,ensure_ascii=False,indent=1))
