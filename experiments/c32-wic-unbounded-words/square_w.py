from pathlib import Path
import csv, json, re, hashlib, sys, math
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
if len(sys.argv) != 4 or not __debug__:
    raise SystemExit('python3 -I -B replay.py ROOT MACER_JSON ALCORPUS_ZIP')
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
FNS = {'ZL': 'ZL3b-n.txt', 'IT': 'structure/IT2a-n.txt', 'RF': 'calendar/RF1b-er.txt'}
for e, h in zip(FNS, ['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5', 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
    assert h5((R / FNS[e]).read_bytes()) == h
import unicodedata as ud, zipfile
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
from itertools import groupby

def desc32(B):
    d = defaultdict(dict)
    pos = {}
    s = 0
    for i, row in enumerate(B, 1):
        for j, (p, w) in enumerate(row):
            if w:
                pos.setdefault(w, p)
        j = 0
        for w, g in groupby(row, lambda a: a[1]):
            u = list(g)
            n = len(u)
            if w:
                d[w].setdefault(i, []).append((j, n))
            j += n
        assert j == len(row)
    poses = {pos[w]: y for w, y in d.items() if any((n > 1 for a in y.values() for j, n in a))}
    return poses

def geometry32(B):
    z = desc32(B)
    active = sum((any((n > 1 for j, n in a)) for y in z.values() for a in y.values()))
    seg = [n for y in z.values() for a in y.values() for j, n in a]
    r1 = [[q, i, j + 1, n, len(B[i - 1])] for q, y in z.items() for i, a in y.items() for j, n in a]
    return [len(B), sum(map(len, B)), len(z), active, max(seg), [sum((n // k for n in seg)) for k in range(1, max(seg) + 1)], len(r1), h5(''.join((stable(r) for r in r1)))]
FNS['Re'] = 'calendar/RF1b-e.txt'

def at32(e, b):
    if b == 'F':
        return src22(e, False)
    if b == 'P':
        return src22(e, True)
    assert b == 'G'
    blocks = []
    for row in (R / FNS[e]).read_text().splitlines():
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', row)
        if m is None:
            continue
        f, n, y = m.groups()
        j = 0
        for u in re.split('<[-~]>', y):
            opened = False
            for word in re.split('[.\\s]+', re.sub('<[^>]*>', '', u)):
                if not word:
                    continue
                j += 1
                if not re.fullmatch('[a-z]+', word):
                    opened = False
                    continue
                if not opened:
                    blocks.append([])
                    opened = True
                blocks[-1].append((f + '.' + n + '.w' + str(j), word))
    assert [a for g in blocks for a in g] == [a for g in src22(e, False) for a in g if a[1]]
    return blocks

def pre32():
    return {e + '-' + p: geometry32(at32(e, p)) for e in FNS for p in ('FPG' if e != 'Re' else 'G')}
assert h5((R / FNS['Re']).read_bytes()) == 'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'
FIX32 = {'IT-F': [278, 33455, 106, 253, 4, [12355, 280, 9, 1], 12066, '954d353144fc8451095d3d3a3eaf87ca116664cc18ece3cb7df2c83c835ca13a'], 'IT-G': [4693, 33383, 105, 265, 3, [12141, 267, 9], 11865, '5b899a168b19c60fe97758dbd13096618e216974d36c5fbaf9a2672fbb97d929'], 'IT-P': [337, 33383, 106, 253, 4, [12355, 280, 9, 1], 12066, '83db97df5115ec5c568f7026a2b2ac46bb6d82413162e7acb98961a779dc0dfc'], 'RF-F': [280, 33002, 96, 227, 4, [11442, 253, 7, 1], 11182, '64e22afad81272528e75591bcb1f5bd61765a4bf93007dc0b4a4007dc12589db'], 'RF-G': [4977, 32425, 95, 241, 3, [11196, 242, 7], 10947, '57cb127308519304441b44609c2a2fbe42cd55ee0630c04423a9f18f12ff4b8b'], 'RF-P': [831, 32425, 96, 239, 4, [11442, 253, 7, 1], 11182, 'ef5f01d51433d349751d4f03b9e65e7c4cc7462f48020e6eee64b8ced8328c8a'], 'Re-G': [7098, 28591, 83, 191, 3, [9233, 191, 5], 9037, 'cce156710920a2cf95e5326b22983dce1afbf6aef1c39bd5a92e018b4d12a758'], 'ZL-F': [280, 31585, 95, 212, 4, [10124, 235, 7, 1], 9882, '1b6438c616cac28c98eefd7f7b433b6f00a22e643759544417af421f701ecb49'], 'ZL-G': [6172, 28491, 95, 227, 3, [10124, 228, 7], 9889, 'b87a3538d4cc408ff6df7e8474eee1ca7e25f5544262f0f56d872c3e8cfc18ac'], 'ZL-P': [2962, 28491, 95, 229, 4, [10124, 235, 7, 1], 9882, '2977261aa2ab329a88b99c16f41936a23d3ac1874467c6fd97405d6e9cc1db95']}
from bisect import bisect_left
from collections import deque
from itertools import product, combinations
import random

def sig32(rows):
    h = hashlib.sha256()
    for r in rows:
        h.update(stable(r).encode('ascii'))
    return h.hexdigest()

def source32(t):
    x = mac22() if t == 'M' else load22()
    h = dict(M='5e8520094184b1effbdfcb99eae53f70da26dc7f3a61c952980fd178de9ee86d', A='c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8')
    assert h5(stable(x)) == h[t]
    assoc = {}
    return [tuple((assoc.setdefault(v, len(assoc)) for v in r)) for r in x]

# The left half of any square contains exactly one multiple of its width.
def squares32(x):
    n = len(x)
    out = []
    for w in range(1, n // 2 + 1):
        for t in range(0, n - w, w):
            if x[t] != x[t + w]:
                continue
            a = t
            while a > max(0, t - w + 1) and x[a - 1] == x[a + w - 1]:
                a -= 1
            b = t + 1
            while b < n - w and b < t + w and (x[b] == x[b + w]):
                b += 1
            for j in range(a, b - w + 1):
                out.append((j, w))
    return sorted(out)

def pack32(starts, length):
    end = count = 0
    for j in starts:
        if j >= end:
            end = j + length
            count += 1
    return count

# ID by earliest (book, start, width); postings for q, qq and longer powers.
def index32(Y):
    catalog = {}
    twins = []
    for i, x in enumerate(Y):
        for j, w in squares32(x):
            v = x[j:j + w]
            assert len(v) == w and v == x[j + w:j + 2 * w]
            catalog.setdefault(v, len(catalog) + 1)
            twins.append([i + 1, j + 1, w])
    assert twins == sorted(twins) and len(twins) == len(set(map(tuple, twins)))
    pri = {v[0]: defaultdict(list) for v in catalog}
    for i, x in enumerate(Y):
        for j, t in enumerate(x):
            if t in pri:
                pri[t][i].append(j)
    m = hashlib.sha256()
    check = []
    uses = 0
    out = []
    for v, num in catalog.items():
        n = len(v)
        starts = [{} for _ in range(5)]
        c = [0] * 5
        for i, J in pri[v[0]].items():
            x = Y[i]
            run = {}
            for j in reversed(J):
                if n == 1 or x[j:j + n] == v:
                    run[j] = 1 + run.get(j + n, 0)
            for j in reversed(run):
                r = run[j]
                uses += 1
                if r >= 2:
                    check.append([i + 1, j + 1, n])
                m.update(stable([num, i + 1, j + 1, n, r]).encode('ascii'))
                for u in range(1, min(4, r) + 1):
                    starts[u].setdefault(i, []).append(j)
            for u in range(1, 5):
                c[u] += pack32(starts[u].get(i, []), u * n)
        assert c[2] > 0
        out.append((num, n, c, starts, v))
    assert sorted(check) == twins
    return (out, dict(twins=len(twins), occurrences=uses, roots=len(out), twinsSHA=sig32(twins), powersSHA=m.hexdigest(), capacitySHA=sig32([[i, w, *c[1:]] for i, w, c, s, v in out]), widths=sorted(Counter((w for _, w, _, _, _ in out)).items()), power_roots=[sum((c[u] > 0 for i, w, c, s, v in out)) for u in range(1, 5)], power_occurrences=[sum((sum(map(len, s[u].values())) for i, w, c, s, v in out)) for u in range(1, 5)]))

# Earliest feasible continuation leaves the most room for later copies.
def block32(entry, lengths, N, J, proof=False):
    num, w, c, starts, v = entry
    j0, u0 = J[0]
    for b in starts[u0]:
        back = prev = 0
        for j, u in J:
            s = starts[u].get(b, ())
            if not s:
                break
            l = bisect_left(s, back + j - prev)
            if l == len(s):
                break
            back = s[l] + u * w
            prev = j + u
        else:
            if back + N - prev <= lengths[b]:
                return True
    return False

def witness32(entry, Y, N, J):
    num, w, c, starts, v = entry
    for b, x in enumerate(Y):
        back = len(x)
        prev = N
        sites = []
        for j, u in reversed(J):
            t = starts[u].get(b, ())
            limit = back - (prev - j - u) - w * u
            idx = bisect_left(t, limit + 1) - 1
            if idx < 0:
                break
            back = t[idx]
            prev = j
            sites.append(back)
        else:
            if back < prev:
                continue
            off = back - prev
            cons = []
            for (j, u), y in zip(J, reversed(sites)):
                d = j - len(cons)
                if d:
                    cons.extend([1] * (d - 1) + [y - off - (d - 1)])
                else:
                    assert y == off
                assert x[y:y + w * u] == v * u
                cons.extend([w] * u)
                off = y + w * u
            cons.extend([1] * (N - len(cons)))
            assert sum(cons) + back - prev <= len(x) and len(cons) == N and (min(cons) > 0)
            return True
    return False

# Necessary non-reuse test only. Overlaps between distinct q remain relaxed.
def flow32(demands, C, opts):
    src = 0
    h = len(demands)
    snk = 1 + h + len(C)
    adj = [{} for _ in range(snk + 1)]

    def edge(a, b, c):
        if c:
            adj[a][b] = c
            adj[b][a] = 0
    for i, (v, A) in enumerate(zip(demands, opts), 1):
        edge(0, i, v)
        for k in A:
            edge(i, h + k, v)
    for k, w in enumerate(C, 1):
        edge(h + k, snk, w)

    def go(i, z):
        if i == snk:
            return z
        while arcs[i]:
            j = arcs[i][-1]
            if adj[i][j]:
                ret = go(j, min(z, adj[i][j]))
                if ret:
                    adj[i][j] -= ret
                    adj[j][i] += ret
                    return ret
            arcs[i].pop()
        return 0
    ret = 0
    while True:
        level = [None] * (snk + 1)
        level[0] = 0
        Q = deque([0])
        while Q:
            i = Q.popleft()
            for j, w in adj[i].items():
                if w and level[j] is None:
                    level[j] = level[i] + 1
                    Q.append(j)
        if level[snk] is None:
            break
        arcs = [[j for j, w in adj[i].items() if w and level[j] == l + 1] if l is not None else [] for i, l in enumerate(level)]
        while (y := go(src, sum(demands))):
            ret += y
    a = {i for i in range(1, h + 1) if level[i] != None}
    J = {j for j in range(1, len(C) + 1) if level[h + j] != None}
    cut = sum((d for i, d in enumerate(demands, 1) if i not in a)) + sum((C[j - 1] for j in J))
    cut += sum((demands[i - 1] for i in a for j in opts[i - 1] if j not in J))
    assert cut == ret
    return ret

def stats32(B, E):
    n = [len(x[2]) for x in E]
    fail = [(lab, i, P) for lab, i, z, P, *_ in E if not z]
    return dict(rows=len(E), none=n.count(0), one=n.count(1), total=sum(n), maximum=max(n, default=0), digest=sig32((x[:3] for x in E)), failed=[fail[0], fail[-1]] if fail else [])

def laws32(B, Y, entries):
    L = []
    S = []
    N = []
    D = []
    lens = list(map(len, Y))
    ok = {'L': False, 'S': False}
    for label, z in desc32(B).items():
        runs = [(i, j, n) for i, a in z.items() for j, n in a]
        R = max((n for i, j, n in runs))
        f, g = next(((i, j) for i, j, n in runs if n == R))
        p = B[f - 1][g][0]
        d = [sum((n // k for i, j, n in runs)) for k in range(1, 5)]
        D.append(d)
        a0 = None
        further = []
        for i, a in z.items():
            if not any((v > 1 for j, v in a)):
                further.append((i, a))
                continue
            b = B[i - 1]
            U = [num for num, w, c, t, v in entries if block32((num, w, c, t, v), lens, len(b), a)]
            L.append([label, i, U, b[next((j for j, n in a if n >= 2))][0]])
            if U and (not ok['L']):
                assert witness32(entries[U[0] - 1], Y, len(b), a)
                ok['L'] = True
            if a0 is None:
                a0 = U
            else:
                V = set(U)
                a0 = [t for t in a0 if t in V]
        assert a0 is not None
        further.sort(key=lambda x: (-len(x[1]), -len(B[x[0] - 1])))
        A = [t for t in a0 if all((block32(entries[t - 1], lens, len(B[i - 1]), a) for i, a in further))]
        if A and (not ok['S']):
            assert all((witness32(entries[A[0] - 1], Y, len(B[i - 1]), a) for i, a in z.items()))
            ok['S'] = True
        S.append([label, 0, A, p])
        N.append([label, 0, [t for t in A if all((x <= y for x, y in zip(d, entries[t - 1][2][1:])))], p])
    F = []
    for k in range(4):
        d = [g[k] for g in D]
        C = [t[2][k + 1] for t in entries]
        F.append([sum(d), flow32(d, C, [x[2] for x in N])])
    return dict(L=stats32(B, L), S=stats32(B, S), N=stats32(B, N), flow=F, witness=ok)

def oracle32(Y, N, J, v):
    want = {j + u for j, n in J for u in range(n)}
    for x in Y:
        for a in combinations(range(len(x) + 1), N + 1):
            if all((x[a[j]:a[j + 1]] == v for j in want)):
                return True
    return False

def checkind32(Y):
    E, z = index32(Y)
    D = {}
    R = []
    A = []
    for i, x in enumerate(Y, 1):
        for s in range(len(x)):
            for w in range(1, (len(x) - s) // 2 + 1):
                v = x[s:s + w]
                if v + v == x[s:s + w * 2]:
                    D.setdefault(v, len(D) + 1)
                    R.append([i, s + 1, w])
    assert z['twins'] == len(R) and sig32(R) == z['twinsSHA']
    for v, l in D.items():
        i, w, C, starts, q = E[l - 1]
        assert q == v and i == l and (w == len(v))
        for b, x in enumerate(Y, 1):
            for j in range(len(x)):
                if x[j:j + w] != v:
                    continue
                r = 1
                while x[j:j + (r + 1) * w] == v * (r + 1):
                    r += 1
                A.append([i, b, j + 1, w, r])
        for k in range(1, 5):
            cap = 0
            for b, x in enumerate(Y):
                ok = [i for i in range(len(x)) if x[i:i + w * k] == v * k]
                assert ok == starts[k].get(b, [])
                cap += max((r for r in range(len(ok) + 1) if any((all((j - i >= w * k for i, j in zip(Y1, Y1[1:]))) for Y1 in combinations(ok, r)))))
            assert C[k] == cap
    assert len(A) == z['occurrences'] and sig32(A) == z['powersSHA']
    return E

def oracle_flow32(D, C, O):
    m = len(D)
    n = len(C)
    ans = sum(D)
    for x in product((0, 1), repeat=m + n):
        a = sum((d for i, d in enumerate(D) if not x[i])) + sum((v for j, v in enumerate(C) if x[m + j]))
        b = sum((d for i, d in enumerate(D) if x[i] for j in O[i] if not x[m + j - 1]))
        ans = min(ans, a + b)
    return ans

# Tiny direct oracles check all starts and widths, assignments and capacity cuts.
def test32():
    checked = 0
    positive = 0
    rng = random.Random(632)
    for n in range(9):
        for x in product((0, 1), repeat=n):
            checkind32([x])
            checked += 1
    examples = 0
    two = 0
    fn = 0
    for c in range(350):
        Y = [tuple((rng.choice([0, 1, 2]) for i in range(rng.randint(2, 9)))) for _ in range(rng.randint(1, 3))]
        E = checkind32(Y)
        checked += 1
        length = list(map(len, Y))
        for n in range(1, 7):
            x = [rng.randint(0, 1) for _ in range(n)]
            J = []
            base = 0
            for l, g in groupby(x):
                u = len(list(g))
                if l:
                    J.append((base, u))
                base += u
            if not J or max((u for i, u in J)) > 4:
                continue
            for e in E:
                ans = block32(e, length, n, J)
                assert ans == witness32(e, Y, n, J) == oracle32(Y, n, J, e[4])
                examples += 1
                positive += ans
                two += ans and e[1] > 1
        D = [rng.randint(0, 5) for _ in range(rng.randint(1, 4))]
        C = [rng.randint(0, 6) for _ in range(rng.randint(1, 4))]
        O = [[i for i in range(1, len(C) + 1) if rng.randint(0, 1)] for _ in D]
        assert flow32(D, C, O) == oracle_flow32(D, C, O)
        fn += 1
    X = [(1, 2, 1, 2), (3, 2, 3)]
    B = [[(f't{i}.w{j}', v) for j, v in enumerate(a)] for i, a in enumerate(['xx', 'xx'])]
    for A in [X, [w[::-1] for w in X]]:
        E1 = checkind32(A)
        assert len(E1) == 1 and E1[0][1] == 2
        R = laws32(B, A, E1)
        assert R['S']['one'] == 1 and R['N']['none'] == 1 and (R['flow'][1] == [2, 0])
        assert not block32(E1[0], [4, 3], 4, [(1, 2)])
    assert not index32([(1, 2, 1), (2,)])[0]
    assert flow32([1, 3], [2], [[1], [1]]) == 2
    return dict(indices=checked, matches=examples, positive=positive, multi=two, flow=fn, reuse=2)

def compute32():
    assert pre32() == FIX32
    B = {k: at32(*k.split('-')) for k in FIX32}
    res = {}
    profiles = {}
    for src in ['M', 'A']:
        Z = source32(src)
        for direction in '+-':
            Y = Z if direction == '+' else [x[::-1] for x in Z]
            E, p = index32(Y)
            profiles[src + direction] = p
            if direction == '-':
                p2 = profiles[src + '+']
                assert all((p[k] == p2[k] for k in ('twins', 'occurrences', 'roots', 'widths', 'power_roots', 'power_occurrences')))
            for key, b in B.items():
                z = laws32(b, Y, E)
                assert [n for n, j in z['flow']] == FIX32[key][5] + [0] * (4 - len(FIX32[key][5]))
                assert z['L']['rows'] == FIX32[key][3] and z['S']['rows'] == FIX32[key][2] == z['N']['rows']
                assert z['S']['none'] <= z['N']['none']
                res[key + '-' + src + direction] = z
            del E, Y
        del Z
    return dict(profile=profiles, laws=res)
