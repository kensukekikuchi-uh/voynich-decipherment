"""PF-following-e and fixed-context expansion; Python stdlib only, no retrieval."""
from collections import Counter, defaultdict, namedtuple
from hashlib import sha256
from itertools import chain
from math import log2
from pathlib import Path
import json, re, sys
PATH=Path
HASH={
'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'RF':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
'VT':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'}
COMMON=re.compile(r'^<(f[^.,>]+)\.([\w-]+),.([^>]+)>\s*(.*)$')
HEAD=re.compile(r'^<(f[^.,>]+)>\s*(.*)$')
MARKERS=re.compile(r'<(?:![^>]*|[$%]|@[^>]*)>')
BASE=re.compile('[a-z]+')
ATOMS=re.compile('c[pkft]h|ch|sh|[a-z]')
TALL=set('pfkt')
BENCH={'c'+x+'h' for x in TALL}
SELECT=TALL|BENCH
MODELS={'direct_e':{'p':'ke','f':'te'}, 'reverse_e':{'p':'te','f':'ke'},
        'direct_plain':{'p':'k','f':'t'}, 'reverse_plain':{'p':'t','f':'k'},
        'pooled_e':{'p':'ke/te','f':'ke/te'}, 'agnostic_plain':{'p':'k/t','f':'k/t'}}
ALLOWED=sorted(set('abcdefghijklmnopqrstuvwxyz')|BENCH|{'ch','sh','$'})
layout_hand={}
WORD=namedtuple('Word','page loc kind pos raw j sect q lang hand atoms')
ANCHORS={
    'f1r opening':('f1r','1',1,'fachys'),
    'f116r opening':('f116r','1',1,'kchdpy'),
    'f75v qopdy':('f75v','',0,'qopdy'),
    'f71v opalar':('f71v','',0,'opalar'),
    'f72r okealar':('f72r','',0,'okealar')}
def read(p,key):
    buf=Path(p).read_bytes()
    h=sha256(buf).hexdigest()
    if h!=HASH[key]: raise ValueError((key,h))
    return buf.decode('utf-8',errors='replace').splitlines()

def metadata(zl):
    meta={}
    for t in zl:
        h=HEAD.match(t)
        if not h: continue
        tag=dict(re.findall(r'\$([IQLH])=([^\s<>]+)',h[2]))
        q=tag.get('Q','?')
        q=ord(q)-64 if re.fullmatch('[A-Z]',q) else 0
        meta[h[1]]=tag.get('I','?'),q,tag.get('L','?'),tag.get('H','?')
    return meta

def segments(body, mode):
    t=MARKERS.sub('',body).strip()
    t=t.replace('<->','.').replace('<~>','.')
    if mode!='strict':
        t=re.sub(r'\[([^:\]]*)(?:\:[^\]]*)?\]',r'\1',t)
        t=re.sub(r'\{([a-z]+)\}',r'\1',t)
    if mode=='comma_split': t=t.replace(',','.')
    return t.split('.')

def parse(lines,meta,mode,layout=None):
    result=[]; S=Counter()
    for t in lines:
        m=COMMON.match(t)
        if not m:continue
        f,n,kind,raw=m.groups()
        sect,q,lang,hand=meta.get(f,('?',0,'?','?'))
        start=('<%>' in raw) if layout is None else layout.get((f,n))
        if hand in ('@','?') and f=='f115r':
            hand=layout_hand.get((f,n),'?')
        pieces=segments(raw,mode)
        for j,w in enumerate(pieces,1):
            S['raw_slots']+=1
            if not BASE.fullmatch(w):
                S['noncomplete_slots']+=1
                continue
            pos=('initial' if j==1 else 'top_other') if start else (
                'regular_first' if j==1 else 'regular_other')
            if start is None: pos='unknown_first' if j==1 else 'unknown_other'
            if kind!='P0' and not start: pos='unspecified'
            a=tuple(ATOMS.findall(w))
            assert ''.join(a)==w
            result.append(WORD(f,n,kind,pos,w,j,sect,q,lang,hand,a))
    S['clean_tokens']=len(result)
    return result,dict(S)

def ctx(w,j,way='atoms'):
    units=w.atoms if way=='atoms' else tuple(w.raw)
    return units[j-1] if j else '#', units[j+1] if j+1<len(units) else '$'

def counts(words):
    count=defaultdict(Counter)
    for w in words:
        for tag, units in [('glyph',w.atoms),('literal',tuple(w.raw))]:
            for i,x in enumerate(units):
                if x not in SELECT:continue
                _,y=ctx(w,i,'atoms' if tag=='glyph' else 'letters')
                for scope in (('all','P0','P') if w.kind=='P0' else
                              ('all','P_not_P0','P') if w.kind.startswith('P') else ('all','non-P')):
                    for stratum in ('all','hand'+w.hand,'pos:'+w.pos,'quire:'+str(w.q)):
                        count[tag,scope,stratum,x][y]+=1
    return [
        {'unit':a,'scope':b,'stratum':c,'glyph':d,'n':sum(z.values()),
         'n_next':sum(z.values())-z['$'],'no_next':z['$'],'e':z['e'],'next':dict(z)}
        for (a,b,c,d),z in sorted(count.items())]

def external_label_hits(words,f,n,slot,w):
    return [(p.page,p.loc,p.kind,p.j,p.raw,p.q) for p in words
            if p.page.startswith(f) and (not n or p.loc==n) and
            (not slot or p.j==slot) and p.raw==w]

def anchors(words):
    return {name:external_label_hits(words,*a) for name,a in ANCHORS.items()}

def corpus_pf(words):
    ret=[]
    for w in words:
        for i,c in enumerate(w.atoms):
            if c not in 'pf':continue
            bef,aft=ctx(w,i)
            if aft=='e':
                ret.append([w.page,w.loc,w.kind,w.j,w.raw,i,bef,w.q,w.hand,w.pos])
    return ret

def rare_boundary_candidates(lines,strict,split):
    # Suspected space adjacency is contextual bookkeeping, not a p+e bigram.
    out=[]; fset=set((w.page,w.loc) for w in strict)
    for t in lines:
        mk=COMMON.match(t)
        if not mk or (mk[1],mk[2]) not in fset: continue
        w=MARKERS.sub('',mk[4])
        if any(y in w for y in ('p.e','f.e','p,e','f,e','p<->e','f<->e','p<~>e','f<~>e')):
            out.append([mk[1],mk[2],
                      sorted(set(re.findall(r'(?:p|f)(?:\.|,|<[-~]>)e',w)))])
    return out

def source_train(seq,mask):
    # Direct counts of next-atom by base shape, independent of any expansion.
    total=defaultdict(Counter)
    detailed=defaultdict(Counter)
    for w in seq:
        for i,s in enumerate(w.atoms):
            if s not in 'kt':continue
            old,nxt=ctx(w,i)
            k=s
            if nxt not in mask:
                for tag in (k,'k/t'):
                    total[tag][nxt]+=1
                    detailed[tag,w.lang,w.pos,old][nxt]+=1
            if nxt=='e':
                nxt=w.atoms[i+2] if i+2<len(w.atoms) else '$'
                if nxt not in mask:
                    for tag in (s+'e','ke/te'):
                        total[tag][nxt]+=1
                        detailed[tag,w.lang,w.pos,old][nxt]+=1
    return total,detailed

def probability(x,tag,w,prev,mask,trn):
    g,d=trn
    allowed=set(ALLOWED)-mask
    n=sum(g[tag].values())
    prior=(g[tag][x]+.5)/(n+.5*len(allowed))
    cc=d[tag,w.lang,w.pos,prev]
    return (cc[x]+10.*prior)/(sum(cc.values())+10.)

def tx_expansions(words):
    target=defaultdict(list); training=defaultdict(list)
    for w in words:
        if w.kind!='P0' or not w.q:continue
        training[w.q].append(w)
        ii=[i for i,x in enumerate(w.atoms) if x in SELECT]
        if len(ii)==1 and w.atoms[ii[0]] in ('p','f'):
            target[w.q].append((w,ii[0]))
    attest=defaultdict(lambda:defaultdict(set))
    for q,z in training.items():
        for w in z: attest[w.raw][q].add(w.page)
    output={}
    for q,z in sorted(target.items()):
        atr=[w for s,line in training.items() if s!=q for w in line]
        qres={}
        for mask in (set(),set('ed')):
            train=source_train(atr,mask)
            obs=Counter(); token_n=Counter(); typ=defaultdict(set); typhit=defaultdict(set); matches=defaultdict(list)
            for w,i in z:
                p=w.atoms[i]; bef,aft=ctx(w,i)
                if aft in mask:continue
                for name,ex in MODELS.items():
                    tag=ex[p]
                    score=probability(aft,tag,w,bef,mask,train)
                    obs[name]+=-log2(score)
                    token_n[name]+=1
                    typ[name].add(w.raw)
                    if '/' in tag:continue
                    full=''.join(w.atoms[:i]+(tag,)+w.atoms[i+1:])
                    others=sorted({j for qq in attest.get(full,{}) if qq!=q for j in attest[full][qq]})
                    if others:
                        typhit[name].add(w.raw)
                        matches[name].append([w.page,w.loc,w.j,w.raw,full,others[:4]])
            qres['full' if not mask else 'exclude_e_d']={
                name:{'n_target':token_n[name], 'types':len(typ[name]),
                      'attested_tokens':len(matches[name]) if '/' not in ex['p'] else None,
                      'attested_source_types':len(typhit[name]) if '/' not in ex['p'] else None,
                      'negative_log2_total':obs[name],
                      'bits_per_target':obs[name]/token_n[name] if token_n[name] else None,
                      'examples':matches[name][:4]}
                for name,ex in MODELS.items()}
        output[q]=qres
    return output

def test():
    m={'f1r':('H',1,'A','1')}
    r=['<f1r.1,@P0> <%>cfe.cfhe.fe.pe.p.e.p<->e.<!n>p[e:ch]y.kedy.kchdy.',
       '<f1r.2,+P0> p,e.fee.o<c>.pfy']
    t,_=parse(r,m,'strict')
    qs=corpus_pf(t)
    assert [(x[1],x[4]) for x in qs]==[('1','cfe'),('1','fe'),('1','pe'),('2','fee')],qs
    c=[x for x in counts(t) if x['unit']=='glyph' and x['stratum']=='all' and x['scope']=='P0']
    assert sorted((z['glyph'],z['e']) for z in c if z['e'])==[('cfh',1),('f',3),('k',1),('p',1)]
    assert [(x[1],x[4]) for x in corpus_pf(parse(r,m,'first_reading')[0]) if x[4]=='pey']==[('1','pey')]
    assert not any(x[4]=='pe' for x in corpus_pf(t) if x[1]=='2')
    a=source_train(t,set())
    assert a[0]['ke']['d']==1 and a[0]['k']['e']==1

def main():
    if len(sys.argv)!=6:raise SystemExit('count.py ZL IT RF VT reports-prefix')
    test()
    data={z:read(p,z) for z,p in zip(HASH,sys.argv[1:5])}
    meta=metadata(data['ZL'])
    layout={}
    here='?'
    for r in data['ZL']:
        m=COMMON.match(r)
        if not m: continue
        f,n,j,b=m.groups()
        if j.startswith('P'):
            layout[f,n]='<%>' in b
        if f=='f115r':
            change=re.search(r'<@H=([1-5])>',b)
            if change: here=change[1]
            layout_hand[f,n]=here
    r={}; base=sys.argv[5]
    for key,lines in data.items():
        rr={}
        for mode in ('strict','first_reading','comma_split'):
            words, info=parse(lines,meta,mode,layout=layout if key in ('RF','VT') else None)
            rr[mode]={'parse':info,'pf_e_candidates':corpus_pf(words),'successors':counts(words)}
            if mode=='strict':
                rr['anchors']=anchors(words)
                rr['corollary_narrow_p0']=corollary(words)
                rr['example_types_all_loci']={target:[
                    [w.page,w.loc,w.kind,w.j] for w in words if w.raw==target]
                    for target in ('qopdy','ofdy','qokedy','otedy','opalar','okealar','okeolar')}
                rr['possible_across_delimiter']=rare_boundary_candidates(lines,words,None)
                rr['expansion']=tx_expansions(words)
        r[key]=rr
    Path(base+'.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
    with open(base+'-exceptions.tsv','w') as o:
        o.write('witness\tpolicy\tpage\tlocus\tkind\tword_slot\tEVA\tgallows_offset\tprior\tquire\thand\tparagraph_pos\n')
        for key,rr in r.items():
            for mode in ('strict','first_reading','comma_split'):
                for x in rr[mode]['pf_e_candidates']:
                    o.write('\t'.join(map(str,[key,mode]+x))+'\n')

def corollary(words):
    info=Counter(); pairs=defaultdict(list)
    for w in words:
        if w.kind!='P0':continue
        for j,a in enumerate(w.atoms):
            b,c=(w.atoms[j+1:]+('$','$'))[:2]
            if a in 'pf' and b in ('d','e'):
                pair=a+b; info[pair]+=1
                pairs[pair].append([w.page,w.loc,w.j,w.raw,j])
            if a in 'kt' and b=='e' and (c in SELECT or c in ('d','e')):
                pair=a+b+c; info[pair]+=1
                pairs[pair].append([w.page,w.loc,w.j,w.raw,j])
    return {k:{'n':info[k], 'examples':pairs[k][:6]} for k in sorted(info)}
if __name__=='__main__': main()
