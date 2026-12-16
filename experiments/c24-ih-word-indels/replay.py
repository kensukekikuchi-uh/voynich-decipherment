"""Offline C24 reproduction. Inputs and conventions: see README.md."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
FNS = {'ZL': 'ZL3b-n.txt', 'IT': 'structure/IT2a-n.txt', 'RF': 'calendar/RF1b-er.txt'}
for e, h in zip(FNS, ['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5', 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
    assert h5((R / FNS[e]).read_bytes()) == h

import os, unicodedata as ud, zipfile
import xml.etree.ElementTree as xml

def load22():
    path = Path(sys.argv[3])
    assert h5(path.read_bytes()) == '6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
    with zipfile.ZipFile(path) as ip:
        root = xml.fromstring(ip.read('alcorpus_0.4.0/Avic_Canon_la.xml'))
    name = lambda r: r.tag.rsplit('}', 1)[-1]

    def walk(b):
        tag = name(b)
        if tag in ('note', 'sic'):
            return ''
        if tag == 'lb':
            return '\uffff' if b.get('break') == 'no' else ' '
        if tag == 'choice':
            return walk(next((t for t in b if name(t) == 'corr')))
        body = (b.text or '') + ''.join((walk(t) + (t.tail or '') for t in b))
        return ' ' + body + ' ' if tag in ('p', 'head') else body
    lats = [re.findall('[^\\W\\d_]+', ud.normalize('NFKC', re.sub('\\s*\\uffff\\s*', '', walk(r))).casefold()) for r in root.iter() if name(r) == 'div' and r.get('type') == 'liber']
    assert len(lats) == 5 and sum(map(len, lats)) == 960420
    return lats

def mac22():
    b = Path(sys.argv[2]).read_bytes()
    assert h5(b) == '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6'
    ct = [re.findall('[a-z]+', ''.join((c for c in ud.normalize('NFD', u['text'].split('About this digital edition')[0].lower()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i')) for u in json.loads(b)['chapters']]
    assert h5(stable([''.join(t) for t in ct])) == 'b19fd46fc3c29eacd9aa444d280bcac1ebc2aafdddfdf6196d5a88c575ace81e'
    return ct

def src22(ed, cut):
    blocks = []
    last = None
    for row in (R / FNS[ed]).read_text().splitlines():
        if not row.startswith('<'):
            continue
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', row)
        if not m:
            last = None
            continue
        f, n, y = m.groups()
        toks = [t for t in re.split('[.\\s]+', re.sub('<[^>]*>', '', re.sub('<[-~]>', '.', y))) if t]
        for j, w in enumerate(toks, 1):
            p = w if re.fullmatch('[a-z]+', w) else None
            if p is None and cut:
                last = None
                continue
            if last != f:
                blocks.append([])
                last = f
            blocks[-1].append((f + '.' + n + '.w' + str(j), p))
    return blocks

def cores22(B, K):
    """Yield inclusion-minimal intervals with K distinct repeated pure types."""
    for row in B:
        for i, (a, w) in enumerate(row):
            if not w:
                continue
            seen = {}
            ints = []
            for j in range(i, len(row)):
                t = row[j][-1]
                if t is None:
                    continue
                if t in seen:
                    if seen[t] < 0:
                        if t == w:
                            break
                        continue
                    ints.append((seen[t] - i, j - i))
                    seen[t] = -1
                    if len(ints) == K:
                        if seen[w] < 0:
                            yield (row, i, j, tuple(ints))
                        break
                else:
                    seen[t] = j
import bisect, random, math
for t in ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[t] = '1'
import numpy as np
KS = (8, 11)
V = ('ZL', 'IT', 'RF')

def enumerate_cores(K, b):
    out = []
    for v in b:
        latest = {}
        left = {}
        last = None
        for j, (_, w) in enumerate(v):
            if w is None:
                continue
            if w in latest:
                left[w] = latest[w]
                if len(left) >= K:
                    i = sorted(left.values(), reverse=True)[K - 1]
                    if last != i:
                        out.append((v[i][0], v[j][0]))
                        last = i
            latest[w] = j
    return out

def properties(B, sub):
    cd = {'base': [len(B), sum(map(len, B)), max(map(len, B)), sum((w is not None for v in B for _, w in v))]}
    for K in KS:
        a = sub[K]
        assert [(v[i][0], v[j][0]) for v, i, j, T in a] == enumerate_cores(K, B)
        for v, i, j, T in a:
            P = v[i:j + 1]
            cnt = Counter((w for _, w in P if w))
            assert len([k for k, c in cnt.items() if c > 1]) == K
            assert cnt[P[0][1]] == cnt[P[-1][1]] == 2
            assert len(set((P[fi][1] for fi, se in T))) == K
            assert len({f for h in T for f in h}) == 2 * K
        cd[str(K)] = [len(a), min((j - i + 1 for v, i, j, p in a)), max((j - i + 1 for v, i, j, p in a)), sum((all((w for _, w in v[i:j + 1])) for v, i, j, p in a)), len({v[i][0].split('.')[0] for v, i, j, p in a}), sum((len({w for _, w in v[i:j + 1] if w}) for v, i, j, p in a)), h5(stable([[v[i][0], v[j][0], j - i + 1, p] for v, i, j, p in a]))]
    return cd

def src_all():
    meta = {}
    groups = {}
    for e in V:
        B = src22(e, False)
        groups[e] = {k: list(cores22(B, k)) for k in KS}
        meta[e] = properties(B, groups[e])
    return (meta, groups)

def ls22(a):
    return [len(a), sum(map(len, a)), [len(z) for z in a], h5(stable(a)), h5(stable([z[::-1] for z in a]))]

def groups22(words):
    d = defaultdict(list)
    n = 0
    for j, (_, w) in enumerate(words):
        if w:
            d[w].append(j)
            n += 1
    return (n, len(d), [tuple(ix) for ix in d.values() if len(ix) >= 2])
PRE24 = {'IT': {'11': [2562, 41, 162, 2412, 106, 175700, '7dc9ec9641536f5ecd91cf23515103a42ed4d96905b16f4c1a68291df43ca115'], '8': [2965, 26, 146, 2802, 140, 159758, 'bdc804ad8ef68c2f141ee0126653ab12879350d4e1dca8d4a4d783616b652825'], 'base': [278, 33455, 615, 33383]}, 'RF': {'11': [2408, 41, 162, 616, 98, 165512, '7b668a76d177bb2339b13a5a419ee539173702bc05153919bdb569c5be60589d'], '8': [2782, 27, 136, 967, 125, 151365, 'eb24f0e05212acd30522a7d235f65349a45847a0dc5427d64b7e3b8d7f389a1a'], 'base': [280, 33002, 602, 32425]}, 'ZL': {'11': [2024, 45, 168, 3, 85, 136818, 'edb601e86f0d4f61c965bc8c144314922648a0cf4f5351134c20432a349ea817'], '8': [2361, 27, 145, 24, 119, 124517, '4108ecd6bf181b5206a99eb49d53ca309de57d21416da7608ca376d3da66ce12'], 'base': [280, 31585, 574, 28491]}}
LT24 = {'A': [5, 960420, [146680, 137721, 409231, 202330, 64458], 'c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8', '4bc8df187dee044840ecabac6ba14df25862b86224ae093cd7238454c7ad23cc'], 'M': [77, 13978, [184, 132, 389, 288, 214, 442, 408, 208, 180, 202, 393, 101, 261, 263, 216, 321, 201, 234, 109, 75, 200, 220, 185, 72, 160, 129, 115, 58, 188, 178, 131, 310, 232, 71, 379, 389, 123, 244, 105, 329, 256, 113, 207, 84, 180, 242, 96, 118, 226, 135, 165, 118, 108, 238, 50, 348, 149, 273, 90, 86, 173, 179, 129, 80, 175, 189, 147, 13, 83, 33, 58, 36, 114, 113, 131, 175, 229], '5e8520094184b1effbdfcb99eae53f70da26dc7f3a61c952980fd178de9ee86d', '2af974f68a81cd7b09b781f3e7b888bad6f5f8ac32aff753d4e2d7f68fa33c0a']}
from itertools import combinations
from functools import cache

class Corpus:

    def __init__(self, books):
        key = {}
        self.books = [[key.setdefault(y, len(key)) for y in a] for a in books]
        self.st = []
        self.end = []
        self.a = []
        for v in self.books:
            self.st.append(len(self.a))
            self.a.extend(v)
            self.end.append(len(self.a))
        self.arr = np.asarray(self.a, dtype=np.uint32)
        self.masks = {}
        self.all = {}
        self.base = {}

    def slots(self, m):
        if m not in self.all:
            self.all[m] = sum(((1 << len(v) - m + 1) - 1 << s for s, v in zip(self.st, self.books) if len(v) >= m))
        return self.all[m]

    def x(self, d):
        if d not in self.base:
            assert d > 0
            self.base[d] = int.from_bytes(np.packbits(self.arr[:-d] == self.arr[d:], bitorder='little').tobytes(), 'little')
        return self.base[d]

    def potential(self, d, delta, g):
        key = (d, delta, g)
        if key not in self.masks:
            p = 0
            for a in range(-g, g + 1):
                for b in range(-g, g + 1):
                    if abs(a) + abs(a - b) + abs(b - delta) > g or d + b - a <= 0:
                        continue
                    t = self.x(d + b - a)
                    p |= t >> a if a >= 0 else t << -a
            self.masks[key] = p
        return self.masks[key]

    def possible(self, P, m, delta, g, B):
        K = len(P)
        theta = B - (g + delta) // 2
        A = self.slots(m)
        y = z = A
        assert 0 <= theta <= 2
        if theta == 0:
            y = z = 0
        elif theta == 1:
            z = 0
        for i, j in P:
            p = self.potential(j - i, delta, g) >> i
            if theta == 2:
                z = z & p | y
            if theta:
                y = y & p | A
            A &= p
            if not (A or y or z):
                return 0
        return (A, y, z)[theta]

    def locate(self, u, m):
        v = bisect.bisect_right(self.st, u) - 1
        assert v >= 0 and u + m <= self.end[v]
        return (v + 1, u - self.st[v] + 1)

def core_info(x):
    d = defaultdict(list)
    for t, w in enumerate(x):
        if w:
            d[w].append(t)
    return [(l[0], *l[1:]) for l in d.values() if len(l) > 1]

def exact24(gr, n, y, delta, g, B):
    m = len(y)
    assert m - n == delta
    best = B + 1
    ways = 0
    D = (g - delta) // 2
    I = (g + delta) // 2
    assert I >= 0 and D >= 0 and (I + D == g)
    for dropped in combinations(range(n), D):
        for extra in combinations(range(m), I):
            fee = g
            for positions in gr:
                vals = []
                for j in positions:
                    if j in dropped:
                        continue
                    jj = j - bisect.bisect_left(dropped, j)
                    for b in extra:
                        if jj >= b:
                            jj += 1
                    vals.append(y[jj])
                z = len(vals)
                if z >= 2 and (z > 2 or vals[0] != vals[1]):
                    if z == 2:
                        fee += 1
                    else:
                        fee += z - max(Counter(vals).values())
                if fee > min(best, B):
                    break
            if fee < best:
                best = fee
                ways = 0
            if fee == best <= B:
                ways += 1
    return (best, ways)

@lru_cache(96)
def index24(n, delta):
    """Bit i indexes a pair of removed positions, never a sequence of edit operations."""

    def packed(x):
        return int.from_bytes(np.packbits(x, bitorder='little').tobytes(), 'little')
    if delta == 0:
        a = np.repeat(np.arange(n, dtype='i4'), n)
        b = np.tile(np.arange(n, dtype='i4'), n)

        def view(i):
            left = i - (a < i)
            return (left + (left >= b) - i, a != i)
    elif delta == 2:
        a, b = np.triu_indices(n + 2, 1)

        def view(i):
            j = i + (a <= i)
            return (j + (b <= j) - i, True)
    else:
        assert delta == -2
        a, b = np.triu_indices(n, 1)

        def view(i):
            return (-(a < i).astype('i4') - (b < i), (a != i) & (b != i))
    offset = []
    for i in range(n):
        d, keep = view(i)
        offset.append(tuple(((i + s, mask) for s in range((delta - 2) // 2, (delta + 2) // 2 + 1) if 0 <= i + s < n + delta and (mask := packed(keep & (d == s))))))
    return ((1 << len(a)) - 1, offset)

@lru_cache(256)
def index1(n, delta):
    m = n + delta
    assert delta in (-1, 1)
    a = (1 << max(m, n)) - 1
    p = []
    for i in range(n):
        bottom = (1 << i + int(delta == 1)) - 1
        top = a ^ (1 << i + 1) - 1
        p.append([(j, b) for j, b in ((i + delta, bottom), (i, top)) if b])
    return (a, p)

def one24(gr, n, y, delta, B):
    """A group admits a single substitution if one vertex covers every mismatch."""
    zero, p = index1(n, delta)
    one = zero
    for r in gr:
        conflict = 0
        bad = []
        for i, j in combinations(r, 2):
            o = 0
            for u, mi in p[i]:
                for v, mj in p[j]:
                    if y[u] != y[v]:
                        o |= mi & mj
            if o:
                conflict |= o
                bad.append((i, j, o))
        if not conflict:
            continue
        if B == 2:
            fail = conflict
            if len(r) == 2:
                fail = 0
            else:
                for x in r:
                    away = 0
                    for i, j, q in bad:
                        if x != i and x != j:
                            away |= q
                    fail &= away
                    if not fail:
                        break
            one = one & ~conflict | zero & ~fail
        zero &= ~conflict
        if not (zero or (B == 2 and one)):
            return (B + 1, 0)
    if zero:
        return (1, zero.bit_count())
    if B == 2 and one:
        return (2, one.bit_count())
    return (B + 1, 0)

def alive24(alive, mask):
    if alive.bit_count() < 7:
        while alive:
            lo = alive & -alive
            yield (lo.bit_length() - 1, [g for g, o in mask.items() if o & lo])
            alive -= lo
        return
    n = (alive.bit_length() + 7) // 8
    b = alive.to_bytes(n, 'little')
    M = [(g, o.to_bytes(n, 'little')) for g, o in mask.items()]
    for z in np.flatnonzero(np.frombuffer(b, np.uint8)):
        i = int(z)
        v = b[i]
        while v:
            lo = v & -v
            v -= lo
            yield (8 * i + lo.bit_length() - 1, [g for g, o in M if o[i] & lo])

def test1():
    rng = random.Random(2790)
    for h in range(1550):
        n = rng.randint(1, 30)
        d = rng.choice([-1, 1])
        x = [rng.choice([1, 2, 3, 4, None, None]) for _ in range(n)]
        y = [rng.choice([1, 2, 3]) for _ in range(n + d)]
        for B in (1, 2):
            gr = core_info(x)
            assert one24(gr, n, y, d, B) == exact24(gr, n, y, d, 1, B)
    for h in range(5, 13):
        x = [rng.getrandbits(1 << h) for _ in range(2)]
        a, b = x
        assert list(alive24(a | b, {1: a, 2: b})) == [(i, [q + 1 for q, u in enumerate(x) if u >> i & 1]) for i in range(1 << h) if (a | b) >> i & 1]
    return 3100

def fast24(gr, n, y, delta, g, B):
    if g == 1:
        return one24(gr, n, y, delta, B)
    if g != 2:
        return exact24(gr, n, y, delta, g, B)
    assert B == 2 and len(y) == delta + n
    legal, p = index24(n, delta)
    for r in gr:
        for i, j in combinations(r, 2):
            for a, mi in p[i]:
                good = 0
                for b, mj in p[j]:
                    if y[a] != y[b]:
                        good |= mj
                legal &= ~(mi & good)
            if not legal:
                return (3, 0)
    return (2, legal.bit_count())

def seek24(corpus, x, P, B, delta):
    """Screen locations by a lower bound; verify every surviving legal gap budget."""
    n = len(x)
    m = n + delta
    gset = range(abs(delta), B + 1, 2)
    mask = {g: corpus.possible(P, m, delta, g, B) for g in gset}
    alive = 0
    for W in mask.values():
        alive |= W
    N = alive.bit_count()
    best = []
    if N:
        gr = core_info(x)
        for u, gaps in alive24(alive, mask):
            h, t = corpus.locate(u, m)
            winners = [0, 0, 0]
            d = B + 1
            sl = corpus.a[u:u + m]
            for g in gaps:
                v, w = fast24(gr, n, sl, delta, g, B)
                if v < d:
                    d = v
                    winners = [0, 0, 0]
                if v == d <= B:
                    winners[g] = w
            if d <= B:
                assert sum(winners) > 0
                best.append((h, t, d, *winners))
    return (N, best)

def brute24(x, y, B):
    best = B + 1
    ties = [0, 0, 0]
    n = len(x)
    m = len(y)
    for length in range(min(n, m) + 1):
        g = n + m - 2 * length
        if g > B:
            continue
        for i in combinations(range(n), length):
            for j in combinations(range(m), length):
                q = defaultdict(Counter)
                for a, b in zip(i, j):
                    if x[a]:
                        q[x[a]][y[b]] += 1
                d = g + sum((t.total() - max(t.values()) for t in q.values()))
                if d < best:
                    best = d
                    ties = [0, 0, 0]
                if d == best <= B:
                    ties[g] += 1
    return (best, *ties)

def dict24(x, y):
    best = 10 ** 6
    num = 0
    for values in product(sorted(set(y)), repeat=len(set(x) - {None})):
        w = dict(zip(sorted(set(x) - {None}), values))
        row = list(range(len(y) + 1))
        for a, k in enumerate(x, 1):
            nxt = [a]
            for b, t in enumerate(y):
                nxt.append(min(1 + row[b + 1], 1 + nxt[-1], row[b] + int(bool(k) and w[k] != t)))
            row = nxt
        best = min(best, row[-1])
        num += 1
    return (best, num)

def toy24():
    rng = random.Random(2412)
    cases = dct = cnt = groups = 0
    ds = Counter()
    for r in range(105):
        n = rng.randint(6, 11)
        x = [rng.choice([None, 1, 2, 3]) for _ in range(n)]
        z = core_info(x)
        P = sorted([t[:2] for t in z], key=lambda t: t[1])
        b1 = [rng.randrange(3) for _ in range(rng.randint(n - 3, n + 2))]
        b2 = [rng.randrange(3) for _ in range(n + 4)]
        if r % 3 == 1:
            b2[:n] = [int(k or 1) % 3 for k in x]
        if r % 4 == 0:
            b2.reverse()
        corp = Corpus([b1, b2])
        for B in (1, 2):
            for delta in range(-B, B + 1):
                m = n + delta
                N, found = seek24(corp, x, P, B, delta)
                E = []
                K = 0
                for h, seq in enumerate(corp.books, 1):
                    for u in range(len(seq) - m + 1):
                        y = seq[u:u + m]
                        d, *w = brute24(x, y, B)
                        if d <= B:
                            E.append((h, u + 1, d, *w))
                        if u == 0:
                            cost, t = dict24(x, y)
                            assert min(cost, B + 1) == d
                            dct += t
                            groups += 1
                        K += 1
                        cases += 1
                        ds[d] += 1
                assert found == E and len(E) <= N <= K and (corp.slots(m).bit_count() == K)
                cnt += len(E)
    assert all((ds[i] for i in (0, 1, 2, 3)))
    for X, Y, p, q in (([1, 1, 2, 2, 3, 3], [1, 0, 2, 0, 3, 0], 3, 0), ([1, 1, 2, 2, 3, 3], [4, 4, 4, 4, 4, 4], 0, 1), ([1, 1, 2, 2], [7, 7], 2, 6), ([1] * 4, [2] * 6, 2, 15)):
        assert dict24(X, Y)[0] == p
        d, *v = brute24(X, Y, 2)
        assert d == p and sum(v) == q
    xx = [1, 1, 2, 2, 3, 3, 4, 4]
    P = [(0, 1), (2, 3), (4, 5), (6, 7)]
    for y in ([5, 6] + xx, xx + [5, 6], xx[:4] + [5, 6] + xx[4:], xx[2:], xx[:-2], xx[1:] + [8]):
        C = Corpus([y])
        d = len(y) - 8
        assert seek24(C, xx, P, 2, d)[1] == [(1, 1, *brute24(xx, y, 2))]
    return [cases, cnt, dct, groups, sorted(ds.items())]

def pre24():
    toy = toy24()
    ms, gr = src_all()
    assert ms == PRE24
    W = {'M': mac22(), 'A': load22()}
    for k, T in W.items():
        assert LT24[k] == ls22(T)
    rows = []
    for ed in V:
        for K, B in ((8, 1), (11, 2)):
            for T in ('M', 'A'):
                lens = Counter((j - i + 1 for v, i, j, P in gr[ed][K]))
                for delta in range(-B, B + 1):
                    n = sum((max(0, len(x) - l - delta + 1) * t for l, t in lens.items() for x in W[T]))
                    rows.append([ed, K, T, delta, n])
    return dict(toy=toy, ms=ms, lt=LT24, rows=rows)

def sweep24(tag, sg, pre, part=None):
    ms, gr = src_all()
    assert ms == pre['ms']
    par = {(e, k, t, d): v for e, k, t, d, v in pre['rows']}
    M = (mac22 if tag == 'M' else load22)()
    assert pre['lt'][tag] == ls22(M)
    corpus = Corpus([ch[::sg] for ch in M])
    rows = []
    hits = []
    for ed in V:
        for K, B in ((8, 1), (11, 2)):
            if part and K != part:
                continue
            for delta in range(-B, B + 1):
                cand = total = total_pure = qa = 0
                label = [ed, K, tag, '+' if sg > 0 else '-']
                count = Counter()
                for ix, (v, i, j, P) in enumerate(gr[ed][K]):
                    x = [w for _, w in v[i:j + 1]]
                    n = len(x)
                    m = n + delta
                    nt = len(set(x) - {None})
                    pure = x.count(None) == 0
                    den = corpus.slots(m).bit_count()
                    total += den
                    if pure:
                        total_pure += den
                    N, found = seek24(corpus, x, P, B, delta)
                    cand += N
                    for h, u, d, a, b, c in found:
                        assert a + b + c > 0
                        y = corpus.books[h - 1][u - 1:u - 1 + m]
                        if qa < 2:
                            assert brute24(x, y, B) == (d, a, b, c)
                            qa += 1
                        hits.append([*label, v[i][0], v[j][0], h, u, n, m, n - x.count(None), nt, d, a, b, c])
                        count[d] += 1
                        count['gap'] += int(a == 0)
                        if pure:
                            count[d + 4] += 1
                            count['gapP'] += int(a == 0)
                        assert abs(delta) <= d <= B and (not a or delta == 0) and (not b or abs(delta) == 1)
                assert total == par[ed, K, tag, delta]
                rows.append([*label, delta, total, total_pure, *[count[r + j] if j <= B else -1 for r in (0, 4) for j in range(3)], count['gap'], count['gapP'], cand, qa])
    return dict(rows=rows, hits=hits)

def merged24(D):
    seq = lambda q: sorted(q, key=lambda z: (V.index(z[0]), z[1], 0 if z[2] == 'M' else 1, z[3]))
    rows = seq([r for x in D for r in x['rows']])
    hits = seq([r for x in D for r in x['hits']])
    assert len(rows) == 96 and len({tuple(x[:5]) for x in rows}) == 96
    assert len(set((tuple(x[:10]) for x in hits))) == len(hits)
    for r in rows:
        q = [v for v in hits if v[:4] == r[:4] and v[9] - v[8] == r[4]]
        assert sum((int(not v[13]) for v in q)) == r[13] and sum((int(not v[13] and v[10] == v[8]) for v in q)) == r[14]
        assert len(q) == sum((max(a, 0) for a in r[7:10])) and sum((int(v[10] == v[8]) for v in q)) == sum((max(a, 0) for a in r[10:13]))
        assert all((sum(v[-3:]) > 0 for v in q))
    return dict(rows=rows, hits=hits, sha=h5(''.join((stable(x) for x in hits))), total=sum((v[5] for v in rows)), pure=sum((v[6] for v in rows)), cand=sum((v[-2] for v in rows)))

def alignments24(x, y, b):
    n = len(x)
    m = len(y)
    for g in range(abs(m - n), b + 1, 2):
        d = (g - m + n) // 2
        for dead in combinations(range(n), d):
            ix = [u for j, u in enumerate(x) if j not in dead]
            for extra in combinations(range(m), g - d):
                c = {}
                for u, v in zip(ix, (v for k, v in enumerate(y) if k not in extra), strict=True):
                    if u is not None:
                        f = c.setdefault(u, {})
                        f[v] = f.get(v, 0) + 1
                e = g + sum((sum(a.values()) - max(a.values()) for a in c.values()))
                if e > b:
                    continue
                box = {w: sorted((v for v, t in f.items() if t == max(f.values()))) for w, f in c.items()}
                rep = {u for u, f in c.items() if sum(f.values()) >= 2}
                assert math.prod(map(len, box.values())) <= 2 ** (b - g)
                yield (e, dead, extra, rep, box)

def record24(id, core, tgt, b, exteriors):
    for a, (d, dead, extra, rep, box) in enumerate(alignments24(core, tgt, b), 1):
        assert d == b
        for m, labels in enumerate(product(*box.values()), 1):
            f = dict(zip(box, labels))
            hdr = [len(f), len(rep), len(set(labels)), len({f[s] for s in rep})]
            for h in (16, 32, 64):
                sides = []
                kept = []
                p = set()
                r = set()
                for seq in exteriors:
                    seq = seq[:h]
                    c = e = u = w = i = j = 0
                    for x, y in seq:
                        if x is None:
                            w += 1
                        elif x not in f:
                            u += 1
                        elif y != f[x]:
                            e += 1
                            j += int(x in rep)
                        else:
                            c += 1
                            p.add(x)
                            if x in rep:
                                i += 1
                                r.add(x)
                    sides.extend([len(seq), c, e, u, w])
                    kept.extend([i, j])
                    assert c + e + u + w == len(seq)
                yield [id, a, m, h, list(dead), list(extra), *hdr, *sides, len(p), len({f[t] for t in p}), len(r), len({f[t] for t in r}), *kept]

def qual24(row):
    id, a, m, h, E, H, U, U2, D, D2, l, c, e, u, w, k, f, b, v, z, s, t, r, g, *_ = row
    bits = [h == 32, l == k == 32, min(c, f) >= 1, c + f >= 6, e + b <= 2, t >= 4, g >= 2]
    return sum(list(map(all, [bits[:j + 1] for j in range(len(bits))])))

def toy24H():
    rng = random.Random(372)
    total = count = mv = 0
    for k in range(760):
        n = rng.randrange(2, 7)
        m = n + rng.randrange(-2, 3)
        x = [rng.choice((None, 'a', 'b', 'c')) for _ in range(n)]
        y = [rng.choice('pqr') for _ in range(m)]
        present = list(alignments24(x, y, 2))
        comps = {}
        for size in range(min(n, m) + 1):
            g = n + m - 2 * size
            if g > 2:
                continue
            for keep in combinations(range(n), size):
                u = [x[j] for j in keep]
                sy = list(dict.fromkeys((v for v in u if v is not None)))
                for ky in combinations(range(m), size):
                    v = [y[j] for j in ky]
                    data = []
                    for out in product('pqr', repeat=len(sy)):
                        f = dict(zip(sy, out))
                        fee = g + sum((w is not None and f[w] != t for w, t in zip(u, v)))
                        data.append((fee, out))
                        total += 1
                    z = min(data)[0]
                    if z <= 2:
                        comps[tuple((j for j in range(n) if j not in keep)), tuple((j for j in range(m) if j not in ky))] = (z, {w for w in sy if u.count(w) >= 2}, [out for fee, out in data if fee == z])
        assert len(comps) == len(present)
        for fee, r, t, rep, box in present:
            assert (fee, rep, list(product(*box.values()))) == comps[r, t]
            count += 1
        if not present:
            continue
        b = min((e for e, *_ in present))
        orig = [(rng.choice(['a', 'c', 'd', None]), rng.choice('pqr')) for _ in range(67)]
        for seq in [(orig, orig[::-1]), (orig[:10], [])]:
            rows = list(record24(k, x, y, b, seq))
            seqs = [r for r in rows if r[3] == 32]
            assert len(rows) == 3 * len(seqs) > 0
            for r in seqs:
                _, a, t, _, d, h, *_ = r
                z = tuple(sorted(set((x[j] for j in range(n) if j not in d and x[j] is not None))))
                zs = list(dict.fromkeys((x[j] for j in range(n) if j not in d and x[j] is not None)))
                cost, rep, vals = comps[tuple(d), tuple(h)]
                assert cost == b
                f = dict(zip(zs, vals[t - 1]))
                for i, q in enumerate(seq):
                    dat = [(0 if f[w] == l else 1) if w in f else 2 if w else 3 for w, l in q[:32]]
                    assert [len(dat)] + [dat.count(j) for j in range(4)] == r[10 + 5 * i:15 + 5 * i]
                mv += 1
    fixture = list(zip('abcd' * 8, 'pqrs' * 8))
    pos = list(record24(1, list('aabbccdd'), list('ppqqrrss'), 0, [fixture, fixture]))[1]
    assert qual24(pos) == 7 and pos[20:24] == [4] * 4
    return [total, count, mv]

def score24H(rows, sig):
    """Use a learned dictionary outside the interval without any shift or refit."""
    assert h5(''.join(map(stable, rows))) == sig
    use = [(j, p) for j, p in enumerate(rows, 1) if p[1] == 11 or p[12] == 0 or p[13] == 0]
    ms, gr = src_all()
    assert ms == PRE24
    lookup = {(e, k, v[a][0], v[b][0]): (v, a, b) for e in V for k in KS for v, a, b, P in gr[e][k]}
    libros = {}
    for t in sorted({p[2] for _, p in use}):
        a = (mac22 if t == 'M' else load22)()
        assert ls22(a) == LT24[t]
        for s, inc in [('+', 1), ('-', -1)]:
            libros[t, s] = [w[::inc] for w in a]
    forms = defaultdict(Counter)
    sh = hashlib.sha256()
    out = []
    h0 = []
    for id, p in use:
        e, k, t, sg, b0, b1, chapter, u, n, m, pure, typ, cost, *mult = p
        seq, i, j = lookup[e, k, b0, b1]
        x = [v for _, v in seq]
        y = libros[t, sg][chapter - 1]
        z = u - 1
        core = x[i:j + 1]
        target = y[z:z + m]
        assert len(core) == n and n - core.count(None) == pure and (len(target) == m)
        l = min(64, i, z)
        r = min(64, len(x) - j - 1, len(y) - z - m)
        outside = [list(zip(x[i - l:i][::-1], y[z - l:z][::-1])), list(zip(x[j + 1:j + 1 + r], y[z + m:z + m + r]))]
        cnt = [0] * 3
        for w in record24(id, core, target, cost, outside):
            g = len(w[4]) + len(w[5])
            assert g <= cost
            sh.update(stable(w).encode('ascii'))
            key = [e, t, sg, k, g, int(pure == n)]
            if w[3] != 32:
                continue
            if w[2] == 1:
                cnt[g] += 1
            h0.append(w)
            q = qual24(w)
            for tag in ['all', '|'.join(map(str, key))]:
                f = forms[tag]
                if w[2] == 1:
                    f['placements'] += 1
                f['dict'] += 1
                for z0 in range(2, q + 1):
                    f[str(z0)] += 1
            if q == 7:
                out.append(w)
        assert cnt == mult, (id, cnt, mult)
    for k, grp in forms.items():
        grp['ids'] = len(set((w[0] for w in h0 if k == 'all' or '|'.join(map(str, [rows[w[0] - 1][0], rows[w[0] - 1][2], rows[w[0] - 1][3], rows[w[0] - 1][1], len(w[4]) + len(w[5]), int(rows[w[0] - 1][8] == rows[w[0] - 1][10])])) == k)))
    return dict(sig=sh.hexdigest(), n=len(h0) * 3, table=forms, passrows=out)

def main():
    if len(sys.argv) != 4 or not __debug__:
        raise SystemExit('usage: python3 -B replay.py INPUT_DIR MACER_JSON ALCORPUS_ZIP (without -O)')
    checks = [test1(), toy24H()]
    pre = pre24()
    q = merged24([sweep24(tag, sg, pre) for tag in 'MA' for sg in (1, -1)])
    z = score24H(q.pop('hits'), q['sha'])
    z['n_pass'] = len(z.pop('passrows'))
    print(stable(dict(checks=checks, pre=pre, I=q, H=z)), end='')
if __name__ == '__main__':
    main()
