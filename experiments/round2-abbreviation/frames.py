"""Test transfer of sparse, verbatim edge formulas, not translation of a single glyph."""
from __future__ import annotations
from prepare import *
from fetch import verify
from dataclasses import replace
from statistics import median,mean
import sys,math,itertools
import numpy as np
OUT=HERE/'frames.json'
@dataclass(frozen=True)
class Pass:
    name:str
    key:str
    groups:tuple
    words:tuple
    lines:tuple
    def trim(self,by=1):
        return replace(self,words=self.words[by:-by],lines=self.lines[by:-by])

def deblock(n):return 'block'+str((int(n)-1)//4)
def deword(s):
    s=s.translate(str.maketrans('ßſ','ss')).lower().replace('ſ','s')
    return re.sub(r'[^a-z]','',ud.normalize('NFKD',s))
def de_sections(D,name,render=None):
    root=ET.parse(D/(name+'.xml'));tm=pages(root);out=[];ctr=Counter()
    head=[list(map(int,re.findall(r'\d+',x.get('range')))) for x in root.iter('title')]
    assert all(x[-1]<y[0] for x,y in zip(head,head[1:]))
    raw={int(tok.get('id')[1:]):tuple((render(a) if render else deword(a.get('ascii'))) for a in tok.findall('tok_anno')) for tok in root.iter('token')}
    ctr['title_tags']=len(head);ctr['final_open_end_excluded']=1
    for a,b in zip(head,head[1:]):
        fp=lambda loc:2*int(loc[0])+int(loc[1]=='v')
        pg=[tm['t'+str(k)][0]for k in range(a[0],b[0]+1)]
        if any(fp(y)-fp(x)>1 for x,y in zip(pg,pg[1:])):
            ctr['cross_gap_excluded']+=1;continue
        groups=tuple(sorted(set(deblock(x[0])for x in pg)))
        ts=[(w,tm['t'+str(k)][0][-1])for k in range(a[-1]+1,b[0]) for w in raw[k] if w]
        if not ts:ctr['empty']+=1;continue
        words,lines=map(tuple,zip(*ts));key=pg[0][0]+pg[0][1]+':t'+str(a[0])
        out.append(Pass(name,key,groups,words,lines))
    ctr['nonempty']=len(out)
    return out,dict(ctr)
def cambridge(D,strip=False):
    t=ET.parse(D/'Cambridge.xml');b=t.find('.//{*}body/{*}div')
    p=None;lex=[];lineno=0;ctr=Counter();table=[];glue=False
    def flatten(node):
        name=node.tag.split('}')[-1]
        if name in ['expunction']:return ''
        if name in ['gap','unclear','supplied']:return ' ? '
        if name=='lb':return '|'
        return (node.text or '')+''.join(flatten(c)+(c.tail or '')for c in node)
    for node in b:
        if node.tag.endswith('pb'):p=node.get('n');continue
        if not node.tag.endswith('ab'):continue
        if 'recto' in p or 'verso' in p:
            table.extend(flatten(node).split('|'));continue
        if not re.fullmatch(r'\d+[rv]',p) or p in ['1r','89v','90r','90v']:continue
        for l in flatten(node).split('|'):
            if not l.strip():continue
            lineno+=1
            raw=re.findall(r'[A-Za-zþÞȝȜ]+|[.?]',l)
            if glue and raw and raw[0] not in ('.','?'):
                lex[-1][0]+=raw.pop(0)
            lex.extend([[x,p,lineno]for x in raw])
            glue=l.rstrip().endswith('-')
    trigger={'For','Forto','To','A','An','Also','Contra','Item','Recepta','Medecyn','Poudre','Oleum'}
    heads=[i for i,(w,p,k) in enumerate(lex)if w in trigger]
    assert lex[heads[0]][0]=='For'
    ctr['triggers']=len(heads);ctr['lines']=lineno;out=[]
    table_raw=re.findall(r'[a-zþȝ]+',(' '.join(table)).lower().replace('- ',''))
    trigrams=set(zip(table_raw,table_raw[1:],table_raw[2:]))
    for i,j in zip(heads,heads[1:]+[len(lex)]):
        ctr['trigger_'+lex[i][0]]+=1
        sample=tuple(w.lower()for w,p,l in lex[i:j] if w not in ('.','?'))[:3]
        if sample in trigrams:ctr['first_3_exactly_in_calendar']+=1
        groups=tuple(sorted(set(deblock(p[:-1]) for w,p,l in lex[i:j])))
        start=i+1
        if strip:
            b=next((k for k in range(start,min(j,start+13)) if lex[k][0]=='.'),None)
            if b is not None:ctr['dropped_to_first_stop']+=1;start=b+1
        ts=[(''if w=='?'else w.lower(),l)for w,p,l in lex[start:j] if w!='.']
        if not ts:ctr['empty']+=1;continue
        words,lines=map(tuple,zip(*ts))
        out.append(Pass('Add9308',lex[i][1]+':'+str(lex[i][2])+':'+str(i),groups,words,lines))
    ctr['nonempty']=len(out)
    return out,dict(ctr)
def eva(s,split=False):
    s=re.sub('<[~-]>','.',s);s=re.sub('<!gap>','.? .',s)
    s=re.sub(r'<[^>]*>','',s)
    s=re.sub(r'\[([^:\]]+):[^\]]*\]',r'\1',s).translate(str.maketrans('','','{}'))
    s=s.replace(',','.' if split else '')
    return tuple(w if re.fullmatch('[a-z]+',w) else '' for w in re.split(r'[.\s]+',s) if w)
def vms(V,split=False):
    info=Counter();groups=getgroups();page=None;active=None;attached=False
    result=defaultdict(list);exceptions=[];star=False
    for row in read_vms(V):
        pg=re.match(r'<(f[0-9]+[rv]\w*)>\s+<! ',row)
        if pg:
            if active:info['open_boundary_excluded']+=1
            page=pg[1];active=None;star=False
            name='Q20' if '$Q=T' in row else ('otherB' if '$L=B' in row else ('otherA' if '$L=A' in row else 'skip'))
            continue
        if row.startswith('#'):
            if re.search(r'\bstar\b',row,re.I):star=True
            continue
        m=re.fullmatch(r'<([^>,.]+)\.([^>]+),.(P.)>\s*(.*)',row)
        if not m:continue
        p,n,typ,s=m.groups()
        if p!=page or name=='skip':star=False;continue
        if name=='Q20':
            info['star_annotations']+=int(star)
            info['paragraph_starts']+=int('<%>' in s)
            info['star_at_start']+=int(star and '<%>' in s)
            info['star_off_start']+=int(star and '<%>' not in s)
        if '<%>' in s:
            if active:info['overlapping_start_excluded']+=1
            active=p+'.'+n;attached=star;inside=0;words=[];lines=[];bad=False
        elif star and active:inside+=1
        star=False
        if not active:continue
        if typ!='P0':bad=True
        ww=eva(s,split);words.extend(ww);lines.extend([p+'.'+n]*len(ww))
        if '<$>' not in s:continue
        obj=Pass(name,active,(groups[page]['bifolium'],),tuple(words),tuple(lines))
        if name=='Q20':
            info['no_annotation_at_start']+=int(not attached);info['extra_annotation_inside']+=int(inside>0);info['non_P0']+=int(bad)
            if not bad:result['Q20_all'].append(obj)
            if not attached or inside or bad:exceptions.append({'id':active,'start_star':attached,'extra_inside':inside,'non_P0':bad})
        if not bad and (name!='Q20' or (attached and not inside)):result[name].append(obj)
        active=None
    info['aligned_single_star']=len(result['Q20'])
    return result,dict(info),exceptions

def assign(data,name):
    split=phases([x for r in data for x in r.groups],name)
    fit=[];test=[];bad=[]
    for r in data:
        labels=set(split[g]for g in r.groups)
        if len(labels)!=1:bad.append(r.key)
        elif 'fit'in labels:fit.append(r)
        else:test.append(r)
    assert not (set(x for r in fit for x in r.groups)&set(x for r in test for x in r.groups))
    return fit,test,dict(groups=split,cross_fold_excluded=len(bad))
NAMES=['word','pair','skip1']
def feats(w,mode,mask=False):
    if mask and w[0] and len(w[0])>=3:w=(w[0][1:],)+w[1:]
    if mode==0:return {x for x in w if x}
    return {a+(' ' if mode==1 else ' * ')+b for a,b in zip(w,w[mode:]) if a and b}
def windows(r,tail,mode,mask=False,line=False):
    w=r.words;n=len(w);p=n-5 if tail else 0
    edge=feats(w[p:p+5],mode,mask)
    intern=range(5,n-9)
    if line:
        if len(set(r.lines[p:p+5]))!=1:return
        intern=[i for i in intern if len(set(r.lines[i:i+5]))==1 and r.lines[i] not in (r.lines[0],r.lines[-1]) and ((r.lines[i]!=r.lines[i-1]) if not tail else (r.lines[i+4]!=r.lines[i+5]))]
    if not intern:return
    counter=Counter(k for i in intern for k in feats(w[i:i+5],mode,mask))
    return edge,counter,len(intern),r.key,r.groups[0],all(w[p:p+5])
def pick(train):
    sup=Counter();expected=Counter()
    for edge,inw,n,*_ in train:
        sup.update(edge)
        for k,t in inw.items():expected[k]+=t/n
    candidates=sorted((k for k,v in sup.items() if v>=2),key=lambda k:(expected[k]-sup[k],-sup[k],k))
    if not candidates:return None
    k=candidates[0];return dict(key=k,train_edge=sup[k],train_interior_exp=expected[k],train_n=len(train),num_candidates=len(candidates))
def poissontail(probs,n):
    dist=np.ones(1)
    for p in probs:dist=np.convolve(dist,[1-p,p])
    return float(min(1,dist[n:].sum()))
def score(test,k):
    rows=[(int(k in e),iw[k],n,key,g)for e,iw,n,key,g,_ in test]
    num=sum(a for a,*_ in rows);exp=sum(b/n for a,b,n,key,g in rows)
    groups=defaultdict(list)
    for a,b,n,key,g in rows:groups[g].append((a,b/n))
    return dict(test_n=len(test),hits=num,expected=exp,
                by_group={g:[len(v),sum(t[0]for t in v),sum(t[1]for t in v)]for g,v in groups.items()},
                hit_keys=[key for a,b,n,key,g in rows if a],p=poissontail([(a+b)/(n+1)for a,b,n,key,g in rows],num))
def peak(test):
    ss=[e for e,iw,n,key,g,ok in test if ok]
    c=Counter(k for e in ss for k in e)
    if not c:return dict(complete=len(ss),peak=None,count=0,rate=0)
    k=min(c,key=lambda k:(-c[k],k))
    return dict(complete=len(ss),peak=k,count=c[k],rate=c[k]/len(ss))
def pass_metrics(rows):
    return dict(sections=len(rows),words=sum(len(r.words)for r in rows),
        unknown=sum(not w for r in rows for w in r.words),
        median_length=median(len(r.words) for r in rows) if rows else None,
        mean_length=mean(len(r.words) for r in rows)if rows else None,
        n15_29=sum(15<=len(r.words)<30 for r in rows),n30_59=sum(30<=len(r.words)<60 for r in rows),n60plus=sum(len(r.words)>=60 for r in rows))
def compare(train,test,minimum=15,maximum=10**7,mask=False,model=None,withlines=True):
    train=[r for r in train if minimum<=len(r.words)<=maximum];test=[r for r in test if minimum<=len(r.words)<=maximum]
    result={'train':pass_metrics(train),'test':pass_metrics(test),'models':{}}
    for tail in (False,True):
        for m,name in enumerate(NAMES):
            key=('end.' if tail else 'start.')+name
            tr=[windows(r,tail,m,mask)for r in train];ts=[windows(r,tail,m,mask)for r in test]
            chosen=pick(tr)if model is None else model['models'][key].get('fit')
            d={'max_observed':peak(ts),'fit':chosen}
            if chosen:
                k=chosen['key'];d['test']=score(ts,k)
                if withlines:
                    inside=[u for r in test if (u:=windows(r,tail,m,mask,line=True))]
                    d['line_control']=score(inside,k)
            result['models'][key]=d
    return result
def holm(pairs):
    seq=sorted(pairs,key=lambda x:x.get('p',1));prev=0
    for i,d in enumerate(seq):
        adj=min(1,max(prev,d.get('p',1)*(len(seq)-i)));prev=adj
        if d:d['holm18']=adj

# Known-domain screening expressions. Exact scope is intentionally narrow.
DN=set('ain eine ainen ein eyn eynen ains zwei zwo zwey zway drei drey dry vier vierd halb halben halbe'.split())
EN=set('one oon two twey tweye tweyne thre þre foure four half halfe'.split())
DU=set('lib lb pfund pfunt phund pfundt lot lott loth quintlin quintli quintlein quint quart uncz unz untz dragma drachma'.split())
EU=set('vnce vnces ounce ounces pound pounde poundes pownd quart quartroun quartrouns pynte pinte potel potelis galoun galouns sponful handful schelleful schellful'.split())
def cues(r):
    eng=r.name=='Add9308';w=r.words;seen=defaultdict(list)
    def mark(label,i,width=1):
        seen[label].append((i,i+width))
    for i,x in enumerate(w):
        if eng and x in ('tak','take'):mark('take',i)
        if not eng and x in ('nym','nim','nem'):mark('take',i)
        if not eng and x in ('item','jtem'):mark('item',i)
        if not eng and x=='recipe':mark('recipe',i)
        if x in (EU if eng else DU):
            mark('unit',i)
            if i and (re.fullmatch(r'[ijvx]+',w[i-1]) or w[i-1] in (EN if eng else DN)):mark('qty_unit',i-1,2)
        if eng and x in ('schal','schalt','schat','shal','shalt') and w[i+1:i+2]==('be',) and i+2<len(w) and w[i+2] in ('hol','hool'):mark('health',i,3)
        if eng and x=='on' and i+1<len(w)and w[i+1]in('warantise','warantyse','warantyze','warantize'):mark('warranty',i,2)
        if eng and w[i:i+2]==('probatum','est'):mark('probatum',i,2)
    return seen
def explicit(rs):
    temp=[(len(r.words),cues(r)) for r in rs];labels=sorted(set(k for n,d in temp for k in d))
    out={'n':len(rs)}
    for label in labels:
        tx=[(n,d[label]) for n,d in temp]
        out[label]=dict(count=sum(len(v)for n,v in tx),present=sum(bool(v)for n,v in tx),
            first5=sum(any(b<=5 for a,b in v)for n,v in tx),first15=sum(any(b<=15 for a,b in v)for n,v in tx),
            last5=sum(any(a>=n-5 for a,b in v)for n,v in tx),
            first_fifth=sum(any(a<n*.2 for a,b in v)for n,v in tx),
            last_fifth=sum(any(a>=n*.8 for a,b in v)for n,v in tx),
            middle_expected_5=sum(sum(any(a>=i and b<=i+5 for a,b in v)for i in range(5,n-9))/(n-14)for n,v in tx))
    out['take_then_qty_unit_within_15']=sum(any(0<c-a<15 for a,b in v['take']for c,d in v['qty_unit'])for n,v in temp)
    return out
def main(D,V):
    verify(D)
    sets,meta,exc=vms(V)
    sets2,_,_=vms(V,True);cts={'Q20':meta}
    for name in ('F120','F292'):sets[name],cts[name]=de_sections(D,name)
    sets['Add9308'],cts['Add9308']=cambridge(D)
    stripped,cts['Add9308_strip']=cambridge(D,True)
    result={'audit':cts,'Q20_exceptions':exc,'primary':{},'sensitivity':{},'readable':{},'splits':{}}
    family=[]
    for name in ['Q20','F120','Add9308','F292','otherB','otherA']:
        fit,test,split=assign(sets[name],name);result['splits'][name]=split
        a=compare(fit,test);result['primary'][name]=a
        if name in ['Q20','F120','Add9308']:family.extend(v.get('test',{})for v in a['models'].values())
        if name in ['F120','F292','Add9308']:
            result['readable'][name]={'all':explicit([r for r in fit+test if len(r.words)>=15]),'heldout':explicit([r for r in test if len(r.words)>=15])}
        if name in ['Q20','F120','Add9308','otherB']:
            sens={'long':compare(fit,test,30,model=a,withlines=False),
                  'medium':compare(fit,test,30,59,model=a,withlines=False),
                  'inner':compare([r.trim()for r in fit],[r.trim()for r in test],withlines=False),
                  'mask':compare(fit,test,mask=True,withlines=False)}
            if name=='Q20':
                for k,ss in [('all_starts',sets['Q20_all']),('split_comma',sets2['Q20'])]:
                    fg,tg,b=assign(ss,name);assert b['groups']==split['groups']
                    sens[k]=compare(fg,tg,model=a,withlines=False)
            if name=='Add9308':
                fg,tg,b=assign(stripped,name);assert b['groups']==split['groups']
                sens['strip']=compare(fg,tg,withlines=False)
                result['readable']['Add9308_strip']={'all':explicit([r for r in fg+tg if len(r.words)>=15]),'heldout':explicit([r for r in tg if len(r.words)>=15])}
            result['sensitivity'][name]=sens
    assert len(family)==18;holm(family);write(OUT,result)
    print('audit',cts)
    for n,r in result['primary'].items():
        print(n,r['train']['sections'],r['test']['sections'],r['test']['median_length'])
        for k,d in r['models'].items():
            fit=d['fit'];t=d.get('test',{});l=d.get('line_control',{});mx=d['max_observed']
            print(k,fit and fit['key'],t.get('hits'),round(t.get('expected',0),2),round(t.get('holm18',1),5),'line',l.get('test_n'),l.get('hits'),round(l.get('expected',0),2),'peak',mx['peak'],mx['count'],mx['complete'])
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else HERE.parent/'ZL3b-n.txt')
