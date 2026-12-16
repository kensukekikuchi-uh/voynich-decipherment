#!/usr/bin/env python3
"""Independent Piko R53 recount; no imports from the audited package."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import argparse, csv, hashlib, html, json, math, re, unicodedata as U
import xml.etree.ElementTree as ET
import zipfile
p=argparse.ArgumentParser()
for s in 'root package leaf calendar wlc out'.split():p.add_argument(s,type=Path)
a=p.parse_args()
a.out.mkdir(exist_ok=True,parents=True)
def js(f):return json.loads(f.read_text(encoding='utf-8'))
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def sha(x):return hashlib.sha256(x).hexdigest()
def packed(z):return json.dumps(z,ensure_ascii=False,separators=(',',':')).encode()
def out(file,cols,rows):
    with (a.out/file).open('w',encoding='utf-8',newline='') as q:
        w=csv.writer(q,delimiter='\t',lineterminator='\n')
        w.writerow(cols.split());w.writerows(rows)

r52=a.root/'round52-piko'
k=js(r52/'key.json')
sources=js(a.package/'SOURCES.json')
I=(js(a.package/'intervals.json')['analysis'])
C=(js(a.package/'conflicts.json'))
U0=js(a.package/'exact.json')['scores']
U1=js(a.package/'full.json')['analysis']
calOrig=js(a.package/'calendar.json')
fold=str.maketrans('ךםןףץ','כמנפצ')
alphabet=''.join(chr(0x5d0+i) for i in range(27)).translate(fold)
target=sorted(set(alphabet))
assert len(target)==22 and target==sorted(k['R49'])==sorted(k['R50'])
nums={x:i+1 for i,x in enumerate(target)}

# Independent state machine: no text across a matched parenthesis pair.
def segments(h):
    s=html.unescape(re.sub('<[^>]*>','',h))
    s=''.join(c for c in U.normalize('NFC',s) if not U.category(c).startswith('M')).translate(fold)
    depth=0;m=[];cur=[];word=[]
    def end():
        if word:cur.append(''.join(word));word.clear()
    for c in s:
        if depth==0 and 'א'<=c<='ת':
            word.append(c)
            continue
        end()
        if c=='(' or c==')':
            if cur:m.append(tuple(cur));cur=[]
            depth += 1 if c=='(' else -1
            assert depth>=0
    assert depth==0
    end()
    if cur:m.append(tuple(cur))
    return m

def adjacency(lines):
    yield from (p for line in lines for p in zip(line,line[1:]))

shas=[]
def check(label,f,expected):
    h=digest(f)
    shas.append((label,h,expected,'equal' if h==expected else 'mismatch'))
    assert h==expected,(label,h,expected)
def cap_report(inputset):
    with zipfile.ZipFile(a.wlc) as archive:
        bare,full=set(),set();rows=[]
        for z in archive.namelist():
            if '/wlc/' not in z or not z.endswith('.xml') or z.endswith('/VerseMap.xml'):continue
            name=Path(z).stem;x=archive.read(z)
            b=inputset[name];assert sha(x)==b['file_SHA256']
            n=Counter()
            for verse in ET.fromstring(x).iter():
                if verse.tag.rsplit('}',1)[-1]!='verse':continue
                n['verses']+=1
                text=[]
                for w in verse:
                    if w.tag.rsplit('}',1)[-1]!='w':continue
                    raw=''.join(w.itertext())
                    f=''.join(c for c in raw if 'א'<=c<='ת').translate(fold)
                    if f:
                        z0=''.join(c for c in (w.text or '') if 'א'<=c<='ת').translate(fold)
                        text.append((z0,f))
                        if z0!=f:n['seg_changes']+=1
                    else:n['missing']+=1
                nb=[x[0] for x in text if x[0]];nf=[x[1] for x in text]
                n['words']+=len(nf);n['positions']+=max(0,len(nf)-1)
                bare.update(zip(nb,nb[1:]));full.update(zip(nf,nf[1:]))
            assert (n['verses'],n['words'],n['positions'])==(b['verses'],b['words'],b['pairs'])
            rows.append((name,n['verses'],n['words'],n['positions'],n['seg_changes'],n['missing'],sha(x)))
        assert len(rows)==39
        rows.sort()
        out('wlc-books.tsv','book verses words positions nested_seg_changes omitted_nonword sha256',rows)
        return bare,full,rows

src='W:'+a.wlc.name
check(src,a.wlc,sources[src]['sha256'])
bare,ban,rows=cap_report(sources[src]['books'])
assert sum(z[1] for z in rows)==23213 and sum(z[2] for z in rows)==305507 and sum(z[3] for z in rows)==282294
assert len(bare)==180911 and len(ban)==180909 and sum(z[4] for z in rows)==11

code_names=['Genesis','Exodus','Leviticus','Numbers','Deuteronomy']
rlines=[];bybook=[]
for name in code_names:
    f=a.leaf/f'han-{name}.json'
    tag='M:'+(f.name if name!='Exodus' else 'hsearch5.json')
    if not f.exists() and name=='Exodus':f=a.leaf/'hsearch5.json'
    d=js(f);t=d['versions'][0];data=t['text']
    spec=sources[tag]
    assert d['ref']=='Ramban on '+name and t['language']=='he' and spec['edition']==t['versionTitle'] and t['license']==spec['license']
    assert len(data)==spec['chapters']
    h=sha(packed(data)); assert spec['hash_hebrew_json']==h
    shas.append((tag+' versions[0].text',h,h,'equal'))
    ls=[s for chapter in data for verse in chapter for note in verse for s in segments(note)]
    flag=name!='Deuteronomy'
    if flag:rlines.extend(ls)
    bybook.append((name,'reference' if flag else 'version-only',len(ls),sum(map(len,ls)),sum(len(l)-1 for l in ls),len(set(adjacency(ls)))))
out('reference-books.tsv','book role fragments words pair_slots distinct_pairs',bybook)

ref=set(adjacency(rlines));strict=ref-ban
assert len(ref)==181956 and len(strict)==153123 and sum(map(len,rlines))==278009
changed=(bare^ban)&ref;assert len(changed)==4
pos={};phase={}
positive=[]
for c,f0 in [('Torat','53Mish1.json'),('Wiki','53Wiki.json')]:
    f=a.calendar/f0;sp=sources['C:'+f0]
    check('C:'+f0,f,sp['raw_sha'])
    d=js(f);v=d['versions'][0]
    assert (v['versionTitle'],v['language'],v['license'])==(sp['version'],sp['language'],sp['license'])
    h=sha(packed(v['text']));assert h==sp['content_sha']
    shas.append(('C:'+f0+' versions[0].text',h,h,'equal'))
    arr=[(i,s) for i,chap in enumerate(v['text'],1)for item in chap for s in segments(item)]
    phase[c]=arr;pairs=list(adjacency(s for _,s in arr))
    assert not any(z in changed for z in pairs)
    for side,matched in [('all',arr),('1-10',[x for x in arr if x[0]<=10]),('11-19',[x for x in arr if x[0]>10])]:
        r=list(adjacency(s for _,s in matched))
        vals=(len(r),sum(q in ref for q in r),sum(q in strict for q in r))
        assert vals==(calOrig['actual'][c][side]['total'],calOrig['actual'][c][side]['matches'],js(a.package/'full.json')['actual'][c][side]['matches'])
        positive.append((c,side,*vals))
    b=defaultdict(list)
    for pp in pairs:b[tuple(map(len,pp))].append((pp in ref,pp in strict))
    pos[c]=b
out('positive-raw.tsv','edition chapter_scope slots matches_unfiltered matches_WLC_masked',positive)

def pages(f,ed):
    if ed=='ZL':rel='ZL3b-n.txt'
    else:rel='calendar/'+{'IT':'IT2a-n.txt','RF':'RF1b-er.txt'}[ed]
    q=a.root/rel
    check('R:'+rel,q,sources['R:'+rel]['sha256'])
    o={}
    for raw in q.read_text(encoding='latin1').splitlines():
        hit=re.match(r'^<(f58[rv])\.(\d+),(.)(P0|Pc)>\s*(.*)$',raw)
        if not hit:continue
        label,n,tag,group,s=hit.groups()
        interval_count=len(re.findall(r'<(?:->|~>)',s))
        s=re.sub(r'<[^>]*>',lambda v:'.' if v.group() in ('<->','<~>') else '',s)
        loc=label+'.'+n
        assert loc not in o
        o[loc]=(label,int(n),tag+group,interval_count,s)
    assert len(o)==80 and sum(v[0]=='f58r' for v in o.values())==41
    return o

def alph(label):
    t=k['EVA'].copy()
    t[7]=label[0];t[16]=label[1:]
    assert len(set(t))==22
    return t

def splitter(t):
    # Longest explicit initial symbol by descending length, matching exact word.
    d={v:i+1 for i,v in enumerate(t)}
    pat=re.compile('|'.join(sorted(d,key=lambda v:(-len(v),v))))
    sign={}
    def out(w):
        if w not in sign:
            fields=pat.findall(w)
            sign[w]=tuple(d[x] for x in fields) if fields and ''.join(fields)==w else ()
        return sign[w]
    return out

def variants(s,split,rev):
    # Form token spans with an independently indexed cut list; rows may contain unknown spans.
    weak=[i for i,x in enumerate(s) if x==',']
    fixed=[i for i,x in enumerate(s) if x=='.']
    n=len(weak);positions=[]
    for mask in range(1<<n):
        cuts=sorted(fixed+[u for bit,u in enumerate(weak[::-1]) if (mask>>bit)&1])
        edges=[-1,*cuts,len(s)]
        g=[split(s[u+1:v].replace(',','')) for u,v in zip(edges,edges[1:])]
        those=[]
        for i,(u,v) in enumerate(zip(g,g[1:])):
            lo,mid,hi=edges[i:i+3]
            if not u or not v:z=None
            else:z=(v[::-1],u[::-1]) if rev else (u,v)
            those.append(((lo+1,mid,hi),z))
        if rev:those.reverse()
        positions.append(those)
    return positions

def union(pages,alpha,rev):
    split=splitter(alpha)
    p,picks=[],{}
    for r,*_,s in pages:
        seen={};opts=[]
        for interval in variants(s,split,rev):
            sel=[]
            for span,words in interval:
                if span not in seen:
                    seen[span]=len(p);p.append((r,span,words))
                else:assert p[seen[span]]==(r,span,words)
                sel.append(seen[span])
            opts.append(sel)
        picks[r]=opts
    return p,picks

def pick(p,picks,mask=False):
    return [j for pp in picks.values()for j in (pp[-1] if mask else pp[0])]

def demand(p,ids):
    return Counter(tuple(map(len,p[j][2])) for j in ids if p[j][2] is not None)

def envelope(p,picks):
    low=Counter();high=Counter()
    for v in picks.values():
        c=[demand(p,ix) for ix in v]
        for m in set().union(*(s.keys()for s in c)):
            vals=[z[m] for z in c];low[m]+=min(vals);high[m]+=max(vals)
    return low,high

def counterpart(cap,dem):
    actual=[win for lengths,n in dem.items()for win in cap[lengths][:n]]
    return len(actual),sum(x for x,_ in actual),sum(x for _,x in actual)

def signature(u):
    # Joint equality class dictionary shared across the two words.
    d={};k=[]
    for w in u:
        k.append(tuple(d.setdefault(c,len(d)) for c in w))
    return tuple(k)

# Render ISO-indexed bags of candidates before viewing any proof result.
def candidate_index(refset):
    idx=defaultdict(set)
    for z in refset:idx[signature(z)].add(tuple(tuple(nums[c] for c in w)for w in z))
    return idx

def materialize(p,idx):
    lines=[f'{len(p)} 22'];local=known=opts=0
    for i,(r,k,pair) in enumerate(p):
        if pair is None:
            lines.append(f'{i} 0 0 0');continue
        known+=1;s=pair[0]+pair[1];domain=sorted(set(s));where=[s.index(k) for k in domain]
        ts=sorted(tuple((x+y)[j] for j in where) for x,y in idx[signature(pair)])
        if ts:local+=1;opts+=len(ts)
        lines.append(' '.join(map(str,[i,1,len(domain),len(ts),*domain])))
        lines.extend(' '.join(map(str,t)) for t in ts)
    return ('\n'.join(lines)+'\n').encode(),(known,local,opts)

def sscore(p,idxs,f,rr):
    return {i for i in idxs if p[i][2] and tuple(''.join(target[f[x-1]-1]for x in t)for t in p[i][2]) in rr}

def sleg(picks,active):
    return sum(max(sum(i in active for i in c)for c in v)for v in picks.values())

def partition(threshold):
    N=math.factorial(22)
    data=threshold['proof_partitions']
    assert len(data)==23 and data[22][1]==1
    below,best=0,0
    for m,n,b,w in data:
        assert n>=b+w and min(n,b,w)>=0
        if m:assert (n-b-w)*m==data[m-1][1]
        else:assert n==b+w
        below+=math.factorial(m)*b;best+=math.factorial(m)*w
    assert below+best==N==threshold['sum'] and best==threshold['n_optimal']
    return N,best

native=[]
allrows={}
for ed in ['ZL','IT','RF']:
    pg=pages('f58',ed);rr=[(name,*v)for name,v in pg.items()]
    allrows[ed]=rr
    stats=Counter(z[2] for z in pg.values())
    c=Counter(z[0] for z in pg.values())
    bits=Counter(z[-1].count(',') for z in pg.values())
    b=sum(i*j for i,j in bits.items())
    breaks=sum(z[-2] for z in pg.values())
    native.append((ed,c['f58r'],c['f58v'],sum(x for y,x in stats.items()if y.endswith('Pc')),b,max(bits),2**b,breaks))
assert [z[-2] for z in native]==[2**62,1,32]
out('native-coverage.tsv','edition f58r_rows f58v_rows Pc_rows commas per_row_max_comma all_parses picture_interruptions',native)
out('input-match.tsv','id observed_sha256 expected_sha256 verified',shas)

side_rows=[];fixed_rows=[];conf=[]
IDX=candidate_index(ref);IDX1=candidate_index(strict)
for name,b in I.items():
    ed,code,di=name.split('-');alpha=alph(code);rev=di=='R'
    p,picks=union(allrows[ed],alpha,rev)
    nparses=math.prod(len(o) for o in picks.values());assert nparses==b['parses']
    z=b['opt_over_union']
    # All 24 independent source builds; same candidate SHA proves identical ordering and payload.
    serialized,stats=materialize(p,IDX)
    assert sha(serialized)==z['input_SHA256'] and len(p)==z['n'] and stats==(z['known'],z['local'],z['rows'])
    W=set(sscore(p,range(len(p)),z['witness'],ref))
    assert len(W)==z['best'] and sleg(picks,W)==b['realized']
    nall,tied=partition(z)
    if name in ('ZL-mi-R','RF-mii-F','ZL-gii-R'):
        (a.out/(name+'.numeric-input')).write_bytes(serialized)
        with (a.out/(name+'.row-parses')).open('w') as f:
            f.write(str(len(picks))+'\n')
            for loc,o in picks.items():
                f.write(str(len(o))+'\n')
                for ix in o:f.write(' '.join(map(str,[len(ix),*ix]))+'\n')
    # All published substitutions including pure label swaps.
    for sr,last,tab in product([0,1],[0,1],['R49','R50']):
        bu=alpha.copy()
        if sr:bu[3],bu[11]=bu[11],bu[3]
        if last:bu[20],bu[21]=bu[21],bu[20]
        pr=[nums[k[tab][bu.index(q)]]for q in alpha]
        assert sleg(picks,sscore(p,range(len(p)),pr,ref))==0
    mn,mx=envelope(p,picks)
    if nparses<=32:
        for c in product(*picks.values()):
            v=demand(p,[e for dx in c for e in dx])
            for kind,pv in pos.items():
                u,actual,w=counterpart(pv,v)
                assert all(x<=t<=y for x,t,y in zip(b['matched_envelope'][kind]['low'],(u,actual,w),b['matched_envelope'][kind]['high']))
    minimum={};true=z['best']
    if name in C:
        zs=C[name];nwin=0;terminalcount=0
        for q in zs['terminals']:
            assert sorted(q['witness'])==list(range(1,23))
            j=sscore(p,range(len(p)),q['witness'],ref)
            assert sorted(j)==q['union_hits'] and len(j)==z['best']
            lawful=sleg(picks,j)
            assert lawful==q['on_legal_parses']
            pref=math.factorial(q['free']);terminalcount+=pref
            if lawful==z['best']:nwin+=pref
        assert tied==terminalcount and nwin==zs['achieve_union']
        true=z['best'] if nwin else b['realized']
        assert true==zs['true_max']
        conf.append((name,len(zs['terminals']),tied,nwin,z['best'],b['realized'],true))
    for text,caps in pos.items():
        lo=counterpart(caps,mn);hi=counterpart(caps,mx)
        assert tuple(b['matched_envelope'][text]['low'])==lo and tuple(b['matched_envelope'][text]['high'])==hi
        assert true <= z['best'] < lo[2] <= lo[1] <= lo[0]
        minimum[text]=lo
        side_rows.append((name,text,nparses,len(p),*stats,z['best'],b['realized'],true,*lo,*hi,lo[2]-true,nall,tied))
    if code!='mi':continue
    for cl,subset in [('S',True),('J',False)]:
        use=pick(p,picks,subset)
        q0=[(p[i][0],nn+1,p[i][2])for r,dx in picks.items()for nn,i in enumerate(dx[-1] if subset else dx[0])]
        id0=ed+'-'+cl+'-'+di
        one=U0[id0];two=U1[id0]
        t0,s0=materialize(q0,IDX);t1,s1=materialize(q0,IDX1)
        assert len(q0)==one['n']==two['n']
        assert sha(t0)==one['input_SHA256'] and sha(t1)==two['input_SHA256']
        for a1 in (one,two):partition(a1)
        for txt,ps in pos.items():
            left=Counter()
            eligible=[]
            for j in range(len(q0)):
                pp=q0[j][2]
                if not pp:continue
                lens=tuple(map(len,pp));left[lens]+=1
                if left[lens]<=len(ps.get(lens,())):eligible.append(j)
            dem=Counter(tuple(map(len,q0[i][2]))for i in eligible)
            n,af,aw=counterpart(ps,dem)
            assert n==len(eligible)==one['subset'][txt]['matching_slots']==U1[id0]['calendars'][txt]['length']['n']
            active0=sscore(q0,eligible,one['witness'],ref);active1=sscore(q0,eligible,two['witness'],strict)
            assert len(active0)==one['best'] and len(active1)==two['best']
            assert (af,aw)==(calOrig['analysis'][id0]['calendars'][txt]['length']['hits'],two['calendars'][txt]['length']['hits'])
            fixed_rows.append((id0,txt,n,len(q0),len(q0)-s0[0],len(active0),af,len(active1),aw))
out('independent-adaptive.tsv','setting positive all_parses union_slots known_union feasible_union candidate_records union_max initial_legal true_max matched_slots_lower true_positives_lower WLC_one_sided_lower matched_slots_upper true_positives_upper WLC_one_sided_upper lower_margin partition_maps union_tie_maps',side_rows)
out('independent-fixed.tsv','setting positive same_slots all_ink_slots undecodable native control native_both_WLC control_both_WLC',fixed_rows)
out('independent-conflicts.tsv','setting certificate_terminals union_tied_maps legal_maps_reaching_union union_max initial_fixed_key true_max',conf)
