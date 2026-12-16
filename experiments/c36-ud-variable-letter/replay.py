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

def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
import random, unicodedata as ud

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

def blocks36(e, mode):
    return [tuple((g for _, w in b for g in (w if mode == 'R' else letters(w)))) for b in src22(e, True)]

def requests36(t, h=256, d=64):
    for ch, y in enumerate(t, 1):
        for i in range(0, len(y) - h + 1, d):
            j = min(i + d - 1, len(y) - h)
            yield (ch, i + 1, j + 1, j + 1, i + h)

def prep36(W):
    res = {}
    for e in FNS:
        for mode in 'RG':
            b = blocks36(e, mode)
            L = list(map(len, b))
            res[e + mode] = [len(b), sum(L), max(L), sum((n >= 256 for n in L)), sum((max(0, n - 255) for n in L)), h5(stable(L)), h5(stable(b))]
    for label, T in [('+', W), ('-', [w[::-1] for w in W])]:
        rows = list(requests36(T))
        res[label] = [len(rows), sum((r[2] - r[1] + 1 for r in rows)), h5(stable(rows)), h5(stable(T))]
    return res

def d36prep():
    r = {}
    for e in FNS:
        for mode in 'RG':
            B = blocks36(e, mode)
            rows = list(requests36(B))
            r[e + mode] = [len(rows), sum((b - a + 1 for _, a, b, _, _ in rows)), h5(stable(rows)), h5(stable(B))]
    M = mac22()
    L = list(map(len, M))
    r['M'] = [len(L), sum(L), max(L), sum((n >= 256 for n in L)), sum((max(0, n - 255) for n in L)), h5(stable(L)), h5(stable(M)), h5(stable([t[::-1] for t in M]))]
    return r
import numpy as np
from itertools import groupby

def choose36(w, maxlen=45):
    m = Counter(w)
    occ = defaultdict(list)
    for i, c in enumerate(w):
        occ[c].append(i)
    weight = {v: 4.0 + 1.7 * (n < 8) + 2.1 * (n < 5) + 2.6 * (n < 4) for v, n in m.items()}
    n = len(w)
    paths = {}
    candidates = []
    for length in range(1, min(n, maxlen) + 1):
        for a in range(n - length + 1):
            b = a + length
            x = w[a:b]
            letters = set(x)
            if any((m[t] < 3 for t in letters)):
                continue
            if length == 1:
                order = (a,)
                cost = 0
            else:
                prev = min(paths[a + 1, b], paths[a, b - 1])
                cost, order = prev
                order = order + (a if order == paths[a + 1, b][1] else b - 1,)
            d = length - len(letters)
            work = math.prod((weight[c] for c in sorted(letters))) * 0.115 ** d
            paths[a, b] = (cost + work, order)
            if d >= 12:
                candidates.append((-min(d, 17), cost + work, order))
    if not candidates:
        raise ValueError('no sufficient bound')
    candidates.sort(key=lambda x: (x[1] * 1.9 ** (x[0] + 17), x[2]))
    orders = []
    for _, cost, x in candidates:
        if all((len(set(x) - set(y)) >= len(x) * 0.55 for y in orders)):
            orders.append(x)
            if len(orders) == 3:
                break
    _, _, wide = min([c for c in candidates if set(orders[0]) <= set(c[2])], key=lambda c: (-len(c[2]), c[1]))
    if len(wide) > len(orders[0]):
        orders.append(wide)
    for x in orders:
        assert len(set(x)) == len(x) and all((max(x[:i]) - min(x[:i]) + 1 == i for i in range(1, len(x) + 1)))
    return orders

def setup36(t):
    plan = {}
    for o, Q in [('+', t), ('-', [s[::-1] for s in t])]:
        rows = []
        for c, a, b, l, r in requests36(Q):
            w = Q[c - 1][l - 1:r]
            orders = choose36(w)
            rows.append((c, a, b, w, orders))
        plan[o] = rows
    return plan

def mask36(v):
    return int.from_bytes(np.packbits(v, bitorder='little').tobytes(), 'little')

class Index36:

    def __init__(self, S, mult=3):
        self.mult = mult
        self.ids = []
        self.bound = []
        self.freq = {}
        self.count = []
        self.n = 0
        for id, t in S:
            self.ids.append(id)
            self.bound.append((self.n, self.n + len(t)))
            self.n += len(t) + 1
        self.t = [None] * self.n
        for (a, b), (id, t) in zip(self.bound, S):
            self.t[a:b] = t
        alphabet = {c: i + 1 for i, c in enumerate(sorted(set((x for x in self.t if x is not None))))}
        base = np.fromiter((alphabet.get(c, 0) for c in self.t), dtype=np.int32, count=self.n)
        self.eq = {}
        self.bytes = base
        self.left = []
        self.right = []
        self.modes = [id for id, t in S]
        for wid in range(1, 1 + max([len(t) for _, t in S], default=0)):
            L = np.zeros(self.n, np.uint16)
            R = np.zeros(self.n, np.uint16)
            ok = False
            for (a, b), (id, t) in zip(self.bound, S):
                bins = defaultdict(list)
                for j in range(len(t) - wid + 1):
                    bins[t[j:j + wid]].append(a + j)
                for seq in bins.values():
                    if len(seq) < mult:
                        continue
                    ok = True
                    for j, p in enumerate(seq):
                        L[p] = j + 1
                        R[p] = len(seq) - j
            if not ok:
                break
            self.left.append(L)
            self.right.append(R)
        self.imageMasks = lru_cache(maxsize=512)(self._images)

    def _images(self, l, r):
        assert l + r + 1 >= self.mult
        out = []
        for X, Y in zip(self.left, self.right):
            bits = mask36((X > l) & (Y > r))
            if bits == 0:
                break
            out.append(bits)
        return out

    def equal(self, d):
        if d not in self.eq:
            x = self.bytes
            self.eq[d] = mask36(x[d:] == x[:-d])
        return self.eq[d]

    def active(self, ids):
        return sum(((1 << b - a) - 1 << a for (a, b), id in zip(self.bound, self.ids) if id in ids))

    def survivors(self, z):
        return {id for (a, b), id in zip(self.bound, self.ids) if (1 << b - a) - 1 & z >> a}

def prove36(idx, w, order, active=None):
    lo = hi = order[0]
    ops = []
    seen = {}
    for t in order:
        side = 1 if t == hi else -1
        if side == 1:
            hi += 1
        else:
            assert t == lo - 1
            lo -= 1
        c = w[t]
        if c not in seen:
            seen[c] = len(ops)
            masks = idx.imageMasks(w[:t].count(c), w[t + 1:].count(c))
            if not masks:
                return (0, 0)
            ops.append((side, -1, masks))
        else:
            ops.append((side, seen[c], None))
    positions = [None] * len(ops)
    n = 0

    def go(k, left, right, mask):
        nonlocal n
        n += 1
        if k == len(order):
            return mask
        side, ref, img = ops[k]
        out = 0
        if ref == -1:
            for wid, freq in enumerate(img, 1):
                l, r = (left, right + wid) if side == 1 else (left - wid, right)
                x = right if side == 1 else left - wid
                z = mask & (freq >> x if x >= 0 else freq << -x)
                if z:
                    positions[k] = (x, wid)
                    out |= go(k + 1, l, r, z)
            return out
        y, wid = positions[ref]
        l, r = (left, right + wid) if side == 1 else (left - wid, right)
        x = right if side == 1 else left - wid
        eq = idx.equal(abs(y - x))
        for p in range(min(x, y), min(x, y) + wid):
            mask &= eq >> p if p >= 0 else eq << -p
            if not mask:
                return 0
        return go(k + 1, l, r, mask)
    z = go(0, 0, 0, -1 if active is None else active)
    return (z, n)

def statplan(X):
    return {mode: [len(rows), sum((len(o) for c, a, b, w, o in rows)), h5(stable([[c, a, b, o] for c, a, b, w, o in rows]))] for mode, rows in X.items()}

def naive36(w, t):
    letters = sorted(set(w))
    F = [set() for _ in w]
    for widths in product(range(1, len(t) + 1), repeat=len(letters)):
        p = dict(zip(letters, widths))
        lengths = [p[c] for c in w]
        for start in range(len(t) - sum(lengths) + 1):
            m = {}
            q = start
            mark = []
            for c, l in zip(w, lengths):
                if m.setdefault(c, t[q:q + l]) != t[q:q + l]:
                    break
                mark.append(q)
                q += l
            else:
                for j, a in enumerate(mark):
                    F[j].add(a)
    return F

def small36():
    randomizer = random.Random(4363)
    B = [(1, '010110'), (2, '11010'), (3, '1010101'), (4, '00000000'), (5, '10001001')]
    index = Index36(B, 1)
    totals = []
    for n in range(1, 7):
        for seq in product('ab', repeat=n):
            w = ''.join(seq)
            marks = [set() for _ in seq]
            for (i, t), (a, b) in zip(B, index.bound):
                F = naive36(w, t)
                for j, r in enumerate(F):
                    marks[j].update((a + q for q in r))
            for origin in range(n):
                for typ in range(2):
                    order = list(range(origin, -1, -1)) + list(range(origin + 1, n)) if typ == 0 else list(range(origin, n)) + list(range(origin - 1, -1, -1))
                    bits, _ = prove36(index, w, order)
                    assert bits == sum((1 << i for i in marks[origin]))
                    p, _ = prove36(index, w, order[:min(n, 3)])
                    assert bits & p == bits
                    totals.append([n, len(marks[origin]), p.bit_count()])
    assert len(totals) > 0
    nplant = 0
    for text in ['aaabbacccab' * 6, 'aaacabcc' * 11, 'aaa' * 7]:
        for lengths in [(21, 1, 8), (1, 33, 2), (1, 1, 1)]:
            for w in (text, text[::-1]):
                images = {c: ''.join((randomizer.choice('abcd') for _ in range(len0))) for c, len0 in zip('abc', lengths)}
                Y = ''.join((images[c] for c in w))
                idx = Index36([(5, Y)], 3)
                for i in (0, len(w) - 1, len(w) // 2):
                    order = list(range(i, len(w))) + list(range(i - 1, -1, -1))
                    j = sum((len(images[c]) for c in w[:i]))
                    assert prove36(idx, w, order)[0] & 1 << j
                    nplant += 1
    for size in (64, 255, 256, 257, 318, 319, 320, 321, 444, 1432):
        covered = [i for _, a, b, l, r in requests36(['x' * size]) for i in range(a, b + 1) if l >= i and r <= i + 255]
        assert covered == list(range(1, size - 254))
    return [len(totals), h5(stable(totals)), nplant]

def check36(B, plan, ed, mode):
    S = [(i, t) for i, t in enumerate(B, 1) if len(t) >= 256]
    target = Index36(S)
    output = {}
    for sign, rows in plan.items():
        rowsum = []
        unknown = []
        cost = Counter()
        h = hashlib.sha256()
        tot = visits = 0
        for c, a, b, w, orders in rows:
            active = None
            for depth, order in enumerate(orders, 1):
                z, n = prove36(target, w, order, active)
                visits += n
                cost[depth] += 1
                if z == 0:
                    break
                if depth < len(orders):
                    active = target.active(target.survivors(z))
                    assert active
            ids = target.survivors(z) if z else set()
            for i, t in S:
                status = 2 if i in ids else 0
                line = [c, a, b, i, status]
                tot += 1
                if status:
                    unknown.append(line)
                h.update(stable(line).encode('ascii'))
        output[sign] = [tot, len(unknown), h.hexdigest(), unknown, visits, sorted(cost.items())]
        print(stable([ed, mode, sign, output[sign]]), end='', flush=True)
    return output

def planned36d():
    plans = {}
    for ed in FNS:
        for mode in 'RG':
            B = blocks36(ed, mode)
            rows = []
            for i, a, b, l, r in requests36(B):
                w = B[i - 1][l - 1:r]
                ords = choose36(w, maxlen=36)
                rows.append((i, a, b, w, ords))
            plans[ed + mode] = rows
    return plans

def frozen36d(pre, stats, toy):
    assert d36prep() == pre
    assert small36() == toy
    plans = planned36d()
    assert statplan(plans) == stats
    M = mac22()
    for sign, tt in (('+', M), ('-', [w[::-1] for w in M])):
        check36(tt, plans, 'D', sign)

def frozen36(pre, stats, toy, modes):
    assert small36() == toy
    M = mac22()
    assert prep36(M) == pre
    plans = setup36(M)
    assert statplan(plans) == stats
    for ed, mode in modes:
        B = blocks36(ed, mode)
        assert h5(stable(B)) == pre[ed + mode][-1]
        check36(B, plans, ed, mode)
frozen36(*json.loads('[{"+":[1010,62319,"7cf01f02ddce07c744db336aa13ea918565d0bc664d6045e8269edd181e57399","b19fd46fc3c29eacd9aa444d280bcac1ebc2aafdddfdf6196d5a88c575ace81e"],"-":[1010,62319,"7cf01f02ddce07c744db336aa13ea918565d0bc664d6045e8269edd181e57399","4f7e8595b9d09026a77e40bbdbbc700eae0552f43d093b7528ca4a5290a60c34"],"ITG":[337,151073,2835,172,87408,"d0579fb4f36df98b0ba4136801a4c85f1cb10a04b97cc14329c61341f4845e40","859dfa890c8278a258266acc1c91d56966d4076f7c5ffb18c506c2e37bfcfc4e"],"ITR":[337,169144,3114,190,103072,"e930bd5cf1aa57214c09a580a59fef48bd5e9195cb1611a8429db44e1d17a69e","802d1788de68ee54eb231ed18b3f4b2bb12bdd50c92ae11bf70fe7c1adab5fbb"],"RFG":[831,147992,1708,202,37428,"618e0d82037658a9aa6058ce7e4937eb4290b607ce325e55f1673da24166c15a","c5d77fd110681787922123efc8e86039a877a6922b060a49dd00e1bbbd02afbe"],"RFR":[831,165892,1864,236,48290,"90f4b70d1cc932434cce88cdbece99c0323a49059941ecdfe25398af4769bd64","2888fa28d34a6ea2eb5fe2db9e528bc4710d689d234d4b8bd3fcb95766a235a9"],"ZLG":[2962,132108,476,16,896,"ae10283d6d6a2f01f587ace86e7f23a7d9bcc9c5562c4d484618f507e88f93fd","f42cd37e209679511756d0a4310b85fdcb4a6f35a324c79fd3de2521adbe5551"],"ZLR":[2962,148033,534,27,1585,"49d178422adea7a9ebbeb6230b03b5156f82c5cc7b86fbbeab3f96145fd28418","0be286c53723574f0b9b30ad441cf1f9f1facf9629b51d3fa5c7ef75652b3572"]},{"+":[1010,4018,"62c236605b895148d5d0b25f0a840a9f679aa2aca35a3765e444f3186d9e498e"],"-":[1010,4014,"d6f4a4d3645301afba3d15be6fdfcab3fa03275f08bc4b182cf5331d9f9c1f0d"]},[1284,"47f7f8a26b10a8e84116723e120c6d0e9a540a68ba383355c1a643cd74f11b6c",54]]'), [(e, m) for e in ('ZL', 'RF', 'IT') for m in 'RG'])
frozen36d(*json.loads('[{"ITG":[1454,87408,"ba59f3626c1f9a52c2a51cc15a669b0c83087908e58af4186fa6e42c3cb3b79e","859dfa890c8278a258266acc1c91d56966d4076f7c5ffb18c506c2e37bfcfc4e"],"ITR":[1711,103072,"6b4a3c31f1ad96bc87a7cd34ea4f60b31c0e98a1853769716ff66289a64c3512","802d1788de68ee54eb231ed18b3f4b2bb12bdd50c92ae11bf70fe7c1adab5fbb"],"M":[77,81707,2570,74,62319,"2999a4c28d7ea3af294190b9ef625d90b4afee716a8840e343ed9a0849ce00dd","b19fd46fc3c29eacd9aa444d280bcac1ebc2aafdddfdf6196d5a88c575ace81e","4f7e8595b9d09026a77e40bbdbbc700eae0552f43d093b7528ca4a5290a60c34"],"RFG":[687,37428,"c4d877a2742bf56ac00d69bf4c71f60eb1f6ee5f0542e788bd125acb758613c2","c5d77fd110681787922123efc8e86039a877a6922b060a49dd00e1bbbd02afbe"],"RFR":[881,48290,"b1a7c88ddc63ff50f0c326d54cbfdb27b27bc298a825edded39092cca1837348","2888fa28d34a6ea2eb5fe2db9e528bc4710d689d234d4b8bd3fcb95766a235a9"],"ZLG":[23,896,"738ac86528995b634b22dd3b7d227a14a0d1fa9122413f1a4f5069c2ca0cbc44","f42cd37e209679511756d0a4310b85fdcb4a6f35a324c79fd3de2521adbe5551"],"ZLR":[41,1585,"4948a539aa60ac85c35456664ea310027fd300be04daff75b8c5dffd814ce897","0be286c53723574f0b9b30ad441cf1f9f1facf9629b51d3fa5c7ef75652b3572"]},{"ITG":[1454,5796,"527165a76d40e0f3bd7874d5020ed24843bc0894c7f860d4dbf45e7e508f1e45"],"ITR":[1711,6837,"c1c2fdb1896ab95156932975f53427be43909fe0fa051691c05dae0443bf92dd"],"RFG":[687,2732,"79e52275922760a3b3611e4018c14b5800f1d36f0fcddd7479f73efd4757d785"],"RFR":[881,3521,"40e6432da9ea9272ad6db67f429fd8ee7884ab0993f264180a5f0a662faed094"],"ZLG":[23,92,"814c6e1bf1cdc344e29bc91c7e5f75a81749cee3033ae43ec8f48f109e1fda5a"],"ZLR":[41,164,"43a19bd9ef4334a7ae571df66f2d0f2e08d847733833e87565c9af1b0b5ca9b4"]},[1284,"47f7f8a26b10a8e84116723e120c6d0e9a540a68ba383355c1a643cd74f11b6c",54]]'))
