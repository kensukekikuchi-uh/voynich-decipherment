from pathlib import Path
from collections import defaultdict,Counter
from dataclasses import dataclass
from xml.etree import ElementTree as ET
import re,sys,json,unicodedata as ud
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round2-abbreviation'))
from prepare import getgroups,check
from fetch import GERMAN,IVTFF
@dataclass(frozen=True)
class Seam:
    side:str
    group:str
    key:str
    left:str
    right:str
    how:str
    def context(self):return (self.side,self.group,min(3,len(self.left)))
    @property
    def full(self):return self.left+self.right
def letters(s):
    s=ud.normalize('NFC',s.lower().replace('ſ','s'))
    a=''.join(c for c in s if ud.category(c)[0] in 'LM')
    if not any(c.isalpha() for c in a):return ''
    return a
def de(d,code):
    root=ET.parse(check(d/(code+'.xml'),GERMAN[code+'.xml']))
    heads={};end={};leaves=[]; loc={};cur=None
    for item in root.find('layoutinfo'):
        if item.tag=='page':
            leaf=item.get('no')
            if leaf not in leaves:leaves.append(leaf)
            cur=(leaf,item.get('side',''));col=None
        elif item.tag=='column':col=item.get('id')
        elif item.tag=='line':
            a=item.get('range').split('..')
            loc[item.get('id')]=(cur,col,item.get('name'))
            heads[a[0]]=item.get('id');end[item.get('id')]=a[-1]
    ranks={v:rank//4 for rank,v in enumerate(leaves)}
    assert leaves==sorted(leaves),(code,leaves)
    m={}; W=defaultdict(list); positions={}; stats=Counter()
    lines=list(loc)
    for index,token in enumerate(root.iter('token')):
        expanded=[letters(x.get('utf',''))for x in token.findall('tok_anno')]
        expanded=[x for x in expanded if x]
        raw=token.findall('tok_dipl');trans=token.get('trans','')
        main=len(expanded)==1 and not set('#|').intersection(trans)
        written=[letters(t.get('utf',''))for t in raw]
        valid=main and bool(written) and all(written) and ''.join(written)==expanded[0]
        kind='unknown'
        if valid and len(written)==1 and '=' not in trans:kind='whole'
        elif valid and len(written)==2 and trans.count('=')==1:
            first=raw[0].get('trans','')
            if first.endswith('(=)'):kind='unmarked'
            elif first.endswith('='):kind='marked'
        stats['token_'+kind]+=1
        for i,t in enumerate(raw):
            tid=t.get('id')
            if tid in heads:current=heads[tid]
            positions[current]=tid
            if written[i]:W[current].append((index,kind,written[i],token.get('id')))
    assert positions==end
    dd=defaultdict(dict);donors=defaultdict(list);seams=[]
    stats['leaves']=len(leaves)
    for i,a in enumerate(lines):
        face,col,number=loc[a]; r=ranks[face[0]];stats['all_lines']+=1
        side='train'if r%2==0 else 'test'
        if len(W[a])<3:stats['short_lines']+=1;continue
        key=''.join(face)+'.'+a
        for _,k,s,tok in W[a][1:-1]:
            if k=='whole':
                if side=='train':dd[code].setdefault(s,key+':'+tok)
                else:donors[code,len(s)].append(s)
        if side!='test' or i+1==len(lines):continue
        b=lines[i+1]
        if loc[b][0]!=face or len(W[b])<3:continue
        if loc[b][1]!=col:stats['across_columns_skipped']+=1;continue
        # Do not bridge a gap in line numbers within a face and column.
        line1,line2=number,loc[b][2]
        if not line1.isdecimal()or not line2.isdecimal() or int(line2)!=1+int(line1):
            stats['nonconsecutive_skipped']+=1;continue
        stats['possible']+=1
        il,kl,left,lt=W[a][-1];ir,kr,right,rt=W[b][0]
        if il==ir and kl==kr and kl in ['marked','unmarked']:how=kl
        elif il+1==ir and kl==kr=='whole':how='distinct'
        else:stats['other_or_uncertain']+=1;continue
        if len(left+right)<4:stats['below4_'+how]+=1;continue
        stats['included_'+how]+=1
        seams.append(Seam(code,str(r),key+'+'+b+':'+lt+'+'+rt,left,right,how))
    stats['dictionary_types']=len(dd[code])
    stats['train_leaves']=sum(v%2==0 for v in ranks.values())
    return dd,dict(test=seams),donors,dict(counts=dict(stats),leaf_to_block0=ranks)
def vms(d,name):
    groups=getgroups();dd=defaultdict(dict);v=defaultdict(list);donors=defaultdict(list);stats=Counter();lines=[]
    clear=lambda x:bool(re.fullmatch('[a-z]+',x))
    for row in check(d/name,IVTFF[name]).read_text('latin1').splitlines():
        h=re.match(r'^<(f[0-9]+[rv]\w*)>',row)
        if h:
            page=h[1]
            lang=re.search(r'\$L=([AB])\b',row)
            lang=lang[1] if lang else None
            continue
        hit=re.fullmatch(r'<(f[0-9]+[rv]\w*)\.(\d+),(.)(P0)>\s*(.*)',row)
        if not hit or not lang:continue
        pg,n,ind,_,raw=hit.groups();assert page==pg
        if pg=='f116v':continue
        g=groups[pg];phase=g['phase'];group=g['bifolium']
        if group in {'T/2','T/3','T/4','T/6'}:assert phase=='excluded';phase='Q20'
        if phase not in ['train','test','Q20']:continue
        start='<%>' in raw;stop='<$>' in raw
        # Standard annotations contain explanatory text, not letter alternatives.
        plain=re.sub(r'<![^>]*>','',raw).replace('<%>','').replace('<$>','').strip()
        words=plain.split('.')
        if len([w for w in words if re.search('[a-z]',w)])<3:continue
        key=pg+'.'+n;stats[phase+'_lines']+=1
        for j,w in enumerate(words[1:-1],1):
            if not clear(w): continue
            if phase=='train':dd[lang].setdefault(w,key+':'+str(j+1))
            else:donors[phase,lang,len(w)].append(w)
        if phase!='train':
            lines.append((phase,lang,group,pg,int(n),start,stop,ind,words[0],words[-1]))
    for a,b in zip(lines,lines[1:]):
        phase,lang,group,page,n,start,stop,_,_,end=a
        if a[:4]!=b[:4]or b[4]!=n+1 or b[7]!='+'or b[5]or stop:continue
        stats[phase+'_seams']+=1
        first=b[8]
        if not clear(end)or not clear(first):
            stats[phase+'_uncertain_or_empty']+=1;continue
        key=page+'.'+str(n)+'+'+str(n+1)
        how=['m']if end.endswith('m')else['none']
        if end.endswith('am'):how.append('am')
        for mode in how:
            left=end if mode=='none'else end[:-len(mode)]
            if not left or len(left+first)<4:
                stats[phase+'_too_short_'+mode]+=1;continue
            stats[phase+'_included_'+mode]+=1
            v[phase].append(Seam(lang,group,key,left,first,mode))
    stats.update({'dictionary_types_'+k:len(d)for k,d in dd.items()})
    return dd,v,donors,dict(counts=dict(stats))
if __name__=='__main__':
    d=Path(sys.argv[1])
    for name in ['ZL3b-n.txt','IT2a-n.txt',*GERMAN.keys()]:
        db,ss,donor,stats=(de(d,name[:-4])if name.endswith('.xml')else vms(d,name))
        print(name,stats['counts'],flush=True)
