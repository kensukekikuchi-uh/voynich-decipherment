"""Limited Teague 2009 table gates, not a full decipherer or a semantic classifier."""
import hashlib,html,itertools,json,random,re,sys
from collections import Counter,defaultdict
from functools import cache
from pathlib import Path
HERE=Path(__file__).resolve().parent
RAW=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/voy-teague-r53')
VMA=Path(sys.argv[2]) if len(sys.argv)>2 else HERE.parent.parent/'voy_marginal'
VGC=Path(sys.argv[3]) if len(sys.argv)>3 else HERE.parent/'calendar'
if (RAW/'GC2a-n.txt').exists():VGC=RAW
if (RAW/'ZL3b-n.txt').exists():VMA=RAW
SITES={'f67r2':'dolchaedy','f68r1':'dolchedy','f68r2':'dcheoldy','f68r3':'dcholday',
       'f72r2':'dalchdy','f82v':'dolchedy','f106v':'dolchedy'}
PROSE={'f82v','f106v'}
HOLD=('f68v1','f68v2','f69r','f70r1')
ADDED=('f67v1','f70v2')
SMALL={k:(v,) for k,v in {'d':'a','a':'b','l':'d','ch':'e','o':'l','y':'n','e':'r'}.items()}
# Appendix B, table 1 inverted; the printed Ch/ch and Sh conventions
# are conservatively merged as basic EVA here. Also test the strict early table.
APP={
 'i':('i','j'),'ch':('e','s'),'sh':('e','s'),'ii':('u','v'),
 'p':('t','k'),'f':('t','k'),'d':('a',),'e':('r','c'),'ee':('r','c'),
 'y':('n',),'r':('o','d'),'l':('o','d'),'n':('m',),
 'k':('p','g'),'t':('p','g'),'o':('l','b'),'a':('l','b'),'s':('h',),
 'q':tuple('adghopt'),
 'qo':tuple(x+s for x,s in itertools.product('adghopt','lb')),
 'cth':('eg','ge'),'cfh':('ek','ke'),'ckh':('ep','pe'),'cph':('et','te'),
}
TABLES={'table7':SMALL,'appendix':APP}
GSOURCE=[
 ('aldeboran',1310),('clota',1320),('pliades',1320),('algol',1329),('alhaiot',1338),
 ('canis maior',1345),('canis minor',1356),('arial',1364),('ala corvi',1371),
 ('alaezel',1380),('almareth',1387),('venenas',1393),('alpheta',1401),
 ('cor scorpionis',1410),('botercadent',1419),('tail of scorpio',1426),
]
# Historical attested spellings of the seed star are excluded from the
# novel-name metric, not used to alter the listed author examples.
SEED={'aldeboran','aldebaran','aldebaram','aldeboram','aldeb'}
def lock_inputs():
    for line in (HERE/'inputs.tsv').read_text().splitlines():
        p,sha,url=line.split('\t')
        root=VMA if p in {'ZL3b-n.txt','IT2a-n.txt','m37f68r.jpg'} else VGC if p=='GC2a-n.txt' else RAW
        assert hashlib.sha256((root/p).read_bytes()).hexdigest()==sha,p
def getgower():
    tx=(RAW/'gower.txt').read_text(encoding='utf-8-sig').splitlines()
    starts=[i for i,s in enumerate(tx) if re.fullmatch(r'The ferste sterre Aldeboran,\s+1310',s)]
    assert len(starts)==1
    lines=[l for l in tx[starts[0]:starts[0]+190] if l.strip()]
    assigned=[]
    for name,loc in GSOURCE:
        s=lines[loc-1310]
        assert re.search(r'\b'+name+r'\b',s,re.I),(loc,s)
        assigned.append((loc,name))
    return assigned
def ox(name):
    s=(RAW/name).read_text()
    s=s.split('<h3>Stars</h3>',1)[1].split('</table>',1)[0]
    rows=[]
    for row in re.findall(r'<tr\b[^>]*>(.*?)</tr>',s,re.S|re.I):
        cs=re.findall(r'<td\b[^>]*>(.*?)</td>',row,re.S|re.I)
        if not cs:continue
        text=' '.join(html.unescape(re.sub('<[^>]+>',' ',cs[0])).split())
        damaged=any('pointer damaged' in c.lower() for c in cs[2:4])
        m=bool(re.fullmatch('[A-Za-z]{5,}',text)) and not damaged
        rows.append(dict(mark=text,keep=m,pointer_damaged=damaged))
    return rows
def loci(p,gc=False):
    for s in p.read_text(encoding='latin1').splitlines():
        hit=re.match(r'^<(f[^.>]+)\.(\d+),.(\w\w)>\s*(.*)$',s)
        if not hit:continue
        f,n,t,body=hit.groups()
        if f not in set(SITES)|set(HOLD)|set(ADDED):continue
        body=re.sub(r'<![^>]*>|<%>|<\$>','',body).replace('<->','.').replace('<~>','.')
        yield f,n,t,body
def substr_rows(row,method='strict'):
    f,n,t,body=row
    words=[]
    for i,k in enumerate(body.split('.'),1):
        if method=='join':
            accepted=[k.replace(',','')]
        elif method=='split':
            accepted=k.split(',')
        else:accepted=[k]
        for j,w in enumerate(accepted,1):
            if re.fullmatch('[a-z]+',w):
                words.append((i,j,w))
    return words
def source_test(rows):
    evidence={}
    for fol,want in SITES.items():
        expected=[]
        wrong=[]
        count=Counter()
        for row in rows:
            f,n,t,b=row
            if f!=fol:continue
            primary=t=='P0' if f in PROSE else t.startswith('L')
            for mode in ('strict','join','split'):
                words=substr_rows(row,mode)
                if primary:
                    count[mode]+=len(words)
                for i,j,w in words:
                    if w==want:
                        candidate=[n,t,i,j,mode]
                        (expected if primary else wrong).append(candidate)
        evidence[fol]=dict(target=want,primary_denominator=count,same_type_matches=expected,other_type_matches=wrong)
    return evidence
TONES=re.compile(r'c[tfkp]h|ch|sh|ii|qo|.')
@cache
def glyphs(word,tab='appendix'):
    return tuple(re.findall(r'ch|.',word) if tab=='table7' else TONES.findall(word))
@cache
def code_values(word,tab):
    spec=TABLES[tab]
    return tuple(spec.get(k,()) for k in glyphs(word,tab))
@cache
def check(word, plain,tab):
    opts=code_values(word,tab)
    if any(not x for x in opts):return False,False,False
    L=len(plain)
    minlen=sum(len(x[0]) for x in opts)
    if L not in range(minlen,minlen+4):return False,False,False
    plain=''.join(plain)
    keep=L==minlen
    def seq(p,at,margin):
        if p==len(opts):
            return L-at<=margin
        for value in opts[p]:
            for skip in range(margin+1):
                if plain.startswith(value,at+skip) and seq(p+1,at+skip+len(value),margin-skip):
                    return True
        return False
    @cache
    def bags(p,left):
        if p==len(opts):return True
        for value in opts[p]:
            tmp=list(left)
            for sym in value:
                if sym not in tmp:break
                tmp.remove(sym)
            else:
                if bags(p+1,tuple(tmp)):return True
        return False
    return keep and seq(0,0,0), L<=minlen+1 and seq(0,0,1), bags(0,tuple(sorted(plain)))
def ordered_subsequence(word,plain):
    it=iter(plain)
    return all(c in it for c in word)
def examples():
    res={}
    for f,w in SITES.items():
        p=''.join(SMALL[x][0] for x in glyphs(w))
        t='aldebaran'
        res[f]=dict(table7=p,length=len(p),plain_omissions=len(t)-len(p),
                    strict=p==t,ordered_0_to_3=ordered_subsequence(p,t),
                    unordered_0_to_3=(len(t)-len(p)<=3 and not (Counter(p)-Counter(t))),
                    edges=(p[0]==t[0] and p[-1]==t[-1]))
    return res
def hold_census(rows,folio_set=HOLD,boundary='strict'):
    c=defaultdict(list);n=defaultdict(Counter)
    for row in rows:
        f,k,t,b=row
        if f not in folio_set:continue
        if not t.startswith('L'):
            n[f]['other_loci']+=1
            continue
        n[f]['label_loci']+=1;n[f]['full_groups']+=len(b.split('.'))
        for i,j,w in substr_rows(row,boundary):
            n[f]['ascii_unambiguous']+=1
            if len(glyphs(w))>=4:
                n[f]['glyph4']+=1
                c[f].append((k,i,j,w))
    return ({f:c[f] for f in folio_set},{f:n[f] for f in folio_set})
def predict(rows,names):
    models={}
    for tab in TABLES:
        for track,ns in (('all',names),('no_ald',names-SEED)):
            out={};ref=[]
            for f,rs in rows.items():
                matched=[(k,i,w,name,check(w,name,tab)) for k,i,j,w in rs for name in sorted(ns)]
                out[f]={}
                for r,name in enumerate(('exact','one_deletion','loose_three')):
                    present=[item[:4] for item in matched if item[-1][r]]
                    out[f][name]=dict(count=len(present),positions=len({(k,i) for k,i,w,h in present}),
                                      forms=sorted({h for k,i,w,h in present}),hits=present[:8])
                    if name=='loose_three':
                        ref.extend(present)
            models[tab+'.'+track]=out
    return models
def permuted_pool(names,rng):
    ret=[]
    for k in sorted(names):
        p=list(k);rng.shuffle(p);ret.append(''.join(p))
    return ret
def control(hold,names):
    # Nonparametric post hoc null of order, conditional on observed name
    # inventories and the known glyph decoder. Not a corpus-wide p-value.
    ret={}
    for tab in TABLES:
        def score(pool):
            c=[0,0,0]
            for k,i,j,w in hold:
                for n in pool:
                    x=check(w,n,tab)
                    for z in range(3):
                        c[z]+=int(x[z])
            return tuple(c)
        v=score(sorted(names))
        rng=random.Random(530091)
        null=[score(permuted_pool(names,rng)) for _ in range(499)]
        assert all(v[2]==x[2] for x in null)
        ret[tab]=dict(trials=len(null),main=v,low=[min(q) for q in zip(*null)],high=[max(q) for q in zip(*null)],
                      equals_or_exceeds=[sum(x[i]>=k for x in null) for i,k in enumerate(v)])
    return ret
def gc_at(p,loc):
    res={}
    for f,n,t,b in loci(p,True):
        if (f,n) not in loc:continue
        # Only show the few short words in a label. For prose/ring cite the
        # diplomatic row by checksum rather than reprint it.
        res[f+'.'+n]=b if t.startswith('L') else dict(kind=t,sha256=hashlib.sha256(b.encode()).hexdigest(),
                                                       groups=len(b.split('.')))
    return res
def main():
    lock_inputs()
    g=getgower()
    oxford={p:ox(p) for p in ('ox47615.html','ox54330.html')}
    names={n for loc,n in g if ' ' not in n and len(n)>=5}
    names|={r['mark'].lower() for rows in oxford.values() for r in rows if r['keep']}
    src={};counts={};pred={};null={};gc={}; extra={}; joined={}
    for p in ('ZL3b-n.txt','IT2a-n.txt'):
        rows=list(loci(VMA/p))
        src[p]=source_test(rows)
        hh,counts[p]=hold_census(rows)
        pred[p]=predict(hh,names)
        null[p]=control([q for x in hh.values() for q in x],names)
        more,nn=hold_census(rows,ADDED)
        extra[p]=dict(counts=nn,comparisons=predict(more,names))
        joined[p]=predict(hold_census(rows,HOLD,boundary='join')[0],names)
    addr={(f,n) for batch in src.values() for f,obj in batch.items()
          for n,*_ in obj['same_type_matches']+obj['other_type_matches']}
    addr.add(('f68r3','10'));addr.add(('f82v','14'))
    gc=gc_at(VGC/'GC2a-n.txt',addr)
    # Only this secondary check converts the contemporary v101-family archive
    # through the publisher's nearest basic EVA mapping.
    config=(RAW/'STA-Eva_Bint.bit').read_text(encoding='latin1')
    proj=dict(re.findall(r'^([A-Z][a-z0-9]) +([a-z]+)\s*$',config,re.M))
    assert proj['B1']=='d' and proj['K1']=='ch'
    def shorten(tx):
        return re.sub(r'[A-Z][a-z0-9]',lambda x:proj.get(x[0],'?'),tx)
    sta=[(f,k,t,shorten(b)) for f,k,t,b in loci(RAW/'GC2a_0.txt')]
    sts=source_test(sta)
    sta_sites={(f,k) for f,z in sts.items() for k,*rest in z['same_type_matches']+z['other_type_matches']}
    for f,k in sta_sites:
        addr.add((f,k))
    gc=gc_at(VGC/'GC2a-n.txt',addr)
    verify_forms={
        name:dict(source=who,ordered_0_to_3=sum(ordered_subsequence(z['table7'],name)
                                for z in examples().values() if 0<=len(name)-len(z['table7'])<=3),
                  unordered_0_to_3=sum(0<=len(name)-len(z['table7'])<=3 and not (Counter(z['table7'])-Counter(name))
                                for z in examples().values()))
        for name,who in (('aldebaran','Teague proposed'),('aldeboran','Gower 1310'),
                         ('aldebaram','Oxford 47615'),('aldeboram','Whipple 1264'))
    }
    a=dict(main_seed=examples(),historical_seed_spellings=verify_forms,evidence=src,
           hist=dict(gower=g,oxford=oxford,opportunities=sorted(names)),
           external_holdout=counts,holdout_comparison=pred,post_hoc_order_only=null,
           supplementary_folios=extra,join_comma_sensitivity=joined,gc_selected=gc,gc_projected_evidence=sts,
           gc_projected_labels={f+'.'+k:b for f,k,t,b in sta if (f,k) in addr and t.startswith('L')},
           missing_author_original_v101_version=True)
    # Known synthetic positive, plus contrast showing exact vs bag.
    assert check('dolchadedy','aldebaran','table7')==(True,True,True)
    assert check('dcholday','aldebaran','table7')==(False,False,True)
    print(json.dumps(a,sort_keys=True,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
