"""Repeated token constraints on fixed Latin corpora; read-only, offline."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 4:
    raise SystemExit('replay.py INPUTS MACER_JSON ALCORPUS_ZIP')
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
    """Minimal MS intervals with K distinct repeated pure types. Both endpoints are essential."""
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
import bisect, random
for t in ['OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS']:
    os.environ[t] = '1'
import numpy as np
KS = (5, 6, 8)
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

def cost22(G, target, off):
    c = 0
    opt = 1
    for ix in G:
        v = list(Counter((target[off + i] for i in ix)).values())
        n = max(v)
        c += len(ix) - n
        opt *= v.count(n)
    return (c, opt)

def cost_alt(words, x):
    ixs = {}
    freq = Counter()
    for (_, w), y in zip(words, x, strict=True):
        if w:
            ixs[w] = ixs.get(w, 0) + 1
            freq[w, y] += 1
    errs = 0
    multi = 1
    for w, val in ixs.items():
        f = [m for (t, _), m in freq.items() if t == w]
        errs += val - max(f)
        multi *= sum((1 for n in f if n == max(f)))
    return (errs, multi)

class Book:

    def __init__(self, Latin, lim):
        self.chaps = Latin
        self.words = W = [w for ch in Latin for w in ch]
        self.offsets = [0]
        for x in Latin:
            self.offsets.append(self.offsets[-1] + len(x))
        y = {}
        arr = []
        for w in W:
            arr.append(y.setdefault(w, len(y)))
        a = np.array(arr, dtype=np.uint32)

        def bits(A):
            return int.from_bytes(np.packbits(A, bitorder='little').tobytes(), 'little')
        self.matches = [0] + [bits(a[:-k] == a[k:]) for k in range(1, lim)]
        self.masks = mask = [0] * (lim + 1)
        self.count = [0] * (lim + 1)
        for span in range(1, lim + 1):
            mask[span] = sum(((1 << max(len(row) - span + 1, 0)) - 1 << off for off, row in zip(self.offsets, Latin)))
            self.count[span] = mask[span].bit_count()

    def screen(self, L, P):
        """Screen starts by K disjoint pair constraints; c permits at most two violations."""
        m = self.masks[L]
        a = b = c = m
        for u, v in P:
            eq = self.matches[v - u] >> u
            c = c & eq | b
            b = b & eq | a
            a &= eq
            if not c:
                break
        return c

    def unroll(self, mask):
        while mask:
            unit = mask & -mask
            ix = unit.bit_length() - 1
            h = bisect.bisect_right(self.offsets, ix) - 1
            yield (ix, h, ix - self.offsets[h])
            mask ^= unit

def check_toys():
    nr = nt = 0
    for q in range(1, 9):
        for x in product([None, 0, 1], repeat=q):
            v = list(enumerate(({None: None, 0: 'a', 1: 'b'}[u] for u in x)))
            for K in [1, 2]:
                cores = [(i, j) for _, i, j, p in cores22([v], K)]
                assert enumerate_cores(K, [v]) == cores
                for i in range(q):
                    for j in range(i, q):
                        rep = sum((n > 1 for w, n in Counter((w for _, w in v[i:j + 1] if w)).items()))
                        assert (rep >= K) == any((i <= k and h <= j for k, h in cores))
                        nr += 1
                nt += 1
    T = list(map(list, ['ExyX', 'aAAExxyXb', 'axxa', 'AAABBABBB', 'aaxa', 'Aa']))
    errseen = set()
    ef = 0
    for seq in ['xx', 'x?x', 'xxx', 'axayxy', 'axaxbyby', 'xxxxxaaa', 'xx?yyzzy']:
        v = [(i, None if c == '?' else c) for i, c in enumerate(seq)]
        n, ns, g = groups22(v)
        key = list(dict.fromkeys((x for _, x in v if x)))
        for r in [1, -1]:
            lt = [z[::r] for z in T]
            b = Book(lt, 20)
            L = len(v)
            mask = b.screen(L, [a[:2] for a in g])
            pr = set(b.unroll(mask))
            for chapter, S in enumerate(lt):
                for j in range(len(S) - L + 1):
                    ext = S[j:j + L]
                    u = cost22(g, S, j)
                    sol = Counter()
                    for vals in product(sorted(set(ext)), repeat=ns):
                        d = dict(zip(key, vals))
                        cost = sum((w and d[w] != ext[k] or 0 for k, w in v))
                        sol[cost] += 1
                        ef += 1
                    assert (min(sol), sol[min(sol)]) == u == cost_alt(v, ext)
                    errseen.add(u[0])
                    assert ((b.offsets[chapter] + j, chapter, j) in pr) == (sum((ext[x[0]] != ext[x[1]] for x in g)) <= 2)
                    if u[0] <= 2:
                        assert (b.offsets[chapter] + j, chapter, j) in pr
    assert {0, 1, 2, 3}.issubset(errseen)
    v = [(i, c) for i, c in enumerate('abcdefghabcdefgh')]
    for step in (1, -1):
        for d in range(4):
            w = list('0123456701234567')
            for j in range(d):
                w[j] = 'x'
            db = Book([w[:10], w[10:], w[::step]], 16)
            _, i, j, t = next(cores22([v], 8))
            m = db.screen(16, t)
            assert m == (1 << 16 if d < 3 else 0)
            assert cost22(groups22(v)[-1], w, 0) == (d, 2 ** d)
    return [nt, nr, ef, sorted(errseen)]

def pre22():
    data, mats = src_all()
    s = {'ms': data, 'lt': {'A': ls22(load22()), 'M': ls22(mac22())}, 'toys': check_toys()}
    return s

def denseix(mask):
    if not mask:
        return []
    if mask.bit_count() < 5:
        ix = []
        while mask:
            q = mask & -mask
            ix.append(q.bit_length() - 1)
            mask ^= q
        return ix
    t = mask.to_bytes((mask.bit_length() + 63) // 64 * 8, 'little')
    a = np.frombuffer(t, dtype='<u8')
    out = []
    for k in np.flatnonzero(a):
        j = int(k)
        x = int(a[j])
        while x:
            u = x & -x
            out.append((j << 6) + u.bit_length() - 1)
            x ^= u
    assert len(out) == mask.bit_count()
    return out

def vectors(reps, arr, idx):
    """Exact minimum cost over all dictionaries, and number of minimizing dictionaries for hits."""
    M = len(idx)
    ix = np.asarray(idx, dtype=np.int64)
    loss = np.zeros(M, dtype=np.int64)
    multiplicity = np.ones(M, dtype=np.int64)
    for g in reps:
        if len(g) == 2:
            unequal = arr[ix + g[0]] != arr[ix + g[1]]
            loss += unequal
            multiplicity *= 1 + unequal
        else:
            z = arr[ix[:, None] + np.array(g)[None, :]]
            counts = (z[:, :, None] == z[:, None, :]).sum(2)
            most = counts.max(1)
            loss += len(g) - most
            multiplicity *= (counts == most[:, None]).sum(1) // most
    return zip(idx, loss.tolist(), multiplicity.tolist())

def inspect22(L, gr, arr, P, l):
    m = L.screen(l, P)
    ix = denseix(m)
    if not ix:
        return (m, [])
    out = []
    for j in range(0, len(ix), 4096):
        v = ix[j:j + 4096]
        for t, d, k in vectors(gr, arr, v):
            if d <= 2:
                assert (d, k) == cost22(gr, L.words, t)
                h = bisect.bisect_right(L.offsets, t) - 1
                u = t - L.offsets[h]
                assert u + l <= len(L.chaps[h]) and u >= 0
                out.append((t, h + 1, u + 1, d, k))
    return (m, out)

def ids(L):
    ct = {}
    return np.array([ct.setdefault(x, len(ct)) for x in L.words], dtype=np.int32)

def try22v():
    seed = random.Random(761)
    rep = 0
    checked = 0
    for i in range(1000):
        a = seed.getrandbits(513 if i < 800 else 4192)
        if i >= 800:
            a &= seed.getrandbits(a.bit_length()) & seed.getrandbits(a.bit_length())
        z = denseix(a)
        assert sum((1 << j for j in z)) == a and z == sorted(set(z))
    for leng in range(4, 23):
        for src in ['xxyyzzww' * (leng // 8 + 1), 'x' * leng, 'xyxyzzy' * 4, 'xxzz' * 7]:
            v = [(j, c) for j, c in enumerate(src[:leng])]
            G = groups22(v)[2]
            L = Book([[seed.randrange(3) for _ in range(53)] for t in range(5)], 30)
            P = [q[:2] for q in G]
            m, R = inspect22(L, G, ids(L), P, leng)
            truth = []
            for h, c in enumerate(L.chaps):
                for u in range(len(c) - leng + 1):
                    ta = L.offsets[h] + u
                    d, k = cost_alt(v, c[u:u + leng])
                    if d <= 2:
                        truth.append((ta, h + 1, u + 1, d, k))
                    checked += 1
            assert R == truth
            rep += 1
    return [1000, rep, checked]

def run22v(pre, tag):
    ms, B = src_all()
    assert ms == pre['ms']
    out = []
    Q = []
    X = hashlib.sha256()
    X.update(b'{"rows":[')
    nr = 0
    top = max((j - i + 1 for Z in B.values() for x in Z.values() for v, i, j, P in x))
    W = (mac22 if tag == 'M' else load22)()
    assert pre['lt'][tag] == ls22(W)
    checks = []
    for sign in [1, -1]:
        L = Book([ch[::sign] for ch in W], top)
        T = ids(L)
        for e in V:
            for K in KS:
                sl = [0, 0]
                cnt = [[0] * 3 for _ in range(2)]
                seen = 0
                supp = 0
                maxk = 0
                qa = 0
                line = hashlib.sha256()
                prefix = [e, K, tag, '+' if sign == 1 else '-']
                for j0, (v, i, j, P) in enumerate(B[e][K]):
                    w = v[i:j + 1]
                    n, nt, gr = groups22(w)
                    l = len(w)
                    assert len(gr) == K
                    modepure = int(n == l)
                    m, rows = inspect22(L, gr, T, P, l)
                    seen += m.bit_count()
                    N = L.count[l]
                    sl[0] += N
                    sl[1] += N * modepure
                    assert N == sum((max(len(a) - l + 1, 0) for a in W))
                    supp += int(bool(rows))
                    maxk = max(maxk, len(rows))
                    for t, h, u, d, k in rows:
                        assert d >= sum((L.words[t + a] != L.words[t + b] for a, b in P))
                        if j0 % 121 == 0 or d < 2 or K == 8:
                            assert (d, k) == cost_alt(w, L.chaps[h - 1][u - 1:u - 1 + l])
                        cnt[0][d] += 1
                        cnt[1][d] += modepure
                        record = [w[0][0], w[-1][0], h, u, l, n, nt, k, d]
                        line.update(stable(record).encode())
                        X.update(((',' if nr else '') + stable(prefix + record).strip()).encode())
                        nr += 1
                        if d == 0 or K == 8:
                            Q.append(prefix + record)
                    if j0 % 121 == 0:
                        for h, x in enumerate(L.chaps):
                            if len(x) < l:
                                continue
                            for y in {0, len(x) - l}:
                                t = L.offsets[h] + y
                                assert m >> t & 1 == int(sum((x[y + a] != x[y + b] for a, b in P)) <= 2)
                                qa += 1
                        h = max(range(len(W)), key=lambda j: len(W[j]))
                        x = L.chaps[h]
                        beta = m >> L.offsets[h] & (1 << min(1100, len(x) - l + 1)) - 1
                        for y in range(min(1100, len(x) - l + 1)):
                            d = sum((len(g) - max(Counter((x[y + u] for u in g)).values()) for g in gr))
                            assert d > 2 or beta >> y & 1
                            qa += 1
                c = [*prefix, len(B[e][K]), *sl, *cnt[0], *cnt[1], seen, qa]
                checks.append(c)
                out.append(c + [supp, maxk, line.hexdigest()])
    X.update(b']}\n')
    return dict(meta=out, rows=Q, raw=checks, all_sha=X.hexdigest(), all_rows=nr)
HREC = {'IT': {'5': [3406, 16, 113, 3255, 178, 129704, '79aee84974dad65f3ab2ec851bcf1e0b753b082fe32e37f602eb2680a5e55226'], '6': [3276, 18, 129, 3118, 168, 142306, '48edd9b6f6ddd3783c96e32de9245b7d33261ce20316cfd5bf3981619b2b653c'], '8': [2965, 26, 146, 2802, 140, 159758, 'bdc804ad8ef68c2f141ee0126653ab12879350d4e1dca8d4a4d783616b652825'], 'base': [278, 33455, 615, 33383]}, 'RF': {'5': [3194, 16, 121, 1625, 172, 122742, '224072f347b08a3f41469e31d0dcf9c7d108f3de266a8f02aa76f7e7d4b2806a'], '6': [3051, 18, 128, 1374, 156, 134175, '51bfdfa08851d4a1a7e53a403e5c75ebc048145db3cecc764a32829de9b5bd1d'], '8': [2782, 27, 136, 967, 125, 151365, 'eb24f0e05212acd30522a7d235f65349a45847a0dc5427d64b7e3b8d7f389a1a'], 'base': [280, 33002, 602, 32425]}, 'ZL': {'5': [2766, 16, 119, 126, 164, 103436, 'cd990746b12d69dc0aa791d0bfe4b49d1dd74b26277e8d0d9f55f30b513957f0'], '6': [2632, 18, 126, 68, 142, 112404, 'efbeaea17ada98db5ce894af704ee7015e00e652eb672fd1620b3d2b212763cb'], '8': [2361, 27, 145, 24, 119, 124517, '4108ecd6bf181b5206a99eb49d53ca309de57d21416da7608ca376d3da66ce12'], 'base': [280, 31585, 574, 28491]}}
LREC = [5, 960420, [146680, 137721, 409231, 202330, 64458], 'c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8', '4bc8df187dee044840ecabac6ba14df25862b86224ae093cd7238454c7ad23cc']
HDIGEST = '46a4210f1cf0bd9085a0649945b2edff504063c4a2f23bf47c599a4313e71eb7'

def scores(words, lat):
    d = {}
    for w, p in zip(words, lat, strict=True):
        if w:
            d.setdefault(w, Counter())[p] += 1
    total = err = rep = 0
    meet = {}
    for w, ct in d.items():
        t = ct.total()
        v = max(ct.values())
        total += t
        rep += int(t >= 2)
        err += t - v
        meet[w] = sorted((q for q, y in ct.items() if y == v))
    return ((err, math.prod(map(len, meet.values())), rep, total, len(d)), meet, {w for w, ct in d.items() if ct.total() >= 2})

def sources(HROWS):
    assert h5(stable(HROWS)) == HDIGEST
    m, G = src_all()
    assert m == HREC
    A = load22()
    assert ls22(A) == LREC
    T = {(h, '+'): v for h, v in enumerate(A, 1)}
    T.update({(h, '-'): v[::-1] for h, v in enumerate(A, 1)})
    B = {(e, k, v[i][0], v[j][0]): (v, i, j) for e in V for k, a in G[e].items() for v, i, j, _ in a}
    R = []
    Q = Counter()
    for id, (ed, k, tag, d, a, b, h, u, l, n, nt, p, c) in enumerate(HROWS, 1):
        v, i, j = B[ed, k, a, b]
        z = T[h, d]
        Q[k] += 1
        assert tag == 'A' and (k == 8 or c == 0) and (c <= 2) and (len(z) >= u - 1 + l)
        assert j + 1 - i == l and 1 <= p <= 4
        left = min(i, u - 1)
        right = min(len(v) - j - 1, len(z) - (u - 1 + l))
        x = [w for _, w in v[i - left:j + 1 + right]]
        y = z[u - 1 - left:u - 1 + l + right]
        assert len(x) == len(y) == left + l + right
        assert scores(x[left:left + l], y[left:left + l])[0] == (c, p, k, n, nt)
        R.append((id, x, y, left, left + l))
    assert Q == {5: 774, 6: 65, 8: 595}
    return R

class State:

    def __init__(self):
        self.c = {}
        self.best = {}
        self.mult = {}
        self.count = {}
        self.d = 0
        self.u = 1
        self.k = 0
        self.n = 0

    def put(self, w, y):
        if not w:
            return
        self.n += 1
        c = self.c[w, y] = self.c.get((w, y), 0) + 1
        self.count[w] = self.count.get(w, 0) + 1
        if self.count[w] == 2:
            self.k += 1
        prev = self.best.get(w, 0)
        if c > prev:
            assert c == prev + 1
            self.u //= self.mult.get(w, 1)
            self.mult[w] = 1
            self.best[w] = c
        else:
            self.d += 1
            if c == prev:
                self.u //= self.mult[w]
                self.mult[w] += 1
                self.u *= self.mult[w]

    def snap(self):
        return [self.d, self.u, self.k, self.n, len(self.count)]

def expand(id, x, y, i, j):
    """Refit on both flanks. The minimum substitution count never decreases on extension."""
    for L in range(i + 1):
        q = State()
        for h in range(i - L, j):
            q.put(x[h], y[h])
        if q.d > 2:
            break
        for R in range(len(x) - j + 1):
            if R:
                q.put(x[j + R - 1], y[j + R - 1])
            if q.d > 2:
                break
            yield [id, L, R, *q.snap()]

def maps(x, y, i, j):
    (d, p, *_), opt, rep = scores(x[i:j], y[i:j])
    assert d <= 2 and p <= 4
    for val in product(*opt.values()):
        yield (dict(zip(opt, val)), rep)

def transfer(id, x, y, i, j):
    """Never refit the dictionary outside the seed. Test all ties on 16/32/64 positions."""
    for m, (f, rep) in enumerate(maps(x, y, i, j), 1):
        D = len(set(f.values()))
        D2 = len({f[t] for t in rep})
        for h in (16, 32, 64):
            hit = set()
            hit2 = set()
            sides = []
            sb = []
            for side in (range(max(0, i - h), i), range(j, min(j + h, len(x)))):
                a = b = u = w = r = s = 0
                for v in side:
                    z = x[v]
                    if not z:
                        w += 1
                    elif z not in f:
                        u += 1
                    elif f[z] != y[v]:
                        b += 1
                        s += int(z in rep)
                    else:
                        hit.add(z)
                        a += 1
                        if z in rep:
                            hit2.add(z)
                            r += 1
                assert a + b + u + w == len(side)
                sides.extend([len(side), a, b, u, w])
                sb.extend([r, s])
            yield [id, m, h, D, D2, *sides, len(hit), len({f[t] for t in hit}), len(hit2), len({f[t] for t in hit2}), *sb]

def ok(x):
    id, m, h, D, D2, n, a, b, u, w, N, A, B, U, W, c, s, c2, s2, *_ = x
    return h == 32 and n == N == 32 and (min(a, A) >= 1) and (a + A >= 6) and (b + B <= 2) and (s >= 4) and (s2 >= 2)

def toy():
    rng = random.Random(22067)
    n = r = keys = flanks = 0
    for z in range(212):
        L = rng.randrange(4)
        M = rng.randrange(1, 7)
        R = rng.randrange(5)
        x = [rng.choice((None, 1, 2, 3, 4)) for _ in range(L + M + R)]
        y = [rng.choice(('u', 'v', 'w')) for _ in x]
        if z % 2:
            y = y[::-1]
        good = []
        fref = None
        for a in range(L + 1):
            for b in range(R + 1):
                X = x[L - a:L + M + b]
                Y = y[L - a:L + M + b]
                R1 = Counter((i for i in X if i))
                best = 99
                winners = []
                for q in product(('u', 'v', 'w'), repeat=len(R1)):
                    fun = dict(zip(R1, q))
                    cost = sum((1 for i, j in zip(X, Y) if i and fun[i] != j))
                    if cost < best:
                        best = cost
                        winners = []
                    if cost == best:
                        winners.append(fun)
                    keys += 1
                rep = {v for v, k in R1.items() if k >= 2}
                if best <= 2:
                    good.append([1, a, b, best, len(winners), len(rep), R1.total(), len(R1)])
                if not a and (not b) and (best <= 2):
                    fref = [(v, rep) for v in winners]
                n += 1
        assert list(expand(1, x, y, L, L + M)) == good
        if fref is not None:
            assert list(maps(x, y, L, L + M)) == fref
            for row in transfer(1, x, y, L, L + M):
                _, m, h, d, e, *t = row
                f, rep = fref[m - 1]
                H = set()
                sides = []
                sq = []
                for xx, yy in ((x[:L], y[:L]), (x[L + M:], y[L + M:])):
                    seen = [(a, b) for a, b in zip(xx, yy) if a in f]
                    rr = [a for a, b in seen if f[a] == b]
                    H.update(rr)
                    sides.extend([len(xx), len(rr), len(seen) - len(rr), len(xx) - len(seen) - xx.count(None), xx.count(None)])
                    sq.extend([sum((a in rep for a in rr)), sum((a in rep for a, b in seen if f[a] != b))])
                out = lambda v: len({f[a] for a in v})
                assert d == out(f) and e == out(rep)
                assert t == [*sides, len(H), out(H), len(H & rep), out(H & rep), *sq]
                flanks += 1
        r += 1
    x = [1, 2, 3, 4, 1, 2, 3, 4] * 20
    y = x[:]
    result = list(transfer(1, x, y, 64, 96))
    assert [ok(v) for v in result] == [False, True, False] and result[1][6] == 32
    assert not any((ok(v) for v in transfer(1, x, [1] * 160, 64, 96)))
    return [r, n, keys, flanks]

def freezeH(HROWS):
    tested = toy()
    a = sources(HROWS)
    return dict(test=tested, n=len(a), source=h5(stable(HROWS)), anchors=sum((i + len(x) - j for id, x, y, i, j in a)), extent=h5(stable([[id, i, j, len(x)] for id, x, y, i, j in a])))
H_LOCK = {'anchors': 409946, 'extent': '2647e1c9a074590de0857240c8a43ad7b8c4e6ba5927e99460c93dfc3be00e76', 'n': 1434, 'source': '46a4210f1cf0bd9085a0649945b2edff504063c4a2f23bf47c599a4313e71eb7', 'test': [212, 1692, 54620, 873]}

def runH(HROWS):
    assert freezeH(HROWS) == H_LOCK
    A = sources(HROWS)
    shaE = hashlib.sha256()
    shaT = hashlib.sha256()
    ext = {}
    tr = {}
    gg = {}

    def digest(h, x):
        h.update(stable(x).encode())
    for rid, x, y, i, j in A:
        ed, K, src, dr, f0, f1, book, u, l, n, t, p, d = HROWS[rid - 1]
        category = ('all', 'k' + str(K), 'k' + str(K) + ':' + ed + dr, ed)
        fe = 0
        ld = 0
        for row in expand(rid, x, y, i, j):
            z, L, R, c, m, k, n2, t2 = row
            n3 = L + R + l
            assert z == rid and m <= 4 and (n2 <= n3) and (d <= c) and (k >= K)
            digest(shaE, row)
            if fe == 0 or fe % 29 == 5:
                assert scores(x[i - L:j + R], y[i - L:j + R])[0] == tuple(row[3:])
            fe += 1
            for rule in ('keep', 'flex'):
                if rule == 'keep' and c > d:
                    continue
                for tag in category:
                    for purity in ('full', 'pure') if n3 == n2 else ('full',):
                        st = ext.setdefault(tag + ':' + rule + ':' + purity, [0, set(), set(), [0, 0, 0], [0, 0, 0], 0, 0, 0])
                        st[0] += 1
                        st[1].add(rid)
                        if min(L, R) > 0:
                            st[2].add(rid)
                        a = (rid, L, R, c, m, k, n3, n2)
                        for idx, q in ((3, n3), (4, k)):
                            if st[idx][0] < q:
                                st[idx] = [q, 0, a]
                            if st[idx][0] == q:
                                st[idx][1] += 1
                        st[5] = max(st[5], min(L, R))
                        st[6] += int(c == 0)
                        st[7] += int(L + R > 0)
        assert fe
        for row in transfer(rid, x, y, i, j):
            digest(shaT, row)
            ld += 1
            z, q, h, D, D2, nL, okL, eL, uL, wL, nR, okR, eR, uR, wR, c1, t1, c2, t2, a, b, g, r = row
            assert z == rid and q <= p and (nL == min(i, h)) and (nR == min(len(x) - j, h))
            assert c1 <= okL + okR and t1 <= c1 and (t2 <= c2) and (c2 <= a + g) and (a <= okL) and (g <= okR)
            hit = okL + okR
            err = eL + eR
            for key in category:
                st = tr.setdefault(key + ':' + str(h), dict(n=0, full=0, correct=0, errors=0, unknown=0, wild=0, s1=0, s2=0, c2=0, e2=0, both=0, possible=0, best_match=0, best_types=0, best_rep=0, best_passing_types=0, top_sample=None, both6=0, pass_n=0))
                st['n'] += 1
                st['correct'] += hit
                st['errors'] += err
                st['unknown'] += uL + uR
                st['wild'] += wL + wR
                st['c2'] += a + g
                st['e2'] += b + r
                st['s1'] += int(D2 == 1)
                st['s2'] += int(D2 == 2)
                st['best_types'] = max(st['best_types'], t1)
                st['best_rep'] = max(st['best_rep'], t2)
                if hit > st['best_match']:
                    st['best_match'] = hit
                    st['top_sample'] = row
                if nL == nR == h:
                    st['full'] += 1
                    if min(okL, okR) > 0:
                        st['both'] += 1
                        st['both6'] += int(hit >= 6)
                        if err <= 2:
                            st['possible'] += int(hit >= 6)
                            st['best_passing_types'] = max(st['best_passing_types'], t1)
                if ok(row):
                    st['pass_n'] += 1
            if ok(row):
                gg[str(rid) + ':' + str(q)] = row
        assert ld == 3 * p
    for tag, a in ext.items():
        a[1] = len(a[1])
        a[2] = len(a[2])
    for h in (16, 32, 64):
        assert tr['all:' + str(h)]['n'] == sum((t[-2] for t in HROWS))
    return dict(lex_sha=shaT.hexdigest(), range_sha=shaE.hexdigest(), extended=ext, transfer=tr, gate=gg)

def summaryWH():
    pre = pre22()
    assert pre['ms'] == HREC and pre['lt']['A'] == LREC
    v = try22v()
    out = {}
    for tag in ('M', 'A'):
        o = run22v(pre, tag)
        if tag == 'M':
            assert not o['rows']
        out[tag] = dict(cells=o['meta'], hit_sha=o['all_sha'], n_hits=o['all_rows'], seeds=len(o['rows']))
        if tag == 'A':
            HROWS = o['rows']
    book = runH(HROWS)
    tr = {k: {name: num for name, num in c.items() if name != 'top_sample'} for k, c in book['transfer'].items() if k.startswith('all:')}
    ex = {k: [*c[:3], c[3][:2], c[4][:2], *c[5:]] for k, c in book['extended'].items() if k.startswith(('all:', 'k8:'))}
    nt = sum((s[5] for z in out.values() for s in z['cells']))
    npure = sum((s[6] for z in out.values() for s in z['cells']))
    return {'counts': [nt, npure], 'base': pre, 'w_tests': v, 'w': out, 'h_seeds': H_LOCK, 'h_transfer': tr, 'h_extent': ex, 'h_pass': len(book['gate']), 'h_lex_sha': book['lex_sha'], 'h_ext_sha': book['range_sha']}
if __name__ == '__main__':
    print(json.dumps(summaryWH(), sort_keys=True, indent=2))
