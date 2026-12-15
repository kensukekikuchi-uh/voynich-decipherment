"""Check four selected public locations and optional Oxford book chapter replay."""
import hashlib, itertools, json, re, sys, unicodedata as ud
from collections import Counter
from pathlib import Path
from html.parser import HTMLParser

PINS = (
    'e9fa5ba822a36448f974bc44671482b3dd43366e7a46199e4bf04a8ea9f923eb',
    'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
    'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
    '7aef2485db0ae0f1a2043e8446a00242638ed93826dd03097e73d6c157b9cf82',
)
LOCI = ('f67r1.1','f67r1.2','f67r1.3','f116r.46')

def pin(name, digest):
    b = Path(name).read_bytes()
    assert hashlib.sha256(b).hexdigest() == digest, name
    return b.decode('utf-8-sig')

class Flatten(HTMLParser):
    def __init__(self, raw):
        super().__init__()
        self.out = []
        self.feed(raw)
    def handle_starttag(self, tag, attrs):
        if tag == 'br':
            self.out.append('\n')
    def handle_data(self, data):
        self.out.append(data)

def proposed(html):
    lines = [x.split() for x in ''.join(Flatten(html).out).splitlines() if x.strip()]
    sample = [next(x for x in lines if x[0] == t and len(x) == n)
              for t,n in zip(('[t]eeodaiin','daiir','ycheo'), (8,9,10))]
    assert sample[1][7] == 'key'
    sample[0][0] = sample[0][0].strip('[]').replace(']','')
    # March 28 publicly indexed example, using base EVA only.
    sample.append('oqokain al shey qokar okaral okey shcphhy oteey o okar otydy'.split())
    return sample

def words(line):
    return tuple(w for w in line.split('.') if w)

def expansions(line):
    p = re.split(r'(\[[^\[\]]+\]|,)', line)
    return {
        words(''.join(a))
        for a in itertools.product(*(('', '.') if x == ',' else
                                     tuple(x[1:-1].split(':')) if x.startswith('[') else (x,)
                                     for x in p))
    }

def distance(a, b):
    previous = list(range(len(b)+1))
    for i,x in enumerate(a,1):
        row = [i]
        for j,y in enumerate(b,1):
            row.append(min(previous[j]+1, row[-1]+1, previous[j-1]+(x!=y)))
        previous = row
    return previous[-1]

def edition(raw, sample):
    rows = {}
    census = Counter({w:0 for w in ('key','keo','shey')})
    for line in raw.splitlines():
        if not line.startswith('<f'):
            continue
        head,sep,tail = line.partition('>')
        loc,comma,tag = head[1:].rpartition(',')
        if not comma or len(tag)!=3 or tag[1:]!='P0':
            continue
        tail = re.sub(r'<[^>]*>', '', tail.strip())
        if loc.split('.')[0] not in ('f67r1','f116r'):
            census.update(x for x in words(tail) if x in census)
        if loc in LOCI:
            assert loc not in rows
            rows[loc] = re.sub(r'[{}!%]', '', tail).strip()
    out = dict(external_P0_strict_tally=dict(census))
    for loc, a in zip(LOCI, sample):
        literal, options = words(rows[loc]), expansions(rows[loc])
        rec = dict(printed_groups=len(a), strict_groups=len(literal),
                   edits=[distance(a,literal), min(distance(a,x) for x in options)],
                   explicit_parses=len(options))
        if loc=='f67r1.1':
            no_t=[a[0][1:]]+a[1:]
            rec.update(initial_t_omitted_edits=[distance(no_t,literal),min(distance(no_t,x) for x in options)],
                       shey_positions=[i for i,w in enumerate(literal,1) if w=='shey'])
        elif loc=='f67r1.2':
            rec.update(eighth_in_nine_groups=sorted({x[7] for x in options if len(x)==9}),
                       exact_key_parses=sum('key' in x for x in options))
            assert rec['eighth_in_nine_groups']==['keo'] and rec['exact_key_parses']==0
        elif loc=='f116r.46':
            rec.update(final_dotted_group=literal[-1])
            if len(literal)==len(a):
                rec.update(strict_matching_group_positions=[i for i,(w,y) in enumerate(zip(a,literal),1) if w==y])
        out[loc]=rec
    return out

def historical(data):
    targets = set('τισ τεσ ταισ τοισ τησ την τισν τεσν τουσ αυτουσ αυταισ'.split())
    out = {}
    for row in data.splitlines():
        c,v,line,s = row.split('\t')
        vv = []
        for w in s.split():
            w = ''.join(x for x in ud.normalize('NFD',w) if ud.category(x).startswith('L') and 'GREEK' in ud.name(x,'')).casefold()
            if w:
                vv.append(w)
        out[c+':'+v] = [int(line),len(vv),[(i,x) for i,x in enumerate(vv,1) if x in targets]]
    assert len(out)==22
    checks=Path(__file__).resolve().parent.parent/'round63-caveney-judaeo-greek'/'oxford-counts.json'
    official={}
    for sec in json.loads(checks.read_text())['sections']:
        for r in sec['rows']:
            official[str(r['chapter'])+':'+str(r['verse'])]=[r['webLine'],r['count'],[(t['ordinal'],t['shape']) for t in r['hits']]]
    assert out==official
    return out

if __name__=='__main__':
    paths=sys.argv[1:]
    assert len(paths) in (4,5), 'Arguments: Mar19HTML ZL3b IT2a RF1b [Oxford normalized TSV]'
    raw=[pin(path,digest) for path,digest in zip(paths,PINS)]
    sample=proposed(raw[0])
    results={name:edition(trans,sample) for name,trans in zip(('ZL3b','IT2a','RF1b-e'),raw[1:4])}
    if len(raw)==5:
        results['oxford_unicode_verse_recheck']=historical(raw[4])
    print(json.dumps(results,ensure_ascii=False,indent=2))
