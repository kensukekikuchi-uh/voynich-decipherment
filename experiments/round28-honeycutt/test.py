"""Literal HAIL-P-017 register audit. Run from here with Python 3.10+."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import html,json,math,os,re
data=Path(os.environ.get("VOY_MARG_DATA","."))
def load(path,h):
    b=Path(path).read_bytes(); assert sha256(b).hexdigest()==h, path
    return b.decode('utf8')
p=load(data/'m28p.md','25723f5a438e01989eb095676090a637ac08ca40e3f9b1ac4b6ddfa031d94089')
x2=load(data/'m28zl.txt','c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5')
x3=load('../ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc')
s=load(data/'m28lattice.html','8d24259d3795101d1bf325482c4dce999d0497a2affa31e53dd0c734509bfe85')
def parse(x):
    h={};z={}
    for line in x.splitlines():
        if not line.startswith('<'): continue
        f,n,t,r=re.fullmatch(r'<(f\w+)(?:\.(\d+),([^>]+))?>\s*(.*)',line).groups()
        if not n:
            h[f]=re.search(r'\$I=(\w)',r)[1];continue
        key=f+'.'+n
        assert key not in z and f in h
        z[key]=(f,t,r.strip())
    return h,z
def strip(raw):
    return re.sub('<[^>]*>','',re.sub('<![^>]*>','',raw).replace('<->','.')).replace('{','').replace('}','')
def slots(raw,m):
    return [w for w in re.split(r'[.\s]+',strip(raw).replace(',',dict(strict=',',split='.',join='')[m])) if w]
def clean(w):
    return bool(re.fullmatch('[a-z]+',w))
base={'otaly':[1,3],'otal':[6,10,18,23],'okaiin':[38],'ytar':[2,13,22],'s':[3,17,28,38,41]}
goals={'otaly':['f73r.1','f73r.6','f84r.47','f88r.6'],'otal':['f75v.50','f99v.27']}
def run(x):
    h,z=parse(x)
    start={int(k.split('.')[1]):r for k,(f,t,r) in z.items() if f=='f58r'}
    assert list(start)==list(range(1,42))
    summary={'pages':len(h),'loci':len(z),'bp':{i:[f for f,j in h.items() if j==i] for i in 'BP'},
      'first_ascii':Counter(strip(r)[0] for r in start.values()),'first_sh':Counter('sh' if strip(r).startswith('sh') else strip(r)[0] for r in start.values()),
      's_start':[i for i,r in start.items() if strip(r).startswith('s')],'sh_start':[i for i,r in start.items() if strip(r).startswith('sh')],
      'f84r_labels':[k for k,(f,t,r) in z.items() if f=='f84r' and t[1]=='L'],'f84r.33_tag':z['f84r.33'][1],
      'f73_metadata':'Clock position for labels is that of nymph.' in x,
      'f84_metadata':'For nymph labels: Petersen ID in comments' in x,
      'recto_lookthrough_in_edition':'f89v2.26' in z,
      'id_at_goals':{k:[z[k][1],re.findall(r'<!([^>]+)>',z[k][2])] for L in goals.values() for k in L}}
    for mode in ['strict','split','join']:
        words=defaultdict(list);occ=defaultdict(list); in58=defaultdict(list)
        for k,(f,t,r) in z.items():
            for w in slots(r,mode):
                if not clean(w): continue
                if f=='f58r': in58[w].append(int(k.split('.')[1]));continue
                # ZL2b 59b is ??loko and always fails 'clean' before here.
                assert k!='f89v2.26'
                occ[w].append((k,f,h[f],t[1]=='L')); words[k].append(w)
        def reach(w,L):
            return {j for k,f,j,t in occ[w] if not L or t}>={'P','B'}
        def ok(ws):
            return [len(ws),sum(reach(w,False) for w in ws),sum(reach(w,True)for w in ws)]
        def pages(w,L):
            return {f for k,f,j,t in occ[w] if (not L or t) and j in 'PB'}
        pred={}
        for w in base:
            freq=len(occ[w]); pool=[v for v in in58 if v!=w and freq/2<=len(occ[v])<=freq*2]
            pred[w]={'exact_lines_on_58':in58.get(w,[]),'at_expected_lines':[i for i in base[w] if i in in58.get(w,[])],
              'n_outside_58':freq, 'page_count':len({f for k,f,j,t in occ[w]}),
              'all_per_section':Counter(j for k,f,j,t in occ[w]),
              'labels_per_section':Counter(j for k,f,j,t in occ[w] if t),
              'bp_labels':[k for k,f,j,t in occ[w] if j in 'PB' and t],
              'matched':[freq/2,freq*2,ok(pool)],'goal_check':{k:words[k].count(w) for k in goals.get(w,[])},
              'all_on_claimed_pages':[k for k,f,j,t in occ[w] if f in {a.split('.')[0] for a in goals.get(w,[])}]}
        summary[mode]={'all_58_slots':sum(len(slots(r,mode))for r in start.values()),
            'clean_58':sum(map(len,in58.values())),'clean_58_types_both_bothlabels':ok(in58),
            '58_both_label_types':sorted(w for w in in58 if reach(w,True)),
            'pairs_same_page':{a+'+'+b: {str(L): sorted(pages(a,L)&pages(b,L)) for L in (False,True)}for a,b in combinations(('otaly','otal','okaiin'),2)},
            'predictions':pred}
    return summary
def lattice():
    _,z=parse(x2)
    t=re.findall(r'<table class="compact lattice-chiptable">(.*?)</table>',s,re.S)
    raws=[html.unescape(w)for w in re.findall(r'<p class="raw-token"><b>raw:</b>\s*<code>(.*?)</code>',s,re.S)]
    assert len(raws)==len(t)==41
    chips=[re.findall(r'<code class="chip">([^<]+)</code>',r,re.S)for r in t]
    baseline=[z['f58r.'+str(i+1)][2] for i in range(41)]
    q=re.findall(r'<table[^>]*>(.*?)</table>',s[s.find("FSM class-openers (frequency)"):],re.S)
    def text(v): return html.unescape(' '.join(re.sub('<[^>]*>',' ',v).split()))
    regs=re.findall(r'([ydstokq])- (\d+) ',text(q[0]))
    exact=re.findall(r'f58r\.(\d+) .P0 (\w+) \(lattice label list, exact word\)',text(q[1]))
    # Diagnostic reconstruction only: first alternative for the public site's chip order, NEVER fed to the native audit.
    differences=[]
    for i,(line,row) in enumerate(zip(baseline,chips),1):
        norm=[re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',w)for w in slots(line,'split')]
        obs=[v[1:].split('=')[0]for v in row]
        exc=[w for j,w in exact if int(j)==i]
        for w in exc: norm.remove(w)
        if norm!=obs: differences.append([i,sorted((Counter(norm)-Counter(obs)).elements()),sorted((Counter(obs)-Counter(norm)).elements())])
    return {'raw_line_differences':[i for i,(a,b) in enumerate(zip(baseline,raws),1)if a!=b],
        'chips':sum(map(len,chips)),'opener':dict(regs),'exact':exact,
        's_chips':[i for i,ls in enumerate(chips,1)for w in ls if w=='★s=syrupus'],
        'post_first_alt_departures':differences}
def eyes():
    a,b=[l[2:].replace(' ','')for l in Path('blind.txt').read_text().splitlines()if l[:2]in ('A ','B ')]
    rows=Path('frames.txt').read_text().splitlines();assert len(a)==len(b)==len(rows)==15
    out=defaultdict(list)
    for line,A,B in zip(rows,a,b):
        i,n,x,y,w=line.split();out['uncertain'if ','in w else 'period'if '.'in w else 'joined'].append((int(i),int(n),w,A+B))
    for name,pts in [('upper',[(823,443),(824,582),(934,374),(946,605)]),('lower',[(748,986),(779,1119),(819,921),(912,1088)])]:
        out[name]=[round(math.degrees(math.atan2(x-1262,1752-y))%360,1) for x,y in pts]
    return out
if __name__=='__main__':
    report={'ZL2b':run(x2),'ZL3b-n':run(x3),'public_viewer':lattice(),'visual':eyes()}
    print(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True))
