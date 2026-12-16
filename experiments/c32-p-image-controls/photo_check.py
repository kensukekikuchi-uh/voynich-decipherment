import sys, csv, hashlib, re, io, zipfile
from pathlib import Path
from collections import Counter
if not __debug__ or len(sys.argv) not in (4, 5, 6):
    raise SystemExit('python3 -I -B photo_check.py INPUT_ROOT GLYPH_ZIP C32_DIR [I | II | VOTES_I VOTES_II]')
root, atlas, src, *extra = sys.argv[1:]
base = Path(src).resolve()
assert hashlib.sha256((base / 'square_w.py').read_bytes()).hexdigest() == 'e5291b116e749aeae4ca22d10f1726205863df1c576c9994c186e08e0c9fce25'
sys.path.insert(0, str(base))
sys.argv = ['photo_check.py', root, 'unused', 'unused']
from square_w import at32, h5, sig32, stable

def EQ32(W):
    d = {}
    return ''.join((chr(65 + d.setdefault(w, len(d))) for w in W))

def atlas32():
    a = Path(atlas)
    assert h5(a.read_bytes()) == 'd0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    with zipfile.ZipFile(a) as zip:

        def table(k):
            return csv.DictReader(io.TextIOWrapper(zip.open('glyph-map/' + k + '.tsv'), encoding='utf-8'), delimiter='\t')
        pages = {x['image']: x for x in table('pages')}
        words = {x['word_id']: x for x in table('words')}
    return (pages, words)

def candidates32():
    pages, W = atlas32()
    B = at32('ZL', 'G')
    ret = []
    for i, row in enumerate(B, 1):
        for j in range(len(row) - 3):
            x = row[j:j + 4]
            ids = [p for p, w in x]
            d = [W.get(p) for p in ids]
            if any((not t or t['reading'].replace(' ', '') != w for t, (p, w) in zip(d, x))):
                continue
            if len(set((t['image'] for t in d))) != 1:
                continue
            if any((not t['box_' + a] for t in d for a in ('x0', 'y0', 'x1', 'y1'))):
                continue
            boxes = [tuple(map(int, [t['box_' + a] for a in ('x0', 'y0', 'x1', 'y1')])) for t in d]
            readings = [w for p, w in x]
            pat = EQ32(readings)
            ret.append((ids, readings, pat, d[0]['image'], boxes))
    return (pages, ret)

def ed32(s, t):
    a = list(range(len(t) + 1))
    for i, x in enumerate(s):
        b = [i + 1]
        for j, y in enumerate(t):
            b.append(min(b[-1] + 1, a[j + 1] + 1, a[j] + (x != y)))
        a = b
    return a[-1]

def schedule32(reader):
    p, t = candidates32()

    def frame(item):
        ids, w, pat, im, b = item
        rec = p[im]
        ox = rec['iiif_canvas'].split('/')[-1]
        width = int(rec['width'])
        height = int(rec['height'])
        x0 = max(0, b[0][0] - 34)
        x1 = min(width, b[-1][2] + 35)
        y0 = max(0, min((x[1] for x in b)) - 28)
        y1 = min(height, max((x[3] for x in b)) + 29)
        marks = [(x[0] + x[2]) // 2 for x in b]
        return [ox, width, height, rec['sha256'], x0, y0, x1, y1, *marks]

    def h(why, i, r=''):
        return h5('C32P|' + why + '|' + i[0][0] + '|' + r)
    chosen = [i for i in t if i[2] == 'ABBA']
    use = {i[0][0].split('.w')[0] for i in chosen}
    assert len(chosen) == 5

    def ok(it):
        ids, w, pat, im, b = it
        if ids[0].split('.w')[0] in use or not all((3 <= len(x) <= 8 for x in w)):
            return False
        if not all((b[j][0] >= b[j - 1][2] for j in (1, 2, 3))):
            return False
        _, _, _, _, x, y, u, v, *_ = frame(it)
        return 500 <= u - x <= 1110 and v - y <= 200

    def rank(i):
        w = i[1]
        return (max(ed32(w[0], w[3]), ed32(w[1], w[2])), h('control', i))
    reps = []
    for pat in ['ABCA', 'ABBC', 'ABCD']:
        cand = sorted((i for i in t if i[2] == pat and ok(i)), key=rank)
        add = []
        for i in cand:
            if ok(i):
                add.append(i)
                use.add(i[0][0].split('.w')[0])
            if len(add) == 16:
                break
        assert len(add) == 16
        chosen += add
        reps += sorted(add, key=lambda i: h('double', i))[:2]
    slots = [(i, 0) for i in chosen] + [(i, 1) for i in reps]
    slots.sort(key=lambda k: h('order', k[0], reader + str(k[1])))
    region = ''
    key = ''
    for j, (i, dup) in enumerate(slots, 1):
        f = frame(i)
        region += str(j).zfill(3) + '\t' + '\t'.join(map(str, f)) + '\n'
        key += '\t'.join([str(j).zfill(3), i[0][0], i[0][-1], i[2], str(dup)]) + '\n'
    return (chosen, region, key)

def verify32(seed):
    regs = {k: schedule32(k)[1:] for k in ('I', 'II')}
    for label in regs:
        a, b = regs[label]
        assert [h5(a), h5(b)] == seed[label]
    return regs

def decode32(k, s):
    assert re.fullmatch('(?:[0-9]{3}\\t[YN?]{5}\\n){59}', s) and len(s) == 590
    D = {}
    for i, (a, b) in enumerate(zip(k.splitlines(), s.splitlines()), 1):
        n, t, end, g, d = a.split('\t')
        idx, v = b.split('\t')
        assert n == idx == str(i).zfill(3)
        assert (t, int(d)) not in D
        D[t, int(d)] = (n, end, g, v)
    assert len(D) == 59
    return D

def countP32(regs, S):
    L, U = [decode32(regs[n][1], S[n]) for n in ('I', 'II')]
    assert L.keys() == U.keys()
    triples = []
    for t, d in sorted(L):
        i, v, g, l = L[t, d]
        j, w, h, u = U[t, d]
        assert (v, g) == (w, h)
        triples.append([t, v, g, d, i, j, l, u])

    def role(g):
        return [int(g[0] == g[-1]), int(g[1] == g[2])]

    def census(rows):
        out = []
        for idx in range(5):
            c = Counter((r[6][idx] + r[7][idx] for r in rows))
            s = [len(rows)] + [c[x + y] for x in 'YN?' for y in 'YN?']
            assert sum(s[1:]) == len(rows)
            out.append(s)
        return out
    rows = [r for r in triples if not r[3]]
    groups = {g: census([r for r in rows if r[2] == g]) for g in ['ABBA', 'ABCA', 'ABBC', 'ABCD']}
    flags = []
    meters = []
    for i in range(2):
        for v in (1, 0):
            S = [r for r in rows if r[2] != 'ABBA' and role(r[2])[i] == v]
            assert len(S) == (16 if v else 32)
            both = [r for r in S if r[6][i] == r[7][i] != '?']
            h = sum((r[6][i] == 'YN'[1 - v] for r in both))
            flags.extend([len(both) >= 9 * (2 - v), bool(both) and 10 * h >= (9 - v) * len(both)])
            meters.append([i, v, len(S), len(both), h])
    reps = []
    for l, X in enumerate([L, U]):
        for i in range(5):
            A = [(z[3][i], X[t, 0][3][i]) for (t, d), z in X.items() if d]
            z = sum((a == b for a, b in A))
            reps.append([l, i, len(A), z, sum((a == b == '?' for a, b in A)), sum((a == b != '?' for a, b in A)), sum(('?' not in (a, b) for a, b in A))])
            if i < 2:
                flags.append(z >= 5)
    target = []
    proof = []
    for r in rows:
        if r[2] == 'ABBA':
            a, b = r[-2:]
            x = a[:2] == b[:2] == 'YY'
            y = a[2:] == b[2:] == 'YYY'
            target.append(r + [x, y])
            if x and y and all(flags):
                proof.append(r[0])
    return dict(controls=meters, repeat=reps, flags=flags, valid=all(flags), target=target, admitted=proof, counts=groups, rawSHA=sig32(triples), agreement=[sum((r[6][i] == r[7][i] for r in rows)) for i in range(5)])

def toyP32(regs):

    def mock(label):
        S = ''
        for ln in regs[label][1].splitlines():
            n, _, _, g, _ = ln.split('\t')
            S += n + '\t' + ('Y' if g[0] == g[3] else 'N') + ('Y' if g[1] == g[2] else 'N') + 'YYY\n'
        return S
    V = {x: mock(x) for x in regs}
    r = countP32(regs, V)
    assert r['valid'] and len(r['admitted']) == 5
    W = {a: b.replace('Y', '?').replace('N', '?') for a, b in V.items()}
    t = countP32(regs, W)
    assert not any(t['flags'][:8]) and all(t['flags'][8:]) and (not t['admitted'])
    U = countP32(regs, {'I': V['I'], 'II': W['II']})
    assert not U['valid'] and all((c[3] == 0 for c in U['controls']))
    m = dict(V)
    m['I'] = V['I'].replace('YYY\n', 'Y?Y\n')
    w = countP32(regs, m)
    assert w['valid'] and (not w['admitted']) and all((row[-2] and (not row[-1]) for row in w['target']))
    return [h5(stable(x)) for x in (r, t, U, w)]
seed = {'I': ['88ea5cce3f9434fa3d342c929b4faf3164a1ded643eb95dadaabf631fddc80e8', '68c5cb487249d6f529af4f3f590e571ee21824b33893410f79cc96908f47f8da'], 'II': ['00958ee5eb248f3eb329bea08ea565b56502e14e8e4a1c2b586f33f4a10d59f8', 'd49ab88c61475add62fb35841c78aaf9aa330a2f4628fa2c810baa251787474b']}
REGS = verify32(seed)
if len(extra) == 1:
    print(REGS[extra[0]][0], end='')
elif len(extra) == 2:
    data = countP32(REGS, {k: Path(v).read_bytes().decode('ascii') for k, v in zip(('I', 'II'), extra)})
    print(stable(data), end='')
else:
    print(stable(dict(selection=seed, toys=toyP32(REGS))), end='')
