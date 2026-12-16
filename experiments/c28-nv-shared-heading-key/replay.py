from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
if len(sys.argv) != 3 or not __debug__:
    raise SystemExit('python3 -I -B replay.py ROOT MACER_JSON')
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
import random, unicodedata as ud

def mac22():
    b = Path(sys.argv[2]).read_bytes()
    assert h5(b) == '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6'
    return [re.findall('[a-z]+', ''.join((c for c in ud.normalize('NFD', u['name'].lower()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i')) for u in json.loads(b)['chapters']]

def records28(ed):
    heard = set()
    rr = []
    for row in (R / FNS[ed]).read_text().splitlines():
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', row)
        if not m:
            continue
        f, n, y = m.groups()
        if H[f].get('I') != 'H' or f in heard:
            continue
        heard.add(f)
        toks = [t for t in re.split('[.\\s]+', re.sub('<[^>]*>', '', re.sub('<[-~]>', '.', y))) if t]
        rr.append([f, n, H[f]['Q'] + H[f]['B'], [t if re.fullmatch('[a-z]+', t) else None for t in toks[:3]]])
    return rr
POS28 = ['3eabb602b158bcf64827d574d47c5edfeb6d1b20978095b2fa5465c81b6b8706', '1599f37a091cb5c58ce75ecd6aee259aee0c0bd4330ba4b3926f9db232e1e16f', '40be93e627c4214d2f55a75cb21cd9269ca5a45f4702531ff8a2be7fa4235245', '72c590fd7da381df8e62f883b9cc325e417c4eb13de889c3f97c7e6bdc45ea3e']

def sigrows(items):
    h = hashlib.sha256()
    for row in items:
        h.update(stable(row).encode('ascii'))
    return h.hexdigest()

def firstnames(a):
    name = {}
    for i, g in enumerate(a, 1):
        assert len(g) == 1
        name.setdefault(g[0], []).append(i)
    return ({min(p): w for w, p in name.items()}, sigrows(([min(p), h5(w), len(p)] for w, p in name.items())))

def in28():
    aa = mac22()
    labels, ns = firstnames(aa)
    assert len(aa) == 77 and len(labels) == 76 and (ns == POS28[0])
    sets = {}
    pr = {}
    for i, ed in enumerate(FNS, 1):
        z = records28(ed)
        assert len(z) == 128
        stamp = sigrows(([f, n, g, [h5(y) if y else None for y in t]] for f, n, g, t in z))
        assert stamp == POS28[i] and len(set((u[0] for u in z))) == 128
        sets[ed] = z
        pr[ed] = {k: [[len(y), len(set(y.values()))] for y in [chosen(z, k, b) for b in (1, 0, None)]] for k in 'abcd'}
    return (labels, sets, dict(positions=POS28, size=pr))

def chosen(z, k, b):
    res = {}
    for p, (f, n, g, t) in enumerate(z, 1):
        if b is not None and int(g[1]) % 2 != b:
            continue
        if k != 'a' and (len(t) != 3 or None in t):
            continue
        j = dict(a=0, b=1, c=2, d=0)[k]
        if t and t[j]:
            res[p] = t[j]
    return res

def unique28(sel, mode, drop=()):
    reps = {}
    for p, w in sel.items():
        if w not in drop:
            reps.setdefault(w, p)
    return {p: letters(w) if mode == 'G' else tuple(w) for w, p in reps.items()}

def graph28(xx, tt):
    vv = []
    seen = defaultdict(int)
    ix = defaultdict(list)
    for key, t in tt.items():
        ix[len(t)].append((key, t))
    for p, u in xx.items():
        for name, t in ix[len(u)]:
            m = dict(zip(u, t))
            if any((m[y] != q for y, q in zip(u, t))):
                continue
            bit = 1 << len(vv)
            seen[0, p] |= bit
            seen[1, name] |= bit
            for c, d in m.items():
                seen[2, c] |= bit
                seen[3, c, d] |= bit
            vv.append((p, name))
    assert vv == sorted(vv)
    full = (1 << len(vv)) - 1
    G = []
    for i, (p, j) in enumerate(vv):
        ban = seen[0, p] | seen[1, j]
        for c, d in zip(xx[p], tt[j]):
            ban |= seen[2, c] ^ seen[3, c, d]
        G.append(full ^ ban)
        assert not G[-1] >> i & 1
    return (vv, G)

def coloring(P, G, cut=0):
    order = []
    bound = []
    color = 0
    while P:
        color += 1
        if cut and color >= cut:
            return True
        unused = P
        while unused:
            m = unused & -unused
            i = m.bit_length() - 1
            unused ^= m
            unused &= ~G[i]
            P ^= m
            if not cut:
                order.append(i)
                bound.append(color)
    if cut:
        return False
    return (order, bound)

def opt28(G):
    calls = 0
    best = 0

    def find(P, depth):
        nonlocal calls, best
        if depth > best:
            best = depth
        if P.bit_count() + depth <= best:
            return
        calls += 1
        order, ub = coloring(P, G)
        for i, b in zip(reversed(order), reversed(ub)):
            if depth + b <= best:
                return
            find(P & G[i], depth + 1)
            P ^= 1 << i
    find((1 << len(G)) - 1, 0)
    return (best, calls)

def sols28(G, k):
    """Find every maximum, including ties, before normalizing to lexical order."""
    def expand(P, cur, n):
        if not n:
            yield tuple(sorted(cur))
            return
        if P.bit_count() < n:
            return
        if n == 1:
            while P:
                i = P.bit_length()-1
                yield tuple(sorted(cur+(i,)))
                P ^= 1 << i
            return
        order, upper = coloring(P, G)
        for i, b in zip(reversed(order), reversed(upper)):
            if b < n:
                return
            yield from expand(P & G[i], cur+(i,), n-1)
            P ^= 1 << i
    yield from sorted(expand((1 << len(G))-1, (), k))

def fit28(X, T):
    V, G = graph28(X, T)
    k, calls = opt28(G)
    h = hashlib.sha256()
    last = None
    m = 0
    for indices in sols28(G, k):
        pairs = [V[j] for j in indices]
        assert last is None or last < pairs
        last = pairs
        assert len(set((p for p, _ in pairs))) == k == len(set((i for _, i in pairs)))
        lut = {}
        for p, i in pairs:
            for a, b in zip(X[p], T[i]):
                assert lut.setdefault(a, b) == b
        h.update(stable(pairs).encode('ascii'))
        m += 1
    assert m >= 1
    return dict(source=len(X), target=len(T), v=len(V), e=sum((b.bit_count() for b in G)) // 2, k=k, m=m, vertices=sigrows(V), witnesses=h.hexdigest(), calls=calls)

def hold28(X, Y, T, pr):
    V, G = graph28(X, T)
    k = pr['k']
    assert sigrows(V) == pr['vertices'] and opt28(G)[0] == k
    root = hashlib.sha256()
    h = hashlib.sha256()
    D = {w: i for i, w in T.items()}
    allnew = set()
    mins = [len(Y) + 1] * 4
    maxs = [0] * 4
    for n, sol in enumerate(sols28(G, k), 1):
        p = [V[i] for i in sol]
        root.update(stable(p).encode('ascii'))
        table = {}
        use = set()
        for a, b in p:
            use.add(b)
            for s, t in zip(X[a], T[b]):
                assert table.setdefault(s, t) == t
        full = old = fresh = 0
        add = set()
        for w in Y.values():
            if not all((c in table for c in w)):
                continue
            full += 1
            v = ''.join((table[c] for c in w))
            idx = D.get(v)
            if idx is None:
                continue
            if idx in use:
                old += 1
            else:
                add.add(idx)
                fresh += 1
        allnew.update(add)
        row = [n, full, old, fresh, len(add)]
        assert len(add) <= fresh and full >= old + fresh
        mins = list(map(min, mins, row[1:]))
        maxs = list(map(max, maxs, row[1:]))
        h.update(stable(row).encode('ascii'))
    assert n == pr['m'] and root.hexdigest() == pr['witnesses']
    return dict(n=n, held=len(Y), sha=h.hexdigest(), lo=mins, hi=maxs, union=len(allnew))

def train28(L, X):
    return {ed: {mode: fit28(unique28(chosen(z, 'a', 1), mode), L) for mode in ('A', 'G')} for ed, z in X.items()}

def eval28(L, X, P):
    assert train28(L, X) == P
    hold = {}
    all28 = {}
    for ed, z in X.items():
        s = chosen(z, 'a', 1)
        vis = set(s.values())
        e = chosen(z, 'a', 0)
        hold[ed] = {mode: hold28(unique28(s, mode), unique28(e, mode, vis), L, P[ed][mode]) for mode in 'AG'}
        all28[ed] = {mode: {a: fit28(unique28(chosen(z, a, None), mode), L) for a in 'abcd'} for mode in 'AG'}
    gates = {}
    for mode in 'AG':
        a, b, c, d = [all28['ZL'][mode][q]['k'] for q in 'abcd']
        flags = [a >= 8, d >= b + 2, d >= c + 2, *[hold[e][mode]['lo'][3] >= (3 if e == 'ZL' else 1) for e in FNS]]
        gates[mode] = dict(pass_all=all(flags), conditions=flags)
    return dict(held=hold, both=all28, gates=gates)

def test28():
    rng = random.Random(1031)
    size = hits = e = 0
    for trial in range(510):
        n = rng.randrange(1, 6)
        m = rng.randrange(1, 5)
        X = {i: tuple(rng.choices('wxyz', k=rng.randrange(1, 4))) for i in range(n)}
        Y = {i: ' '.join(rng.choices('abcd', k=rng.randrange(1, 4))).replace(' ', '') for i in range(m)}
        X = unique28({i: ''.join(w) for i, w in X.items()}, 'A')
        Y, _ = firstnames([[w] for w in Y.values()])
        vv, g = graph28(X, Y)

        def oracle(table):
            if len({i for _, i in table}) != len(table):
                return False
            pairs = []
            for i, j in table:
                if len(X[i]) != len(Y[j]):
                    return False
                pairs += list(zip(X[i], Y[j]))
            return all((s != t or a == b for s, a in pairs for t, b in pairs))
        pairs = [(i, j) for i in X for j in Y if oracle([(i, j)])]
        assert vv == pairs
        for i, v in enumerate(vv):
            for j, w in enumerate(vv):
                assert bool(g[i] >> j & 1) == (v[0] != w[0] and oracle([v, w]))
                e += 1
        ans = []
        best = -1
        for cand in product([None, *Y], repeat=len(X)):
            t = [(i, c) for i, c in zip(X, cand) if c != None]
            size += 1
            if not oracle(t):
                continue
            if len(t) > best:
                best = len(t)
                ans = []
            if len(t) == best:
                ans.append(t)
        assert best == opt28(g)[0]
        seq = [[vv[j] for j in v] for v in sols28(g, best)]
        assert sorted(ans) == seq
        q = fit28(X, Y)
        hits += len(seq)
        assert q['witnesses'] == sigrows(sorted(ans))
    X = {1: 'xy'}
    Y = {1: 'ab', 2: 'aab', 3: 'abb', 4: 'aaa'}
    Z = {2: 'xxy', 3: 'xyy', 4: 'xxx', 5: 'yyx', 6: 'zyz'}
    q = fit28(X, Y)
    assert q['k'] == q['m'] == 1
    r = hold28(X, Z, Y, q)
    assert r['lo'] == r['hi'] == [4, 0, 3, 3]
    q = fit28({1: 'xx'}, {1: 'rs'})
    assert (q['k'], q['m']) == (0, 1)
    q = fit28({1: 'xy', 2: 'zz'}, {1: 'aa', 2: 'bb'})
    assert q['k'] == 2 and q['m'] == 2
    q = fit28({1: 'xy', 2: 'zz'}, {1: 'aa'})
    assert q['k'] == 1 and q['m'] == 2
    a = [('fr', '1', 'A1', ['x', 'y', 'z']), ('fv', '1', 'A1', ['x', 'q', 'f']), ('fn', '1', 'B2', ['y', None, 'z']), ('fx', '9', 'C4', ['x', 'x'])]
    assert unique28(chosen(a, 'a', 0), 'A', set(chosen(a, 'a', 1).values())) == {3: ('y',)}
    assert chosen(a, 'd', 0) == {} and chosen(a, 'c', None) == {1: 'z', 2: 'f'}
    assert letters('chcphckhshcthcfh') == ('ch', 'cph', 'ckh', 'sh', 'cth', 'cfh')
    return dict(assignments=size, maxima=hits, e=e, training=q, held=r)
from itertools import combinations

def prefix28V(L, S):
    D = {}
    for ed, z in S.items():
        for mode in 'AG':
            X = unique28(chosen(z, 'a', None), mode)
            D[ed + mode] = [len(X), sum((math.comb(len(u), len(w) - len(u)) for u in X.values() for w in L.values() if len(u) <= len(w) <= 2 * len(u)))]
    assert D == {'ZLA': [95, 45845], 'ZLG': [95, 45910], 'ITA': [121, 56905], 'ITG': [121, 55849], 'RFA': [122, 57132], 'RFG': [122, 57630]}
    return D

def pieces28(t, mask):
    i = 0
    r = []
    for b in mask:
        j = i + int(b)
        r.append(t[i:j])
        i = j
    assert i == len(t)
    return r

def graph28V(xx, tt):
    V = []
    idx = defaultdict(int)
    rel = []
    for p, u in xx.items():
        n = len(u)
        for i, t in tt.items():
            d = len(t) - n
            if not 0 <= d <= n:
                continue
            for pat in combinations(range(n), n - d):
                mask = ''.join(('1' if j in pat else '2' for j in range(n)))
                y = pieces28(t, mask)
                mu = dict(zip(u, y))
                if not all((mu[s] == v for s, v in zip(u, y))):
                    continue
                bit = 1 << len(V)
                idx[0, p] |= bit
                idx[1, i] |= bit
                for s, v in mu.items():
                    idx[2, s] |= bit
                    idx[3, s, v] |= bit
                V.append((p, i, mask))
                rel.append(tuple(mu.items()))
    G = []
    full = (1 << len(V)) - 1
    for j, (p, i, wd) in enumerate(V):
        banned = idx[0, p] | idx[1, i]
        for s, v in rel[j]:
            banned |= idx[2, s] ^ idx[3, s, v]
        G.append(full ^ banned)
        assert not G[-1] >> j & 1
    assert V == sorted(V)
    return (V, G)

def fit28V(X, T):
    V, G = graph28V(X, T)
    k, calls = opt28(G)
    h = hashlib.sha256()
    last = None
    m = 0
    u2 = []
    for indices in sols28(G, k):
        pairs = [V[j] for j in indices]
        assert last is None or last < pairs
        last = pairs
        assert len(set((p for p, _, _ in pairs))) == k == len(set((i for _, i, _ in pairs)))
        lut = {}
        for p, i, mask in pairs:
            for a, b in zip(X[p], pieces28(T[i], mask)):
                assert lut.setdefault(a, b) == b
        u2.append(sum((len(y) == 2 for y in lut.values())))
        h.update(stable(pairs).encode('ascii'))
        m += 1
    assert m >= 1
    return dict(two=[min(u2), max(u2)], source=len(X), target=len(T), v=len(V), e=sum((b.bit_count() for b in G)) // 2, k=k, m=m, vertices=sigrows(V), witnesses=h.hexdigest(), calls=calls)

def hold28V(X, Y, T, pr):
    V, G = graph28V(X, T)
    k = pr['k']
    assert sigrows(V) == pr['vertices'] and opt28(G)[0] == k
    root = hashlib.sha256()
    h = hashlib.sha256()
    D = {w: i for i, w in T.items()}
    allnew = set()
    mins = [len(Y) + 1] * 4
    maxs = [0] * 4
    for n, sol in enumerate(sols28(G, k), 1):
        p = [V[i] for i in sol]
        root.update(stable(p).encode('ascii'))
        table = {}
        use = set()
        for a, b, mask in p:
            use.add(b)
            for s, t in zip(X[a], pieces28(T[b], mask)):
                assert table.setdefault(s, t) == t
        full = old = fresh = 0
        add = set()
        for w in Y.values():
            if not all((c in table for c in w)):
                continue
            full += 1
            v = ''.join((table[c] for c in w))
            idx = D.get(v)
            if idx is None:
                continue
            if idx in use:
                old += 1
            else:
                add.add(idx)
                fresh += 1
        allnew.update(add)
        row = [n, full, old, fresh, len(add)]
        assert len(add) <= fresh and full >= old + fresh
        mins = list(map(min, mins, row[1:]))
        maxs = list(map(max, maxs, row[1:]))
        h.update(stable(row).encode('ascii'))
    assert n == pr['m'] and root.hexdigest() == pr['witnesses']
    return dict(n=n, held=len(Y), sha=h.hexdigest(), lo=mins, hi=maxs, union=len(allnew))

def train28V(L, X):
    return {ed: {mode: fit28V(unique28(chosen(z, 'a', 1), mode), L) for mode in ('A', 'G')} for ed, z in X.items()}

def eval28V(L, X, P):
    assert train28V(L, X) == P
    hold = {}
    all28 = {}
    for ed, z in X.items():
        s = chosen(z, 'a', 1)
        vis = set(s.values())
        e = chosen(z, 'a', 0)
        hold[ed] = {mode: hold28V(unique28(s, mode), unique28(e, mode, vis), L, P[ed][mode]) for mode in 'AG'}
        all28[ed] = {mode: {a: fit28V(unique28(chosen(z, a, None), mode), L) for a in 'a'} for mode in 'AG'}
    gates = {}
    for mode in 'AG':
        a = all28['ZL'][mode]['a']['k']
        flags = [a >= 8, *[hold[e][mode]['lo'][3] >= (3 if e == 'ZL' else 1) for e in FNS]]
        gates[mode] = dict(pass_all=all(flags), conditions=flags)
    return dict(held=hold, both=all28, gates=gates)

def test28V():
    rng = random.Random(28954)
    size = cases = mt = 0
    for _ in range(310):
        X = unique28({u: ''.join(rng.choices('xyw', k=rng.randint(1, 3))) for u in range(rng.randint(1, 4))}, 'A')
        Y, _ = firstnames([[''.join(rng.choices('ab', k=rng.randint(1, 5)))] for j in range(rng.randint(1, 4))])
        v, g = graph28V(X, Y)
        ids = list(sorted(set((c for t in X.values() for c in t))))
        sols = set()
        vertices = set()
        edges = set()
        for code in product(('a', 'b', 'ab', 'ba', 'aa', 'bb'), repeat=len(ids)):
            c = dict(zip(ids, code))
            opts = []
            for i, a in X.items():
                w = ''.join((c[d] for d in a))
                for j, t in Y.items():
                    if w == t:
                        opts.append((i, j, ''.join((str(len(c[d])) for d in a))))
            for r in range(len(opts) + 1):
                for z in combinations(opts, r):
                    size += 1
                    if len(set((i for i, j, m in z))) < r or len(set((j for i, j, m in z))) < r:
                        continue
                    if r == 1:
                        vertices.add(z[0])
                    if r == 2:
                        edges.add(z)
                    sols.add(z)
        assert sorted(vertices) == v
        assert edges == {(a, b) for i, a in enumerate(v) for j, b in enumerate(v) if i < j and g[i] >> j & 1}
        best = max(map(len, sols))
        top = sorted((t for t in sols if len(t) == best))
        assert best == opt28(g)[0]
        assert top == [tuple((v[i] for i in seq)) for seq in sols28(g, best)]
        q = fit28V(X, Y)
        assert q['witnesses'] == sigrows(top)
        cases += 1
        mt += len(top)
    assert graph28V({1: 'xx'}, {1: 'abb', 2: 'abac', 3: 'abab'})[0] == [(1, 3, '22')]
    assert graph28V({1: 'xy'}, {1: 'abc'})[0] == [(1, 1, '12'), (1, 1, '21')]
    x = {1: 'xyx', 2: 'yyzz'}
    names = {1: 'bacb', 2: 'acacbb'}
    assert graph28V(x, names)[0] == [(1, 1, '121'), (2, 2, '2211')]
    q = fit28V(x, names)
    assert q['k'] == 2 and q['m'] == 1
    new = {1: 'y', 2: 'xx', 3: 'zxy', 4: 'xxk', 5: 'yxzz'}
    names.update({3: 'ac', 4: 'bb', 5: 'bbac'})
    q = fit28V(x, names)
    r = hold28V(x, new, names, q)
    assert r['lo'] == r['hi'] == [4, 0, 3, 3]
    return dict(n=cases, all_count=size, maximum_count=mt, planted=r)
L, S, pre = in28()
n_toy = test28()
v_toy = test28V()
length = prefix28V(L, S)
N = train28(L, S)
V = train28V(L, S)
print(stable(dict(pre=pre, n_toy=n_toy, v_toy=v_toy, length=length, N=dict(train=N, rest=eval28(L, S, N)), V=dict(train=V, rest=eval28V(L, S, V)))), end='')
