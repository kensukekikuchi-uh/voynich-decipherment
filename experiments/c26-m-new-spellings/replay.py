from pathlib import Path
import csv, json, re, hashlib, sys, math
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
if len(sys.argv) != 2 or not __debug__:
    raise SystemExit('python3 -I -B replay.py ROOT')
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

def split20(e):
    X = raw07(e)[0]
    train = []
    test = []
    for j, b in enumerate(X):
        if b.i < 1 or b.i + 1 >= b.n:
            continue
        z = X[j - 1:j + 2]
        if any((m.c == '-' for m in z)):
            continue
        assert len(set(((m.f, m.loc, m.g) for m in z))) == 1
        (train if int(H[b.f]['B']) % 2 else test).append(tuple(z))
    return (train, test)
import string, bisect
sys.set_int_max_str_digits(0)
import decimal as dec
from functools import cache

def alttrios(X):
    d = defaultdict(list)
    for m in X:
        d[m.f, m.loc, m.g].append(m)
    s = []
    q = []
    for seg in d.values():
        for i, m in enumerate(seg):
            assert m.n == len(seg) and m.i == i
            if i == 0 or i + 1 == len(seg):
                continue
            a, b = (seg[i - 1], seg[i + 1])
            if not all((re.fullmatch('[a-z]+', j.w) for j in (a, m, b))):
                continue
            if int(m.p[1:]) % 2:
                s.append((a.w, m.w, b.w))
            elif i % 2:
                q.append((m.k, a.k, b.k, a.w, b.w, m.p, m.q))
    return (s, q)

def layout(ed, answer=False):
    t, u = split20(ed)
    A = [(a.w, m.w, b.w) for a, m, b in t]
    Q = [(m.k, a.k, b.k, a.w, b.w, m.p, m.q) for a, m, b in u if m.i % 2]
    positions = {q[0] for q in Q}
    assert len(positions) == len(Q) and (not any((q[i] in positions for q in Q for i in [1, 2])))
    assert not set((m.p for a, m, b in t)) & set((m.p for a, m, b in u))
    X = raw07(ed)[0]
    for sub in ('a', 'cthschcphdaiinchy'):
        Y = [token(w.f, w.loc.split('.')[1], w.g, w.i, sub, int(w.k.split('.w')[-1]) - 1, w.n) if w.k in positions else w for w in X]
        assert all((m.k == n.k and (m.k in positions) == (n.w == sub and m.k in positions) for m, n in zip(X, Y)))
        assert alttrios(Y) == (A, Q)
    T = None
    if answer:
        T = [m.w for a, m, b in u if m.i % 2]
    return (A, Q, T)

def obs26(e):
    S, Q, _ = layout(e)
    P = {r[0] for r in Q}
    V = defaultdict(list)
    index = {}
    ln = defaultdict(dict)
    for w in raw07(e)[0]:
        if int(w.p[1:]) % 2:
            continue
        li = ln[w.f].setdefault(w.loc, len(ln[w.f]))
        if w.k in P:
            index[w.k] = (w.f, li)
        elif w.c != '-':
            V[w.f].append((w.k, w.w, li))
    assert len(index) == len(Q)
    return (S, Q, P, V, index)
import heapq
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
        while h and h not in self.states:
            h = h[1:]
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

    def bestpair(self, k):
        j = k[-1]
        V = self.V
        if len(k) == 1:
            best = (k, 1, Fraction(1))
            return (best, ('', 0, Fraction()) if k in V else best, (0, 0, 0, 0, '0'))
        h = [(Fraction(-1), k[0])]
        f = 0
        mxlen = 0
        cut = Fraction()
        killed = 0
        best = [('', 0, Fraction()), ('', 0, Fraction())]
        while h:
            m, pre = heapq.heappop(h)
            if -m < best[1][2]:
                cut = max(cut, -m)
                killed += 1 + len(h)
                break
            f += 1
            mxlen = max(mxlen, len(pre))
            den, p, ray = self.plane(('^' + pre)[-3:], j)
            n = -m.numerator
            d = m.denominator * den
            w = pre + j
            score = Fraction(n * p[0], d)
            for b in (0, 1):
                if b and w in V:
                    continue
                u, r, q = best[b]
                if score > q:
                    best[b] = (w, 1, score)
                if score == q:
                    best[b] = (min(u, w), r + 1, q)
            t = best[1][2]
            bot = t.denominator * n
            target = (t.numerator * d + bot - 1) // bot
            for ix, (mass, c) in enumerate(ray):
                if mass < target:
                    cut = max(cut, Fraction(mass * n, d))
                    killed += 26 - ix
                    break
                heapq.heappush(h, (Fraction(-n * mass, d), pre + c))
        assert f * 25 + 1 == killed and cut < best[1][2] <= best[0][2] and (best[1][0] not in V)
        assert all((self.cond(u) == q for u, r, q in best))
        return (best[0], best[1], (f, mxlen, killed, len(h), str(cut)))

    def factor(self, side, mode, x):
        if not x:
            return dict.fromkeys(abc, 1)
        key = (side, mode, x)
        if key not in self.factors:
            pot = (self.L, self.R)[side][mode, x]
            base = (self.I, self.E)[side]
            dts = [Fraction(1) + Fraction(pot[t] * (self.N + 26), 64 * (base[t] + 1)) for t in abc]
            low = math.lcm(*(q.denominator for q in dts))
            v = [low // q.denominator * q.numerator for q in dts]
            g = math.gcd(*v)
            self.factors[key] = {t: k // g for t, k in zip(abc, v)}
        return self.factors[key]

    def calc(self):
        K = defaultdict(Fraction)
        for w in self.V:
            K[edge(w)] += self.cond(w)
        den = math.lcm(*(a.denominator for a in K.values()))
        self.DK = den
        self.NK = [den // K[k].denominator * K[k].numerator for k in KK]
        assert all((u == den if k in self.V and len(k) == 1 else 0 <= u < den for u, k in zip(self.NK, KK)))
        modes = [self.bestpair(k) for k in KK]
        self.ms = [u for u, v, c in modes]
        self.mu = [v for u, v, c in modes]
        book = [[k, h5(u[0]), u[1], str(u[2]), h5(v[0]), v[1], str(v[2]), str(K[k])] for k, (u, v, c) in zip(KK, modes)]
        rows = [c for u, v, c in modes]
        return dict(bestrows=h5(stable(book)), cut=h5(stable(rows)), expanded=sum((x[0] for x in rows)), longest=max((x[1] for x in rows)), maxexp=max((x[0] for x in rows)), cut_paths=sum((x[2] for x in rows)), unknown_den_digits=len(str(den)))

    def endpoints(self, mode, x, y):
        a = self.factor(0, mode, x)
        b = self.factor(1, mode, y)
        pots = [z * a[k[0]] * b[k[-1]] for k, z in zip(KK, self.bs)]
        return (pots, sum(pots))

    def winner(self, W, den, arr):
        num = 0
        z = 1
        tag = ''
        ties = 0
        for w, (u, r, p) in zip(W, arr):
            c = w * p.numerator
            d = p.denominator
            if c * z > num * d:
                num, z, tag, ties = (c, d, u, r)
            elif c * z == num * d:
                ties += r
                tag = min(tag, u)
        assert tag and ties
        return (tag, ties, Fraction(num, z * den))

    def estimate(self, mode, x, y):
        key = (mode, x, y)
        if key not in self.entries:
            W, d = self.endpoints(*key)
            D = d * self.DK
            U = Fraction(D - sum((a * b for a, b in zip(W, self.NK))), D)
            assert 0 < U < 1
            v = self.winner(W, d, self.ms)
            u, r, p = self.winner(W, d, self.mu)
            uu = (u, r, p / U)
            assert p <= min(U, v[2]) and u not in self.V
            canon = [h5(v[0]), v[1], str(v[2].numerator), str(v[2].denominator), h5(u), r, str(uu[2].numerator), str(uu[2].denominator), str(U.numerator), str(U.denominator)]
            self.entries[key] = (W, d, v, uu, U, stable(canon)[:-1])
        return self.entries[key]

def revisions26(w):
    D = set()
    for i in range(len(w) + 1):
        if i < len(w):
            if len(w) > 1:
                D.add(w[:i] + w[i + 1:])
            D.update((w[:i] + k + w[i + 1:] for k in abc if k != w[i]))
        D.update((w[:i] + k + w[i:] for k in abc))
    assert len(D) == 25 * len(w) + 25 * len(w) + 26 + (len(w) > 1) * sum((i == 0 or c != w[i - 1] for i, c in enumerate(w)))
    return D

def prior26(e):
    S, Q, P, V, ix = obs26(e)
    T = {t for a, t, b in S}
    typ = {w for r in V.values() for k, w, t in r}
    d = Counter()
    union = set()
    for s in typ:
        raw = revisions26(s)
        union |= raw
        d['total'] += len(raw)
        d['eligible'] += len(raw - T)
        d['min'] = min(d.get('min', 10 ** 8), len(raw - T))
    return [e, len(S), len(Q), len(T), len(typ), d['total'], d['eligible'], len(union), len(union - T), d['min']]
from operator import itemgetter
from collections import namedtuple
ME = 'LOGCHD'

def rr(q):
    return [str(q.numerator), str(q.denominator)]

def shaadd(sh, o):
    sh.update(stable(o).encode('ascii'))

def selected26(m, s):
    A = revisions26(s) - m.V.keys()

    def term(y):
        return (-(m.bs[Kidx[edge(y)]] * m.cond(y)), y)
    top = heapq.nsmallest(8, map(term, A))
    z = sum(m.bs)
    assert len(top) == 8
    return [(y, max(1, -p.numerator * 10 ** 12 // (z * p.denominator))) for p, y in top]

def pick(*ents):
    best = max((u[2] for u in ents))
    a = [x for x in ents if x[2] == best]
    return (min((u for u, r, t in a)), sum((r for u, r, t in a)), best)

def retune(t, f):
    return (t[0], t[1], f * t[2])

def eX(m, vis):
    TV = m.V
    m.V = set(TV) | vis
    try:
        xt = [m.bestpair(k)[1] if u in vis or r > 1 else (u, r, p) for k, (u, r, p) in zip(KK, m.mu)]
    finally:
        m.V = TV
    return xt

def Ntable(m, q):
    pos, _, _, a, b, p, r = q
    x, y = hv(a, b)[3]
    key = (x, y)
    if key not in m.nmem:
        W, d, v, uu, U, _ = m.estimate('N', x, y)
        l = m.factor(0, 'N', x)
        r = m.factor(1, 'N', y)
        F = [l[k[0]] * r[k[-1]] for k in KK]
        assert all((a * b == c for a, b, c in zip(F, m.bs, W)))
        m.nmem[key] = (W, d, v, U, F)
    return m.nmem[key]

class Page:

    def __init__(self, m, pr, raw):
        self.m = m
        self.raw = raw
        self.n = n = Counter((x[1] for x in raw))
        self.xt = eX(m, set(n))
        self.gen = defaultdict(list)
        self.z = {}
        self.cache = {}
        for s in sorted(n):
            for y, z in pr[s]:
                if y in n:
                    continue
                self.gen[y].append(s)
                self.z.setdefault(y, z)
                assert self.z[y] == z and y not in m.V
        self.ys = ys = sorted(self.gen)
        self.vs = sorted(n)
        self.decomp = dc = {s: (Kidx[edge(s)], m.cond(s)) for s in self.vs + ys}
        more = defaultdict(Fraction)
        for s in self.vs:
            if s in m.V:
                continue
            i, p = dc[s]
            more[i] += p
        self.more = more
        self.byline = {}

    def line(self, t):
        if t in self.byline:
            return self.byline[t]
        n = self.n
        D = self.decomp
        J = Counter((w for k, w, ix in self.raw if abs(ix - t) <= 2))
        K = Counter((w for k, w, ix in sorted(self.raw, key=lambda r: -abs(r[2] - t))[:sum(J.values())]))
        assert 0 < sum(J.values()) == sum(K.values())
        src = []
        yc = {}
        for y in self.ys:
            j = self.z[y]
            ss = self.gen[y]
            c = sum((n[s] for s in ss))
            h = sum((J[s] for s in ss))
            g = sum((K[s] for s in ss))
            i, q = D[y]
            yc[y] = (j, j * c, j * (c + 4 * h), j * (c + 4 * g))
            src.append((y, i, q.numerator, q.denominator, yc[y]))
        self.byline[t] = (J, K, src, yc)
        return self.byline[t]

    def getX(self, W, d, U):
        mass = U - sum((W[i] * self.more[i] for i in self.more)) / d
        win = self.m.winner(W, d, self.xt)
        assert 0 < win[2] <= mass <= U < 1
        return (mass, win)

    def forecast(self, q, t, slow=False):
        W, d, v, U, F = Ntable(self.m, q)
        key = tuple(hv(q[3], q[4])[3])
        if key not in self.cache:
            self.cache[key] = self.getX(W, d, U)
        mass, wX = self.cache[key]
        J, K, src, yc = self.line(t)
        vf = {s: F[self.decomp[s][0]] * (self.n[s] + 4 * J[s]) for s in self.vs}
        zL = sum(vf.values())
        yweights = [(u, i, p, z, [F[i] * r for r in y]) for u, i, p, z, y in src]
        zz = [0] * 4
        for _, _, _, _, ys in yweights:
            for r, w in enumerate(ys):
                zz[r] += w
        mL = mass * 7 / 8
        mO = (217 * mass + 8) / 256
        Ms = [mL] + [mO] * 5

        def prob(s):
            i, c = self.decomp[s] if s in self.decomp else (Kidx[edge(s)], self.m.cond(s))
            pn = c * W[i] / d
            pl = (7 * pn + Fraction(vf.get(s, 0), zL)) / 8
            po = pn / mass if s not in self.m.V and s not in self.n else Fraction()
            a = (31 * pl + po) / 32
            row = [pl, a]
            if not src:
                return row + [a] * 4
            if s in yc:
                row.extend(((31 * pl + Fraction(F[i] * b, z)) / 32 for b, z in zip(yc[s], zz)))
            else:
                row += [31 * pl / 32] * 4
            return row
        ll = retune(v, Fraction(7, 8))
        for s in self.vs:
            i, c = self.decomp[s]
            p = (7 * c * W[i] / d + Fraction(vf[s], zL)) / 8
            ll = pick(ll, (s, 1, p))
        init = retune(ll, Fraction(31, 32))
        x0 = retune(wX, Fraction(7, 8))
        x1 = retune(wX, mO / mass)
        x2 = retune(wX, Fraction(217, 256))
        xx = [x0, x1]
        if not src:
            xx += [x1] * 4
        else:
            best = [(0, 1, '', 0) for _ in range(4)]
            for u, i, p, z, b in yweights:
                a1 = 217 * W[i] * p
                a2 = 8 * z * d
                for j in range(4):
                    n = a1 * zz[j] + a2 * b[j]
                    a, e, g, r = best[j]
                    if e * n > a * z:
                        best[j] = (n, z, u, 1)
                    elif e * n == a * z:
                        best[j] = (n, z, min(g, u), r + 1)
            for j, (n, z, u, r) in enumerate(best):
                cand = (u, r, Fraction(n, z * zz[j] * d * 256))
                assert prob(u)[2 + j] == cand[2]
                xx.append(pick(x2, cand))
        tops = [ll, pick(init, x1)]
        for j, x in enumerate(xx[2:]):
            if not src:
                tops.append(tops[1])
            else:
                n, z, u, r = best[j]
                tops.append(pick(init, (u, r, Fraction(n, z * zz[j] * d * 256))))
        if slow:
            sset = sorted(self.vs + self.ys)
            assert set(self.ys).isdisjoint(set(self.vs) | self.m.V.keys())
            ps = [prob(s) for s in sset]
            assert all((prob(t[0])[i] == t[2] for i, t in enumerate(tops)))
            for j in range(2, 6):
                if not src:
                    continue
                summ = sum((F[self.decomp[s][0]] * yc[s][j - 2] for s in self.ys))
                assert summ == zz[j - 2]
                e = pick(*[(s, 1, p[j]) for s, p in zip(sset, ps) if s in yc])
                assert pick(e, x2) == xx[j] and pick(e, init) == tops[j]
        conds = [retune(x, 1 / mm) for x, mm in zip(xx, Ms)]
        return (tops, conds, Ms, prob)

def toys():
    m = Body([('w', w, 'x') for w in ('b', 'a', 'bc', 'bca', 'ca', 'aabb', 'cbbc', 'cc', 'a', 'b', 'b', 'b')])
    m.nmem = {}
    info = m.calc()
    for k in ['ab', 'ca', 'cc', 'yz']:
        bp, bu, sk = m.bestpair(k)
        brute = {k[0] + ''.join(z) + k[-1] for r in range(3) for z in product(abc, repeat=r)}
        for one, exclude in ((bp, set()), (bu, m.V)):
            if len(one[0]) <= 4:
                assert one == pick(*[(w, 1, m.cond(w)) for w in brute if w not in exclude])
        assert sk[0] > 0 and Fraction(sk[4]) < bu[2]
    assert pick(('aaa', 1, Fraction(1, 3)), ('aba', 1, Fraction(1, 3))) == ('aaa', 2, Fraction(1, 3))
    assert 'a' not in revisions26('a') and '' not in revisions26('a')
    for w in ('aa', 'bbc', 'aba', 'abcc', 'a'):
        q = revisions26(w)
        allz = set()
        for k in range(len(w) + 1):
            for x in abc:
                allz.add(w[:k] + x + w[k:])
            if k < len(w):
                allz.add(w[:k] + w[k + 1:])
                for x in abc:
                    allz.add(w[:k] + x + w[k + 1:])
        assert q == allz - {'', w}
    raw = [('f.1.w1', 'b', 0), ('f.1.w2', 'b', 0), ('f.2.w1', 'cb', 1), ('f.7.w1', 'bb', 6), ('f.8.w1', 'bk', 7)]
    pr = {s: selected26(m, s) for _, s, _ in raw}
    for s, sy in pr.items():
        n = m.endpoints('B', '', '')
        gold = sorted([(-m.cond(y) * n[0][Kidx[edge(y)]] / n[1], y) for y in revisions26(s) if y not in m.V])
        assert sy == [(y, max(1, math.floor(-10 ** 12 * p))) for p, y in gold[:8]]
    for d in [pr, dict.fromkeys(pr, [])]:
        page = Page(m, d, raw)
        for t in range(8):
            q = ('x', 0, 0, 'w', 'x', 'a', 'a')
            tops, conds, M, prob = page.forecast(q, t, True)
            for j in range(6):
                assert prob(tops[j][0])[j] == tops[j][2]
                assert prob(conds[j][0])[j] == conds[j][2] * M[j]
                assert sum((prob(s)[j] for s in set(page.n) | set(m.V))) + M[j] == 1
            assert conds[0] == conds[1]
            assert page.n['b'] == 2
    return info
M26_PRIOR = [['ZL', 9029, 4407, 2275, 2915, 993041, 979285, 812143, 810146, 58], ['IT', 12644, 6246, 2980, 3129, 1052142, 1034713, 858279, 855707, 55], ['RF', 11855, 5947, 2928, 3209, 1096297, 1079355, 901590, 899096, 54]]
M26_VIS = ['fd3cd5f40e64ad07d9870b130b45df61f25f0995e03351e613862fd0c40c6e00', '247850193b725c762ae709768c0b1e4620a35c96443bbbcfc9472d562ab4770c', '8a296faaec0831a9c033459a98d5feb64339cfe50eba27dca87a4d4c54ef4e3f']

def verify_vis(e):
    S, A, P, V, ix = obs26(e)
    hh = hashlib.sha256()
    for q in A:
        k = q[0]
        f, i = ix[k]
        page = V[f]
        s = sum((abs(i - t) <= 2 for _, _, t in page))
        K = {r[0] for r in sorted(page, key=lambda r: -abs(i - r[2]))[:s]}
        shaadd(hh, [k, [[j, w, t - i, int(j in K)] for j, w, t in page]])
    assert hh.hexdigest() == M26_VIS[list(FNS).index(e)]
    for sub in ('x', 'cthchckhcthdaiin'):
        Y = [token(w.f, w.loc.split('.')[1], w.g, w.i, sub, int(w.k.split('.w')[-1]) - 1, w.n) if w.k in P else w for w in raw07(e)[0]]
        nv = defaultdict(list)
        ni = {}
        lin = defaultdict(dict)
        for w in Y:
            if int(w.p[1:]) % 2:
                continue
            ri = lin[w.f].setdefault(w.loc, len(lin[w.f]))
            if w.k in P:
                ni[w.k] = (w.f, ri)
            elif w.c != '-':
                nv[w.f].append((w.k, w.w, ri))
        assert nv == V and ni == ix and (alttrios(Y) == (S, A))
    return hh.hexdigest()

def prepare26():
    m = [prior26(e) for e in FNS]
    assert m == M26_PRIOR
    return dict(vis=[verify_vis(e) for e in FNS], prior=m, toy=toys())

def conduct(e, prior=None):
    S, A, P, V, ix = obs26(e)
    m = Body(S)
    m.nmem = {}
    base = m.calc()
    proposals = {}
    pr = hashlib.sha256()
    for s in sorted({w for r in V.values() for _, w, _ in r}):
        sy = proposals[s] = selected26(m, s)
        shaadd(pr, [h5(s), [[h5(y), j] for y, j in sy]])
    fore = hashlib.sha256()
    pages = set()
    ysizes = []
    FP = []
    fnow = None
    for qi, q in enumerate(A):
        k = q[0]
        f, i = ix[k]
        if f != fnow:
            page = Page(m, proposals, V[f])
            fnow = f
            assert f not in pages
            pages.add(f)
            ysizes.append(len(page.ys))
        tops, conds, Ms, prob = page.forecast(q, i, qi in (0, len(A) - 1))
        rep = [[h5(w), n, *rr(p), h5(z), r, *rr(a), *rr(b)] for (w, n, p), (z, r, a), b in zip(tops, conds, Ms)]
        shaadd(fore, [k, len(page.ys), rep])
        assert conds[0] == conds[1] and all((0 < a <= 1 for a in Ms))
        if prior:
            FP.append(([x[0] for x in tops], [x[0] for x in conds], Ms))
    rec = dict(ed=e, base=base, proposals=pr.hexdigest(), pred=fore.hexdigest(), n=len(A), pages=len(pages), Ysum=sum(ysizes), Ymin=min(ysizes), Ymax=max(ysizes))
    if prior is None:
        return rec
    assert rec == prior
    S2, Q2, tgt = layout(e, True)
    assert S2 == S and Q2 == A and (len(FP) == len(tgt))
    outside = {w.w for w in raw07(e)[0] if w.c != '-' and w.k not in P}
    assert set(m.V) <= outside and {s for r in V.values() for k, s, t in r} <= outside
    fnow = None
    rows = []
    after = hashlib.sha256()
    dec.getcontext().prec = 43
    ln2 = dec.Decimal(2).ln()
    for q, truth, pre in zip(A, tgt, FP):
        k = q[0]
        f, i = ix[k]
        if f != fnow:
            page = Page(m, proposals, V[f])
            fnow = f
        tops, conds, Ms, pfn = page.forecast(q, i)
        assert ([x[0] for x in tops], [x[0] for x in conds], Ms) == pre
        probs = pfn(truth)
        t = int(truth in m.V)
        v = int(truth in page.n)
        x = int(not t and (not v))
        xs = int(truth not in outside)
        y = int(truth in page.gen)
        assert xs <= x and y <= x
        shaadd(after, [k, h5(truth), t, v, xs, y, [rr(p) for p in probs]])
        for diagn in range(x + 1):
            z = [a / b for a, b in zip(probs, Ms)] if diagn else probs
            ts = conds if diagn else tops
            assert all((0 < p <= w[2] and (p == w[2] or w[0] != truth) for w, p in zip(ts, z)))
            a = [int(w[0] == truth) for w in ts]
            b = [-(dec.Decimal(p.numerator) / p.denominator).ln() / ln2 for p in z]
            assert all((abs(float(w) + math.log2(float(p))) < 1e-10 for w, p in zip(b, z)))
            rows.append((diagn, f, q[5], q[6], t, v, xs, y, truth, a, b))
    return dict(**rec, truth=after.hexdigest(), results=stats26(rows))

def stats26(rows):

    def report(r, extra):
        n = len(r)
        a = [sum((s[9][j] for s in r)) for j in range(6)]
        b = [sum((s[10][j] for s in r), dec.Decimal()) for j in range(6)]
        if extra:
            c = [[len({s[k] for s in r if s[9][j]}) for k in (1, 8)] for j in range(6)]
        else:
            c = []
        d = []
        for u, v in ['HL', 'HO', 'HG', 'HC', 'HD', 'GL', 'CL', 'CO']:
            i = ME.index(u)
            j = ME.index(v)
            w = sum((s[9][i] and (not s[9][j]) for s in r))
            d.append([w, (jj := (w - a[i] + a[j])), float(b[j] - b[i])])
            assert jj == sum((s[9][j] and (not s[9][i]) for s in r))
        return [n, a, list(map(float, b)), d, c]
    ret = {}
    for h in range(2):
        z = [r for r in rows if r[0] == h]
        s = {'all': z, 'star': [r for r in z if r[6]], 'Y': [r for r in z if r[7]]}
        if not h:
            for t, v in product(range(2), repeat=2):
                s[str(t) + str(v)] = [r for r in z if r[4:6] == (t, v)]
        b = {k: report(r, True) for k, r in s.items()}
        fields = {}
        for k in sorted({r[3] for r in z}):
            g = report([r for r in z if r[3] != k], False)
            fields[k] = [g[0], g[1], [v[2] for v in g[3]]]
        b['omit'] = fields
        ret[str(h)] = b
    return ret

def pass26(R):

    def one(which, name):
        i = ['HL', 'HO', 'HG', 'HC', 'HD', 'GL', 'CL', 'CO'].index(name)
        r = [R[e]['results'][which] for e in FNS]
        a, b, c = [x['all'][3][i] for x in r]
        return a[2] >= 8 and a[0] > a[1] and all((d[2] > 0 and d[0] >= d[1] for d in (b, c))) and (min((row[2][i] for row in r[0]['omit'].values())) > 0)

    def enough(name):
        for e in FNS:
            v = R[e]['results']['0'][name]
            if min(v[1][4], *v[4][4]) < 3:
                return False
        return True
    return [one('0', 'HL') and one('0', 'HO'), enough('00'), enough('star'), one('1', 'HL') and one('1', 'HG'), one('1', 'HC') and one('1', 'HD')]

def replay26():
    import gc
    pre = prepare26()
    pred = {}
    for e in FNS:
        pred[e] = conduct(e)
        gc.collect()
    out = {}
    for e in FNS:
        out[e] = conduct(e, pred[e])
        gc.collect()
    print(stable(dict(pre=pre, stats=out, gates=pass26(out))), end='')
if __name__ == '__main__':
    replay26()
