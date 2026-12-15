"""Independent audit of Kiltau 9.25.1 admitted whole words and native sites.
No original test modules or third-party software are executed by this file.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
from unicodedata import category, normalize

MAN='1fbfbfbb0f100d77d96b94360a7559fc905ad4c4e8b8f640cdd97ce0b8dd4f5f'
SOURCE_HASHES={
 'map':'049fc82fb9ad887c991ace79a9c9c36bf740718e3b348efe8e33b9630708de2d',
 'lex':'1a0ead0956cf3d3ff52b384293eaae1a3d43b593bbd0c7534c09b47258fe2054',
 'lexraw':'654143e788a2cea4f626eadef10062093d9903ee6e27d643f46d25764e59cf6b',
 'rules':'6d98c743eae691bbf37e49591d34a119a440c6fdc511fb24ec410e65b0045600',
 'translate':'0aecaea079fed09101c7b65676292466757562dae766acf59ac470963e5ff2e0',
 'atlas113r':'415f8771288aff0e5c345a286005e6f12f0fcd1ba4fb3f9aa1f4429c6f91bca5',
 'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'RF1b-e':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
}
IMAGE='ad748f9012b174be520b7ac837fdadf913e49a696323920ca655ecf5474afb5c'
FACES={'f51r','f77v','f113r'}
FORMA=re.compile(r'[a-z]+')
FOLIO=re.compile(r'(?<!\w)f[0-9]+[rv][0-9]*(?!\w)')
LETTERS=set(map(chr,range(0x05d0,0x05eb)))
FINALS=str.maketrans('ךםןףץ','כמנפצ')
WHOLE=re.compile(r'<(?P<face>f[0-9]+[rv])\.(?P<line>[0-9]+),(?P<flags>[^>]*)>\s*(?P<body>.*)')
VALID_MODES=('nfc','points_deleted','final_shapes_folded','both')

def checkbytes(path,dig):
    b=path.read_bytes()
    assert sha256(b).hexdigest()==dig,(path,sha256(b).hexdigest())
    return b

def canon(s,mode):
    s=normalize('NFC',s)
    if mode in ('points_deleted','both'):
        s=''.join(c for c in s if not category(c).startswith('M'))
    if mode in ('final_shapes_folded','both'):
        s=s.translate(FINALS)
    return s

def accepted(s):
    options=tuple(normalize('NFC',x.strip()) for x in unescape(s).split('/'))
    for x in options:
        if not any(i in LETTERS for i in x) or not all(i in LETTERS or '\u0591'<=i<='\u05c7' and category(i).startswith('M') for i in x):
            return ()
    return tuple(sorted(set(options)))

class Literal:
    def __init__(self, pack):
        def unpack(rs):
            ans={}
            for r in rs:
                assert r['eva'] not in ans
                ans[r['eva']]=tuple(s.strip().replace('+','').replace('◌','') for s in r['heb'].split('/'))
            return ans
        self.symbols=unpack(pack['mapping'])
        self.prefixes=unpack(pack['prefixes'])

    @lru_cache(None)
    def runs(self,w,greedy):
        # Advance over a fixed source string via same-order local matches; no mutation or substitution.
        dp=[set() for i in range(len(w)+1)]
        dp[0].add('')
        for i in range(len(w)):
            if not dp[i]:
                continue
            matched=[s for s in self.symbols if w.startswith(s,i)]
            if greedy and matched:
                matched=[max(matched,key=len)]
            for s in matched:
                dp[i+len(s)].update(before+after for before in dp[i] for after in self.symbols[s])
        return frozenset(dp[-1])

    @lru_cache(None)
    def raw(self,w,method):
        if method=='greedy':
            return self.runs(w,True)
        values=set(self.runs(w,False))
        if method=='one_prefix_or_any':
            for s,vals in self.prefixes.items():
                if w.startswith(s) and len(s)<len(w):
                    values.update(p+tail for p in vals for tail in self.runs(w[len(s):],False))
        return frozenset(values)

    @lru_cache(None)
    def out(self,w,method='any',norm='both'):
        return frozenset(canon(x,norm) for x in self.raw(w,method))

def dictionary(pack,raw):
    def keys(p):
        return Counter(tuple(x.get(k) for k in ('eva','heb','section')) for x in p['data'])
    assert keys(pack)==keys(raw)
    rows={}
    removed=Counter()
    for d in pack['data']:
        w=d['eva']
        if not FORMA.fullmatch(w):
            removed['non_eva']+=1
            continue
        targets=accepted(d.get('heb') or '')
        if not targets:
            removed['non_literal_hebrew']+=1
            continue
        assert w not in rows,w
        rows[w]=(targets,d)
    assert len(rows)==438 and removed==Counter({'non_literal_hebrew':111})
    print('dictionary: raw and enriched bags identical on (EVA, Hebrew, section); total 549; admitted 438 unique; excluded 111 in target.',len([1 for ts,d in rows.values()if len(ts)>1]),'admitted have explicit alternatives.')
    print('status:',dict(Counter(s.get('readingStatus') for s in pack['data'])))
    return rows

def evlist(row,field):
    return set(FOLIO.findall(row.get(field) or ''))

def sourcebody(path,digest):
    for line in checkbytes(path,digest).decode('utf-8-sig').splitlines():
        z=WHOLE.fullmatch(line)
        if not z or z['face'] not in FACES or not re.fullmatch(r'.P0',z['flags']):
            continue
        # Inline manuscript editorial comments and explicit paragraph/end tags aren't source word barriers.
        body=re.sub(r'<![^>]*>|<%>|<\$>','',z['body'])
        chunks=re.split(r'<[^>]*>',body)
        yield z['face'],int(z['line']),'<%>' in z['body'], z['body'].lstrip().startswith('<%>'),[[w for w in re.split(r'[.%-]',chunk) if w] for chunk in chunks]

def check_folios(L,rows,path,nm):
    total=Counter()
    by=defaultdict(Counter)
    targets={'בית','בעל','אמת'}
    n1=defaultdict(list)
    for f,line,para,para_at_start,segments in sourcebody(path,SOURCE_HASHES[nm]):
        c=by[f]
        c['lines']+=1
        c['inline_not_front_para_mark']+=int(para and not para_at_start)
        if segments[0] and FORMA.fullmatch(segments[0][0]):
            c['line_heads']+=1
            c['para_heads']+=int(para)
            if segments[0][0]=='daiin':
                c['daiin_line_heads']+=1
                c['daiin_para_heads']+=int(para)
                n1[f].append(line)
        for seg in segments:
            c['lexical_pairs']+=sum(bool(FORMA.fullmatch(w) and FORMA.fullmatch(v)) for w,v in zip(seg,seg[1:]))
            for w in seg:
                if not FORMA.fullmatch(w): continue
                c['readable']+=1
                c['daiin']+=int(w=='daiin')
                outputs=L.out(w)
                for t in targets:
                    c['phrase_partner_'+t]+=int(t in outputs)
                c['direct_din_slots']+=int(canon('דין','both') in outputs)
                if w not in rows: continue
                c['lookup']+=1
                opts,row=rows[w]
                hit=bool(outputs & {canon(x,'both') for x in opts})
                c['map_lex_hit']+=int(hit)
                if f not in evlist(row,'anchorFolio'):
                    c['outside_earliest_folio_field']+=1
                mentioned=evlist(row,'anchorFolio')|evlist(row,'evidence')
                if f in mentioned:
                    c['lookup_same_folio_named']+=1
                    c['map_lex_hit_same_folio_named']+=int(hit)
                if FACES.isdisjoint(mentioned):
                    c['lookup_no_eval_folio_named_anywhere']+=1
                    c['map_lex_no_eval_folio_named_anywhere']+=int(hit)
    for f in sorted(by): total.update(by[f])
    print(nm,'per-folio evidence sensitivity',[(f,by[f]['lookup'],by[f]['lookup_same_folio_named'],by[f]['map_lex_hit'],by[f]['map_lex_hit_same_folio_named'])for f in sorted(by)])
    for k in sorted(total): print(nm,k,total[k])
    print(nm,'daiin physical line heads',dict(sorted(n1.items())))
    return (total['readable'],total['lookup'],total['map_lex_hit'],total['lexical_pairs'])

def main():
    ap=ArgumentParser()
    ap.add_argument('frozen',type=Path)
    ap.add_argument('src',type=Path)
    ap.add_argument('image',type=Path)
    for k in ('ZL3b','IT2a','RF1b-e'):
        ap.add_argument(k,type=Path)
    a=ap.parse_args()
    manifest=checkbytes(a.frozen/'SHA256SUMS',MAN).decode().splitlines()
    assert len(manifest)==12
    for row in manifest:
        h,name=row.split(maxsplit=1);checkbytes(a.frozen/name,h)
    print('original manifest 12/12 verified')
    j={k:json.loads(checkbytes(a.src/(k+'.json'),SOURCE_HASHES[k])) for k in ('map','lex','lexraw','rules','translate','atlas113r')}
    checkbytes(a.image,IMAGE)
    assert {j[k]['version'] for k in ('map','lex','lexraw','rules','translate')}=={'9.25.1'}
    L=Literal(j['map'])
    print('map symbols, prefixes:',len(L.symbols),len(L.prefixes))
    rows=dictionary(j['lex'],j['lexraw'])
    expected={'greedy':(7,122),'any':(7,137),'one_prefix_or_any':(17,147)}
    for method in expected:
        totals=[]
        for norm in VALID_MODES:
            matched=[]
            for w,(t,s) in rows.items():
                y=L.out(w,method,norm)
                if y & {canon(v,norm) for v in t}:
                    matched.append((w,len(y),bool(s.get('isAnchor'))))
            print('map',method,norm,len(matched),'single-output hits',sum(y==1 for _,y,_ in matched),'anchor hits',sum(z for _,_,z in matched))
            totals.append(len(matched))
        assert (totals[0],totals[-1])==expected[method]
    # An exact expected value under the author's stratified shuffling rule; read original mean separately.
    groups=defaultdict(list)
    for w,(ts,row) in rows.items():
        spans={canon(x,'both') for x in ts}
        groups[(tuple(sorted(map(len,spans))),row.get('section',''))].append((w,spans))
    expectation=0.0
    num_singles=0
    for group in groups.values():
        num_singles+=len(group)==1
        hits=sum(bool(L.out(w)&other) for w,_ in group for _,other in group)
        expectation+=hits/len(group)
    print('paired-length-and-section null, exact expected matches',round(expectation,8),'singleton strata',num_singles)
    for w in ('aiin','daiin','dain','din'):
        s=rows.get(w,[[],{}])
        print('locus',w,'strict-greedy',sorted(L.out(w,'greedy','nfc')),
              'all-split skeleton',sorted(L.out(w)),'plus prefix skeleton',sorted(L.out(w,'one_prefix_or_any')),
              'own lexicon',list(s[0]),'same selected folios in evidence',sorted(evlist(s[1],'evidence')&FACES))
    assert canon('דין','both') not in L.out('daiin','one_prefix_or_any')
    assert canon('דין','both') in L.out('dain','any')
    alias=j['lex']['aliases']
    print('exact-table procedure excludes aliases',len(alias))
    ra=next(x for x in j['rules']['data'] if x['id']=='R7')
    print('R7 label',ra['status'],'control',ra['control']['verdict'],'selected folios already listed',sorted(FACES & set(ra['folioIds'])))
    doc=j['translate']['paragraphs'][0]
    for w in doc['words']:
        s=w.get('lookup')
        print('api fixed GET lookup',w['word'],[s[k] for k in ('heb','matchType','readingStatus')] if s else None)
    for w in j['atlas113r']['words']:
        if w[0] in ('f113r.6.w5','f113r.11.w1'):
            print('atlas OID1006270',w[0],w[2],w[3:6])
    for nm,expected in [('ZL3b',(807,280,106,654)),('IT2a',(929,326,132,821)),('RF1b-e',(788,289,108,596))]:
        v=check_folios(L,rows,getattr(a,nm),nm)
        assert v==expected,(nm,v)
if __name__=='__main__':
    main()
