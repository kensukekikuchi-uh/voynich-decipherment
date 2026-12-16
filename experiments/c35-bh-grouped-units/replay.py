from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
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
import random, unicodedata as ud

@lru_cache(maxsize=1)
def mac22():
    b = Path(sys.argv[2]).read_bytes()
    assert h5(b) == '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6'
    lines = [''.join(re.findall('[a-z]+', ''.join((c for c in ud.normalize('NFD', u['text'].split('About this digital edition')[0].lower()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i'))) for u in json.loads(b)['chapters']]
    assert h5(stable(lines)) == 'b19fd46fc3c29eacd9aa444d280bcac1ebc2aafdddfdf6196d5a88c575ace81e'
    return lines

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

def stream35(ed, blocks=None):
    if blocks is None:
        blocks = src22(ed, True)
    if ed is not None:
        assert sum((max(0, sum((len(w) for _, w in b)) - 31) for b in blocks)) == {'ZL': 77723, 'IT': 158986, 'RF': 141922}[ed]
    for arm in 'WI':
        words = [tuple(v) for b in blocks for v in ([w for a, w in b] if arm == 'W' else [''.join((w for a, w in b))])]
        N = Counter(words)
        stack = []
        for k in range(1, 65 if ed is not None else 3):
            F = Counter()
            for w, n in N.items():
                for z in zip(w, w[1:]):
                    F[z] += n
            a, b = min(F, key=lambda z: (-F[z], z))
            stack.append((a, b, F[a, b]))

            def join(w):
                j = 0
                y = []
                while j < len(w):
                    if w[j] == a and j + 1 < len(w) and (w[j + 1] == b):
                        y.append(a + b)
                        j += 2
                    else:
                        y.append(w[j])
                        j += 1
                return tuple(y)
            converter = {w: join(w) for w in N}
            N2 = Counter()
            for w, n in N.items():
                N2[converter[w]] += n
            N = N2
            words = [converter[w] for w in words]
            if k in (32, 64) or ed is None:
                it = iter(words)
                raw = [tuple((s for z in (bb if arm == 'W' else [0]) for s in next(it))) for bb in blocks]
                assert not list(it)
                yield (arm + str(k), raw, 0, h5(stable(stack)))
    for d in (2, 3):
        for i in range(d):
            raw = []
            for b in blocks:
                r = ''.join((w for a, w in b))
                raw.append(tuple((r[k:k + d] for k in range(i, len(r) - d + 1, d))))
            yield ('P%d%d' % (d, i), raw, i, None)

def minima35(u, K):
    c = Counter()
    a = 0
    k = 0
    for i, s in enumerate(u):
        if c[s] > 0:
            k += 1
        c[s] += 1
        if k < K:
            continue
        while c[u[a]] == 1:
            c[u[a]] -= 1
            a += 1
        yield (a, i + 1)
        c[u[a]] -= 1
        a += 1
        k -= 1

def pats35(u):
    t = {}
    return [t.setdefault(s, len(t)) for s in u]

def candidates35(blocks, K):
    for n, b in enumerate(blocks, 1):
        for a, j in minima35(b, K):
            yield (n, a + 1, j, pats35(b[a:j]))

def intake35():
    out = {}
    for ed in FNS:
        for tag, blocks, off, msha in stream35(ed):
            k = ed + '-' + tag
            row = [msha, len(blocks), sum(map(len, blocks)), len({s for b in blocks for s in b})]
            for K in (12, 16):
                h = hashlib.sha256()
                size = Counter()
                for z in candidates35(blocks, K):
                    h.update(stable(z).encode('ascii'))
                    size[len(z[-1])] += 1
                row.append([sum(size.values()), min(size), max(size), h.hexdigest()])
            out[k] = row
    return out
from bisect import bisect_right

def lat35(text, dmax):
    joined = ''.join(text)
    starts = []
    p = 0
    mask = {f: bytearray((len(joined) + 7) // 8) for f in set(joined)}
    for v in text:
        starts.append(p)
        p += len(v)
    for j, v in enumerate(joined):
        mask[v][j // 8] |= 1 << (j & 7)
    x = [int.from_bytes(v, 'little') for v in mask.values()]
    eq = {}
    legal = {}
    for d in range(1, dmax + 1):
        r = 0
        for z in x:
            r |= z & z >> d
        eq[d] = r
        legal[d] = sum(((1 << max(0, len(w) - d + 1)) - 1 << u for u, w in zip(starts, text)))
    return (joined, starts, eq, legal)

def disjoint35(pattern):
    by = defaultdict(list)
    for i, q in enumerate(pattern):
        by[q].append(i)
    paired = []
    for xs in by.values():
        paired += list(zip(xs[::2], xs[1::2]))
    return (by, paired)

def slots35(L, w):
    joined, starts, eq, legal = L
    by, pairs = disjoint35(w)
    t = z = legal[len(w)]
    for x, y in pairs:
        e = eq[y - x] >> x
        t = t & e | z
        z &= e
        if not t:
            return
    while t:
        bit = t & -t
        t ^= bit
        j = bit.bit_length() - 1
        d = 0
        ties = 1
        for idx in by.values():
            if len(idx) == 1:
                continue
            if len(idx) == 2:
                if joined[j + idx[0]] != joined[j + idx[1]]:
                    d += 1
                    ties *= 2
            else:
                c = Counter((joined[j + i] for i in idx))
                a = max(c.values())
                d += len(idx) - a
                ties *= sum((n == a for n in c.values()))
            if d > 1:
                break
        if d <= 1:
            ch = bisect_right(starts, j) - 1
            yield (ch + 1, j - starts[ch] + 1, len(w), len(by), len(set(joined[j:j + len(w)])), d, ties)

def check35(w, text, allmaps=False):
    m = len(set(w))
    n = len(w)
    for i, t in enumerate(text, 1):
        for j in range(len(t) - n + 1):
            v = t[j:j + n]
            by = defaultdict(str)
            for g, c in zip(w, v):
                by[g] += c
            groups = list(by.values())
            d = sum((len(s) - max((s.count(q) for q in set(s))) for s in groups))
            ties = math.prod((sum((s.count(q) * 2 >= len(s) for q in set(s))) for s in groups)) if d <= 1 else 0
            if allmaps:
                costs = Counter((sum((x != e for x, s in zip(a, groups) for e in s)) for a in product(sorted(set(v)), repeat=m)))
                assert d == min(costs)
                if d <= 1:
                    assert ties == costs[d]
            if d <= 1:
                yield (i, j + 1, n, m, len(set(v)), d, ties)

def z35_qa():
    obj = list(stream35(None, [[(1, 'aaaaa'), (2, 'bbbbb')], [(1, 'a'), (2, 'ab')]]))
    assert obj[0][1] == [('aa', 'aa', 'a', 'b', 'b', 'b', 'b', 'b'), ('a', 'a', 'b')]
    assert obj[0][3] == h5(stable([['a', 'a', 4]]))
    assert obj[1][1] == [('aa', 'aa', 'a', 'bb', 'bb', 'b'), ('a', 'a', 'b')]
    assert obj[2][1][1] == ('aa', 'b') and obj[2][3] == h5(stable([['a', 'a', 5]]))
    assert obj[4][1][1] == ('aa',) and obj[5][1][1] == ('ab',) and (obj[8][1][1] == ())
    m = 0
    b = 0
    c = 0
    for n in range(1, 8):
        for z in product('ab', repeat=n):
            for K in range(1, 5):

                def r(u):
                    return len(u) - len(set(u))
                Y = [(i, j) for i in range(n) for j in range(i + 1, n + 1) if r(z[i:j]) >= K and r(z[i + 1:j]) < K and (r(z[i:j - 1]) < K)]
                assert Y == list(minima35(z, K))
                b += 1
            if n <= 6:
                for T in (['ab', 'a', 'baa', 'aaabb'], ['cacbc', 'cbaabb', 'aaaa'], ['abca', 'zzzzzzz', 'cabacbcb']):
                    for TS in (T, [w[::-1] for w in T]):
                        a = list(slots35(lat35(TS, n), z))
                        assert a == list(check35(z, TS, True))
                        for row in a:
                            assert 1 <= row[1] <= len(TS[row[0] - 1]) - n + 1
                        m += 1
    gen = random.Random(12711)
    for _ in range(200):
        w = [gen.randrange(10) for i in range(32)]
        for k in range(3):
            t = ''.join(('abcd'[a % 4] for a in w))
            assert len(set(w)) > 4
            q = list((i for i, x in enumerate(w) if w.count(x) > 1))
            x = q[0]
            y = next((i for i in q if w[i] != w[x]))
            t = ''.join(('z' if i in [x, y][:k] else v for i, v in enumerate(t)))
            a = list(slots35(lat35([t], len(w)), w))
            assert a == list(check35(w, [t]))
            assert not a if k == 2 else a[0][-2] == k
            c += 1
    return [m, b, c]

def r35(pre=None):
    texts = mac22()
    if pre is None:
        return [h5(stable(texts)), intake35(), z35_qa()]
    assert h5(stable(texts)) == pre[0] and z35_qa() == pre[2]
    C = pre[1]
    D = max((r[b][2] for r in C.values() for b in (4, 5)))
    targets = {o: (T, lat35(T, D)) for o, T in [('+', texts), ('-', [s[::-1] for s in texts])]}
    totals = {n: mask.bit_count() for n, mask in targets['+'][1][3].items()}
    out = {}
    witness = {}
    for ed in FNS:
        for tag, blocks, off, msha in stream35(ed):
            k = ed + '-' + tag
            assert [msha, len(blocks), sum(map(len, blocks)), len({s for b in blocks for s in b})] == C[k][:4]
            for ki, K in enumerate([12, 16]):
                h = hashlib.sha256()
                mn = D
                mx = 0
                total = n = 0
                rows = {o: [] for o in targets}
                for z in candidates35(blocks, K):
                    h.update(stable(z).encode('ascii'))
                    p, a, b, w = z
                    mn = min(mn, len(w))
                    mx = max(mx, len(w))
                    n += 1
                    total += totals[len(w)]
                    for o, (T, L) in targets.items():
                        found = list(slots35(L, w))
                        if n == 1:
                            assert found == list(check35(w, T))
                        for r in found:
                            i, j = r[:2]
                            H = [T[i - 1][j - 1:j - 1 + len(w)]]
                            assert list(check35(w, H)) == [(1, 1, *r[2:])]
                            rows[o].append([p, a, b, *r])
                assert [n, mn, mx, h.hexdigest()] == C[k][ki + 4]
                for o, ls in rows.items():
                    assert ls == sorted(ls)
                    label = k + '-' + str(K) + o
                    hits0 = sum((x[-2] == 0 for x in ls))
                    out[label] = [n, total, hits0, len(ls) - hits0, h5(''.join(map(stable, ls)))]
                    if ls:
                        witness[label] = ls
    return [out, witness]

def dist35(x, y):
    groups = defaultdict(Counter)
    assert len(x) == len(y)
    for u, v in zip(x, y):
        groups[u][v] += 1
    best = sum((max(z.values()) for z in groups.values()))
    choices = [tuple(sorted((a for a, b in z.items() if b == max(z.values())))) for z in groups.values()]
    return (len(x) - best, len(x) - len(groups), lambda: (dict(zip(groups, p)) for p in product(*choices)))

def combine35(X):
    S = []
    for key, group in groupby(sorted(((n, c, i - a, a, b) for n, a, b, c, i, *_ in X)), key=lambda x: x[:3]):
        n, c, d = key
        end = None
        for _, _, _, a, b in group:
            if end is None or a > end:
                S.append([n, a, b, c, a + d])
            else:
                S[-1][2] = max(S[-1][2], b)
            end = S[-1][2]
    return sorted(S)

def grow35(row, B, T):
    n, a, b, c, i = row[:5]
    x, y = (B[n - 1], T[c - 1])
    delta = i - a
    for l in range(min(a, i)):
        for r in range(min(len(x) - b, len(y) - b - delta) + 1):
            u, v = (a - l, b + r)
            d, k, _ = dist35(x[u - 1:v], y[u - 1 + delta:v + delta])
            if d > 1:
                break
            yield (n, u, v, c, u + delta, v + delta, k, d)
        if r == 0 and d > 1:
            break

def transfer35(row, B, T):
    n, a, b, c, i = row[:5]
    x, y = (B[n - 1], T[c - 1])
    d = i - a
    err, k, gen = dist35(x[a - 1:b], y[i - 1:b + d])
    yout = []
    for table in gen():
        for h in (16, 32, 64):
            L = max(0, -d, a - 1 - h)
            R = min(len(x), len(y) - d, b + h)

            def get(t):
                pos = set()
                A = E = B = 0
                for j in t:
                    if x[j] not in table:
                        B += 1
                    elif table[x[j]] == y[j + d]:
                        A += 1
                        pos.add(x[j])
                    else:
                        E += 1
                return ([len(t), len(t) == h, A, E, B, len(pos)], pos)
            left, l = get(range(L, a - 1))
            right, r = get(range(b, R))
            union = len(l | r)
            gate = err <= 1 and h == 32 and left[1] and right[1] and (min(left[2], right[2]) > 0) and (union >= 6) and (left[3] + right[3] <= 2)
            yout.append([h, left, right, union, gate])
    return [row[:5], err, k, yout]

def exhaust35(w, y, K):
    hits = []
    cores = []
    for length in range(1, min(len(w), len(y)) + 1):
        for a in range(len(w) - length + 1):
            x = w[a:a + length]
            k = length - len(set(x))
            idx = sorted(set(x))
            if k < K:
                continue
            for i in range(len(y) - length + 1):
                v = y[i:i + length]
                cc = Counter((sum((m[u] != j for u, j in zip(x, v))) for q in product(sorted(set(y)), repeat=len(idx)) for m in [dict(zip(idx, q))]))
                d = min(cc)
                e, r, g = dist35(x, v)
                assert d == e and cc[d] == sum((1 for _ in g()))
                if d > 1:
                    continue
                z = (1, a + 1, a + length, 1, i + 1, i + length, k, d)
                hits.append(z)
                if (a, a + length) in set(minima35(w, K)):
                    cores.append(z)
    assert sorted(hits) == sorted(set((t for row in cores for t in grow35(row, [w], [y]))))
    return (len(hits), len(cores))
from itertools import groupby

def toy35h():
    z = [exhaust35(''.join(a), ''.join(b), 2) for a in product('01', repeat=5) for b in product('ab', repeat=5)]
    assert combine35([(1, 3, 6, 2, 7), (1, 5, 9, 2, 9), (1, 11, 15, 2, 15), (1, 5, 9, 1, 9)]) == [[1, 3, 9, 2, 7], [1, 5, 9, 1, 9], [1, 11, 15, 2, 15]]
    w = 'abcdefff' * 13
    x = w.upper()
    row = [1, 33, 64, 1, 33]
    assert transfer35(row, [w], [x])[3][1][-1]
    assert not transfer35(row, [w], [x[:94]])[3][1][-1]
    assert transfer35(row, ['z' * 32 + w[32:]], [x])[3][1][1] == [32, True, 0, 0, 32, 0]
    assert transfer35([1, 1, 2, 1, 1], ['aa'], ['XY'])[3][0][1] == [0, False, 0, 0, 0, 0]
    return [len(z), *map(sum, zip(*z)), h5(stable(z))]

def r35h(old, proof=None):
    T = mac22()
    pre = {'test': toy35h(), 'M': h5(stable(T)), 'core': h5(stable(old))}
    raw = {}
    for tag, bb, i, ms in stream35('RF'):
        if tag not in ('P20', 'W32'):
            continue
        key = 'RF-' + tag + '-12+'
        pre[tag] = [ms, h5(stable(bb)), len(bb)]
        raw[tag] = bb
        V = old[key]
        spots = {(n, l, r) for n, l, r, *_ in V}
        checks = [z[:3] for z in candidates35(bb, 12) if z[:3] in spots]
        assert [tuple(z[:3]) for z in V] == checks
    if proof is None:
        return pre
    assert proof == pre
    result = {}
    for tag, bb in raw.items():
        key = 'RF-' + tag + '-12+'
        V = old[key]
        W = combine35(V)
        B = [transfer35(x, bb, T) for x in V]
        U = [transfer35(x, bb, T) for x in W]
        assert all((t[1] == 1 and t[2] == 12 and (len(t[3]) == 3) for t in B))
        X = sorted({z for x in V for z in grow35(x, bb, T)})
        k = max((z[6] for z in X))
        m = max((z[2] - z[1] + 1 for z in X))
        result[key] = {'cores': B, 'union': U, 'ext': X, 'maxK': [k, sum((z[6] == k for z in X))], 'maxLen': [m, sum((z[2] - z[1] + 1 == m for z in X))], 'sha': h5(''.join(map(stable, X))), 'gate': any((t[-1] for x in U for t in x[3]))}
    return result
pre = r35()
A = r35(pre)
assert set(A[1]) == {'RF-P20-12+', 'RF-W32-12+'}
heldpre = r35h(A[1])
H = r35h(A[1], heldpre)
print(stable({'pre': pre, 'B': A, 'Hpre': heldpre, 'H': H}), end='')
