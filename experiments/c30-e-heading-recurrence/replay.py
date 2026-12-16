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

def source30():
    b = Path(sys.argv[2]).read_bytes()
    assert h5(b) == '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6'
    return json.loads(b)['chapters']

def words30(v):
    return re.findall('[a-z]+', ''.join((c for c in ud.normalize('NFD', v.lower()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i'))

def intake30():
    faces, _ = ms29()
    d = {}
    for ed, fs in faces.items():
        allrows = defaultdict(list)
        for ln in (R / FNS[ed]).read_text().splitlines():
            m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', ln)
            if not m:
                continue
            f, n, y = m.groups()
            toks = [t for t in re.split('[.\\s]+', re.sub('<[^>]*>', '', re.sub('<[-~]>', '.', y))) if t]
            allrows[f].append([t if re.fullmatch('[a-z]+', t) else None for t in toks])
        out = []
        for f, n, _, t in fs:
            r = allrows[f]
            assert t == r[0][:3]
            if len(t) != 3 or None in t:
                continue
            bod = [w for row in r[1:] for w in row if w]
            out.append((f, H[f]['Q'], H[f]['H'], t, bod))
        d[ed] = out
    q = []
    k = []
    for i, r in enumerate(source30()):
        a = words30(r['name'])
        b = words30(r['text'])
        assert len(a) == 1 and len(b) >= 4
        q.append((i + 1, i // 8, 0, [a[0], b[1], b[2]], b[3:]))
        k.append((i + 1, i // 8, 0, b[:3], b[3:]))
    d['title'] = q
    d['opening'] = k
    return d

def pre30(d):
    return {k: [len(v), sum((len(r[4]) for r in v)), sum((not r[4] for r in v)), sorted(Counter(((r[1], r[2]) for r in v)).values()), sigrows(([i, g, h, [h5(w) for w in a], [h5(w) for w in b]] for i, g, h, a, b in v))] for k, v in d.items()}
FIXED30 = {'IT': [127, 10087, 0, [1, 2, 3, 4, 4, 4, 4, 6, 6, 8, 8, 8, 12, 12, 14, 15, 16], '5363d7ce73c8bdc2931082b65bbf33f22f8ba0484c09f726759571c15d28690c'], 'RF': [124, 9568, 0, [1, 2, 3, 4, 4, 4, 4, 5, 6, 7, 8, 8, 11, 12, 14, 15, 16], '15878f144004852c0829746365edfa313bb501dcd4eaa510a6319464d6601dc5'], 'ZL': [85, 5720, 0, [1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 7, 9, 10, 11, 12], 'db424abdff5230e04ec642edc273dbb1625bcea86620928ef56058266b2f57a8'], 'opening': [77, 13895, 0, [5, 8, 8, 8, 8, 8, 8, 8, 8, 8], '6544afb9fa3c490c42019763da4afd6297ab7fbfaea0ed412822b103a3ec76e1'], 'title': [77, 13895, 0, [5, 8, 8, 8, 8, 8, 8, 8, 8, 8], '8a12a5f587d7e60f0d44baa06b303e2b43e2510664ab3c615ff125a2656e916e']}

def ld30(a, b):
    if len(a) > len(b):
        a, b = (b, a)
    n = len(a)
    m = len(b)
    if m > n + 1:
        return False
    x = 0
    while x < n and a[x] == b[x]:
        x += 1
    return x == n or a[x + int(m == n):] == b[x + 1:]

def dpdist30(a, b):
    r = list(range(len(b) + 1))
    for i, s in enumerate(a, 1):
        t = [i]
        for j, c in enumerate(b, 1):
            t.append(min(r[j] + 1, t[-1] + 1, r[j - 1] + (s != c)))
        r = t
    return r[-1]

def mat30(F, mode):
    layers = defaultdict(list)
    for j, row in enumerate(F):
        layers[row[1], row[2]].append(j)
    A = {}
    record = []
    abc = letters if mode == 'G' else lambda w: w
    T = [tuple(map(abc, row[3])) for row in F]
    B = [set(map(abc, row[4])) for row in F]
    M = [tuple(sorted(u)) for u in B]
    for i, (f, g, h, tokens, body) in enumerate(F):
        for j in layers[g, h]:
            flags = []
            for a in T[i]:
                eq = a in B[j]
                if not eq and mode != 'E':
                    eq = any((ld30(a, b) for b in M[j]))
                flags.append(int(eq))
            A[i, j] = flags + [2 * flags[0] - flags[1] - flags[2]]
            record.append([i + 1, j + 1, *flags])
    return (A, layers, sigrows(record))

def poly30(A):
    sys_n = len(A)
    assert all((len(row) == sys_n for row in A))
    n = sys_n
    w = math.factorial(n).bit_length()
    mask = (1 << w) - 1
    r = [0] * (1 << n)
    r[0] = 1
    shift = sum((min(row) for row in A))
    a = [[w * (v - min(row)) for v in row] for row in A]
    full = (1 << n) - 1
    for q in range(full):
        k = q.bit_count()
        z = q ^ full
        v = r[q]
        while z:
            s = z & -z
            z ^= s
            r[q | s] += v << a[k][s.bit_length() - 1]
    d = {}
    k = shift
    v = r[-1]
    while v:
        if v & mask:
            d[k] = v & mask
        v >>= w
        k += 1
    assert sum(d.values()) == math.factorial(n)
    return d

def conv30(a, b):
    d = defaultdict(int)
    for i, x in a.items():
        for j, y in b.items():
            d[i + j] += x * y
    return dict(d)

def law30(A, L, stat):
    out = {0: 1}
    obs = rot = cnt = 0
    E = Fraction()
    occupied = defaultdict(lambda: [0, Fraction()])
    for (q, tag), I in L.items():
        block = [[A[i, j][stat] for j in I] for i in I]
        r = poly30(block)
        assert r == poly30(list(zip(*block[::-1])))
        T = sum((A[i, i][stat] for i in I))
        U = sum((A[i, j][stat] for i, j in zip(I, I[1:] + I[:1])))
        mean = Fraction(sum(map(sum, block)), len(I))
        assert T in r and U in r and (sum((k * v for k, v in r.items())) == mean * sum(r.values()))
        cnt += len(r) > 1
        obs += T
        rot += U
        E += mean
        out = conv30(out, r)
        occupied[q][0] += T
        occupied[q][1] += mean
    den = sum(out.values())
    same = out[obs]
    lo = sum((v for k, v in out.items() if k <= obs))
    hi = den - lo + same
    assert den == math.prod((math.factorial(len(I)) for I in L.values())) and rot in out
    assert sum((v * k for k, v in out.items())) == E * den
    omit = {str(q): [obs - t, str(obs - t - (E - e))] for q, (t, e) in occupied.items()}
    dif = [Fraction(x[1]) for x in omit.values()]
    return dict(vary=cnt, ob=obs, rot=rot, min=min(out), max=max(out), E=str(E), delta=str(obs - E), lower=lo, upper=hi, tie=same, den=den, omit=omit, dmin=str(min(dif)), dmax=str(max(dif)), sha=sigrows(sorted(out.items())), law=sorted(out.items()))

def run30(d):
    assert pre30(d) == FIXED30
    R = {}
    for ed, F in d.items():
        for mode in 'EAG' if ed in FNS else 'EA':
            A, L, h = mat30(F, mode)
            Z = {m: law30(A, L, j) for j, m in enumerate(('H1', 'H2', 'H3', 'D'))}
            for w in ('ob', 'rot', 'E', 'delta'):
                assert Fraction(Z['D'][w]) == sum((t * Fraction(Z[k][w]) for t, k in zip([2, -1, -1], ['H1', 'H2', 'H3'])))
            for part in Z['D']['omit']:
                assert Fraction(Z['D']['omit'][part][1]) == sum((t * Fraction(Z[m]['omit'][part][1]) for t, m in zip([2, -1, -1], ['H1', 'H2', 'H3'])))
            R[ed + mode] = dict(n=len(A), cell_sha=h, stats=Z)
    gates = {}
    for mode in 'EA':
        flags = []
        for k in ('H1', 'D'):
            a = R['title' + mode]['stats'][k]
            b = R['ZL' + mode]['stats'][k]
            flags.extend([a['upper'] * 100 <= a['den'], Fraction(a['dmin']) > 0, b['vary'] >= 4, b['upper'] * 200 <= b['den'], Fraction(b['dmin']) > 0])
            flags.extend((Fraction(R[n + mode]['stats'][k]['delta']) > 0 for n in ('IT', 'RF')))
            if mode == 'A':
                flags.append(Fraction(R['ZLG']['stats'][k]['delta']) > 0)
        gates[mode] = dict(flags=flags, all=all(flags))
    return dict(cells=R, gates=gates)

def test30():
    from itertools import permutations
    tr = random.Random(54430)
    ec = 0
    count = 0
    seq = [s for n in range(6) for s in product(range(2), repeat=n)]
    for s, t in product(seq, repeat=2):
        ec += 1
        assert ld30(s, t) == (dpdist30(s, t) <= 1)
    for n in range(1, 8):
        for _ in range(7):
            A = [[tr.choice(range(-2, 3)) for j in range(n)] for i in range(n)]
            D = Counter((sum((A[i][j] for i, j in enumerate(p))) for p in permutations(range(n))))
            assert poly30(A) == D
            count += sum(D.values())
    assert poly30([[1, 1], [1, 1]]) == {2: 2}
    t = [['f', 'A', 'x', ['a', 'ab', 'cd'], ['c', 'b', 'ab', 'ab']], ['g', 'A', 'x', ['ab', 'b', 'bc'], ['a']], ['h', 'B', 'y', ['ab', 'c', 'a'], []]]
    a, b, _ = mat30(t, 'E')
    assert a[0, 0] == [0, 1, 0, -1]
    r = law30(a, b, 3)
    assert r['ob'] == -1 and r['rot'] == 3 and (r['den'] == 2)
    assert conv30(dict(r['law']), {0: 2}) == {-1: 2, 3: 2}
    return dict(edit=ec, permutations=count, trial=r)
if __name__ == '__main__':
    assert json.loads(stable(test30())) == json.loads('{"edit":3969,"permutations":41391,"trial":{"E":"1","delta":"-2","den":2,"dmax":"0","dmin":"-2","law":[[-1,1],[3,1]],"lower":1,"max":3,"min":-1,"ob":-1,"omit":{"A":[0,"0"],"B":[-1,"-2"]},"rot":3,"sha":"7127660231b51e47521270fde053a26ec993ea4340afc7eba53aa7eb744443be","tie":1,"upper":2,"vary":1}}')
    z = run30(intake30())
    for e, v in z['cells'].items():
        v['record_sha256'] = h5(stable(v))
        for r in v['stats'].values():
            del r['omit'], r['law']
            for q in ['upper', 'lower', 'tie', 'den']:
                r[q] = str(r[q])
    z['inputs'] = FIXED30
    print(stable(z), end='')
