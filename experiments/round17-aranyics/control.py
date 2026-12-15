"""Known-word calibration, Cambridge Add.9308, kept separate from coding and not a VMS decipherment."""
import xml.etree.ElementTree as ET,sys,json,re,itertools
from pathlib import Path
from collections import Counter
from dataclasses import dataclass,replace
import decode,fetch
# Exact excerpts from our previously fixed round2-abbreviation/frames.py lines 10:20,42:85.
# SHA256 of original 64c752b3f3a728e58c5eafa62acb7c7c6d92b27329388343f691f303e5ea5b0c.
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

def whole(D):
    def flat(n):
        if n.tag.split('}')[-1]=='lb':return '|'
        return (n.text or '')+''.join(flat(c)+(c.tail or '') for c in n)
    positions=[]
    for n in ET.parse(D/'Cambridge.xml').find('.//{*}body/{*}div'):
        if n.tag.endswith('pb'):p=n.get('n')
        if not n.tag.endswith('ab'):continue
        s=flat(n)
        for m in re.finditer(r'\bamen\b',s,re.IGNORECASE):
            post=s[m.end():]
            sign=post.lstrip(' | \n\t')
            mark=sign[:1] if sign[:1] in ('.','+') else 'other'
            line=post.split('|')[0]
            following=re.search('[A-Za-zþÞȜȝ]+',post)
            positions.append(dict(page=p,stop=mark,ends_physical_line=not bool(re.search(r'[A-Za-zþÞȜȝ]+',line)),
                                  next_initial=following.group(0)[:1] if following else None))
    return positions
def control(D):
    fetch.run(D)
    rows,stats=cambridge(D)
    k=[];witness=[];counts=Counter()
    for row in rows:
        seq=[]
        groups=itertools.groupby(zip(row.lines,row.words),lambda x:x[0])
        for li,pairs in groups:
            ws=[w for _,w in pairs]
            seq.append((int(ws[-1]=='amen') if ws[-1] else None,sum(map(len,ws))))
            for j,w in enumerate(ws):
                if w!='amen':continue
                flags={'end_of_passage_segment':j==len(ws)-1,'last_in_passage':li==row.lines[-1] and j==len(ws)-1}
                counts['total']+=1;counts.update(flags)
                witness.append(dict(key=row.key,line=li,**flags))
        k.append((row.key,seq))
    raw=whole(D)
    assert len(raw)==counts['total']==16
    result=dict(parser=stats,per_entry_segments=decode.endpoint(k,False),occurrences=witness,
                occurrence_counts=dict(counts),original=raw,signs=dict(Counter(z['stop'] for z in raw)),
                ends_physical_line=sum(z['ends_physical_line'] for z in raw))
    (fetch.HERE/'control.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print({x:result[x] for x in ('occurrence_counts','signs','ends_physical_line','per_entry_segments')})
    print([x for x in witness if x['last_in_passage']])
if __name__=='__main__':control(Path(sys.argv[1]))
