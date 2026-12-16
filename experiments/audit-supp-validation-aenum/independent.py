"""R68 follow-on. From declared raw inputs, no import of audit.py and no re-use of its results."""
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import re
import sys
from unicodedata import normalize, combining

data,zod,orig=map(Path,sys.argv[1:4])
manifest=json.loads((orig/'sources.json').read_bytes())

def read(k):
    path=(zod if k in {'130.jpg','f72v3.json'} else data)/k
    b=path.read_bytes()
    assert hashlib.sha256(b).hexdigest()==manifest[k]['sha256'],k
    return b

def variants(c):
    p=re.split(r'(?:[.]|<->)', c)
    yield 'strong',[j for j in p if j]
    yield 'split',[u for j in p for u in j.split(',') if u]
    yield 'joined',[j.replace(',','') for j in p if j.replace(',','')]

def tap(k,h):
    b=read(k)
    if h:b=gzip.decompress(b)
    for row in b.decode('latin1').splitlines():
        tag,close,w=row.partition('>')
        if not(close and tag.startswith('<')):continue
        if h:
            if not tag.endswith(';H'):continue
            pos=tag[1:-2]
            rr=pos.split('.')
            if len(rr)<3:continue
            sec=rr[1]
            w=w.partition('%')[0].strip().rstrip('-=').replace('!','')
            w=re.sub(r'-?\{[^}]*\}', '.',w)
        else:
            pos,sep,loc=tag[1:].partition(',')
            if not sep:continue
            sec=loc[1:]
            if not re.search(r'\.\d+$',pos):continue
            w=re.sub(r'<![^>]*>|<[%$]>|<@H=[^>]*>','',w).strip()
        yield pos,sec,w

def frame(d):
    h=hashlib.sha256
    def project(r):
        return re.sub(r'sh|s',lambda m:{'sh':'ese','s':'z'}[m[0]],r.replace('ch','ee'))
    def dg(r):
        return h(r.encode()).hexdigest()
    def f(words):
        return dg(''.join(words))
    ans={}
    art=json.loads((orig/'article.json').read_bytes())
    for face,positions in d.items():
        raw=[w for p in positions for w in p]
        encoded=[project(w) for w in raw]
        x=2 if face=='f83r' else 6
        em=list(encoded)
        if len(em)>x and em[x].startswith('o'):
            em[x]='@'+em[x][1:]
        want=art[face]['anchor_sha']
        ans[face]={'block_lengths':list(map(len,positions)),
                   'lol_in_block':[(j+1,i+1) for j,p in enumerate(positions) for i,v in enumerate(p) if v=='lol'],
                   'whole_stream_equal':f(encoded)==art[face]['anchor_joined_at_to_o'],
                   'mismatch_after_three_local_recodings':[i+1 for i in range(max(len(em),len(want))) if i>=len(em) or i>=len(want) or dg(em[i])!=want[i]]}
    return ans

MODE=('strong','split','joined')
FOCI=('lol','lain')
def trans(k):
    h=k.endswith('.gz')
    rec=list(tap(k,h))
    outputs={}
    for mode in MODE:
        cls={x:Counter() for x in FOCI}
        hits={x:[] for x in FOCI}
        selected=[]
        labels_rows=labels_tokens=ntext_rows=ntext_tokens=0
        for loc,c,w in rec:
            ls=dict(variants(w))[mode]
            if c.startswith('L'):
                labels_rows+=bool(ls)
                labels_tokens+=len(ls)
            if c==('P' if h else 'P0'):
                ntext_rows+=bool(ls)
                ntext_tokens+=len(ls)
                selected.append((loc,ls))
            for i,v in enumerate(ls):
                if v in hits:
                    hits[v].append([loc,c,i+1,ls[i-1] if i else None,ls[i+1] if i+1<len(ls) else None])
                    cls[v][c]+=1
        bothloc=sorted({x[0] for x in hits['lol']} & {x[0] for x in hits['lain']})
        bothpanels=sorted({x[0].split('.')[0] for x in hits['lol']} & {x[0].split('.')[0] for x in hits['lain']})
        n=edge=start=end=0
        count={}
        for key,gate in {'all':lambda v:True,'3':lambda v:re.fullmatch('[a-z]{3}',v)}.items():
            e=ep=Fraction(0)
            on=op=0
            for loc,ls in selected:
                nloc=ls.count('lol')
                if nloc==0:continue
                ix=[p for p,a in enumerate(ls) if gate(a)]
                opposite=[p for p in ix if ls[p]!='lol']
                last=len(ls)-1
                edges={0,last}
                e+=nloc*Fraction(len(set(ix)&edges),len(ix))
                if opposite:
                    ep+=nloc*Fraction(len(set(opposite)&edges),len(opposite))
                    on+=1
                    op+=sum(ls[p]=='lol' for p in edges)
            count[key]=[float(e),on,op,float(ep)]
        for loc,ls in selected:
            if 'lol' not in ls:continue
            n+=ls.count('lol')
            edge+=sum(ls[i]=='lol' for i in {0,len(ls)-1})
            start+=ls[0]=='lol'
            end+=ls[-1]=='lol'
        outputs[mode]={'stats':{w:dict(sorted(x.items())) for w,x in cls.items()},
                       'labels_rows_tokens':[labels_rows,labels_tokens],
                       'P0_or_H_P_rows_tokens':[ntext_rows,ntext_tokens],
                       'labelhits':{w:[a for a in hits[w] if a[1].startswith('L')] for w in FOCI},
                       'P_lain':hits['lain'],'same_rows':bothloc,'same_faces':bothpanels,
                       'shared_left_neighbor':sorted(({x[3] for x in hits['lol']}&{x[3] for x in hits['lain']})-{None}),
                       'okes':{w:[a for a in hits[w] if a[3]=='okeey']for w in FOCI},
                       'lol_edge_start_end_n':[edge,start,end,n],'edge_controls':count}
    index={loc:dict(variants(w))['strong'] for loc,c,w in rec}
    ps=['f83r.W.1','f83r.W.2','f83r.X.32','f83r.X.33','f83r.X.34','f83r.Y.6','f83r.Y.7'] if h else [f'f83r.{i}'for i in range(45,52)]
    return {'readings':outputs,'anchors':frame({'f83r':[index[p] for p in ps],'f37r':[index['f37r.P.9'if h else'f37r.9']]}),
            'f83r_classes':[next(c for r,c,w in rec if r==p) for p in ps],
            'f37r_target_side':index['f37r.P.9'if h else'f37r.9'][-3:],
            'line_records':len(rec)}

def normalized(w):
    w=''.join(c for c in normalize('NFD',w.lower()) if not combining(c))
    return w.replace('h','').replace('j','i')

def accepts(txt,mode):
    # Finite-state recognizer for the same envelope; no source regex used.
    s=normalized(txt)
    vset=set('aeio')
    m=['m','n','gn','mn']
    if mode!=2:m+=['mm','nn']
    terminal=not not mode
    out=set()
    for i in range(len(s)):
        if set(s[:i])-vset:break
        if terminal and i and s[i-1]=='a':continue
        for g in m:
            if not s.startswith(g,i):continue
            z=s[i+len(g):]
            if terminal:
                for suffix,slot in [('um','lol'),('o','lain')]:
                    if z.endswith(suffix) and not set(z[:-len(suffix)])-vset:out.add(slot)
                continue
            for j in range(len(z)):
                if set(z[:j])-vset:break
                if z[j]=='o' and not set(z[j+1:])-vset:out.add('lain')
                if z[j] not in 'uvbyo':continue
                rest=z[j+1:]
                for n in range(len(rest)):
                    if set(rest[:n])-vset:break
                    if any(rest.startswith(t,n) and not set(rest[n+len(t):])-vset for t in m):out.add('lol')
    return out

STEM='aenum aeno ahenum aheno meum meo annum anno novem aegrellam'.split()
def lex(k,inf):
    forms={}
    rowinfo={}
    selected={}
    for i,l in enumerate(read(k).decode('latin1').splitlines(),1):
        tags=l[76:100].split()
        if not tags or tags[0] not in {'N','ADJ','V'}:continue
        ss=[l[j:j+19].strip().lower() for j in (0,19,38,57)]
        p,a,b,g=tags[:4]
        gi='X' if p=='V' else g
        t=(p,a,b,gi)
        if t not in forms:forms[t]=[]
        forms[t].append((i,ss))
        rowinfo[i]=(t,ss)
        if ss[1]=='aegr':selected[i]=(p,a,b,g)
    pars={};hits=[{x: {} for x in FOCI} for i in range(3)];targets={s:[] for s in STEM}
    for i,l in enumerate(read(inf).decode('latin1').splitlines(),1):
        fields=l.partition('--')[0].split()
        p=fields[0] if fields else ''
        if p not in {'N','ADJ','V'}:continue
        cut={'N':6,'ADJ':7,'V':8}[p]
        k1,n=map(int,fields[cut:cut+2])
        suffix=fields[cut+2].lower() if n else ''
        if len(suffix)!=n:
            assert (i,p,fields[1],fields[2],suffix)==(242,'N','2','7','yos')
            continue
        if k1 not in (1,2,3,4):continue
        for t,rows in forms.items():
            p0,a,b,g=t
            if p0!=p or fields[1] not in (a,'0') or fields[2] not in (b,'0'):continue
            if p=='N' and fields[5] not in (g,'X') and (fields[5]!='C' or g=='N'):continue
            if p=='ADJ' and g!='X' and fields[6] not in (g,'X'):continue
            for row,ss in rows:
                stem=ss[k1-1]
                if stem in ('','-','zzz'):continue
                w=stem+suffix
                if w in targets:
                    targets[w].append([row,i,fields[3:cut]])
                if p in ('N','ADJ') and k1 in (1,2) and fields[5] in ('N','X') and fields[3] in ('NOM','GEN','DAT','ACC','ABL','VOC'):
                    item=next((f'{s}/{k0}'for s,k0 in [('aen','N'),('aen','ADJ'),('me','ADJ')]if t in {(k0,'2','2','N'),(k0,'1','1','POS')} and ss[:2]==[s,s]), None)
                    if item:
                        pars.setdefault(tuple(fields[3:5]),{}).setdefault(item,set()).add(suffix)
                if not re.fullmatch('[aeghiijomouvbyn]+',w) or ('m'not in w and 'n'not in w):continue
                for mode in range(3):
                    for slot in accepts(w,mode):
                        hits[mode][slot].setdefault(row,set()).add(w)
    families=[]
    for h in hits:
        pairs=sorted(set(h['lol']) & set(h['lain']))
        distinct={(' '.join(sorted(h['lol'][x])), ' '.join(sorted(h['lain'][x]))) for x in pairs}
        families.append({'both_rows':len(pairs),'distinct_output_sets':len(distinct),
                         'pair_rows':{i:[sorted(h['lol'][i]),sorted(h['lain'][i])]for i in pairs},
                         'row_counts':{k0:len(d)for k0,d in h.items()},
                         'spellings':{k0:len(set().union(*d.values())) for k0,d in h.items()}})
    return {'lemma_lines':len(rowinfo),'candidate_policy':families,
            'same_neuter_ending':{' '.join(key):sorted(set.intersection(*d.values())) for key,d in sorted(pars.items()) if len(d)==3},
            'direct_target_pointers':{s:sorted((l, n, q) for l,n,q in d) for s,d in targets.items()},
            'ell_root_aegr_stem_key_2':selected}

out={}
for k,v in manifest.items():
    if v.get('sha256'):read(k)
    if v['kind'] in ('ivtff','Stolfi'):out[k]=trans(k)
a=json.loads(read('f72v3.json'))
box={}
for row in a['words'][23:27]:
    x1,y1,x2,y2=row[2]
    box[row[0]]=round(math.degrees(math.atan2(y1+y2-2*1758,x1+x2-2*2293)),2)
out['ring_positions']=box
out['WW']={k:lex(k,i) for k,i in [('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),('m38whitaker.txt','m38inflect.txt')]}
path=data/'m68ovU.htm'
rows=read(path.name).decode('latin1').splitlines()
num={}
for loc in ['1.118','2.287','7.274','7.279','7.282','7.771','7.801','7.847']:
    w,=[r for r in rows if f'id="lat{loc}"' in r]
    z=re.sub('<[^>]+>','',w).strip()
    num[loc]=[hashlib.sha256(z.encode()).hexdigest(),[u for u in re.findall('[a-z]+',z.lower()) if u in STEM]]
out['uva_edition']=num
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
