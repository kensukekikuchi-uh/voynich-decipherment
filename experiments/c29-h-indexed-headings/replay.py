from pathlib import Path
import json, re, hashlib, sys
from collections import Counter, defaultdict
from itertools import product
if len(sys.argv) != 3 or not __debug__:
    raise SystemExit('python3 -I -B replay.py ROOT MEDICINES_JSON')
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

def ms29():
    sets = {}
    pr = {}
    for i, ed in enumerate(FNS, 1):
        z = records28(ed)
        assert len(z) == 128
        stamp = sigrows(([f, n, g, [h5(y) if y else None for y in t]] for f, n, g, t in z))
        assert stamp == POS28[i] and len(set((u[0] for u in z))) == 128
        sets[ed] = z
        pr[ed] = {k: [[len(y), len(set(y.values()))] for y in [chosen(z, k, b) for b in (1, 0, None)]] for k in 'abcd'}
    return (sets, dict(positions=POS28[1:], size=pr))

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

def hr29(kind):
    b = Path(sys.argv[2]).read_bytes()
    return (b, json.loads(b))

def norm29(x):
    y = ''.join((c for c in ud.normalize('NFD', x.lower().strip()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i')
    return y if re.fullmatch('[a-z]+', y) else None

def read29():
    b, o = hr29(1)
    assert len(b) == 1262355 and hashlib.sha256(b).hexdigest() == '1afd80b9f41095956c4145b6c5d1d08e03b54388229d8eb37bc00abb6793a922'
    out = {}
    for x in o:
        assert x['type'] == 'Herbal entry'
        lab = x['field_herbal']
        if not (lab.endswith(': De virtutibus herbarum (Galganum)') or lab.endswith(': Herbarius, Cristannus de Prachaticz')):
            continue
        ms = {'I d 20': 380, '113/110': 341, 'VIII G 28': 340, 'I F 35': 339, 'G 12 II 87': 352}[lab.split(':')[0]]
        idd = int(x['nid'])
        po = x['field_order_of_entry_value']
        assert re.fullmatch('[0-9]+[.]', po), (ms, idd, po)
        out[idd] = [ms, int(po[:-1]), norm29(x['title']), norm29(x['field_unified_medieval_name'])]
    return out

def sig29(Q):
    return hashlib.sha256(''.join((json.dumps(v, separators=(',', ':')) + '\n' for v in Q)).encode()).hexdigest()

def hh29(w):
    return hashlib.sha256(w.encode()).hexdigest() if w else None

def vocab29(R, skip=None):
    idd = {}
    d = defaultdict(dict)
    u = {}
    for i, (m, n, t, v) in sorted(R.items()):
        if not v:
            continue
        c = idd.setdefault(v, i)
        d[v].setdefault(c, 2 * i)
        u[c] = v
        if t and m != skip:
            d[t].setdefault(c, 2 * i + 1)
    return (u, {(c, k): s for s, row in d.items() for c, k in row.items()})

def header29(R):
    sig = sig29(([i, m, n, hh29(t), hh29(v)] for i, (m, n, t, v) in sorted(R.items())))
    assert len(R) == 181 and sig == '5b1284dbc8f41d2a08cb0e6f65dca6cb4761661c95e92c6d955108de04aeb134'
    out = [sig]
    for sk in [None, 380, 341, 340, 339, 352]:
        u, r = vocab29(R, sk)
        g = [[c, k, hh29(w)] for (c, k), w in sorted(r.items())]
        out.append([sk, len(u), len(r), len(set(r.values())), sig29(g)])
    return out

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

    def expand(P, cur, n):
        if not n:
            yield cur
            return
        if P.bit_count() < n:
            return
        if n > 1 and (not coloring(P, G, n)):
            return
        while P and P.bit_count() >= n:
            m = P & -P
            P ^= m
            i = m.bit_length() - 1
            yield from expand(P & G[i], cur + (i,), n - 1)
    yield from expand((1 << len(G)) - 1, (), k)
CHECK29 = ['5b1284dbc8f41d2a08cb0e6f65dca6cb4761661c95e92c6d955108de04aeb134', [None, 85, 137, 137, '66f2fbfc16ba18af825ae02901a9eadf149bbc68664694f28de01fb6506fd6d5'], [380, 85, 127, 127, '39a31a4ac86c7d40ddad2c8ac21ce53113297b0d30be1940db010ebe3cce875e'], [341, 85, 129, 129, '4de07c4427c1861264cdc2e813ca8da2bc181c831becd05ab708a447e68ccdfe'], [340, 85, 126, 126, '0540a22a13d7f6cbd8eb1fefe8f0543bce489c1530cd921d508fec026c0f15b6'], [339, 85, 134, 134, 'db3ab70efe414100d4e5de5c1335c0e30a9f05cd05262d9e5b0be7a76c545673'], [352, 85, 135, 135, '78f5b545bf479b9dfdc504e57ab3763331090ef981c7000859cfecfbcff74615']]

def vertices29(W, T):
    size = defaultdict(list)
    for (c, k), s in sorted(T.items()):
        size[len(s)].append((c, k, s))
    V = []
    links = []
    tag = defaultdict(int)
    for p, g in sorted(W.items()):
        for c, k, t in size[len(g)]:
            m = dict(zip(g, t))
            if any((m[s] != v for s, v in zip(g, t))):
                continue
            b = 1 << len(V)
            V.append((p, c, k))
            links.append(m)
            tag[0, p] |= b
            tag[1, c] |= b
            for h, v in m.items():
                tag[2, h] |= b
                tag[3, h, v] |= b
    full = (1 << len(V)) - 1
    G = []
    for i, (p, c, k) in enumerate(V):
        b = tag[0, p] | tag[1, c]
        for h, v in links[i].items():
            b |= tag[2, h] ^ tag[3, h, v]
        G.append(full ^ b)
        assert not G[i] >> i & 1
    assert V == sorted(set(V))
    return (V, G)

def solve29(W, T):
    V, G = vertices29(W, T)
    k, n = opt28(G)
    r = hashlib.sha256()
    m = 0
    last = None
    for ids in sols28(G, k):
        bits = 0
        tab = []
        for i in ids:
            assert G[i] & bits == bits
            bits |= 1 << i
            tab.append(V[i])
        assert len(tab) == k and (last is None or last < tab)
        last = tab
        m += 1
        r.update(stable(tab).encode())
    assert m > 0
    return dict(n=len(W), v=len(V), e=sum((v.bit_count() for v in G)) // 2, k=k, m=m, vertices=sigrows(V), tables=r.hexdigest(), calls=n)

def hold29(W, Y, T, train, tag=None):
    V, G = vertices29(W, T)
    assert train['vertices'] == sigrows(V)
    U = {w: c for (c, i), w in T.items()}
    assert len(U) == len(T)
    hi = []
    lo = []
    seen = set()
    s = hashlib.sha256()
    r = hashlib.sha256()
    for n, jj in enumerate(sols28(G, train['k']), 1):
        rows = [V[i] for i in jj]
        r.update(stable(rows).encode())
        used = set()
        lut = {}
        q = 0
        for p, c, i in rows:
            for x, y in zip(W[p], T[c, i]):
                assert lut.setdefault(x, y) == y
            if tag is not None:
                q += int(tag.get(p) == c)
            used.add(c)
        assert len(used) == len(rows)
        full = old = new = good = 0
        fresh = set()
        corr = set()
        for p, w in Y.items():
            if any((x not in lut for x in w)):
                continue
            full += 1
            c = U.get(''.join((lut[x] for x in w)))
            if c is None:
                continue
            if c in used:
                old += 1
            else:
                new += 1
                fresh.add(c)
                if tag is not None and tag.get(p) == c:
                    good += 1
                    corr.add(c)
        row = [full, old, new, len(fresh)]
        if tag is not None:
            row += [q, good, len(corr)]
        seen |= fresh
        s.update(stable([n] + row).encode())
        hi = [max(x, y) for x, y in zip(row, hi)] if hi else row.copy()
        lo = [min(x, y) for x, y in zip(row, lo)] if lo else row.copy()
    assert r.hexdigest() == train['tables'] and n == train['m']
    return dict(held=len(Y), lo=lo, hi=hi, union=len(seen), sha=s.hexdigest())
KEEP = (380, 341, 340, 339, 352)

def todos(S, R):
    for sk in (*KEEP, None):
        U, D = vocab29(R, sk)
        for t, T in [('U', {(c, 2 * c): v for c, v in U.items()}), ('D', D)]:
            assert len(T) == len(set(T.values()))
            if sk:
                x = {p: w for m, p, w, v in R.values() if m == sk and w}
                assert len(x) == len(set(x.values())) == sum((bool(w) for m, p, w, v in R.values() if m == sk))
                W = {p: tuple(w) for p, w in sorted(x.items()) if p % 2}
                Y = {p: tuple(w) for p, w in sorted(x.items()) if not p % 2}
                yield (str(sk) + t, W, Y, T, None)
            else:
                for ed, z in S.items():
                    for mode in 'AG':
                        q = chosen(z, 'a', 1)
                        W = unique28(q, mode)
                        Y = unique28(chosen(z, 'a', 0), mode, set(q.values()))
                        yield (ed + mode + t, W, Y, T, (z, mode))

def preread29():
    S, ledger = ms29()
    R = read29()
    checks = header29(R)
    assert checks == CHECK29
    pr = {}
    for k, W, Y, T, _ in todos(S, R):
        pr[k] = [len(W), len(Y), len(T), sigrows(([p, h5(''.join(w))] for x in (W, Y) for p, w in x.items())), sigrows(([c, i, h5(w)] for (c, i), w in sorted(T.items())))]
    assert len(pr) == 22
    return (S, R, dict(input=ledger, check=checks, branches=pr))

def train29(S, R):
    return {k: solve29(W, T) for k, W, Y, T, d in todos(S, R)}

def evaluate29(S, R, training):
    assert train29(S, R) == training
    held = {}
    whole = {}
    U, _ = vocab29(R)
    ref = {n: c for c, n in U.items()}
    for k, W, Y, T, d in todos(S, R):
        tag = None
        if not d:
            sk = int(k[:-1])
            tag = {p: ref.get(v) for m, p, w, v in R.values() if m == sk}
        held[k] = hold29(W, Y, T, training[k], tag)
        if d:
            z, mode = d
            whole[k] = {q: solve29(unique28(chosen(z, q, None), mode), T) for q in 'abcd'}
    gates = {}
    for t in 'UD':
        cal = [held[str(u) + t]['lo'][6] >= 3 for u in KEEP[:2]]
        for mode in 'AG':
            z = whole['ZL' + mode + t]
            p = {a: v['k'] for a, v in z.items()}
            c = [*cal, p['a'] >= 8, p['d'] - p['b'] >= 2, p['d'] - p['c'] >= 2, *[held[ed + mode + t]['lo'][3] >= (3 if ed == 'ZL' else 1) for ed in FNS]]
            gates[mode + t] = {'flags': c, 'pass': all(c)}
    return dict(held=held, whole=whole, gates=gates)

def test29():
    rng = random.Random(9029)
    all_c = ties = empty = legacy = 0
    for i in range(340):
        W = {j + 1: tuple(w) for j, w in enumerate(rng.sample(['a', 'b', 'c', 'ac', 'ba', 'bc', 'aba'], rng.randint(0, 4)))}
        unit = rng.sample(['u', 't', 'tt', 'ut', 'tu', 'uu', 'utu', 'ttt'], rng.randint(0, 5))
        T = {(rng.choice([9, 12, 13]), j): w for j, w in enumerate(unit)}
        opts = [[None] + [(p, c, j) for (c, j), w in T.items() if len(w) == len(W[p])] for p in W]
        ref = []
        best = -1
        for a in product(*opts):
            all_c += 1
            v = [r for r in a if r]
            if len(v) < best or len(set((c for p, c, j in v))) < len(v):
                continue
            if any((len({s for p, c, j in v for t, s in zip(W[p], T[c, j]) if t == x}) > 1 for x in 'abc')):
                continue
            if len(v) > best:
                ref = []
                best = len(v)
            ref.append(sorted(v))
        ref.sort()
        M = solve29(W, T)
        assert M['m'] == len(ref) and M['k'] == best and (M['tables'] == sigrows(ref))
        empty += not best
        ties += len(ref) > 1
        Y = {20: tuple('ca'), 21: tuple('b'), 22: tuple('db')}
        tag = {1: 9, 2: 13, 3: 12, 4: None, 20: 12, 21: None, 22: 13}
        check = hold29(W, Y, T, M, tag)
        raw = []
        for j, row in enumerate(ref):
            cv = {a: b for p, c, k in row for a, b in zip(W[p], T[c, k])}
            C = {c for p, c, k in row}
            r = {p: ''.join((cv[s] for s in w)) for p, w in Y.items() if set(w) <= set(cv)}
            f = [(p, c) for p, s in r.items() for (c, k), w in T.items() if w == s and c not in C]
            v = sum((s in T.values() for s in r.values())) - len(f)
            g = [c for p, c in f if tag[p] == c]
            raw.append([j + 1, len(r), v, len(f), len({c for p, c in f}), sum((tag[p] == c for p, c, k in row)), len(g), len(set(g))])
        assert check['sha'] == sigrows(raw)
    assert ties and empty
    W = {1: tuple('aba')}
    T = {(1, 1): 'xyx', (1, 2): 'xy', (2, 3): 'yx'}
    t = solve29(W, T)
    h = hold29(W, {2: tuple('ab'), 4: tuple('ba'), 6: tuple('z')}, T, t, {1: 1, 2: 1, 4: 2})
    assert h['hi'] == h['lo'] == [2, 1, 1, 1, 1, 1, 1]
    W = {1: tuple('ab')}
    T = {(4, 1): 'xx'}
    h2 = hold29(W, {2: tuple('a')}, T, solve29(W, T), {})
    assert h2['lo'] == [1, 0, 0, 0, 0, 0, 0]
    assert norm29('  ÁvJ ') == 'aui' and norm29('x_y') is None
    return dict(configs=all_c, ties=ties, empty=empty, same_name=h, non_inject=h2)
if __name__ == '__main__':
    S, registered, pre = preread29()
    toy = test29()
    train = train29(S, registered)
    out = evaluate29(S, registered, train)
    print(stable(dict(pre=pre, toy=toy, train=train, **out)), end='')
