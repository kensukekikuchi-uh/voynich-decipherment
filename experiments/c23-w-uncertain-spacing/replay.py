from pathlib import Path
import csv, json, re, hashlib, sys, math
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
assert len(sys.argv) == 2, 'usage: python3 -I -B audit.py PATH_TO_TRANSCRIPT_ROOT'
if not __debug__:
    raise SystemExit('Assertions must be enabled')
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
FNS = {'ZL': 'ZL3b-n.txt', 'IT': 'structure/IT2a-n.txt', 'RF': 'calendar/RF1b-er.txt'}
for e, h in zip(FNS, ['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5', 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
    assert h5((R / FNS[e]).read_bytes()) == h

def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
H = {}
for ln in (R / 'ZL3b-n.txt').read_text().splitlines():
    a = re.match('^<(f\\d+[rv]\\d*)>\\s+<!', ln)
    if a:
        H[a[1]] = dict(re.findall('\\$(\\w)=([\\w?@]+)', ln))

def unit(u):
    if u.startswith('qok'):
        return 'Q'
    if u.startswith('ok'):
        return 'K'
    if u.startswith('ot'):
        return 'O'
    if any((p in u for p in ('chedy', 'shedy', 'chey', 'shey'))):
        return 'C'
    if 'aiin' in u or 'ain' in u:
        return 'A'
    return 'X'
from typing import NamedTuple
from itertools import combinations
from math import comb
sys.set_int_max_str_digits(50000)

class Word(NamedTuple):
    k: str
    f: str
    p: str
    q: str
    loc: str
    g: int
    i: int
    n: int
    w: str
    c: str
    first: str
    last: str
    le: int

def token(f, n, g, i, w, j, t):
    loc = f + '.' + n
    k = loc + '.w' + str(j + 1)
    p = H[f]['Q'] + H[f]['B']
    good = bool(re.fullmatch('[a-z]+', w))
    a = letters(w) if good else ('?',)
    if good:
        assert ''.join(a) == w
    return Word(k, f, p, H[f]['Q'], loc, g, i, t, w, unit(w) if good else '-', a[0], a[-1], len(a) if good else 0)

def raw07(e):
    allpos = {}
    loci = set()
    for no, line in enumerate((R / FNS[e]).read_text().splitlines(), 1):
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', line)
        if not m:
            continue
        f, n, s = m.groups()
        assert (f, n) not in loci
        loci.add((f, n))
        j = 0
        for g, seg in enumerate(re.split('<[-~]>', s)):
            v = [t for t in re.split('[.\\s]+', re.sub('<[^>]*>', '', seg)) if t]
            for i, w in enumerate(v):
                z = token(f, n, g, i, w, j, len(v))
                assert z.k not in allpos
                allpos[z.k] = z
                j += 1
    return (list(allpos.values()), len(loci))
import os, string, bisect
import decimal as dec
from functools import cache
import decimal as dec
abc = string.ascii_lowercase
MS = 'BLRNFO'
KK = tuple(abc) + tuple((a + b for a in abc for b in abc))
Kidx = {k: j for j, k in enumerate(KK)}
cmpr = 'BLRFO'

def edge(w):
    return w if len(w) < 2 else w[0] + w[-1]

def hv(a, b):
    x = letters(a)
    y = letters(b)
    return (('', ''), (x[-1], ''), ('', y[0]), (x[-1], y[0]), (x[0], y[-1]), (y[0], x[-1]))

def runs(ed):
    return from_x(raw07(ed)[0])

def from_x(X):
    prev = None
    RS = []
    for x in X:
        if x.c == '-':
            prev = None
            continue
        gid = (x.f, x.loc, x.g)
        if prev != gid:
            RS.append([])
        RS[-1].append(x)
        prev = gid
    return tuple([[r for r in RS if int(r[0].p[1:]) % 2 == a] for a in [1, 0]])

def edge_counts(ed):
    o = []
    for L in runs(ed):
        tags = [[w.k, w.p, w.i, w.n] for r in L for w in r]
        l = sum(map(len, L))
        m = len(L)
        p = sum((max(len(x) - 2, 0) for x in L))
        t = Counter((sum((int(x.i % 2 == 1) for x in r[1:-1])) for r in L))
        u = Counter((sum((int(x.i % 2 == 0) for x in r[1:-1])) for r in L))
        o.append([l, m, l - m, p, max(map(len, L)), max(t), max(u), [sum((v for k, v in c.items() if k >= 2)) for c in [t, u]], h5(stable(tags))])
    return o

class Body:

    def __init__(self, S):
        self.hist = {}
        self.dist = {}
        self.L = defaultdict(Counter)
        self.R = defaultdict(Counter)
        V = Counter()
        self.states = set()
        self.J = set()
        for a, t, b in S:
            V[t] += 1
            j = t[-1]
            for mode, (x, y) in zip(MS, hv(a, b)):
                if x:
                    self.L[mode, x][t[0]] += 1
                if y:
                    self.R[mode, y][t[-1]] += 1
            for l in range(1, len(t)):
                r = ('^' + t[:l])[-3:]
                c = 0 if l == len(t) - 1 else ord(t[l]) - 96
                for i in range(len(r) + 1):
                    h = r[len(r) - i:]
                    self.states.add(h)
                    self.J.add((j, h))
                    for z in [('', h), (j, h)]:
                        freq = self.hist.setdefault(z, [0] * 27)
                        freq[c] += 1
        self.V = V
        self.N = n = len(S)
        self.type = Counter((edge(t) for a, t, b in S))
        self.si = s = sum((len(t) == 1 for a, t, b in S))
        self.I = C = Counter((t[0] for a, t, b in S))
        self.E = D = Counter((t[-1] for a, t, b in S))
        self.bs = bs = []
        den = (n + 2) * (n + 26) ** 2
        for k in KK:
            i = k[0]
            j = k[-1]
            m = (s + 1) * (C[i] + 1) * (n + 26) if len(k) == 1 else (n + 1 - s) * (C[i] + 1) * (D[j] + 1)
            bs.append(self.type[k] * den + 64 * m)
        assert sum(bs) == (n + 64) * den and min(bs) > 0
        self.entries = {}
        self.factors = {}

    def plane(self, h, j):
        key = (j, h)
        if key not in self.dist:
            P = [1] * 27
            den = 27
            for k in range(len(h) + 1):
                hh = h[len(h) - k:]
                for y in ('', j):
                    d = self.hist.get((y, hh))
                    if d is None:
                        continue
                    P = [x * den + 16 * n for x, n in zip(d, P)]
                    den *= sum(d) + 16
            g = math.gcd(*P)
            assert den == sum(P) and min(P) > 0
            P = [i // g for i in P]
            den //= g
            ray = tuple(sorted(((P[i + 1], c) for i, c in enumerate(abc)), reverse=True))
            self.dist[key] = (den, tuple(P), ray)
        return self.dist[key]

    def cond(self, w):
        top = bot = 1
        for l in range(1, len(w)):
            d, v, c = self.plane(('^' + w[:l])[-3:], w[-1])
            x = 0 if l + 1 == len(w) else ord(w[l]) - 96
            top *= v[x]
            bot *= d
        return Fraction(top, bot)
from itertools import accumulate, permutations
alph = '$' + abc
QBASE = 1 << 80
TMAX = 1 << 112
HALF = TMAX >> 1
QTR = TMAX >> 2

def oi(c):
    return ord(c) - 97

def flip(run, mode):
    return run[::-1] if mode == 'T' else run

def table(tr, mode):
    N = 0
    A = [0] * 26
    C = [0] * 26
    Z = [[0] * 26 for _ in abc]
    for x in tr:
        run = flip(x, mode)
        for a, b in zip(run, run[1:]):
            i = oi(b[0])
            j = oi(a[-1])
            A[j] += 1
            C[i] += 1
            Z[j][i] += 1
            N += 1
    W = [[4096] * 26 for _ in abc]
    if mode != 'B' and N:
        for j in range(26):
            for i in range(26):
                D = A[j] * C[i] + N
                W[j][i] = max(1, (2 * (1 + Z[j][i]) * N * 4096 + D) // (D * 2))
    return (W, Z)

def quant(P):
    n = sum(P)
    d = len(P)
    x = QBASE - d
    a = tuple((i + x * z // n for i, z in enumerate(accumulate(P, initial=0))))
    assert a[-1] == QBASE and min(P) > 0
    return a

def makebody(tr):
    return Body([(w, w, w) for t in tr for w in t])
import os, random
from decimal import Decimal

def ints(P):
    c = quant(P)
    v = [b - a for a, b in zip(c, c[1:])]
    assert min(v) > 0 and sum(v) == QBASE
    return tuple(v)

class Lang23:

    def __init__(self, tr):
        self.I = {}
        self.cfg = {}
        self.M = makebody(tr)
        self.first = ints(self.M.bs)
        n = self.M.N
        r = len(tr)
        assert n > r
        learned = {}
        for m in 'BFV':
            W, _ = table(tr, 'T' if m == 'V' else m)
            w = []
            for j in range(26):
                s = [b * W[j][oi(k[0])] for b, k in zip(self.M.bs, KK)]
                w.append(ints([r * sum(s)] + [(n - r) * v for v in s]))
            self.cfg[m] = w
            learned[m] = {'W': h5(stable(W)), 'Q': h5(stable(w))}
        self.signature = {'b': h5(stable(self.M.bs)), 'i': h5(stable(sorted(self.M.hist.items()))), 'q0': h5(stable(self.first)), 'kernels': learned}

    def interior(self, h, end):
        sig = (h, end)
        if sig not in self.I:
            self.I[sig] = ints(self.M.plane(h, end)[1])
        return self.I[sig]

    def components(self, x):
        out = []
        m = len(x)
        for start in range(m):
            row = [(Kidx[x[start]], 1)]
            products = {}
            updated = {}
            for end in range(start + 1, m):
                z = x[end]
                j = updated.get(z, start + 1)
                v = products.get(z, 1)
                while j < end:
                    h = ('^' + x[max(j - 3, start):j])[-3:]
                    v *= self.interior(h, z)[oi(x[j]) + 1]
                    j += 1
                updated[z] = end
                products[z] = v
                h = ('^' + x[max(end - 3, start):end])[-3:]
                row.append((Kidx[x[start] + z], v * self.interior(h, z)[0]))
            out.append(row)
        return out

    def layout(self, x, comp, mode):
        arr = []
        for i, row in enumerate(comp):
            w = self.cfg[mode][oi(x[i - 1])] if i else self.first
            arr.append([v * w[k + int(i > 0)] for k, v in row])
        return (arr, self.cfg[mode][oi(x[-1])][0])

    def direct(self, x, mode, cuts):
        last = 0
        z = 1
        for j in range(1, len(x) + 1):
            if j < len(x) and cuts[j - 1] == '0':
                continue
            w = x[last:j]
            k = Kidx[edge(w)]
            z *= self.first[k] if not last else self.cfg[mode][oi(x[last - 1])][k + 1]
            for j0 in range(1, len(w)):
                h = ('^' + w[:j0])[-3:]
                q = 0 if j0 == len(w) - 1 else oi(w[j0]) + 1
                z *= self.interior(h, w[-1])[q]
            last = j
        return z * self.cfg[mode][oi(x[-1])][0]

def solve23(A, stop):
    m = len(A)
    S = [1] + [0] * m
    V = S.copy()
    T = S.copy()
    code = [0] * (m + 1)
    for j in range(1, m + 1):
        for i in range(j):
            a = A[i][j - i - 1]
            S[j] += a * S[i]
            gain = a * V[i]
            tag = code[i] | int(i > 0) << m - i
            if gain > V[j]:
                V[j] = gain
                T[j] = T[i]
                code[j] = tag
            elif gain == V[j]:
                T[j] += T[i]
                code[j] = min(code[j], tag)
    D = [0] * m + [stop]
    bp = D.copy()
    cnt = [0] * m + [1]
    bits = [''] * (m + 1)
    for i in range(m - 1, -1, -1):
        for j in range(i + 1, m + 1):
            a = A[i][j - i - 1]
            D[i] += a * D[j]
            gain = a * bp[j]
            if gain >= bp[i]:
                tag = '0' * (j - i - 1) + ('1' if j < m else '') + bits[j]
                if gain > bp[i]:
                    bp[i] = gain
                    cnt[i] = cnt[j]
                    bits[i] = tag
                else:
                    cnt[i] += cnt[j]
                    bits[i] = min(bits[i], tag)
    assert D[0] == S[m] * stop and cnt[0] == T[m] and (bp[0] == V[m] * stop)
    assert len(bits[0]) == m - 1 and int('0' + bits[0], 2) << 1 == code[m]
    marg = [S[i] * D[i] for i in range(1, m)]
    assert all((0 < v < D[0] for v in marg))
    return (bits[0], bp[0], D[0], cnt[0], marg)

def exams23():
    lines = [['a', 'baa', 'ac'], ['a', 'aac', 'cb'], ['a'], ['b', 'ea', 'bcz', 'i'], ['b', 'foo', 'bar'], ['y', 'dog', 'and', 'cat', 'a', 'dog', 'ou']]
    c = Lang23(lines)
    nq = 0
    npath = 0
    for x in ['a', 'b', 'ee', 'aba', 'abaaba', 'eabcacab', 'xzyactrp', 'kalaoomeh', 'aaaaiinaaar', 'qokainyyiin']:
        p = c.components(x)
        for mode in 'BFV':
            A, s = c.layout(x, p, mode)
            bit, maxv, part, n, pm = solve23(A, s)
            test = {''.join(b): c.direct(x, mode, ''.join(b)) for b in product('01', repeat=len(x) - 1)}
            win = [k for k, v in test.items() if v == max(test.values())]
            assert maxv == max(test.values()) and bit == min(win) and (len(win) == n) and (part == sum(test.values()))
            assert pm == [sum((v for k, v in test.items() if k[i] == '1')) for i in range(len(x) - 1)]
            nq += 1
            npath += len(test)
    for m in range(1, 13):
        A = [[1] * (m - j) for j in range(m)]
        z = solve23(A, 1)
        assert z == ('0' * (m - 1), 1, 1 << m - 1, 1 << m - 1, [1 << m - 2] * (m - 1) if m > 1 else [])
    return dict(toys=nq, paths=npath, constant=12)

def X23(ed):
    a, b = runs(ed)
    tr = [[z.w for z in r] for r in a]
    L = [[''.join((z.w for z in r)), r[0].p, r[0].q] for r in b]
    assert all((x == (lambda w: ''.join(w))(list(x)) == ''.join([x]) for x, p, q in L))
    assert set((t[0].p for t in a)).isdisjoint(set((p for x, p, q in L)))
    st = [[p, q, h5(x)] for x, p, q in L]
    return (Lang23(tr), L, h5(stable(st)))

def prep23():
    expected = json.loads(C23_COUNTS)
    ans = {}
    for e in FNS:
        model, X, stamp = X23(e)
        lens = [len(x) for x, p, q in X]
        assert stamp == expected[e][-1]
        assert [len(X), max(lens), sum(lens), sum((x - 1 for x in lens))] == expected[e][2:6]
        assert sum((x * (x + 1) // 2 for x in lens)) == expected[e][8]
        ans[e] = dict(layout=expected[e], seal=model.signature)
    return dict(bases=ans, toy=exams23())
C23_COUNTS = '{"IT":[2593,17719,2100,114,79868,77768,13564,1999,1938700,"e1e35ea895f1bc657ad53ed7a71f328cda7ee66227ea811e1a158e1736499d8a"],"RF":[2750,17171,2227,118,78484,76257,13027,2068,1833741,"322e55598f35020fe6017811545699788913a9c05723b4d41d607ae002ffd638"],"ZL":[3369,15174,2803,82,69706,66903,10514,2309,1320768,"9a2308849852d1dfcee4ec808ed8c66f6f92318309f50dd6cc8b4edc9c31a9e5"]}\n'

def segments(ed):
    v = {}
    for a in (R / FNS[ed]).read_text().splitlines():
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', a)
        if m:
            f, n, x = m.groups()
            v[f + '.' + n] = [re.findall('<[-~]>', x), [[w for w in re.split('[.\\s]+', re.sub('<[^>]*>', '', s)) if w] for s in re.split('<[-~]>', x)]]
    return v

def compare23(t, P, Q):
    loc = t.loc
    if loc not in Q or Q[loc][0] != P[loc][0]:
        return '?'
    r = P[loc][1][t.g]
    s = Q[loc][1][t.g]
    assert t.w == r[t.i]

    def cc(a):
        return ''.join(a).replace(',', '')
    if any((not cc([w]) for w in s)):
        return '?'
    L = cc(r)
    A = cc(s)
    lo = len(cc(r[:t.i]))
    hi = lo + len(t.w) - 1
    J = set()
    if L[:hi] == A[:hi]:
        J.add(lo)
    if L[lo:] == A[lo + len(A) - len(L):]:
        J.add(lo + len(A) - len(L))
    if len(J) != 1:
        return '?'
    j = next(iter(J))
    inds = [0] + list(accumulate((len(u.replace(',', '')) for u in s)))
    if j not in inds or j + hi - lo not in inds:
        return '?'
    v = s[inds.index(j):inds.index(j + hi - lo)]
    if v == [t.w]:
        return 'W'
    if v == t.w.split(','):
        return 'G'
    if v == [t.w.replace(',', '')]:
        return 'I'
    return '?'

def pairs23():
    Z = segments('ZL')
    I = segments('IT')
    R = segments('RF')
    v = []
    for t in raw07('ZL')[0]:
        if not re.fullmatch('[a-z]+,[a-z]+', t.w):
            continue
        a = compare23(t, Z, I)
        b = compare23(t, Z, R)
        v.append([t, a, b, a if a == b and a in ('I', 'G') else '?'])
    return v

def grouped23(rows, co):
    G = defaultdict(lambda: defaultdict(list))
    for x, *v in rows:
        a = v[co]
        if a in ('G', 'I'):
            G[x.p][a].append(x.k)
    return G

def eligible23(parity):
    return [t for t in raw07('ZL')[0] if int(t.p[1:]) % 2 == parity and re.fullmatch('[a-z]+,[a-z]+', t.w)]

def fold23(parity):
    train = runs('ZL')[parity]
    ty = [t for t in eligible23(parity)]
    assert set((x.p for r in train for x in r)).isdisjoint((t.p for t in ty))
    c = Lang23([[x.w for x in r] for r in train])
    return (c, ty)

def laws_(V):
    a = Counter({0: 1})
    for x in V:
        n = Counter()
        for y, s in a.items():
            n[y - x] += s
            n[y + x] += s
        a = n
    assert sum(a.values()) == 1 << len(V)
    return a

def signpairs(V):
    b = laws_(V)
    k = len(V) // 2
    lo = laws_(V[:k])
    hi = laws_(V[k:])
    A = Counter()
    for x, a in lo.items():
        for y, c in hi.items():
            A[x + y] += a * c
    assert A == b
    total = sum(V)
    return [total, sum((w for t, w in b.items() if t >= total)), b[total], 1 << len(V), sum((t != 0 for t in V)), sum((t > 0 for t in V)), sum((t < 0 for t in V)), h5(''.join((f'{v}:{b[v]}\n' for v in sorted(b))))]

def tests23w():
    k = 'f1r.a'
    obj = Word._make(['f1r.a.w2', 'f1r', 'A1', 'A', k, 0, 1, 3, 'aa,b', '-', None, None, 0])
    d = lambda u: {k: [[], [u.split()]]}
    orig = d('p aa,b c')
    oks = []
    for row, truth in [('p aa b c', 'G'), ('p aab c', 'I'), ('p aa,b c', 'W'), ('p a b c', '?'), ('p aa b zz', 'G'), ('aa aa b c', 'G'), ('p , aa b c', '?'), ('p aa b d aa b c', '?'), ('p aa ba c', '?'), ('p aa b', 'G')]:
        assert compare23(obj, orig, d(row)) == truth
        oks.append(truth)
    num = 0
    for size in range(6):
        for v in product([-2, -1, 0, 1, 2], repeat=size):
            x = Counter((sum((i * j for i, j in zip(v, z))) for z in product((-1, 1), repeat=size)))
            assert x == laws_(v)
            num += 1
    return [oks, num, exams23()]

def forecast23w(p, info):
    lang, rs = fold23(p)
    assert h5(stable([[t.k, t.p, *map(len, t.w.split(','))] for t in rs])) == info['locations']
    assert lang.signature == info['model']
    signed = hashlib.sha256()
    db = {}
    for i, t in enumerate(rs):
        a, b = t.w.split(',')
        x = a + b
        ar = lang.components(x)
        values = [t.k, t.p, len(a), len(b)]
        db[t.k] = []
        for m in 'BFV':
            V, H = lang.layout(x, ar, m)
            A = V[0][len(a) - 1] * V[len(a)][len(b) - 1] * H
            U = V[0][-1] * H
            _, _, Z, _, P = solve23(V, H)
            J = P[len(a) - 1]
            assert A <= J and U <= Z - J
            assert A == lang.direct(x, m, '0' * (len(a) - 1) + '1' + '0' * (len(b) - 1))
            assert U == lang.direct(x, m, '0' * (len(x) - 1))
            values.append([str(v) for v in [A, U, Z, J]])
            db[t.k].append((Fraction(A, U), Fraction(J, Z - J)))
        signed.update(stable(values).encode())
    return (signed.hexdigest(), db)

def auditW(p, pre, stamp):

    def pm(x, y):
        return int(x > y) - int(x < y)
    h, Q = forecast23w(p, pre['sets'][str(p)])
    assert h == stamp
    g = [v for v in pairs23() if int(v[0].p[1:]) % 2 == p]
    answers = h5(''.join((t.k + '\t' + i + '\t' + r + '\n' for t, i, r, m in g)))
    assert list(Q) == [t.k for t, *_ in g]
    report = {}
    cross = {}
    for c, cc in enumerate(('IT', 'RF', 'Both')):
        D = grouped23(g, c)
        for choice, score in enumerate(('Odds', 'Marg')):
            key = cc + ':' + score
            cross[key] = {}
            for j, m in enumerate('BFV'):
                cross[key][m] = [[sum((pm(Q[x][j][choice], 1) == s for z in D.values() for x in z[lab])) for s in [1, 0, -1]] for lab in ['G', 'I']]
            for match in ('Cross', 'Paired'):
                words = {}
                for z in sorted(D):
                    l = D[z]['G']
                    r = D[z]['I']
                    points = []
                    for x, y in product(l, r) if match == 'Cross' else zip(l, r):
                        a, b, v = (pm(Q[x][j][choice], Q[y][j][choice]) for j in range(3))
                        points.append([a, b, v, b - a, b - v])
                    if points:
                        words[z] = points
                for j, m in enumerate(['B', 'F', 'V', 'F-B', 'F-V']):
                    pp = {w: sum((u[j] for u in z)) for w, z in words.items()}
                    ss = signpairs(list(pp.values()))
                    cuts = {q: sum((v for w, v in pp.items() if w[:1] != q)) for q in sorted(set((t.q for t, *_ in g)))}
                    vals = [u[j] for z in words.values() for u in z]
                    report[key + ':' + match + ':' + m] = [ss, pp, cuts, [sum((pm(v, 0) == s for v in vals)) for s in [1, 0, -1]], len(vals)]
    return dict(answers=answers, predict=h, report=report, counts=cross)

def gatesW(r):
    o = {}
    for m in ['F', 'F-B', 'F-V']:
        get = lambda p, cls, rule: r[p]['report'][cls + ':Odds:' + rule + ':' + m]
        x = get(0, 'Both', 'Cross')
        t, u, d, n, k, *_ = x[0]
        o[m] = [t > 0, u * 100 <= n, k >= 8, min(x[2].values()) > 0, get(0, 'IT', 'Cross')[0][0] > 0, get(0, 'RF', 'Cross')[0][0] > 0, get(0, 'Both', 'Paired')[0][0] > 0, get(1, 'Both', 'Cross')[0][0] > 0]
    o['Prediction'] = all(o['F'])
    o['Gain'] = o['Prediction'] and all(o['F-B']) and all(o['F-V'])
    return o

def release23():
    inclusion = {}
    for p in [0, 1]:
        lang, rs = fold23(p)
        inclusion[str(p)] = {'locations': h5(stable([[t.k, t.p, *map(len, t.w.split(','))] for t in rs])), 'model': lang.signature, 'n': len(rs)}
    forecast = [forecast23w(p, inclusion[str(p)])[0] for p in (0, 1)]
    assert forecast == ['d0a3497d1f0ceaa7775dcba0f6f7bf4faf1a2040979ebba1cca1dd042315c555', 'ec39814e87648d52f4bacb59c3ede24e4c188e07dcad1b4c6651eb5787f70f22']
    pre = {'sets': inclusion}
    scored = [auditW(p, pre, forecast[p]) for p in (0, 1)]
    assert [r['answers'] for r in scored] == ['b7216a2114effdf380e50c60fab9d592fd15948e625377921ee1c2eeb2e25cfd', '0f71d4c4a48fef97890098d25c195b959d384f77e26241384a1374f400119735']
    gates = gatesW(scored)
    assert gates['Prediction'] and (not gates['Gain'])
    overall = []
    for p, res in enumerate(scored):
        overall.append([p, inclusion[str(p)]['n'], inclusion[str(p)]['locations'], h5(stable(inclusion[str(p)]['model'])), res['predict'], res['answers'], h5(stable(res['report']))])
        for k, (law, papers, leaves, wlt, n) in sorted(res['report'].items()):
            assert law[0] == sum(papers.values()) and n == sum(wlt)
            assert law[3] == 2 ** len(papers)
        for dose, expected in [('Odds', [[347, 126], [339, 161]]), ('Marg', [[347, 126], [339, 161]])]:
            for m, a in res['counts']['Both:' + dose].items():
                assert list(map(sum, a)) == expected[p]
    return {'stamps': overall, 'gates': gates, 'QA_SHA256': h5(stable(tests23w())), 'threshold': [r['counts'] for r in scored], 'ranking': [[p, k, n, *wlt, len(papers), *law[:7], min(leaves.values()), law[-1]] for p, res in enumerate(scored) for k, (law, papers, leaves, wlt, n) in sorted(res['report'].items())]}
if __name__ == '__main__':
    print(stable(release23()), end='')
