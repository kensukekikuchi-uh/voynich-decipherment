from pathlib import Path
import sys
import hashlib
assert hashlib.sha256((Path(__file__).resolve().parent/"square_w.py").read_bytes()).hexdigest()=="e5291b116e749aeae4ca22d10f1726205863df1c576c9994c186e08e0c9fce25"
sys.path.insert(0, str(Path(__file__).resolve().parent))
from square_w import FNS, at32, stable, source32, index32, squares32, sig32, h5, compute32, test32
from itertools import groupby, product
from functools import lru_cache
from collections import defaultdict, Counter

def islands32(B):
    first = {}
    maxu = {}
    runs = {}
    for i, row in enumerate(B, 1):
        n = 0
        for w, g in groupby(row, lambda r: r[1]):
            A = list(g)
            first.setdefault(w, A[0][0])
            k = len(A)
            maxu[w] = max(maxu.get(w, 0), k)
            runs.setdefault(w, []).append((i, n, k))
            n += k
    out = []
    for i, row in enumerate(B, 1):
        n = 0
        for active, g in groupby(row, lambda r: maxu[r[1]] >= 2):
            A = list(g)
            if active:
                out.append((i, n, A))
            n += len(A)
    return (out, maxu, runs, first)

def isi32(B):
    out, maxu, runs, first = islands32(B)
    rows = ([i, n + j + 1, pos, first[w], maxu[w]] for i, n, A in out for j, (pos, w) in enumerate(A))
    return [len(out), sum((len(A) for i, n, A in out)), sorted(Counter((len(A) for i, n, A in out)).items()), sig32(rows)]
FIXI32 = {'IT': [7565, 12141, [[1, 4843], [2, 1631], [3, 646], [4, 263], [5, 103], [6, 52], [7, 12], [8, 6], [9, 5], [10, 2], [11, 2]], '47f6b6f8b7d5e9748ee3684953715079b883d15c32f131e07374c220d2c17f48'], 'RF': [7195, 11196, [[1, 4739], [2, 1521], [3, 578], [4, 201], [5, 97], [6, 37], [7, 14], [8, 3], [9, 3], [10, 1], [11, 1]], 'cc3b1607ea11524af90c27d5e919641e1f0534ceb078bceb2c76e1ca4915e7aa'], 'Re': [6548, 9233, [[1, 4707], [2, 1268], [3, 397], [4, 106], [5, 52], [6, 13], [7, 4], [9, 1]], 'fca34268a06c4d8df7c33fc18800c50d9b8d9bdd5712cff8724e7c46a0b56937'], 'ZL': [6645, 10124, [[1, 4455], [2, 1385], [3, 491], [4, 200], [5, 77], [6, 28], [7, 5], [8, 1], [9, 1], [10, 1], [11, 1]], 'e33d4794f4c572fe0c9f9e8bbeda4c6f1641742a7c3871f8a63335b54cc53f36']}

# Edges consume an entire q. Longest paths are upper bounds for constrained DFS.
def query32(Y):
    E, profile = index32(Y)
    base = [0]
    for x in Y:
        base.append(base[-1] + 1 + len(x))
    out = defaultdict(list)
    for num, w, caps, starts, val in E:
        mx = max((k for k in (2, 3, 4) if caps[k]))
        for i, J in starts[1].items():
            for j in J:
                a = base[i] + j
                assert j + w <= len(Y[i])
                out[a].append((num, mx, a + w))
    high = bytearray(base[-1]) if max(map(len, Y), default=0) < 255 else [0] * base[-1]
    for a in sorted(out, reverse=True):
        high[a] = 1 + max((high[b] for _, _, b in out[a]))
    H = max(high, default=0)
    queries = sorted(out, key=high.__getitem__, reverse=True)

    # Pattern entries are (local equivalence class, required repetition order).
    @lru_cache(None)
    def feasible(pat):
        n = len(pat)
        if not n:
            return 1
        assign = [0] * n

        def seek(j, x):
            if j == n:
                return True
            if high[x] < n - j:
                return False
            cl, m = pat[j]
            fixed = assign[cl]
            for q, k, y in out[x]:
                if k < m or (fixed and fixed != q):
                    continue
                assign[cl] = q
                if seek(j + 1, y):
                    return True
                assign[cl] = fixed
            return False
        for start in queries:
            if high[start] < n:
                break
            if seek(0, start):
                return 1
        return 0

    def check(a, m):
        n = len(a)
        p = {}
        if n > H:
            return (0, 0, 0, 0)
        D = tuple(((p.setdefault(x, len(p)), m[x]) for x in a))
        X = feasible(tuple(((j, r) for j, (c, r) in enumerate(D))))
        D2 = feasible(tuple(((c, 2) for c, r in D)))
        both = feasible(D) if X and D2 else 0
        return (1, X, D2, both)
    return (profile, H, check)

def windows32(B, check):
    islands, m, _, _ = islands32(B)
    r = {}
    for i, j, A in islands:
        for a in range(len(A)):
            for b in range(a + 1, len(A) + 1):
                r[i, j + a, j + b] = check([w for p, w in A[a:b]], m)
    return r

# Pack position-disjoint obstructions with their own tandem witnesses.
def cert32(B, z, r, k):
    islands, m, runs, _ = z

    def ok(i, a, b):
        return a == b or r[i, a, b][k]
    bad = []
    longest = 0
    for i, a, b in r:
        if ok(i, a, b):
            longest = max(longest, b - a)
        else:
            if ok(i, a + 1, b) and ok(i, a, b - 1):
                bad.append((b - a, i, a))
            if a > 0 and (i, a - 1, b) in r:
                assert not ok(i, a - 1, b)
            if (i, a, b + 1) in r:
                assert not ok(i, a, b + 1)
    reject = sum((not ok(i, j, j + len(A)) for i, j, A in islands))

    def bounds(i, j, k):
        return [B[i - 1][j][0], B[i - 1][k - 1][0]]
    v = [bounds(i, a, a + n) for n, i, a in bad]
    answer = dict(rejected=reject, minimal=len(bad), lengths=sorted(Counter((n for n, i, a in bad)).items()), longest=longest, examples=v[:1] + v[-1:] if v else [])
    if k < 2:
        return answer
    used = set()
    cert = []
    for n, i, a in sorted(bad):
        P = {(i, j) for j in range(a, a + n)}
        if P & used:
            continue
        W = []
        ps = set()
        for w in dict.fromkeys((w for id, w in B[i - 1][a:a + n])):
            h = 2 if k == 2 else m[w]

            def choices():
                for b, j, u in runs[w]:
                    for t in range(j, j + u - h + 1):
                        U = {(b, x) for x in range(t, t + h)}
                        if not U & used:
                            yield (-len(U & P), b, t, U)
            best = min(choices(), default=None)
            if best is None:
                break
            _, b, t, U = best
            assert not U & ps and all((B[l - 1][x][1] == w for l, x in U))
            W.append(bounds(b, t, t + h))
            ps |= U
        else:
            assert not (P | ps) & used
            used |= P | ps
            cert.append(bounds(i, a, a + n) + [W])
    answer['packing'] = [len(cert), len(used), sig32(cert), cert[:1] + cert[-1:] if cert else []]
    return answer

def record32(B, r):
    z = islands32(B)
    ret = {name: cert32(B, z, r, k) for k, name in enumerate(('U', 'X', 'D2', 'D'))}
    ret['windows'] = len(r)
    ret['SHA'] = sig32(([B[i - 1][a][0], B[i - 1][b - 1][0], *v] for (i, a, b), v in r.items()))
    return ret

def scoreI32(Y):
    T = {}
    first = {}
    for sign, Z in [('+', Y), ('-', [row[::-1] for row in Y])]:
        pro, H, check = query32(Z)
        T[sign] = dict(profile=pro, depth=H)
        for e in FNS:
            B = at32(e, 'G')
            assert stable(isi32(B)) == stable(FIXI32[e])
            r = windows32(B, check)
            T[e + sign] = record32(B, r)
            if sign == '+':
                first[e] = r
            else:
                assert first[e].keys() == r.keys()
                combo = {p: tuple(map(max, first[e][p], x)) for p, x in r.items()}
                T[e + '?'] = record32(B, combo)
        del check
    assert T['+']['depth'] == T['-']['depth']
    return T

def bruteI32(Y):
    q = {}
    for y in Y:
        for i in range(len(y)):
            for j in range(i + 1, len(y) + 1):
                v = y[i:j]
                if y[j:j + len(v)] != v:
                    continue
                r = 2
                while y[i + r * len(v):i + (r + 1) * len(v)] == v:
                    r += 1
                q[v] = max(q.get(v, 2), r)
    poses = defaultdict(list)
    for y in Y:
        for i in range(len(y)):

            def walk(a, s):
                for v in q:
                    j = a + len(v)
                    if y[a:j] == v:
                        seq = s + (v,)
                        poses[len(seq)].append(seq)
                        walk(j, seq)
            walk(i, ())

    def check(S, m):
        vals = [0, 0, 0, 0]
        for seq in poses[len(S)]:
            power = all((q[v] >= m[w] for v, w in zip(seq, S)))
            ids = len(set(zip(S, seq))) == len(set(S))
            vals = [1, int(power or vals[1]), int(ids or vals[2]), int(power and ids or vals[3])]
        return tuple(vals)
    return (q, max(poses, default=0), check)

def toyI32():
    T = []
    hits = set()
    for n in range(1, 8):
        for y in product([0, 1], repeat=n):
            Y = [y, (1, 2, 2, 2, 0)] if n % 2 == 0 else [y]
            p, H, f = query32(Y)
            q, h, bf = bruteI32(Y)
            assert p['roots'] == len(q) and H == h
            for l in range(1, 5):
                for s in product(range(2), repeat=l):
                    m = {0: 2, 1: 3}
                    v = f(s, m)
                    assert v == bf(s, m)
                    hits.add(v)
                    T.append((n, y, s, v))
    for Y in [[(0, 1) * 3], [(0, 1, 0), (1, 1, 0, 1)], [(1, 1, 0, 1, 2, 0, 2, 2)], [(1, 1, 0, 0, 1, 0, 1, 2, 2, 2)]]:
        for yy in [Y, [x[::-1] for x in Y]]:
            p, H, f = query32(yy)
            q, h, bf = bruteI32(yy)
            assert p['roots'] == len(q) and H == h
            for s in product(range(4), repeat=4):
                m = {0: 2, 1: 3, 2: 2, 3: 2}
                v = f(s, m)
                assert v == bf(s, m)
                hits.add(v)
                T.append((yy, s, v))
    assert (1, 0, 1, 0) in hits and (1, 1, 1, 1) in hits
    _, H, f = query32([(8, 8)])
    assert H == 2 and f((0, 1), {0: 2, 1: 2})[-1] == 1
    B = [[(str(i) + ':' + str(j), s) for j, s in enumerate(u)] for i, u in enumerate(['abc', 'abc', 'bb', 'aa', 'cc', 'aa', 'cc', 'bb'])]
    r = windows32(B, f)
    tr = record32(B, r)
    ex = [['0:0', '0:2', [['3:0', '3:1'], ['2:0', '2:1'], ['4:0', '4:1']]], ['1:0', '1:2', [['5:0', '5:1'], ['7:0', '7:1'], ['6:0', '6:1']]]]
    assert tr['D']['packing'] == [2, 18, sig32(ex), ex] and tr['D2']['packing'] == tr['D']['packing']
    assert tr['U']['minimal'] == tr['D']['rejected'] == 2
    B = [[('a0', 'a'), ('a1', 'a'), ('a2', 'a')], [('a3', 'a')]]
    s = record32(B, windows32(B, f))
    assert s['D']['minimal'] == 4 and s['D']['packing'][:2] == [1, 3]
    assert s['D2']['minimal'] == 1 and s['D2']['packing'][:2] == [1, 3]
    return dict(n=len(T), sha=sig32(T), states=sorted(hits), bundles=tr['D']['packing'][2])

def EQ32(W):
    d = {}
    return ''.join((chr(65 + d.setdefault(w, len(d))) for w in W))

def sq32(W):
    return [(i, w) for i in range(len(W)) for w in range(1, (len(W) - i) // 2 + 1) if W[i:i + w] == W[i + w:i + 2 * w]]

def phi32(B):
    return [(i, j, k, eq) for i, g in enumerate(B, 1) for j in range(len(g)) for k in range(j + 4, min(len(g), j + 9) + 1) if (eq := EQ32([w for pos, w in g[j:k]])) and min(Counter(eq).values()) >= 2 and sq32(eq)]

def posC32(e):
    B = at32(e, 'G')
    D = phi32(B)
    return [[B[i - 1][j][0], B[i - 1][k - 1][0], eq] for i, j, k, eq in D]

def pc32():
    return {e: [len((d := posC32(e))), dict(Counter((x[2] for x in d))), sig32(d)] for e in FNS}
FIXC32 = {'IT': [17, {'AABB': 1, 'AABBA': 1, 'ABAAB': 1, 'ABAB': 5, 'ABBA': 7, 'ABBAB': 2}, '1403cbc6d500bfbff2ffc7cbdf150ee88ce745c4d11a0569f7bbe386c6d5afa4'], 'RF': [16, {'AABB': 1, 'AABBA': 1, 'ABAAB': 1, 'ABAB': 3, 'ABBA': 8, 'ABBAB': 2}, '0c745d9c8d627471f5acb9d7b475cf61d87229daaa9579f88d06e84883edc894'], 'Re': [10, {'ABAAB': 1, 'ABAB': 2, 'ABBA': 6, 'ABBAB': 1}, '7094349ff2b5d9982581edd4cb8e50231cd2abef0549ba9152ccf7599bfab563'], 'ZL': [15, {'AABB': 1, 'AABBA': 1, 'ABAAB': 1, 'ABAB': 2, 'ABBA': 8, 'ABBAB': 2}, '66889b043630b827721aed7c98d715be88b63312532412cce8d5b839fa16546f']}
SHC = tuple((''.join(s) for n in (4, 5) for s in product('AB', repeat=n) if s[0] == 'A' and min(Counter(s).values()) >= 2))

def allowed32(t, Y, j, u, v):
    n = len(Y)
    a = b = None
    for g in t:
        k = j + (u if g == 'A' else v)
        if j < 0 or n < k:
            return -1
        if g == 'A':
            if a is None:
                a = Y[j:k]
            elif a != Y[j:k]:
                return -1
        elif b is None:
            b = Y[j:k]
        elif b != Y[j:k]:
            return -1
        j = k
    return int(a == b)

# A mixed square fixes total width. Single-letter powers may leave one free width.
def cenum32(Y):
    out = {t: [] for t in SHC}
    for b, y in enumerate(Y, 1):
        sq = squares32(y)
        wset = sorted(set((w for j, w in sq)))
        lo = defaultdict(list)
        for i, x in enumerate(y):
            lo[x].append(i)
        for t in SHC:
            row = out[t]

            def check(j, x, z):
                if j < 0 or j + x * t.count('A') + z * t.count('B') > len(y):
                    return
                k = allowed32(t, y, j, x, z)
                if k >= 0:
                    row.append((b, j + 1, x, z, k))
            ab = [i for i in range(len(t) - 3) if t[i:i + 4] in ('ABAB', 'BABA')]
            if 'B' not in t:
                for j, w in sq:
                    check(j, w, 0)
            elif ab:
                r = ab[0]
                for j, w in sq:
                    for x in range(1, w):
                        z = w - x
                        check(j - t[:r].count('A') * x - t[:r].count('B') * z, x, z)
            elif 'AA' in t and 'BB' in t:
                r = t.index('AA')
                for j, w in sq:
                    for z in wset:
                        check(j - t[:r].count('A') * w - t[:r].count('B') * z, w, z)
            else:
                c = 'A' if 'AA' in t else 'B'
                d = 'B' if c == 'A' else 'A'
                r = t.index(c + c)
                p = r + 2
                while p < len(t) and t[p] == c:
                    p += 1
                assert r > 0 and p < len(t) and (t[r - 1] == t[p] == d)
                for j, w in sq:
                    stop = j + (p - r) * w
                    if stop >= len(y):
                        continue
                    if p - r > 2 and y[j:stop] != y[j:j + w] * (p - r):
                        continue
                    for h in lo[y[stop]]:
                        if h >= j:
                            break
                        z = j - h
                        if stop + z > len(y) or y[stop + z - 1] != y[j - 1]:
                            continue
                        x1, z1 = (w, z) if c == 'A' else (z, w)
                        check(j - t[:r].count('A') * x1 - t[:r].count('B') * z1, x1, z1)
    for a in out.values():
        a.sort()
        assert len(a) == len(set(a))
    return out

# Reversing readings within each book also reverses patterns and their widths.
def revC32(Y, r):
    R = {t: [] for t in SHC}
    for t, rows in r.items():
        s = EQ32(t[::-1])
        for b, j, u, v, k in rows:
            L = t.count('A') * u + t.count('B') * v
            f, g = (u, v) if t[-1] == 'A' else (v, u)
            R[s].append((b, len(Y[b - 1]) - j - L + 2, f, g, k))
    return {s: sorted(a) for s, a in R.items()}

def stampC32(r):
    T = {}
    for t, rows in r.items():
        widths = [u * t.count('A') + v * t.count('B') for b, j, u, v, k in rows]
        T[t] = [len(rows), min(widths, default=None), max(widths, default=None), sum((k for b, j, u, v, k in rows)), sig32([[t, b, j, u, v] for b, j, u, v, k in rows]), [list(a[:-1]) for a in rows[:1] + rows[-1:]]]
    return dict(total=sum((len(v) for v in r.values())), table=T, sig=sig32(([t, b, j, u, v] for t in SHC for b, j, u, v, k in r[t])))

def testsC32(B, plus, minus):
    raw = phi32(B)
    rows = [[B[i - 1][a][0], B[i - 1][b - 1][0], t, len(plus[t]), len(minus[t])] for i, a, b, t in raw]
    Z = dict(rows=rows, SHA=sig32(rows))
    for mode in ('+', '-', '?'):
        ix = [n for n, (s, e, t, x, y) in enumerate(rows) if not (x if mode == '+' else y if mode == '-' else x + y)]
        minimal = []
        for n in ix:
            i, a, b, t = raw[n]
            if not any((k != n and raw[k][0] == i and (raw[k][1] >= a) and (raw[k][2] <= b) for k in ix)):
                minimal.append(n + 1)
        Z[mode] = [len(ix), minimal]
    return Z

def runC32(Y):
    assert pc32() == FIXC32
    plus = cenum32(Y)
    minus = cenum32([y[::-1] for y in Y])
    assert revC32(Y, plus) == minus and revC32(Y, minus) == plus
    return dict(pos=pc32(), forward=stampC32(plus), reverse=stampC32(minus), tests={e: testsC32(at32(e, 'G'), plus, minus) for e in FNS})

# Independent small-case oracle: all starts times all positive widths.
def directC32(Y):
    rows = {t: [] for t in SHC}
    for t in SHC:
        for b, y in enumerate(Y, 1):
            for i in range(len(y)):
                for x in range(1, (len(y) - i) // t.count('A') + 1):
                    ends = range(1, (len(y) - i - x * t.count('A')) // t.count('B') + 1) if 'B' in t else [0]
                    for v in ends:
                        s = i + t.index('B') * x if v else i
                        a = y[i:i + x]
                        c = y[s:s + v]
                        if len(c) != v:
                            continue
                        z = sum((a if h == 'A' else c for h in t), ())
                        if y[i:i + len(z)] == z:
                            rows[t].append((b, i + 1, x, v, int(a == c)))
    return rows

def toyC32():
    z = []
    for n in range(1, 10):
        for y in product(range(2), repeat=n):
            Y = [y, (1, 1, 0, 0, 1, 2)]
            c = cenum32(Y)
            d = directC32(Y)
            assert c == d and revC32(Y, c) == cenum32([row[::-1] for row in Y])
            z.append(stampC32(c)['sig'])
    y = tuple(range(19)) + (22, 22) + tuple(range(19)) + (22,)
    r = cenum32([y])
    assert r == directC32([y]) and (1, 1, 19, 1, 0) in r['ABBAB']
    Y = [(1,) * 17]
    r = cenum32(Y)
    assert r == directC32(Y) and any((row[-1] for row in r['AABB']))
    b = [[(str(i) + '.' + str(j), w) for j, w in enumerate(t)] for i, t in enumerate(['aabba', 'abab', 'abba', 'aba'])]
    p = testsC32(b, cenum32([(1,)]), cenum32([(1,)]))
    assert p['?'] == [5, [1, 3, 4, 5]]
    return dict(books=len(z), forms=SHC, sha=sig32(z), long=19, one=stampC32(r)['sig'])
if __name__ == '__main__':
    assert test32() == {'flow': 350, 'indices': 861, 'matches': 3954, 'multi': 518, 'positive': 2333, 'reuse': 2}
    assert stable(toyI32()) == '{"bundles":"239672d92177d676588cbdf15497906278766afc255b4f882d029c4e11a0c9bf","n":9668,"sha":"40a2b8a83a02fe3608da7796c472a476f45545f84dba6315de6237d6afcface1","states":[[0,0,0,0],[1,0,0,0],[1,0,1,0],[1,1,0,0],[1,1,1,0],[1,1,1,1]]}\n'
    for e in FNS:
        assert stable(FIXI32[e]) == stable(isi32(at32(e, 'G')))
        assert max(islands32(at32(e, 'G'))[1].values()) <= 4
    assert stable(toyC32()) == '{"books":1022,"forms":["AAAA","AABB","ABAB","ABBA","AAAAA","AAABB","AABAB","AABBA","AABBB","ABAAB","ABABA","ABABB","ABBAA","ABBAB","ABBBA"],"long":19,"one":"91d565172faf1dab60fb91fbdf64fbf4639faf3b488f986a9ef3211f3b9e46e9","sha":"3d3ddbb8f70a46ebffaf4921fab45a34c6cbcbe0a6ce0b939f7cbe28107e48ed"}\n'
    assert pc32() == FIXC32
    W = compute32()
    w = [h5(stable(W['profile']))] + [h5(stable({k: v for k, v in W['laws'].items() if k[-2] == letter})) for letter in 'MA']
    assert w == ['e3095bc3bdad9a6d7a91ea293ee121ea321b3b174b3cc5a29e9b747bc5f204a1', '356f63a954a2cbf2a380a5f6b6055f79721263e468de788d44406d7a47d3f85b', 'b3f1c0943f5a437d525bec059cfb305d89532fbb6e5d5c13bde631aff543a393']
    Y = source32('A')
    I = scoreI32(Y)
    i = sig32(([k, I[k]] for k in sorted(I)))
    assert i == '11c55333a3cfa3665aeefd14b4b30848e311afaaacdcbbff5df7d4ed3f3acb80'
    C = runC32(Y)
    c = h5(stable(C))
    assert c == 'c8f5ef10985f906b424779b522bbfe350d465cef5b78cb439bdf94a16ab1be5d'
    print(stable(dict(digests=[*w, i, c], W_counts={k: [*[z[t]['none'] for t in ('L', 'S', 'N')], z['flow']] for k, z in W['laws'].items()}, W_sources=W['profile'], I_max=[I['+']['depth'], I['-']['depth']], I_counts={k: [[z[t]['rejected'], z[t]['minimal'], z[t]['longest'], *(z[t]['packing'][:2] if t in ('D2', 'D') else [])] for t in ('U', 'X', 'D2', 'D')] for k, z in I.items() if len(k) > 1}, C_matching={k: [v[:4], C['reverse']['table'][k][:4]] for k, v in C['forward']['table'].items()}, C_counts={k: [len(v['rows']), *[[v[t][0], len(v[t][1])] for t in ('+', '-', '?')]] for k, v in C['tests'].items()})), end='')
