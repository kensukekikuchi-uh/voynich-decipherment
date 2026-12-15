"""Foreign heading -> vernacular heading -> its own text; VMS labels -> own face.
This is a comparison of form and assignment only. See PLAN.md before using.
The raw documents are read from a separate directory, and are not redistributed.
"""
from pathlib import Path
import re,sys,json,itertools,math,hashlib,unicodedata as ud
from collections import Counter,defaultdict
from fractions import Fraction as Q
from statistics import mean,median
HOME=Path(__file__).resolve().parent
BASE=HOME.parent/'round2-abbreviation'
sys.path.insert(0,str(BASE))
from prepare import ET,check,write,getgroups,pages
from fetch import IVTFF,GERMAN
EDITION='ZL3b-n.txt'
def norm(w):
    return re.sub('[^a-z]','',ud.normalize('NFKD',w.lower().replace('ſ','s').replace('ß','ss')))
def near(a,b):
    # Exactly one unit edit, not zero, no transposition.
    if len(a)>len(b):a,b=b,a
    if len(a)==len(b):return sum(x!=y for x,y in zip(a,b))==1
    if len(a)+1!=len(b):return False
    for j,x in enumerate(a):
        if b[j]!=x:return a[j:]==b[j+1:]
    return True
def lemma(z):
    q=z.find('lemmaId')
    return q.get('tag')if q is not None else ''
def german(D):
    r=ET.parse(check(D/'F167.xml',GERMAN['F167.xml']));tm=pages(r)
    tokens={int(t.get('id')[1:]):t for t in r.iter('token')}
    assert list(tokens)==list(range(1,len(tokens)+1))
    starts=[n for n,t in tokens.items() if int(tm[t.get('id')][0][0])<=22 and re.search(r'\*[\{\(]A\*',t.get('trans'))]
    fixed=json.loads(check(HOME/'pairs.json','57bf57888c2741ae4babf058d4e2a0cdc597f4bd4225eb3bc9e805fced834ded').read_text())
    selected=dict(fixed['start_to_gloss']);assert starts==list(selected)
    def field(i):
        for e in tokens[i].findall('tok_anno'):
            x=norm(e.get('ascii'))
            if x:yield x,lemma(e)
    def tag(i):return 't'+str(i)
    docs={};demo={}
    for j,k in zip(starts,starts[1:]):
        label=selected[j]
        if label is None:continue
        assert j<label<j+12
        f=list(field(j));g=list(field(label));assert len(f)==len(g)==1
        a,_=f[0];b,lem=g[0];assert min(len(a),len(b))>=5
        face,side,line=tm[tag(j)][0]
        d=dict(first_foreign=a,foreign_id=tag(j),vernacular=b,vernacular_id=tag(label),lemma=lem,
            page=face+side,starts_on_line=line,start_body_id=tag(j+12),last_id=tag(k-1),
            group='block'+str(1+len(docs)//4),body=defaultdict(list))
        for i in range(j+12,k):
            for x,le in field(i):
                if len(x)>=4:d['body'][x].append((tag(i),le))
        if j==1:demo=d
        else:docs[tag(j)]=d
    assert len(docs)==19
    return docs,demo
def shape(s,collapse=False):
    if not re.fullmatch('[a-z]+',s):return ''
    if collapse:
        for j,k in enumerate(['ckh','cth','cph','cfh','ch','sh']):s=s.replace(k,str(j))
    return s
def strip(s):
    # Remove location comments at the beginning, not damaged readings in the middle.
    s=re.sub(r'^(?:<![0-9]+(?:/(?:high|low))?>)+','',s.strip())
    return s.translate(str.maketrans('','','{}'))
def line_words(s,collapse=False):
    s=re.sub(r'<[%$]>','',strip(s))
    s=re.sub(r'<[^>]*>','.? .',s)
    s=re.sub(r'\[[^]]*\]','?',s)
    return [shape(t,collapse)for t in s.split('.')]
def locs(D,f):
    t={}
    for s in check(D/f,IVTFF[f]).read_text('latin1').splitlines():
        m=re.fullmatch(r'<(f(?:7[5-9]|8[0-4])[rv]\.\d+),.(\w\w)>\s*(.*)',s)
        if not m:continue
        loc,typ,raw=m.groups()
        assert loc not in t
        t[loc]=(typ,raw)
    return t
def vms(D,f,collapse=False):
    groups=getgroups();ref=locs(D,EDITION);other=locs(D,f)
    docs={f'f{k}{s}':dict(group=groups[f'f{k}{s}']['bifolium'],labels={},body=defaultdict(list),covered=Counter())
          for k in range(75,85)for s in 'rv'}
    assert len(docs)==20 and all(len([x for x in docs if docs[x]['group']=='M/'+str(j)])==4 for j in range(1,6))
    notes=Counter();omitted=[]
    for loc,(typ,raw)in ref.items():
        if typ not in ['Ln','Lt','P0','P1']:continue
        page=loc.split('.')[0];doc=docs[page];notes['eligible_id_'+typ]+=1
        if loc not in other:
            notes['missing_'+typ]+=1;omitted.append((loc,'no_locus'));continue
        typ2,src=other[loc]
        if typ2[0]!=typ[0]:
            notes['changed_'+typ]+=1;omitted.append((loc,'type_discrepancy'));continue
        if typ.startswith('L'):
            word=shape(strip(src),collapse)
            if len(word)<5:
                reason='invalid_or_multiple'if not word else 'short'
                notes[reason]+=1;omitted.append((loc,reason));continue
            if word in doc['labels']:
                notes['repeated_on_face']+=1;omitted.append((loc,'repeated_on_face'));continue
            doc['labels'][word]=dict(loc=loc,typ=typ)
        else:
            for j,w in enumerate(line_words(src,collapse)):
                if len(w)>=4:doc['body'][w].append((loc+'@'+str(j+1),''))
        doc['covered'][typ]+=1;notes['kept_'+typ]+=1
    return docs,dict(counts=dict(notes),omitted=omitted)
def source(doc,which):
    if which=='vms':return doc['labels']
    return {doc[which]:dict(loc=doc['foreign_id'if which=='first_foreign'else 'vernacular_id'],typ=which)}
def rows(docs,which,detail=True):
    keys=list(docs);allwords=set(x for d in docs.values()for x in d['body'])
    inventory=defaultdict(set)
    for x in allwords:inventory[len(x)].add(x)
    cache={};records=[]
    for i,(kid,d)in enumerate(docs.items()):
        own=[]
        for x,q in source(d,which).items():
            if x not in cache:
                possible=set.union(*(inventory[k] for k in range(len(x)-1,len(x)+2)))
                cache[x]=sorted(y for y in possible if near(x,y))
            hits={};eq=[];ne=[]
            for j,(donor,r)in enumerate(docs.items()):
                target=r['body']
                same=x in target
                alt=[y for y in cache[x]if y in target]
                if same:eq.append(j)
                if alt:ne.append(j)
                if (same or alt) and detail:
                    def evidence(w):
                        rec=target[w]
                        z=dict(word=w,count=len(rec),first=rec[0][0])
                        if which=='vernacular'and d['lemma']:
                            known=[v for _,v in rec if v];z.update(with_lemma=len(known),same_lemma=known.count(d['lemma']))
                        return z
                    hits[donor]=dict(exact=evidence(x)if same else None,near=[evidence(y)for y in alt])
            own.append(dict(**q,query=x,exact=eq,near=ne,hits=hits))
        records.append(dict(key=kid,block=d['group'],body_types=len(d['body']),body_tokens=sum(map(len,d['body'].values())),queries=own))
    return records
def matrix(records,mode='primary'):
    M=[];counts=Counter();size=len(records)
    for i,r in enumerate(records):
        lines=[Q(0)]*size
        queries=r['queries']
        for q in queries:
            x=q['exact'];y=q['near']
            if mode=='primary':w=[2 if j in x else int(j in y)for j in range(size)]
            if mode=='exact':w=[int(j in x)for j in range(size)]
            if mode=='near':w=[int(j in y)for j in range(size)]
            counts['queries']+=1
            counts['exact_on_target']+=i in x;counts['near_on_target']+=i in y
            counts['near_without_exact']+=i in y and i not in x
            counts['query_length']+=len(q['query'])
            nz=sum(v>0 for v in w);counts['could_match']+=nz>0
            counts['ambiguous']+=nz>1;counts['own_hit']+=w[i]>0
            counts['unique_to_own']+=nz==1 and w[i]>0
            if nz:
                m=sum(w)*len(queries)
                for j,v in enumerate(w):
                    if v:lines[j]+=Q(v,m)
        M.append(lines)
    counts['faces']=size;counts['active_faces']=sum(bool(r['queries'])for r in records)
    return M,dict(counts)
def test(M,records,restrict=False):
    denominator=math.lcm(*(z.denominator for row in M for z in row))
    mat=[[int(v*denominator)for v in row]for row in M]
    strata=defaultdict(list)
    for i,r in enumerate(records):
        if not restrict or r['queries']:strata[r['block']].append(i)
    ways=Counter({0:1});meta={}
    for group,ix in strata.items():
        a=Counter(sum(mat[i][j]for i,j in zip(ix,perm))for perm in itertools.permutations(ix))
        keys=[records[i]['key']for i in ix]
        truth=sum(mat[i][i]for i in ix)
        avg=sum(v*k for k,v in a.items())/(denominator*sum(a.values()))
        meta[group]=dict(faces=keys,observed=truth/denominator,null_mean=avg,values=len(a))
        w=Counter()
        for x,n in ways.items():
            for y,m in a.items():w[x+y]+=n*m
        ways=w
    obs=sum(mat[i][i]for i in range(len(M)))
    N=sum(ways.values());large=sum(v for k,v in ways.items()if k>=obs)
    mean0=sum(v*k for k,v in ways.items())/(denominator*N)
    return dict(observed=obs/denominator,expected=mean0,n=N,ge=large,p_upper=large/N,
        groups_above=sum(d['observed']>d['null_mean']for d in meta.values()),
        group_detail=meta,score_matrix=[[str(v)for v in r]for r in M])
def analyze(records):
    data={'records':records}
    for mode in ['primary','exact','near']:
        M,counts=matrix(records,mode)
        data[mode]=dict(descriptive=counts,test=test(M,records))
        if mode=='primary' and any(not d['queries']for d in records):
            data['labelled_only']=test(M,records,True)
    return data
def calibrate(D):
    docs,demo=german(D)
    ext=analyze(rows(docs,'first_foreign'));native=analyze(rows(docs,'vernacular'))
    a=matrix(ext['records'])[0];b=matrix(native['records'])[0]
    m=[[y-x for x,y in zip(g,h)]for g,h in zip(a,b)]
    gain=test(m,native['records']);gain['local_gains']=sum(x[i]>0 for i,x in enumerate(m))
    ok=gain['p_upper']<=.05 and native['primary']['test']['p_upper']<=.05 and gain['local_gains']>=3
    mark={k:rows({'t1':demo},k)for k in ('first_foreign','vernacular')}
    return dict(context={k:{t:v for t,v in d.items()if t!='body'}for k,d in docs.items()},foreign=ext,vernacular=native,
                withheld_demo=mark,gain=gain,passed=ok)
def plant(D,all_words,truncate):
    docs,_=vms(D,EDITION)
    n=0;total=0
    for k,d in docs.items():
        for word in list(d['labels'])[:None if all_words else 1]:
            new=word[:-1]if truncate else word
            n+=new not in d['body'];total+=1;d['body'][new].append(('injected',''))
    rec=rows(docs,'vms',False);mat,c=matrix(rec)
    return dict(attempts=total,new_types=n,summary=c,test=test(mat,rec))
def run(D):
    scores=calibrate(D);write(HOME/'paired.json',scores)
    def compact(v):return {k:v[k] for k in ['observed','expected','n','p_upper','groups_above']}
    for a in ['foreign','vernacular']:
        x=scores[a]['primary'];print(a,x['descriptive'],compact(x['test']),flush=True)
    print('gain',scores['gain']['local_gains'],compact(scores['gain']),'criterion',scores['passed'],flush=True)
    out={}
    for corpus,col in [(f,False)for f in IVTFF]+[(EDITION,True)]:
        label=corpus if not col else 'grouped'
        docs,counts=vms(D,corpus,col)
        out[label]=res=analyze(rows(docs,'vms'));res['coverage']=counts
        x=res['primary'];print(label,x['descriptive'],compact(x['test']),flush=True)
    write(HOME/'positions.json',out)
    power={}
    for mode in [False,True]:
        for trunc in [False,True]:
            key=('all' if mode else 'first')+('_minus_final'if trunc else '_exact')
            power[key]=result=plant(D,mode,trunc)
            print('planted',key,result['new_types'],compact(result['test']),flush=True)
    write(HOME/'planted.json',power)
if __name__=='__main__':run(Path(sys.argv[1]))
