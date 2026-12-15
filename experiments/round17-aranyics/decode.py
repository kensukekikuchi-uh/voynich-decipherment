"""Apply only the published two- and one-letter printed codes to EVA tokens."""
import itertools,re,json,math,collections,sys
from functools import lru_cache
from pathlib import Path
import fetch,corpus
from exact import test,plant,signs,checks

@lru_cache(None)
def parses(word,preceding=''):
    # Recursion over maximal non-overlapping pair selections. If a single letter
    # is left unmatched, the next letter cannot also be unmatched when that would
    # leave a recognized two-letter code free.
    if not word:return ((),)
    ans=[]
    if word[:2] in KEY and len(word)>=2:
        ans.extend((word[:2],)+q for q in parses(word[2:]))
    if word[0] in KEY and (not preceding or preceding+word[0] not in KEY):
        ans.extend((word[0],)+q for q in parses(word[1:],word[0]))
    return tuple(ans)

def greedy(w):
    res=[]
    while w:
        g=w[:2] if len(w)>1 and w[:2] in KEY else w[0]
        if g not in KEY:return None
        res.append(g);w=w[len(g):]
    return tuple(res)
@lru_cache(None)
def decode(w):
    if not re.fullmatch('[a-z]+',w):return None
    a=greedy(w);z=parses(w)
    if a is None:
        assert not z,(w,z)
        return None
    assert z[0]==a
    assert all(sum(s in ('am','om','m') for s in row)==w.count('m') for row in z)
    return dict(greedy=a,paths=sum(math.prod(len(KEY[g]) for g in row) for row in z),
                parses=len(z),options=math.prod(len(KEY[g]) for g in a))
def edition(f):
    rows={};q=None;page=None
    for row in f.read_bytes().decode('latin1').splitlines():
        pg=re.match(r'^<([^>. ]+)>\s+<! .*\$Q=(.) ',row)
        if pg:page,q=pg[1],pg[2];continue
        loc=re.fullmatch(r'<([^.> ]+)\.([^,>]+),.(..)>\s*(.*)',row)
        if not loc:continue
        f,n,t,s=loc.groups()
        if f!=page:raise ValueError((f,page,n))
        idx=f+'.'+n
        assert idx not in rows
        rows[idx]=(q,t,s)
    return rows
def tokens(s,split):
    s=re.sub(r'<!gap[^>]*>', '.?.',s)
    s=re.sub(r'<![^>]*>|<@[^>]*>|<%>|<\$>','',s)
    s=re.sub('<[~-]>','.',s)
    s=s.replace(',','.' if split else '')
    return tuple(w for w in re.split(r'[\s.]+',s) if w)
def closed(db):
    c=collections.Counter();out=[];block=None
    for k,(q,t,s) in db.items():
        if t[0]!='P':continue
        if '<%>' in s:
            if block:c['extra_open']+=1
            block=[]
        if block is None:
            c['line_outside']+=1
            continue
        block.append(k)
        if '<$>' in s:
            if len(set(x.split('.')[0] for x in block))>1:c['cross_face']+=1
            elif any(db[x][1]!='P0' for x in block):c['mixed_or_nonP0']+=1
            else:out.append(tuple(block))
            block=None
    c['accepted']=len(out)
    if block:c['unclosed']+=1
    return out,dict(c)
def counts(db,slots):
    x=collections.Counter();unseen=collections.Counter();examples=[];line_uniq=collections.Counter()
    for k,(q,t,s) in db.items():
        ws=slots[k]
        x['loci']+=1;x['tokens']+=len(ws)
        if t=='P0':x['p0_loci']+=1
        allgood=True
        paths=1;options=1;tr=[]
        for i,w in enumerate(ws):
            a=decode(w)
            if a is None:
                allgood=False
                if re.fullmatch('[a-z]+',w):
                    x['clear_not_convertible']+=1
                    unseen.update(g for g in w if g not in KEY)
                else:x['unclear_or_nonbasic']+=1
                continue
            x['covered']+=1
            paths*=a['paths'];options*=a['options']
            x['multiple_parses']+=int(a['parses']>1);x['multiple_paths']+=int(a['paths']>1);x['multiple_greedy']+=int(a['options']>1)
            if t=='P0':
                x['p0_token_covered']+=1
                x['p0_m_all']+=w.count('m')
                x['p0_m_internal_token']+=w[:-1].count('m')
                if w.endswith('m'):x['p0_m_endline' if i==len(ws)-1 else 'p0_m_nonendline']+=1
                x['p0_output_words']+=len(a['greedy'])+a['greedy'].count('dy')
            if k in ('f1r.1','f1v.1','f2r.1','f103r.1') and i<3:
                tr.append((w,a['greedy'],a['parses'],a['options']))
        if not ws:continue
        if allgood:
            x['full_locus']+=1
            x['one_greedy_sequence']+=int(options==1)
            x['one_path']+=int(paths==1)
            if t=='P0':
                x['p0_full_locus']+=1;x['p0_one_greedy_sequence']+=int(options==1)
        if tr:examples.append(dict(row=k,first_tokens=tr,covered=allgood,paths=paths if allgood else None,greedy_options=options if allgood else None))
    return dict(counts=dict(x),unhandled_unigrams_in_clear_tokens=dict(unseen),diagnostics=examples)
def endpoint(paras,include_ids=True):
    strata=[];pairs=[];c=collections.Counter();ids=[]
    for key,pp in paras:
        c['all_paragraphs']+=1
        if len(pp)<=1:c['single_line']+=1;continue
        if pp[-1][0] is None:c['unknown_terminal']+=1;continue
        eligible=[(x,n,i) for i,(x,n) in enumerate(pp[:-1]) if x is not None]
        if not eligible:c['no_nonfinal']+=1;continue
        y,w=pp[-1]
        nearest=min(eligible,key=lambda a:(abs(a[1]-w),a[2]))
        pairs.append((y,nearest[0]))
        strata.append((len(eligible)+1,y+sum(x for x,n,i in eligible),1,y))
        if include_ids:ids.append((key,len(pp),[i+1 for i,(x,n) in enumerate(pp) if x],nearest[2]+1))
    r={'flow':dict(c),'exact':test(strata),'matched_length':signs(pairs),'maximal_plant':plant(strata)}
    if include_ids:r['positions']=ids
    return r
def seals(db,slots,blocks,ids):
    uses=[];skip=0
    for block in blocks:
        if any(k not in db or db[k][1]!='P0' for k in block):
            skip+=1;continue
        def final(k):
            ws=slots[k]
            return (None if not ws or decode(ws[-1]) is None else int(ws[-1].endswith('m')),sum(map(len,ws)))
        uses.append((block[0],list(map(final,block))))
    zone=lambda k:db[k][0]=='T'
    return dict(all=endpoint(uses,ids),Q20=endpoint([(k,l) for k,l in uses if zone(k)],False),other=endpoint([(k,l) for k,l in uses if not zone(k)],False),unaligned_blocks=skip)
def feature(w,role,condition):
    matches=[]
    for parse in parses(w):
        matches.append(any((any if condition=='possible' else all)(x in role for x in KEY[g]) for g in parse))
    return matches[0] if condition=='greedy' else all(matches) if condition=='robust' else any(matches)
def labels(db,slots,ids):
    c=collections.Counter();rr=[]
    for k,(q,tag,s) in db.items():
        if tag not in ('Lc','Lf'):continue
        c[tag+'_all']+=1
        ws=slots[k]
        if not ws or any(decode(w) is None for w in ws):
            c[tag+'_excluded']+=1
            continue
        def code(role,condition):return int(any(feature(w,role.split(),condition) for w in ws))
        rr.append(dict(tag=tag,key=k,quire=q,n=sum(map(len,ws)),
            calicem=code('calicem','greedy'),confirmed=code('calicem','robust'),possible=code('calicem','possible'),
            arbor=code('arbor','greedy'),grano=code('grano','greedy'),granno=code('granno','greedy'),
            flora=code('arbor grano granno','greedy'),maybe_flora=code('arbor grano granno','possible')))
    def trial(measure,qlist='OS',length=True):
        groups=collections.defaultdict(list);chosen='Lc' if measure in ('calicem','confirmed','possible') else 'Lf'
        for item in rr:
            if item['quire'] not in qlist:continue
            n=item['n'];z=sum(n>=x for x in (5,7,9)) if length else 0
            groups[(item['key'].split('.')[0],z)].append((item['tag']==chosen,item[measure]))
        strata=[(len(rows),sum(y for x,y in rows),sum(x for x,y in rows),sum(y for x,y in rows if x)) for rows in groups.values()]
        return test(strata),strata
    assert set(r['quire'] for r in rr)=={'O','S'}
    result={'coverage':dict(c)}
    for g in ['calicem','confirmed','possible','arbor','grano','granno','flora','maybe_flora']:
        result[g]={'all':trial(g)[0],'unbinned':trial(g,length=False)[0],'Q15':trial(g,'O')[0],'Q19':trial(g,'S')[0]}
    result['maximal_plant']=plant(trial('calicem')[1])
    if ids:result['positions']=rr
    return result
def setup(p):
    global KEY
    KEY=corpus.keytable(fetch.article(p/'a1'));parses.cache_clear();decode.cache_clear()
    assert KEY['m']==KEY['am']==KEY['om']==('amen',)
    assert sorted(g for g in KEY if 'amen' in KEY[g])==['am','m','om']
    assert set(parses('ech'))=={('ec','h'),('e','ch')} and greedy('ech')==('ec','h')
    assert decode('am')['paths']==1 and decode('om')['paths']==1 and decode('dy')['paths']==1
    assert decode('sa')['paths']==2 and decode('m?') is None
    assert KEY['dy']==('tetigit ait',)
    checks()
def main(p):
    fetch.run(p);setup(p)
    results={};it=edition(p/'IT2a-n.txt')
    ib,ic=closed(it)
    for tag in ['IT2a-n.txt','VT0e-n.txt','ZL3b-n.txt']:
        d=edition(p/tag)
        blocks,flow=(ib,ic) if tag.startswith('VT') else closed(d)
        if tag.startswith('VT'):
            assert not any('<%>' in s or '<$>' in s for _,_,s in d.values())
            flow={'IT_transfer':len(ib)}
        for split in [True,False]:
            name=tag+('!split' if split else '!join')
            ids=split and tag.startswith('IT')
            slots={k:tokens(s,split) for k,(q,t,s) in d.items()}
            result={'paragraph_filter':flow,'mapping':counts(d,slots),'seal':seals(d,slots,blocks,ids),'vessel':labels(d,slots,ids)}
            results[name]=result
            z=result['seal']['all']['exact'];y=result['vessel']['calicem']['all']
            print(name,[tuple(r[x] for x in ('selected_hits','selected','other_hits','other','conditional_mean','upper_p','power_at_conditional_OR3')) for r in [z,y]])
    (fetch.HERE/'decode.json').write_text(json.dumps(results,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
