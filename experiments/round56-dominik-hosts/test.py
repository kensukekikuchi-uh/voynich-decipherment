"""Read only literal settings and pinned data from Dominik's v1 ZIP.
No execution of downloaded Python or rendering from English free text."""
import ast
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ARCHIVE='b428c0f28215f5c2f50878d3ea84321cadde54d4751ed1238b543e3f2fb116a1'
def sha(b):
    return hashlib.sha256(b).hexdigest()

def fold(x):
    return re.sub(r'^f(\d+)[rv]\d*$',r'\1',x)

def side(x):
    return re.sub(r'^(f\d+[rv])\d*$',r'\1',x)

def norm(s,commas,canonical=False):
    s=re.sub(r'<![^>]*>','',s).replace('<->','.').replace('<%>','').replace('<$>','')
    s=re.sub(r'<[^>]*>','',s)
    s=re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]',lambda m:m[1],s)
    ss=[]
    for chunk in s.replace(',', '.' if commas else '').split('.'):
        chunk=re.sub(r'[@][0-9]+;','?',chunk)
        chunk=re.sub("[{}'\\s]",'',chunk)
        if '?' in chunk:
            if not canonical: ss.append('__unk__')
        else:
            cleaned=''.join(x.lower() for x in chunk if x.isascii() and x.isalpha())
            if cleaned: ss.append(cleaned)
    return ss

def read_rows(b):
    res={}; kinds={}
    for line in b.decode('utf-8',errors='replace').splitlines():
        m=re.match(r'^<(f(?:[0-9]+[rv][0-9]*|Ros)\.\d+),([^>;]+)(?:;[^>]+)?>\s*(.*)$',line)
        if m:
            assert m[1] not in res
            res[m[1]]=m[3]
            kinds[m[1]]=m[2][-2:]
    return res,kinds

def source_zip(filename):
    b=Path(filename).read_bytes()
    assert sha(b)==ARCHIVE
    z=zipfile.ZipFile(io.BytesIO(b))
    namebase='Zenodo_Upload_Package_22049207/'
    manifest=z.read(namebase+'SHA256SUMS.txt').decode().splitlines()
    for line in manifest:
        h,p=line.split('  ',1)
        assert sha(z.read(namebase+p[2:]))==h,p
    def data(suffix):
        name, = (n for n in z.namelist() if n.endswith('/'+suffix))
        return z.read(name)
    nodes=ast.parse(data('Voynich_R2_Frozen_Parser_Transfer_v1.py').decode())
    def val(k):
        n,=(x for x in nodes.body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id',None)==k)
        return ast.literal_eval(n.value)
    def rows(s):
        return list(csv.DictReader(io.StringIO(data(s).decode('utf-8-sig'))))
    X=rows('Voynich_Cycle28_Token_Classification_KT_Referent_Overlay_v1.csv')
    A=rows('Voynich_Controlled_Translation_Reading_Edition_v1_Audit.csv')
    E=data('Voynich_Manuscript_Translation_Edition_v1.md').decode()
    Z=read_rows(data('ZL3b-n.txt'))
    R=read_rows(data('RF1b-er.txt'))
    r2=zipfile.ZipFile(io.BytesIO(data('Voynich_R2_Replication_Packet_v1.zip')))
    J=json.loads(r2.read('Voynich_R2_Parser_Transfer_Summary_v1.json'))
    assert sha(r2.read('Voynich_Translation_Engine_v1_FROZEN_2026-08-20.md'))==J['engine_sha256']
    code=val('core_inventory'), val('via_to_rule'), val('priority')
    configured_atoms=next(n.value.args[0].args[0] for n in nodes.body if getattr(n,'targets',None) and getattr(n.targets[0],'id',None)=='outer_atoms')
    atoms=ast.literal_eval(configured_atoms)
    return len(manifest),X,A,E,Z,R,J,code,atoms

def bounded(w):
    for core in ('eol','or','al','ar'):
        if w.endswith('e'+core): yield w[:-len(core)-1],core,w[:-len(core)-1]+core

def transformations(w):
    if w.endswith('o'):yield 'OtoY',w[:-1]+'y'
    if w.endswith('eo'):yield 'EOtoOL',w[:-2]+'ol'
    if w.endswith('aiir'):yield 'AIIRtoAIR',w[:-4]+'air'
    if w.endswith('air'):yield 'AIRtoAR',w[:-3]+'ar'
    if w.endswith('aiiin'):yield 'AIIINtoAIIN',w[:-5]+'aiin'
    for m in re.finditer('eod',w):yield 'EOD',w[:m.start()]+'ed'+w[m.end():]
    for h in ('che','she'):
        for m in re.finditer(h,w):yield 'stageE',w[:m.start()+2]+w[m.end():]
    for pref,core,base in bounded(w):yield 'boundedE',base

class Fitted:
    def __init__(self,rows,code,atoms):
        core,route,pref=code
        self.core=core;self.priority=pref
        self.atoms=sorted(set(atoms),key=lambda a:(-len(a),a))
        self.good={r['token'] for r in rows if r['new_tier'] in ('A','B')}
        self.bad={r['token'] for r in rows if r['new_tier'] in ('C','D')}
        self.known=self.good|self.bad
        self.rec={r['token'] for r in rows if r['new_via']=='recursive'}
        self.direct={r['token'] for r in rows if r['new_tier'] in ('A','B') and r['new_via']!='recursive'}|core
        self.author_hints=defaultdict(set)
        for r in rows:
            if r['new_via'] in route and r['base']:
                self.author_hints[route[r['new_via']]].add(r['base'])
        self.root={}
        self.host_stacks=defaultdict(set)
        self.host_atoms=defaultdict(set)
        for w in sorted(self.rec):
            root=next((w[k:] for k in range(1,len(w)) if w[k:] in self.direct),None)
            if root is None: continue
            self.root[w]=root
            pref=w[:-len(root)]
            self.host_stacks[root].add(pref)
            self.host_atoms[root].update(self.seg(pref) or [])
        self.bounded={(pref,core) for w in self.good for pref,core,b in bounded(w) if b in self.good or b in self.core}
    @lru_cache(None)
    def seg(self,w):
        if not w:return tuple()
        for a in self.atoms:
            if w.startswith(a):
                s=self.seg(w[len(a):])
                if s is not None:return (a,)+s
        return None
    def parse(self,without_exact_recursive=False,rival=False):
        exact=self.direct if without_exact_recursive else self.good|self.core
        S=self.host_stacks;A=self.host_atoms
        if rival:
            hosts=sorted(S,key=lambda w:sha(('holdout-rival-2026-12-16\x1f'+w).encode()))
            assert len(hosts)>1
            S={w:self.host_stacks[v] for w,v in zip(hosts,hosts[1:]+hosts[:1])}
            A={w:self.host_atoms[v] for w,v in zip(hosts,hosts[1:]+hosts[:1])}
        stacklist=sorted({s for vv in S.values() for s in vv},key=lambda s:(-len(s),s))
        @lru_cache(None)
        def allowed(w):
            if w in self.bad and w not in exact:return None
            if w in exact:return ('exact',self.root.get(w,w if w in S else None))
            if not w or w=='__unk__':return None
            for rule,c in sorted(transformations(w),key=lambda x:self.priority[x[0]]):
                r=allowed(c)
                if r is None:continue
                if rule=='boundedE':
                    if not any((p,x) in self.bounded and b==c for p,x,b in bounded(w)):
                        continue
                elif c not in self.author_hints[rule]:
                    continue
                return (rule,r[1])
            for label,starts,opts in [('stack',stacklist,S),('outer',self.atoms,A)]:
                for start in starts:
                    if not w.startswith(start) or len(start)>=len(w):continue
                    r=allowed(w[len(start):])
                    if r and r[1] in opts and start in opts[r[1]]:
                        return (label,r[1])
            return None
        return allowed

def wordstats(group, model, parser):
    # Score agreement with the public A/B tier calls. They are not independent truth.
    result={}
    for which,keep in [('all',lambda r:True),('novel',lambda r:r['token'] not in model.known)]:
        d=[r for r in group if keep(r)]
        t=Counter()
        detail=Counter()
        types=defaultdict(set)
        for r in d:
            w=r['token'];p=parser(w)
            g='AB' if r['new_tier'] in ('A','B') else 'CD'
            q='YES' if p else 'NO'
            t[g+'_'+q]+=1
            types[g+'_'+q].add(w)
            if r['new_via']=='recursive':
                detail[p[0] if p else 'unparsed']+=1
        result[which]=dict(n=len(d),types=len({r['token']for r in d}),confusion={a:t[a] for a in ('AB_YES','AB_NO','CD_YES','CD_NO')},
                          type_panel_counts={key:len(v) for key,v in types.items()},recursive_route=detail)
    return result

def summary(group,model,parse):
    return [len(group),sum(t in model.good for t in group),sum(parse(w) is not None for w in group)]

def source_rows(X):
    xx=defaultdict(list)
    for r in X:
        xx[r['line']].append(r)
    for k in xx:
        xx[k].sort(key=lambda r:int(r['pos']))
        n=[int(r['pos'])for r in xx[k]]
        assert all(a<b for a,b in zip(n,n[1:]))
    return xx

def abstract_fields(s):
    # Sample source-order cells are delimited by semicolons outside brackets.
    d=0;start=0;ans=[]
    for i,x in enumerate(s):
        if x=='[':d+=1
        if x==']':d-=1
        if x==';' and d==0:
            ans.append(s[start:i].strip());start=i+1
        assert d>=0
    assert d==0
    ans.append(s[start:].strip())
    return ans

def sample_rows(X,A,E,Z,R,model):
    XX=source_rows(X); Z0,Zk=Z; R0,_=R
    encoded={}
    for m in re.finditer(r'^\*\*(f(?:\d+[rv]\d*|Ros)\.\d+)\*\*\n(?:\n)?\*\*English:\*\* ([^\n]+)\n\n\*Controlled:\* ([^\n]+)',E,re.M):
        assert m[1] not in encoded
        encoded[m[1]]=m[2],m[3]
    assert len(encoded)==1609
    A0={r['line']:r for r in A}
    leaves=defaultdict(set);panels=defaultdict(set);sides=defaultdict(set)
    for r in X:
        f=r['folio'];t=r['split']
        leaves[fold(f)].add(t);panels[f].add(t);sides[side(f)].add(t)
    both=lambda q:sum(len(x)>1 for x in q.values())
    assert both(sides)==5 and both(leaves)==37 and both(panels)==0
    HS=[r for r in A if r['split']=='Holdout']
    side_pure=[r for r in HS if len(sides[side(r['folio'])])==1]
    leaf_pure=[r for r in HS if len(leaves[fold(r['folio'])])==1]
    panels_fix={'panel':['f2r.11','f2r.12','f2r.13','f6v.11','f6v.12','f6v.13'],'leaf':['f18r.4','f18r.5','f18r.6','f58v.17','f58v.18','f58v.19']}
    all_pass={}
    pm=model.parse()
    for name,Q in panels_fix.items():
        show=[]
        for k in Q:
            assert k in A0 and Zk[k]=='P0' and A0[k]['split']=='Holdout'
            r=A0[k];c=r['surface'].split();y=encoded[k]
            cols={key:y[0]==r[key] for key in ('natural_rough_translation_v6','reading_translation')}
            show.append(dict(id=k,n=len(c),parse=Counter(pm(w)[0] if pm(w) else 'unparsed' for w in c),
                ledger=[r['token'] for r in XX[k]]==c,zl_split=norm(Z0[k],True)==c,zl_merge=norm(Z0[k],False)==c,
                zl_split_native=norm(Z0[k],True,True)==c,zl_merge_native=norm(Z0[k],False,True)==c,
                rf_split=norm(R0[k],True)==c,rf_merge=norm(R0[k],False)==c,
                n_controlled_cells=len(abstract_fields(r['controlled_translation'])),controlled_matches=y[1]==r['controlled_translation'],
                english_columns=cols,n_opaque=int(r['opaque_positions_reading_edition']),
                physical_leaf_seen_in_discovery='Discovery'in leaves[fold(r['folio'])]))
        all_pass[name]=show
    labels=list(A0)
    return dict(published=[len(labels),sum(len(A0[k]['surface'].split())for k in labels),sum(int(A0[k]['opaque_positions_reading_edition'])for k in labels)],
                disposition=[len(X),len(XX),Counter(r['new_tier']for r in X)],polished_exact_csv=Counter(
                  name for k, (e,c) in encoded.items() for name in ('natural_rough_translation_v6','reading_translation','controlled_translation') if (c if name=='controlled_translation' else e)==A0[k][name]),
                strict_split={str(k):[len(v),sum(len(x['surface'].split())for x in v)]for k,v in zip(('panel','side','leaf'),(HS,side_pure,leaf_pure))},
                samples=all_pass,nonconsecutive_source_ordinals=sorted(k for k,rs in XX.items() if [int(r['pos'])for r in rs]!=list(range(len(rs)))),full_corpus_keys=[len(panels),len(sides),len(leaves)],mixed=[both(panels),both(sides),both(leaves)])

def main(path):
    digest_files, X,A,E,Z,R,J,code,atoms=source_zip(path)
    T=[r for r in X if r['split']=='Discovery']
    f={fold(r['folio']) for r in T}
    H=[r for r in X if r['split']=='Holdout' and fold(r['folio']) not in f]
    assert {fold(r['folio']) for r in H}=={'18','58'}
    full=Fitted(X,code,atoms);known=full.parse();held=full.parse(True)
    project=set(r['line'] for r in X)
    raw={'STATE_CANONICAL':[r['token'] for r in X]}
    for s,(source,_) in (('ZL',Z),('RF',R)):
        assert project<=set(source)
        for label,split in [('SPLIT',True),('MERGE',False)]:
            raw[f'{s}_{label}_UNCERTAIN']=[w for k in project for w in norm(source[k],split)]
    coverage={k:summary(v,full,known) for k,v in raw.items()}
    assert coverage=={k:[v['tokens'],v['exact_licensed'],v['full_licensed']]for k,v in J['coverage'].items()}
    rec=[r['token']for r in X if r['new_via']=='recursive']
    witnesses=0
    for w in rec:
        if w in full.root:
            root=full.root[w]; p=w[:-len(root)]
            if root in full.direct and root in full.host_stacks and p in full.host_stacks[root] and w not in full.bad:
                witnesses+=1
    assert len(rec)==sum(held(w) is not None for w in rec)==witnesses==4258
    model=Fitted(T,code,atoms)
    def exact(w):
        return ('exact',None) if w in (model.good|model.core) else None
    methods=[('discovery_exact',exact),('discovery_full',model.parse()),('shifted_host_rival',model.parse(rival=True))]
    panels={key:wordstats(H,model,p) for key,p in methods}
    separate={leaf:{k:wordstats([r for r in H if fold(r['folio'])==leaf],model,p) for k,p in methods}
              for leaf in ('18','58')}
    aa=source_rows(H); parser=model.parse()
    small={k:{'types':Counter((parser(r['token']) or ('unparsed',))[0]for r in aa[k]),
              'n_source_words':len(aa[k])} for k in ('f18r.4','f18r.5','f18r.6','f58v.17','f58v.18','f58v.19')}
    out=dict(verified_author_files=digest_files, coverage=coverage,
             fidelity=dict(recursive=len(rec),types=len(set(rec)),regenerated=len(rec),explicit_resuffixed_stacks=witnesses,
                           routes=Counter(held(w)[0]for w in rec)),
             holdout=dict(training_positions=len(T),test_positions=len(H),test_leaves=['18','58'],test_lines=len({r['line']for r in H}), results=panels,by_leaf=separate,declared_sample_transfer=small),
             reading=sample_rows(X,A,E,Z,R,full))
    return out
if __name__=='__main__':
    print(json.dumps(main(sys.argv[1]),indent=2,sort_keys=True,ensure_ascii=False))
