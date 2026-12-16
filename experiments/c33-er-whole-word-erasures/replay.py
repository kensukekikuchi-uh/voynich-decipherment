import random
import sys
from pathlib import Path
import hashlib
from collections import Counter, defaultdict
from itertools import product, groupby
from fractions import Fraction
from functools import lru_cache
if not __debug__ or len(sys.argv) != 5:
    raise SystemExit('python3 -I -B replay.py ROOT MACER_JSON ALCORPUS_ZIP C32_DIR')
base = Path(sys.argv.pop()).resolve()
assert hashlib.sha256((base / 'square_w.py').read_bytes()).hexdigest() == 'e5291b116e749aeae4ca22d10f1726205863df1c576c9994c186e08e0c9fce25'
sys.path.insert(0, str(base))
from square_w import FNS, at32, stable, source32, index32, sig32, squares32

def tag33(B):
    d = {}
    T = []
    o = []
    for i, row in enumerate(B, 1):
        v = []
        for j, (p, w) in enumerate(row, 1):
            c = d.setdefault(w, len(d) + 1)
            v.append(c)
            o.append([i, j, p, c])
        T.append(tuple(v))
    return (T, [len(T), len(o), len(d), max(map(len, T)), sum((len(r) == 1 for r in T)), sig32(o)])

def events33(a, mode):
    n = len(a)
    s = defaultdict(list)
    p = set()
    for j in range(n):
        for w in range(1, (n - j) // 2 + 1):
            if a[j:j + w] == a[j + w:j + 2 * w]:
                s[j].append(w)
                if mode == 'M':
                    p.update(a[j:j + w])
    if mode == 'M':
        return p
    eq = set()
    for j, us in s.items():
        for u in us:
            A = frozenset(a[j:j + u])
            k = j + 2 * u
            for v in s.get(k, []):
                eq.add((A, frozenset(a[k:k + v])))
            for v in range(1, min(j, n - k) + 1):
                if a[j - v:j] == a[k:k + v]:
                    eq.add((frozenset(a[k:k + v]), A))
    return eq

def slow33(row, mode):
    n = len(row)
    if mode == 'M':
        out = set()
        for j in range(n):
            for i in range(j):
                if row[i:j] == row[j:2 * j - i]:
                    out.update(row[i:j])
        return out
    r = set()
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                u = row[i:j]
                v = row[j:k]
                q = row[i:i + 2 * (k - i)]
                if q == u + v + v + u:
                    r.add((frozenset(u), frozenset(v)))
                v = row[2 * j - i:2 * j - i + k - j]
                if v and q == u + u + v + v:
                    r.add((frozenset(u), frozenset(v)))
    return r

def left33(row, Z):
    return tuple((x for x in row if x not in Z))

def erase33(T, mode):
    freq = Counter((x for row in T for x in row))

    def weight(Y):
        return sum((freq[y] for y in Y))
    rounds = []
    if mode == 'M':
        D = frozenset()
        while True:
            more = set()
            for row in T:
                more.update(events33(left33(row, D), 'M'))
            if not more:
                return ([sorted(D)], rounds)
            D = D.union(more)
            rounds.append([len(more), weight(more), weight(D), sig32([sorted(more)])])
    lookup = defaultdict(set)
    root = {}

    @lru_cache(None)
    def ev(a):
        return events33(a, 'A')
    for i, row in enumerate(T):
        if len(row) < 4:
            continue
        for x in row:
            lookup[x].add(i)
        z = ev(row)
        if z:
            root[i] = z
    incumbent = [sum(freq.values())]
    answers = set()
    visited = set()

    def go(D, A, cost):
        if cost > incumbent[0] or D in visited:
            return
        visited.add(D)
        if not A:
            if incumbent[0] > cost:
                answers.clear()
                incumbent[0] = cost
            answers.add(tuple(sorted(D)))
            return
        if cost == incumbent[0]:
            return
        ranked = []
        for i, Q in A.items():
            for x, y in Q:
                if weight(x) > weight(y):
                    x, y = (y, x)
                ranked.append((-weight(x), i, tuple(sorted(x)), tuple(sorted(y))))
        ranked.sort()
        low = cost
        must = set()
        took = set()
        for a, i, x, y in ranked:
            S = set(x)
            H = set(y)
            if S <= H or cost + weight(y) > incumbent[0]:
                must.update(S)
            if not took.intersection(S | H):
                low -= a
                took |= S | H
            if low > incumbent[0]:
                return
        for branch in [must] if must else ranked[0][2:]:
            new = D.union(branch)
            price = cost + weight(branch)
            if price > incumbent[0]:
                continue
            nexta = A.copy()
            for i in set().union(*(lookup[g] for g in branch)):
                q = ev(left33(T[i], new))
                if q:
                    nexta[i] = q
                else:
                    nexta.pop(i, None)
            go(new, nexta, price)
    go(frozenset(), root, 0)
    ev.cache_clear()
    return ([list(q) for q in sorted(answers)], rounds)

def grade33(T, mode):
    d = sum(map(len, T))
    best, rounds = erase33(T, mode)
    counts = []
    for S in best:
        z = set(S)
        proj = [left33(r, z) for r in T]
        assert all((not events33(a, mode) for a in proj))
        v = [len(orig) for orig, clip in zip(T, proj) if not clip]
        counts.append([d - sum(map(len, proj)), len(S), len(v), sum((x >= 3 for x in v)), sum((x >= 5 for x in v))])
    cost = counts[0][0]
    assert all((x[0] == cost for x in counts))
    extremes = [[min(v), max(v)] for v in list(zip(*counts))[1:]]
    return dict(result=[cost, len(best), *extremes, d - cost, sig32(best)], fractions=[int(q * cost <= d) for q in [10, 4, 2]], M=rounds)

def preE33():
    return {e: tag33(at32(e, 'G'))[1] for e in FNS}

def toyE33():
    import random
    r = random.Random(33107)
    fixtures = [[(1, 2, 1, 2)], [(1, 2, 2, 1), (1, 3, 4, 1), (2, 2)], [(1, 2, 3, 1, 2, 3, 4, 4)], [(1, 2, 2, 1)], [(1, 1, 2, 2), (3, 3, 4, 4)], [(1, 2, 2, 1), (1, 3, 3, 1), (3, 2, 2, 3)], [(1, 1, 2, 2), (1, 3, 3, 2, 4), (3, 4, 4, 1), (1, 4, 4, 1)], [(1, 1, 2, 2), (3, 1, 3, 4, 4), (2, 2, 2)], [(1, 2, 3, 3, 1, 2)], [(1, 1, 1, 1)], [(1,), (2, 3)], [(2, 2, 3, 3), (3, 3, 1, 1), (2, 2, 1, 1)]]
    for _ in range(320):
        n = r.randint(1, 6)
        fixtures.append([tuple((r.randrange(1, n + 1) for _ in range(r.randint(1, 9)))) for j in range(r.randint(1, 5))])
    states = []
    tie = multi = 0
    for T in fixtures:
        G = sorted(set().union(*map(set, T)))
        for m in 'MA':
            opts = []
            Z, rounds = erase33(T, m)
            for a in product((0, 1), repeat=len(G)):
                drop = [g for j, g in enumerate(G) if a[j]]
                rows = [left33(v, drop) for v in T]
                ok = True
                for row in rows:
                    t = slow33(row, m)
                    assert t == events33(row, m)
                    if t:
                        ok = False
                if ok:
                    amt = sum(map(len, T)) - sum(map(len, rows))
                    opts.append((amt, drop))
            p = min((k for k, d in opts))
            assert sorted((d for k, d in opts if k == p)) == Z
            states.append([m, p, len(Z)])
            tie += int(len(Z) > 1)
            multi += int(len(rounds) > 1)
    assert tie and multi
    assert erase33([(1, 1, 2, 2)], 'A')[0] == [[1], [2]]
    assert erase33([(1, 1, 2, 2), (2,)], 'A')[0] == [[1]]
    assert len(erase33([(1, 1), (2, 1, 2)], 'M')[1]) == 2
    return dict(checks=len(states), ties=tie, cascades=multi, sha=sig32(states))

def grow33(seq):
    d = {}
    return tuple((d.setdefault(x, len(d) + 1) for x in seq))

def paths33(books):
    roots, z = index32(books)
    graph = defaultdict(list)
    depth = {}
    for num, w, c, starts, key in roots:
        depth[num] = max((r for r in range(1, 5) if c[r]))
        for i, J in starts[1].items():
            for j in J:
                graph[i, j].append((num, (i, j + w)))
    paths = set()

    def walk(k, L):
        for num, t in graph.get(k, ()):
            q = L + (num,)
            paths.add(tuple(zip(grow33(q), map(depth.get, q))))
            walk(t, q)
    for k in graph:
        walk(k, ())
    return (paths, dict(index=z, counts=sorted(Counter(map(len, paths)).items()), digest=sig32(sorted(paths, key=lambda x: (len(x), x)))))

def admit33(paths):
    bylength = defaultdict(list)
    for p in paths:
        bylength[len(p)].append(p)

    @lru_cache(None)
    def ok(g):
        for p in bylength[len(g)]:
            ch = {}
            if all((r >= m and ch.setdefault(x, n) == n for (x, m), (n, r) in zip(g, p))):
                return True
        return False
    return ok

def longest33(row):
    more = {}
    for g, j in groupby(row):
        z = sum((1 for _ in j))
        if z > 1:
            more[g] = max(more.get(g, 1), z)
    return more

def bad33(row, m, ok, cap):
    Q = set()
    for u, v in events33(row, 'A'):
        for i in u:
            for j in v:
                Q.add(frozenset([i, j]))
    for marked, island in groupby(row, lambda t: m.get(t, 1) >= 2):
        if not marked:
            continue
        a = list(island)
        left = 0
        for end in range(1, len(a) + 1):
            if end - left > cap + 1:
                raise AssertionError
            rejected = None
            while left < end:
                w = a[left:end]
                if ok(tuple(zip(grow33(w), map(m.get, w)))):
                    break
                rejected = frozenset(w)
                left += 1
            if rejected is not None:
                Q.add(rejected)
    return tuple(Q)

def preR33(Y):
    p = {}
    alls = set()
    for tag in ['+', '-']:
        P, p[tag] = paths33(Y if tag == '+' else [r[::-1] for r in Y])
        alls |= P
        assert p[tag]['index']['roots'] == 139 and max(map(len, P)) == 9
    return (alls, p)

def solverR33(T, P):
    ok = admit33(P)
    cap = max(map(len, P), default=0)
    where = defaultdict(set)
    freq = Counter()
    mx = {}
    for i, r in enumerate(T):
        freq.update(r)
        for x in r:
            where[x].add(i)
        for x, n in longest33(r).items():
            mx[x] = max(mx.get(x, 1), n)

    @lru_cache(100000)
    def clauses(r, t):
        return bad33(r, dict(t), ok, cap)

    def at(r, m):
        return clauses(r, tuple(((x, m[x]) for x in r if x in m)))
    initial = {}
    for i, r in enumerate(T):
        x = at(r, mx)
        if x:
            initial[i] = x
    optimum = sum(freq.values())
    sol = set()
    seen = set()

    def search(S, total, m, C):
        nonlocal optimum
        if total > optimum or S in seen:
            return
        seen.add(S)
        if not C:
            if total < optimum:
                sol.clear()
                optimum = total
            sol.add(tuple(sorted(S)))
            return
        if total == optimum:
            return
        clauses0 = set().union(*C.values())
        counts = Counter((v for row in clauses0 for v in row))
        ordered = sorted([tuple(sorted(q, key=lambda x: (freq[x], x))) for q in clauses0], key=lambda q: (len(q), -freq[q[0]], -sum((counts[x] for x in q)), q))
        used = Counter()
        lb = total
        for q in ordered:
            y = min((freq[x] - used[x] for x in q))
            if y > 0:
                lb += y
                for x in q:
                    used[x] += y
            if lb > optimum:
                return
        minimum = None
        forced = set()
        for q in ordered:
            allowed = [x for x in q if lb + freq[x] - used[x] <= optimum]
            if not allowed:
                return
            if len(allowed) == 1:
                forced.add(allowed[0])
            if minimum is None or len(allowed) < len(minimum):
                minimum = allowed
        options = [forced] if forced else [{x} for x in sorted(minimum, key=lambda x: (Fraction(freq[x], counts[x]), x))]
        for add in options:
            price = total + sum((freq[x] for x in add))
            if price > optimum:
                continue
            z = S.union(add)
            dirty = set().union(*(where[x] for x in add))
            m1 = m.copy()
            changed = set()
            for i in dirty:
                for x, n in longest33(left33(T[i], z)).items():
                    if n > m1.get(x, 1):
                        changed.add(x)
                        m1[x] = n
            for x in changed:
                dirty.update(where[x])
            nextC = C.copy()
            for i in dirty:
                c = at(left33(T[i], z), m1)
                if c:
                    nextC[i] = c
                else:
                    nextC.pop(i, None)
            search(z, price, m1, nextC)
    search(frozenset(), 0, mx, initial)
    return ([list(s) for s in sorted(sol)], len(seen))

def checkR33(T, S, P):
    a = [left33(r, set(S)) for r in T]
    mx = {}
    ok = admit33(P)
    for r in a:
        if events33(r, 'A'):
            return False
        for x, n in longest33(r).items():
            mx[x] = max(mx.get(x, 1), n)
    if max(mx.values(), default=1) > 3:
        return False
    for r in a:
        for z, raw in groupby(r, lambda g: g in mx):
            if z:
                d = tuple(raw)
                if not ok(tuple(zip(grow33(d), map(mx.get, d)))):
                    return False
    return True

def gradeR33(T, P):
    d = sum(map(len, T))
    old, _ = erase33(T, 'A')
    kept = sum((checkR33(T, S, P) for S in old))
    best, nodes = solverR33(T, P)
    assert best
    counts = []
    for S in best:
        assert checkR33(T, S, P)
        z = set(S)
        proj = [left33(r, z) for r in T]
        v = [len(orig) for orig, clip in zip(T, proj) if not clip]
        counts.append([d - sum(map(len, proj)), len(S), len(v), sum((x >= 3 for x in v)), sum((x >= 5 for x in v))])
    cost = counts[0][0]
    assert all((x[0] == cost for x in counts))
    extremes = [[min(v), max(v)] for v in list(zip(*counts))[1:]]
    return dict(result=[cost, len(best), *extremes, d - cost, sig32(best)], fractions=[int(q * cost <= d) for q in [10, 4, 2]], first=[kept, len(old), sig32(old)], nodes=nodes)

def toyR33():

    def exists(src, w):
        return any((row[i:i + len(w)] == w for row in src for i in range(len(row))))

    def direct(T, Y, G):
        A = [left33(row, set(G)) for row in T]
        U = defaultdict(lambda: 1)
        for row in A:
            if slow33(row, 'A'):
                return False
            for i, x in enumerate(row):
                for j in range(i, len(row)):
                    if row[j] != x:
                        break
                    U[x] = max(U[x], j + 1 - i)
        if max(U.values(), default=1) > 3:
            return False
        roots = {w for row in Y for i in range(len(row)) for k in range(i + 1, len(row) + 1) for w in [row[i:k]] if exists(Y, w * 2)}
        for row in A:
            for used, a in groupby(row, lambda g: U[g] >= 2):
                if not used:
                    continue
                a = list(a)
                N = sorted(set(a))
                domains = [[q for q in roots if exists(Y, q * U[x])] for x in N]
                for reading in product(*domains):
                    d = dict(zip(N, reading))
                    b = sum((d[g] for g in a), ())
                    if exists(Y, b) or exists(Y, sum((d[g] for g in a[::-1]), ())):
                        break
                else:
                    return False
        return True

    def prepare(Y):
        for b in Y:
            for i in range(len(b)):
                for w in range(1, len(b) + 1):
                    assert b[i:i + w] * 4 != b[i:i + 4 * w]
        return paths33(Y)[0] | paths33([r[::-1] for r in Y])[0]
    y1 = [(1, 1, 1, 2, 3, 4, 3, 4), (3, 4, 1)]
    y2 = [(1, 1), (2, 2), (2, 1)]
    y3 = [(1, 2, 1, 2), (1, 2, 1, 2, 1, 2), (3, 4), (5, 6, 5, 6)]
    small = [y1, y2, y3, [(1, 2, 3)], [(1, 1)], [(1, 1, 1), (2, 1, 3, 1, 3, 1, 1)], [(1, 1, 2, 3, 2, 3, 2, 3), (2, 1, 1)]]
    r = random.Random(339)
    TS = [([(1, 1), (2, 2), (3, 3), (1, 2, 3)], [(8, 8, 8)]), ([(1, 1), (2, 2), (1, 2, 1)], y2), ([(1, 1, 1), (2, 2, 2), (3, 3), (3, 2, 1)], y1), ([(1, 1, 2, 2), (2, 3, 4), (3, 3), (4, 4)], y3), ([(1, 1), (2, 2), (1, 3, 2), (3, 3, 3, 3)], [(1, 1)]), ([(1, 1), (2, 2), (2, 1, 1), (1, 3, 1, 1), (3, 3, 3, 3)], y1), ([(1, 1), (2, 2), (3, 3)], [(1, 2, 3)]), ([(1, 2, 3), (3, 4, 5)], [(1, 1)]), ([(1, 1), (2, 2), (1, 2, 1)], [(1, 1), (2, 2)]), ([(1, 1), (2, 2), (2, 1, 2)], [(1, 1, 2, 1, 2, 2)])]
    for _ in range(220):
        n = r.randint(1, 6)
        T = [tuple((r.randint(1, n) for _ in range(r.randint(1, 7)))) for j in range(r.randint(1, 5))]
        if r.randrange(2):
            T += [(g, g) for g in range(1, n + 1)]
        TS.append((T, r.choice(small)))
    answers = []
    subsets = ties = allout = empty = 0
    for no, (T, Y) in enumerate(TS):
        P = prepare(Y)
        G = sorted(set().union(*map(set, T)))
        options = []
        d = sum(map(len, T))
        for mask in range(1 << len(G)):
            S = [x for k, x in enumerate(G) if mask >> k & 1]
            val = direct(T, Y, S)
            assert val == checkR33(T, S, P)
            if val:
                options.append((d - sum((len(left33(row, S)) for row in T)), S))
            subsets += 1
        m = min((i for i, s in options))
        expected = sorted((s for i, s in options if i == m))
        assert solverR33(T, P)[0] == expected, (no, T, Y, expected)
        ties += len(expected) > 1
        allout += m == d
        empty += m == 0
        answers.append([m, expected])
    assert allout * empty * ties and answers[0][0] == 0 and (answers[8][0] > 0) and (answers[9][0] == 0)
    return dict(n=len(TS), subsets=subsets, ties=ties, all_deleted=allout, no_deletion=empty, sha=sig32(answers))
if __name__ == '__main__':
    tests = [toyE33(), toyR33()]
    blocks = preE33()
    assert all((not squares32(r) for r in source32('M')))
    P, z = preR33(source32('A'))
    E = {}
    R = {}
    for e in FNS:
        T, _ = tag33(at32(e, 'G'))
        E[e] = {m: grade33(T, m) for m in 'MA'}
        R[e] = gradeR33(T, P)
        R[e].pop('nodes')
    print(stable(dict(tests=tests, blocks=blocks, profiles=z, E=E, R=R)), end='')
