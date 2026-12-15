"""Exact contextual alternations for one initial. No automated reading or semantic interpretation."""
from pathlib import Path
import json,sys,re
from collections import defaultdict,Counter
import xml.etree.ElementTree as ET
HERE=Path(__file__).resolve().parent
libs=HERE.parent/'round2-abbreviation'
sys.path.insert(0,str(libs))
from frames import vms,assign
from prepare import phases,check,write
from fetch import IVTFF,CORPORA
def text(x):
    # Only lower-case EVA letters allowed. Ambiguous or interrupted strings are not joined.
    x=re.sub(r'<[%$]>','',x.strip())
    x=re.sub(r'<[^>]*>','.? .',x).translate(str.maketrans('','','{}'))
    x=re.sub(r'\[[^]]*\]','?',x)
    return tuple(w if re.fullmatch(r'[a-z]+',w)else '' for w in re.split(r'\.',x))
def load(D,f):
    d={}
    for s in check(D/f,IVTFF[f]).read_text('latin1').splitlines():
        m=re.fullmatch(r'<([^>,]+),.P0>\s*(.+)',s)
        if m:
            assert m[1]not in d
            d[m[1]]=text(m[2])
    return d
def pairs(row):
    # Keep only consecutive words, excluding all line-initial occurrences.
    for i in range(1,len(row)-1):
        if row[i]and row[i+1]:yield i,row[i],row[i+1]
def library(pool):
    d=defaultdict(list);n=0
    for loc,(gp,row)in pool.items():
        for i,x,y in pairs(row):
            for initial,rest in [('',x),(x[0],x[1:])]:
                if rest:d[(rest,y)].append((initial,loc,i+1,gp))
            n+=1
    return d,n
def lookup(index,key,group):
    return sorted((c,z,j)for c,z,j,g in index.get(key,())if g!=group)
def resolve(index,loc,g,key,donor_for_mock=None,show_context=True):
    hits=lookup(index,key,g)
    typ=sorted(set(a[0]for a in hits))
    # Duplicate injection unit test: inverted index must recover deletion and substitution where planted.
    injected,_=library({'duplicate':('fake',('unused',*key))})
    assert lookup(injected,key,g)==[('','duplicate',2)]
    changed,_=library({'replacement':('fake',('unused','x'+key[0],key[1]))})
    assert lookup(changed,key,g)==[('x','replacement',2)]
    out={'id':loc,'group':g,'lengths':[len(w)for w in key],'hits':hits,'vote':typ[0]if len(typ)==1 else None}
    if hits and show_context:out['context']=list(key)
    if donor_for_mock:out.update(source=donor_for_mock)
    return out
def collect(rows,library,loc,target,vals,grp):
    if len(target)<2 or len(target[0])<2 or not target[1]:return
    key=target[0][1:],target[1]
    record=resolve(library,loc,grp,key)
    near=[(abs(len(a)+len(b)-sum(map(len,key))),abs(len(a)-len(key[0])),il,i,ln,a,b)
          for il,ln in enumerate(rows)for i,a,b in pairs(vals.get(ln,()))]
    if near:
        _,_,_,j,ln,a,b=min(near)
        record['control']=resolve(library,loc,grp,(a,b),(ln,j+1))
    return record
def stats(rows,choice=None):
    votes=Counter(r['vote'] for r in rows if r['vote']is not None)
    winners=sorted(k for k,v in votes.items()if v==max(votes.values()))
    supporting=[r for r in rows if choice is not None and r['vote']==choice]
    v=dict(n=len(rows),voted=sum(votes.values()),ambiguous=sum(bool(r['hits'])and r['vote']is None for r in rows),
           votes=dict(votes),winners=winners,any_match=sum(bool(r['hits'])for r in rows),
           any_delete=sum(any(c==''for c,l,j in r['hits'])for r in rows),choice=choice,success=len(supporting),
           distinct_support=len(set(tuple(x['context'])for x in supporting if 'context'in x)),
           supporting_groups=sorted(set(x['group']for x in supporting)))
    return v
def chart(rows,selector=True):
    out={};base=stats(rows['fit']);choice=(base['winners']or[None])[0]if selector else ''
    for subset,rs in rows.items():
        out[subset]=dict(observed=stats(rs,choice))
        if selector:out[subset]['known_delete_control']=stats([r['control']for r in rs if 'control'in r],'')
        out[subset]['records']=rs
    return out
def voy(D,f,base):
    vals=load(D,f);pool={};seq={};counts={}
    for folder,key in [('Q20_all','Q20'),('otherB','otherB')]:
        fit,test,meta=assign(base[folder],key)
        for r in fit:
            for loc in dict.fromkeys(r.lines):
                if loc not in vals:continue
                assert loc not in pool
                pool[loc]=(r.groups[0],vals[loc])
        for fold,rs in [('fit',fit),('test',test)]:
            selected=[r for r in rs if (folder!='Q20_all'or r.key in {a.key for a in base['Q20']})and len(r.words)>=15]
            name=fold if key=='Q20'else 'otherB_'+fold
            seq[name]=selected;counts[name]=len(selected)
    donors,n=library(pool)
    out=dict(counts=counts,donor_lines=len(pool),donor_pairs=n)
    for head in ('p','t'):
        rs={}
        for name in ('fit','test','otherB_test'):
            cases=[]
            for r in seq[name]:
                row=vals.get(r.key,())
                if not row or not row[0].startswith(head):continue
                if name!='fit':
                    assert r.key not in pool and all(r.groups[0]!=g for g,w in pool.values())
                e=collect(list(dict.fromkeys(r.lines)),donors,r.key,row,vals,r.groups[0])
                if e:cases.append(e)
            rs[name]=cases
        out[head]=chart(rs)
    return out
def exercise(D,name):
    f='PPEA-'+name+'-text.xml';root=ET.parse(check(D/f,CORPORA[f][1]))
    def render(e):
        if e.tag in ('note','del','corr','reg','ref','supplied','rdg'):return ''
        if e.tag=='space':return ' '
        return (e.text or '')+''.join(render(x)+(x.tail or '')for x in e)
    p=None;all_lines=[];marked=set()
    for x in root.iter():
        if x.tag=='milestone'and x.get('unit')=='fol.':p=re.sub(r'[rv]$','',x.get('n'))
        if not p or x.tag!='l':continue
        s=render(x).lstrip()
        sign=s.startswith('¶') and any((t.text or '').strip()=='¶' for t in x.iter('hi'))
        words=tuple(re.findall(r'[a-zþȝð]+|&',s.lower()))
        loc=x.get('id') or name+'_'+str(len(all_lines))
        if sign and words:marked.add(p)
        all_lines.append((p,loc,words,sign))
    phase=phases(marked,'PPEA-'+name+'-text')
    pool={loc:(p,w)for p,loc,w,sign in all_lines if phase.get(p)=='fit'}
    lib,n=library(pool)
    marked_rows={'fit':[],'test':[]}
    for p,loc,w,sign in all_lines:
        if sign and len(w)>=2:
            marked_rows[phase[p]].append(resolve(lib,loc,p,w[:2],show_context=False))
    # Store no text of outside editions. A known deletion is scored, not a model-selected interpretation.
    out=chart(marked_rows,False)
    for meta in out.values():
        del meta['observed']['distinct_support']
        for r in meta['records']:r['hits']=sorted(set(c for c,loc,j in r['hits']))
    out['donor_pairs']=n
    return out
def main(D):
    V=check(D/'ZL3b-n.txt',IVTFF['ZL3b-n.txt']);base,_,_=vms(V)
    out={}
    for f in IVTFF:
        obj=voy(D,f,base)
        out[f]=obj;print(f,obj['donor_pairs'],obj['counts'])
        for h in ('p','t'):
            for k,c in obj[h].items():
                x=c['observed'];b=c['known_delete_control']
                print(h,k,x['n'],x['votes'],x['ambiguous'],'control',b['success'],b['n'],'any deletion',b['any_delete'])
    for corpus in ['F','L']:
        obj=exercise(D,corpus);out[corpus]=obj;print(corpus,obj['donor_pairs'],obj['test']['observed'])
    write(HERE/'results.json',out)
if __name__=='__main__':main(Path(sys.argv[1]))
