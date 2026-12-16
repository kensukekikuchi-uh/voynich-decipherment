from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if len(sys.argv) != 3 or not __debug__:
    raise SystemExit('python3 -I -B replay.py ROOT HERBAL_JSON')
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

def hr29(kind):
    blob = Path(sys.argv[2]).read_bytes()
    return (blob, json.loads(blob))

def norm29(x):
    y = ''.join((c for c in ud.normalize('NFD', x.lower().strip()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i')
    return y if re.fullmatch('[a-z]+', y) else None

def raw31():
    b, o = hr29(1)
    assert len(b) == 1262355 and h5(b) == '1afd80b9f41095956c4145b6c5d1d08e03b54388229d8eb37bc00abb6793a922'
    high = {'RKP 156': '350', 'I F 10': '376', 'DA IV 15': '402', 'I F 11': '450', 'I d 20': '380', '113/110': '341'}
    books = {x: [] for x in high.values()}
    allids = set()
    for x in o:
        s = x['field_herbal'].split(':')[0]
        if s in high:
            gid = high[s]
            ix = int(x['nid'])
            rank = int(x['field_order_of_entry_value'][:-1])
            assert ix not in allids
            allids.add(ix)
            w = norm29(x['title'])
            books[gid].append((rank, ix, w))
    rows = {}
    for gid, y in books.items():
        y = sorted(y)
        assert len(set((r[0] for r in y))) == len(y)
        rows[gid] = [(ix, w) for _, ix, w in y if w]
    ms, _ = ms29()
    for e, z in ms.items():
        rows[e] = [(p, x) for p, x in chosen(z, 'a', None).items()]
    return rows

def maps31(data):
    r = {}
    for k, d in data.items():
        for m in 'AG' if k in FNS else 'A':
            w = [letters(v) if m == 'G' else tuple(v) for p, v in d]
            for c in 'FLT' if k in FNS else 'F':
                z = [x[:1] if c == 'F' else x[1:2] if c == 'L' else x[:2] for x in w]
                dct = {}
                a = []
                for t in z:
                    a.append(tuple(sorted({dct.setdefault(u, len(dct) + 1) for u in t})))
                r[k + '-' + m + '-' + c] = (a, [[p, h5(v), list(x)] for (p, v), x in zip(d, a)])
    return r

def pre31(m):
    v = {}
    for k, (a, h) in m.items():
        f = [set().union(*a[:i]) & set().union(*a[i:]) for i in range(len(a))]
        v[k] = [len(a), len(set().union(*a)), sum((1 for q in a if not q)), max(map(len, f)), sigrows(h)]
    return v
FIX31 = {'341-A-F': [45, 14, 0, 8, '5630c954b1fbeea5e108f407a59d99ad74cb027d0a2c22271ca0e47fd4805da7'], '350-A-F': [96, 20, 0, 4, 'f986671d143fae59d8abcc8782be0e4c29c88483c75be7202086d5b14acb8c70'], '376-A-F': [94, 18, 0, 2, 'ff453cbbdcc9fae884bb6487cb4177ba54524613bbef2716ecc2f3ffd320d0ae'], '380-A-F': [48, 14, 0, 9, '6bd8e438de5f34b8d430dfa4c067aa31c868ba54778d549120e7d32195d8af01'], '402-A-F': [95, 20, 0, 3, 'd9ebf52c343880dad9cb4411eab1620643a2a5bc81f0721254808ac5cb25af28'], '450-A-F': [85, 19, 0, 3, 'b1df021eb752a2b49f38ed2845168151ade2b576e1b254ef19fe4680f937a91b'], 'IT-A-F': [128, 7, 0, 6, 'bd2c676480b4858a33354b1da888cf54bd01d3098910c044a901ccd4d619c77f'], 'IT-A-L': [128, 11, 0, 9, '5191f7da608590c8dea7ed4437de0c7a2edb4f13f807b881faaad5d75a7cc7a5'], 'IT-A-T': [128, 12, 0, 11, '3b46d809b10eea85480c9feffada8f5a2131552fca575c526e089abcdb22cbc1'], 'IT-G-F': [128, 8, 0, 6, '49ea00b09475df681dacd3606050387b45f43c3dc355bece64925e06b95e704c'], 'IT-G-L': [128, 10, 0, 9, '5bacc0c2fde8fdfc5d41231fa506ade033e4d36d74ffb3dafc1f580de6d37e3d'], 'IT-G-T': [128, 14, 0, 13, 'f5ee6663e2da54bf41303b6fde28a64835b5a0c1588eebb44f815c4913d1223f'], 'RF-A-F': [126, 6, 0, 6, '9a4acb3e4049f592c35da1f242d34aea0f2a28529865f9fdea83b2342c0e634a'], 'RF-A-L': [126, 9, 0, 9, 'd910555998112c6d506b9b4de6d1a4925599c9122b1fe8c6a4cc041f152a62fa'], 'RF-A-T': [126, 11, 0, 11, '76d22fc79bb0584458c7723fdc40cf6a20557f7b22e4e35ce602c2e10d463f0b'], 'RF-G-F': [126, 6, 0, 6, '9a4acb3e4049f592c35da1f242d34aea0f2a28529865f9fdea83b2342c0e634a'], 'RF-G-L': [126, 10, 0, 9, '5dad74928cf8af722dbd67368d085aaedee82056f52bc5b4cca6f49652a1d813'], 'RF-G-T': [126, 13, 0, 13, '1059c7d0989f769e36a08c8efc60f82bf8f85689c68a2b17a132e97e39d11975'], 'ZL-A-F': [99, 6, 0, 5, 'bd1014e6678bc29f250df34b17008cfe5f7252e4dddcb5c2279802b4e577713c'], 'ZL-A-L': [99, 9, 0, 7, '1f0ad37689d008641c85adb893c3bb82ce2d0ecb6e145dd2e0619e788d462bbd'], 'ZL-A-T': [99, 11, 0, 9, '7a444f385440aaf7fc769fc113ee78ff91052634450e593e7150fc1f70980bb5'], 'ZL-G-F': [99, 6, 0, 5, 'bd1014e6678bc29f250df34b17008cfe5f7252e4dddcb5c2279802b4e577713c'], 'ZL-G-L': [99, 9, 0, 7, '3d2d83d4977685401d59ce23c61d1f6ba73305373747d3d5c7e7c988738b9825'], 'ZL-G-T': [99, 13, 0, 9, '7e6e83de131fa89dd89bc5c007b79cce20020eb4f15ff1158e4b8af9c526b8f1']}

def certificate31(a, K, m, r, z):
    assert z >> 3 * len(a) == r
    d = {}
    sizes = []
    for i, x in enumerate(a):
        l = z >> 3 * i & 7
        if l == 0:
            continue
        assert l in (1, 2, 5, 6) and 1 <= l & 3 <= len(x)
        if l > 4:
            sizes.append(0)
        sym = x[(l & 3) - 1]
        assert sizes and d.setdefault(sym, len(sizes)) == len(sizes)
        sizes[-1] += 1
    assert len(sizes) == K and min(sizes) >= m and (sum(sizes) == r)
    return sizes

def solve31(a, K, m=3):
    """Max kept records. State = two disjoint live symbol sets and progress.
    U has symbols closed to future use; V is the open group. Forget a symbol
    when it will never recur. Progress counts fulfilled slots, capped at m
    per group. A value stores count first and three certificate bits per row.
    """
    n = len(a)
    score = 1 << n * 3
    goal = m * K
    assert m > 0 and K > 0 and all((len(set(y)) == len(y) <= 2 for y in a))
    A = [tuple((1 << t - 1 for t in y)) for y in a]
    c = Counter((b for row in A for b in row))
    M = sum(c)
    states = {(0, 0, 0): 0}
    visit = peak = 0
    for i, x in enumerate(A):
        visit += len(states)
        peak = max(peak, len(states))
        for b in x:
            c[b] -= 1
            if c[b] == 0:
                M ^= b
        B = sum(x)
        cap = [sum((b for b, s in c.items() if s >= j)) for j in range(1, m + 1)]
        maxleft = {}
        left = n - i - 1
        f = 1 << i * 3
        choices = [(b, score + (j + 1) * f) for j, b in enumerate(x)]
        nxt = {}

        # Safe remaining-class bound: each as-yet unused sign can supply at most m slots.
        def add(U, V, p, z):
            if left < goal - p:
                return
            R = M & ~(U | V)
            if R not in maxleft:
                maxleft[R] = sum(((R & b).bit_count() for b in cap)) // m
            if maxleft[R] + (p + m - 1) // m < K:
                return
            t = (U & M, V & M, p)
            if nxt.get(t, -1) < z:
                nxt[t] = z
        for (U, V, p), z in states.items():
            # If the current class already fits, omitting or adding another sign to it is dominated.
            if not B & V:
                add(U, V, p, z)
            step = p + int(p % m > 0)
            end = p % m == 0 and p < goal
            for bit, w in choices:
                if bit & U:
                    continue
                if end and (not bit & V):
                    add(U | V, bit, p + 1, z + w + 4 * f)
                if p and (bit & V or not B & V):
                    add(U, V | bit, step, z + w)
        states = nxt
        if not states:
            break
    z = states.get((0, 0, goal), -1)
    r = z // score if z >= 0 else -1
    if z < 0:
        assert not states or not a
    witness = certificate31(a, K, m, r, z) if z >= 0 else None
    return [n, r, n - r if r >= 0 else -1, int(10 * r >= 9 * n), witness, visit, peak]

def direct31(a, K, m):
    from itertools import combinations
    n = len(a)
    A = sorted(set().union(*a))
    if len(A) < K:
        return -1
    for r in range(n, K * m - 1, -1):
        for cuts in combinations(range(m, r - m + 1), K - 1):
            lens = [v - u for u, v in zip((0, *cuts), (*cuts, r))]
            if min(lens) < m:
                continue
            need = [j for j, b in enumerate(lens) for _ in range(b)]
            for pick in combinations(range(n), r):
                for y in product(*(a[j] for j in pick)):
                    D = {}
                    if all((D.setdefault(u, t) == t for u, t in zip(y, need))):
                        return r
    return -1

def direct31b(a, K, m):
    ids = sorted(set().union(*a))
    best = -1
    for rho in product(range(K), repeat=len(ids)):
        if len(set(rho)) < K:
            continue
        d = dict(zip(ids, rho))
        reach = {(): 0}
        for row in a:
            alt = reach.copy()
            for u in row:
                j = d[u]
                for p, k in reach.items():
                    if j == len(p) - 1:
                        q = p[:-1] + (min(m, p[-1] + 1),)
                    elif j == len(p) and (not p or p[-1] == m):
                        q = p + (1,)
                    else:
                        continue
                    alt[q] = max(alt.get(q, -1), k + 1)
            reach = alt
        best = max(best, reach.get((m,) * K, -1))
    return best

def toy31():
    cases = 0
    stamps = []

    def audit(a, k, m, b=True):
        nonlocal cases
        r = solve31(a, k, m)[1]
        t = direct31(a, k, m)
        assert t == r, (a, k, m, t, r)
        if b:
            assert t == direct31b(a, k, m)
        stamps.append([a, k, m, t])
        cases += 1
    Q = [(), (1,), (2,), (1, 2)]
    for n in range(6):
        for a in product(Q, repeat=n):
            for k, m in [(1, 2), (2, 1), (2, 2)]:
                audit(a, k, m)
    rng = random.Random(318142)
    for j in range(700):
        n = rng.randrange(3, 11)
        v = rng.randrange(2, 6)
        a = [tuple(sorted(rng.sample(range(1, v + 1), rng.choice([0, 1, 1, 1, 2])))) for i in range(n)]
        audit(a, rng.randint(1, 3), rng.randint(1, 3), j < 200)
    a = [(1,), (1, 2), (2,), (), (1, 3), (3,), (4,), (1, 4)]
    audit(a, 2, 3)
    assert solve31(a, 2, 3)[1] == 7 and solve31(a, 3, 3)[1] == -1
    for k in [7, 8]:
        t = [(x,) for x in range(1, k + 1) for j in range(3)]
        assert solve31(t, k)[1] == 3 * k and solve31(t[::-1], k)[1] == 3 * k
        assert solve31(t[:2] + t[3:], k)[1] == -1
    return dict(count=cases, sha=sigrows(stamps), long_cases=6)

def grade31(M):
    assert pre31(M) == FIX31
    D = {}
    for k in [8, 7]:
        for tag, (a, _) in M.items():
            row = solve31(a, k)
            D[tag + str(k)] = row
    for ed in FNS:
        for e in 'AG':
            for k in ['7', '8']:
                anchor = ed + '-' + e + '-'
                assert all((D[anchor + 'T' + k][1] >= D[anchor + s + k][1] for s in 'FL'))
    for t in M:
        assert D[t + '7'][1] >= D[t + '8'][1]
    return D
if __name__ == '__main__':
    assert toy31() == json.loads('{"count":4796,"long_cases":6,"sha":"cd2b25481108d3469736e9e00a9e9d0d781447337b4b663d4ec0ded8cab10fe0"}')
    print(stable(grade31(maps31(raw31()))), end='')
