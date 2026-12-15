#!/usr/bin/env python3
"""R53 independent table checks plus retrospective ordering and edge sensitivity."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json,re,sys,subprocess
from lxml import html

INPUTS={
 'teague.pdf':'16ce1fa594c126f0a441552a42f5f1340c0d7b1724facca22a3f7f676f4a4a3e',
 'ox47615.html':'0fac74062ed43ef8a6127be5c67c239e91faf5b86e5bd4f17a0a71d42eaaf24c',
 'ox54330.html':'9b282e336299a87c6a3a6d9864205b0063efc74c19e685256c6895738911e558',
 'gower.txt':'cb7e3703479eb2e07d299057741ede1df3a1570cd05061fe38a6e5e120e2cf3b',
 'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
PRIMARY=['f68v1','f68v2','f69r','f70r1']
ADDED=['f67v1','f70v2']

# Strict small table and inclusive Appendix B table used by R53; not an inference about upper/lower EVA.
T7={'d':'a','a':'b','l':'d','ch':'e','o':'l','y':'n','e':'r'}
APP={'i':'ij','ch':'es','sh':'es','ii':'uv','p':'tk','f':'tk','d':'a','e':'rc','ee':'rc','y':'n','r':'od','l':'od',
     'n':'m','k':'pg','t':'pg','o':'lb','a':'lb','s':'h','q':'adghopt','qo':tuple(x+y for x in 'adghopt' for y in 'lb'),
     'cth':('eg','ge'),'cfh':('ek','ke'),'ckh':('ep','pe'),'cph':('et','te')}
SEG='cth cfh ckh cph ch sh ii qo'.split()
SEED_NAMES={'aldebaran','aldebaram','aldeboran','aldeboram','aldeb'}
# 15 labelled lines in this edition; one slot carries two names.
GOWER={1310:['aldeboran'],1320:['clota','pliades'],1329:['algol'],1338:['alhaiot'],1345:['canis maior'],1356:['canis minor'],
       1364:['arial'],1371:['ala corvi'],1380:['alaezel'],1387:['almareth'],1393:['venenas'],1401:['alpheta'],
       1410:['cor scorpionis'],1419:['botercadent'],1426:['tail of scorpio']}

@lru_cache(None)
def seg(s,table):
    keys=['ch'] if table=='T7' else SEG
    pos=0; out=[]
    for _ in range(len(s)):
        if pos>=len(s):break
        k=next((k for k in keys if s.startswith(k,pos)),s[pos]);pos+=len(k);out.append(k)
    return tuple(out)

def parse_article(pdf):
    tx=subprocess.check_output(['pdftotext','-f','2','-l','2','-layout',str(pdf),'-'],text=True)
    block=tx.split('Table 1: The Collected Variations',1)[1].split('Study of these variations',1)[0]
    B={}
    for l in block.splitlines():
        t=l.split()
        if t:B[t[0]]=''.join(t[1:])
    assert set(B)==set('f67r2 f68r1 f68r2 f68r3 f72r2 f82v f106v'.split())
    return B

def lex(P):
    ds={};
    g=(P/'gower.txt').read_text(encoding='utf-8-sig').splitlines(); b=next(i for i,s in enumerate(g) if re.fullmatch(r'The ferste sterre Aldeboran,\s+1310',s));
    G=[l for l in g[b:b+190] if l.strip()]; assert len(G)>120
    for k,forms in GOWER.items():
        assert all(re.search(r'\b'+w+r'\b',G[k-1310],flags=re.I) for w in forms)
    ds['gower']=[w for names in GOWER.values() for w in names if re.fullmatch('[a-z]{5,}',w)]
    ox={}
    for f in ('ox47615.html','ox54330.html'):
        t=html.fromstring((P/f).read_bytes()); arr=t.xpath('//h3[normalize-space(.)="Stars"]/following::table[1]'); assert len(arr)==1
        rows=[]
        for q in arr[0].xpath('.//tr[td]'):
            c=[' '.join(x.text_content().split()) for x in q.xpath('./td')]
            if not c:continue
            w=c[0]; bad=any('pointer damaged' in x.lower() for x in c[2:4]); valid=re.fullmatch('[A-Za-z]{5,}',w) and not bad
            rows.append({'catalogue_engraved_field':w,'modern_field_not_used':c[1],'kept':bool(valid),'pointer_damaged':bad})
        ds[f]=[q['catalogue_engraved_field'].lower() for q in rows if q['kept']];ox[f]=rows
    forms=sorted(set(x for v in ds.values() for x in v));assert len(forms)==39
    return forms,ds,ox

def getrows(F,targets):
    out=[]
    for l in F.read_text(encoding='latin-1').splitlines():
        m=re.match(r'^<(f\d+[rv]\d*)\.(\d+),.(\w\w)>',l)
        if not m or m[1] not in targets:continue
        h=l[m.end():].strip()
        h=re.sub(r'<![^<>]*>|<[%$]>','',h).replace('<->','.').replace('<~>','.')
        out.append((m[1],int(m[2]),m[3],h))
    return out

def toks(raw,mode):
    for i,z in enumerate(raw.split('.'),1):
        if mode=='join':A=[z.replace(',','')]
        elif mode=='split':A=z.split(',')
        else:A=[z]
        for j,k in enumerate(A,1):
            if re.fullmatch('[a-z]+',k):yield i,j,k

@lru_cache(None)
def steps(w,table):
    v=(T7 if table=='T7' else APP)
    return tuple(v.get(k,()) for k in seg(w,table))

@lru_cache(None)
def available(w,table):
    options=steps(w,table)
    if not all(options):return (),0
    width=sum(len(x[0]) for x in options)
    assert all(len(set(map(len,o)))==1 for o in options)
    return options,width

@lru_cache(None)
def permitted(name,length):
    return tuple(sorted({''.join(x) for x in combinations(name,length)}))

@lru_cache(None)
def fit(w,table,name):
    opt,width=available(w,table)
    if not opt or not width<=len(name)<=width+3:return {}
    opts=set(''.join(x) for x in product(*opt))
    seq=permitted(name,width)
    direct=next((t for t in seq if t in opts),None)
    edge_hist=[]; bag=[]; edge_after=[]
    for t in sorted(seq):
        target=Counter(t)
        # R53 loose match compares only the letter multiset. Add explicitly different edge conventions.
        for u in sorted(opts):
            if Counter(u)!=target:continue
            bag.append((u,t))
            if u[0]==name[0] and u[-1]==name[-1]:edge_hist.append((u,t))
            if u[0]==t[0] and u[-1]==t[-1]:edge_after.append((u,t))
    return {'full_order':direct is not None and width==len(name),
            'order_one':direct is not None and len(name)-width<=1,
            'order_three':direct is not None,
            'bag_three':bool(bag), 'bag_keep_historical_first_and_last':bool(edge_hist),
            'bag_keep_first_last_of_retained_spelling':bool(edge_after),
            'example_ordered':direct,'example_bag':bag[0] if bag else None}

TESTS=('full_order','order_one','order_three','bag_three','bag_keep_historical_first_and_last','bag_keep_first_last_of_retained_spelling')

def layer(rows,faces,method,forms):
    out={}
    for f in faces:
        r=[(f2,n,typ,raw) for f2,n,typ,raw in rows if f2==f];
        L=[(n,i,j,w) for _,n,typ,raw in r if typ.startswith('L') for i,j,w in toks(raw,method) if len(seg(w,'APP'))>=4]
        u={'label_loci':sum(t.startswith('L') for ff,n,t,raw in r),'four_symbol_groups':len(L),'not_label_loci':sum(not t.startswith('L') for ff,n,t,raw in r),'rules':{}}
        for tab in ('T7','APP'):
            pairs={rule:[] for rule in TESTS}
            min_width_with_history=set()
            for n,i,j,w in L:
                v,l=available(w,tab)
                if v and any(l<=len(q)<=l+3 for q in forms):min_width_with_history.add((n,i,j))
                for q in forms:
                    fits=fit(w,tab,q)
                    for rule in TESTS:
                        if fits.get(rule): pairs[rule].append((n,i,j,w,q,fits['example_ordered'],fits['example_bag']))
            u['rules'][tab]={'fully_mappable_groups':sum(bool(available(w,tab)[0]) for n,i,j,w in L),
                             'at_least_one_name_of_compatible_length':len(min_width_with_history),
                             'relations':{rule:{'pairs':len(x),'physical_dotted_positions':len({(n,i) for n,i,j,w,q,d,e in x}),
                                'pairs_without_seed_names':sum(q not in SEED_NAMES for n,i,j,w,q,d,e in x),'examples':x} for rule,x in pairs.items()}}
        out[f]=u
    return out

def main():
    P,Z,I=map(Path,sys.argv[1:4]);
    for n,h in INPUTS.items():
        p=Z if n=='ZL3b-n.txt' else I if n=='IT2a-n.txt' else P/n
        assert sha256(p.read_bytes()).hexdigest()==h,n
    pub=parse_article(P/'teague.pdf'); forms,sources,ox=lex(P)
    u={}
    for file in (Z,I):
        rows=getrows(file,set(pub)|set(PRIMARY)|set(ADDED)); good={}
        for f,w in pub.items():
            records=[(n,typ,i,j,k,meth) for ff,n,typ,b in rows if ff==f for meth in ('strict','join','split') for i,j,k in toks(b,meth) if k==w]
            good[f]={'expected_prose' if f in ('f82v','f106v') else 'expected_label':
                     [t for t in records if (t[1]=='P0' if f in ('f82v','f106v') else t[1].startswith('L'))],
                     'wrong_locus_category':[t for t in records if not (t[1]=='P0' if f in ('f82v','f106v') else t[1].startswith('L'))]}
        u[file.name]={'all_seven_table1_transcription_opportunities':good, 'mapped_inventory_and_boundaries':{method:layer(rows,PRIMARY+ADDED,method,forms) for method in ('strict','join','split')},
                      'separate_retro_damaged_pointer_engraved_ALDEB_only':layer(rows,PRIMARY+ADDED,'strict',['aldeb'])}
    out={'article_table1_literals':pub,'table7_outputs':{f:''.join(T7[c] for c in seg(s,'T7')) for f,s in pub.items()},
         'astronomical_catalogue_and_gower_spelling_counts':{k:len(v) for k,v in sources.items()},
         'historical_inventory':forms,'instrument_name_fields':ox,'checks':u}
    print(json.dumps(out,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
