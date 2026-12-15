#!/usr/bin/env python3
"""Read-only audit of fixed editions, chapter fields and two deliberately distinct controls."""
import argparse
import hashlib
import itertools as it
import json
import re
import unicodedata as ud
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

MANIFEST_SHA = '7d8affdcfbb7a1ab46ec32570074feab5b5c241685ecf84f6e55ab1006859f54'
OWN_INPUT = {'m30paper7.md': 'c4c4c25c3772709320be77a70cfa537e060661e795805d9fda672620c4ce5223',
             'm30supp6.zip': '0f7e1bbb74d5c468676c9fde3ac109278a43007b6827f20a251b1f7d3821230c',
             'm30kb4.zip': '4482bf2e013321e934e5d2acef173dcfdd06fc7838f60bf5b1968bae07441c24',
             'm30kb2.zip': '47c4a964399b915a6195dce0b5a0d4dbb6b6fe941b4ec4af7b4fe893f358e47f'}


def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def checks(d, f):
    items = [ln.split(maxsplit=1) for ln in (d / f).read_text().splitlines() if ln.strip()]
    for h, name in items:
        assert digest(d / name) == h, (f, name)
    return len(items)


def table(s, start, end):
    rows = {}
    for n in range(start, end + 1):
        c = s[n - 1].strip().strip('|').split('|')
        if len(c) >= 5 and c[0].strip().isdigit() and re.fullmatch(r'f\d+[rv]', c[1].strip()):
            face = c[1].strip()
            assert face not in rows
            rows[face] = [n, *(a.strip() for a in c[2:])]
    assert len(rows) == 23
    return rows


def ch(s, prefix=''):
    m = re.match(re.escape(prefix) + r'(\d+(?:[/\-]\d+)?)\b', s)
    return tuple(map(int, re.split(r'[-/]', m[1]))) if m else ()


def normalized(s):
    t = ud.normalize('NFC', s.casefold()).replace('ṛ', 'ri').replace('ṣ', 'sh')
    return ''.join(c for c in ud.normalize('NFD', t) if 'a' <= c <= 'z')


def find_headings(rows, anchors):
    headings = {k: normalized(parts[2].split('(')[0]) for k, parts in rows.items()}
    r = {a: [k for k, lead in headings.items() if re.search('.*'.join(normalized(p) for p in re.split(r'[-+]', a)), lead)] for a in anchors}
    return r


def max_injective(matches):
    # Bit masks over matched faces; a repeated face cannot be used twice.
    slots = {p: 1 << i for i, p in enumerate(sorted({p for row in matches.values() for p in row}))}
    states = {0}
    for row in matches.values():
        states |= {prev | slots[p] for prev in states for p in row if not prev & slots[p]}
    return max(i.bit_count() for i in states)


def count_matches(m):
    return [sum(bool(s) for s in m.values()), len(set(it.chain.from_iterable(m.values()))), max_injective(m)]


def summary(matches):
    e = {k: v[:] for k, v in matches.items()}
    for k, p in [('Unmada+Apasmara', 'f113r'), ('Sarvaroga', 'f111r'), ('Sopha', 'f103v')]:
        assert p not in e[k]
        e[k] += [p]
    return {'literal_primary': count_matches(matches), 'literal_matches': {k: v for k, v in matches.items() if v},
            'three_explicit_equivalences': count_matches(e), 'augmented_matches': {k: v for k, v in e.items() if v}}


def pairs(vals):
    vals = [v for v in vals if v is not None]
    d = Counter((b > a) - (b < a) for a, b in it.combinations(vals, 2))
    return [len(vals), d[1], d[-1], d[0], d[1] - d[-1]]


def order(v):
    # Bifolio companions are taken from Layfield–Davis Table 5. Positions remain recto then verso.
    right = {104: 115, 105: 114, 106: 113, 107: 112, 108: 111}
    left = [103, *right]
    backs = [*reversed(right.values()), 116]
    all_leaves = left + backs
    t = defaultdict(list)
    for leaf, n in zip((n for n in all_leaves for _ in range(1 if n == 116 else 2)), v, strict=True):
        t[leaf].append(n)
    def scores(ls):
        return pairs(v for i in ls for v in t[i])
    a, b, c = (scores(d) for d in (left, backs, all_leaves))
    threshold = a[-1] + b[-1]
    within = [(scores((103, *q))[-1] + scores((*[right[i] for i in q[::-1]], 116))[-1]) for q in it.permutations(right)]
    f = Counter(scores(q)[-1] for q in it.permutations(left))
    g = Counter(scores((*q, 116))[-1] for q in it.permutations(backs[:-1]))
    full = c[-1] - threshold
    assert full == sum((y > x) - (y < x) for x in v[:12] for y in v[12:] if x is not None and y is not None)
    return {'pairs_n_asc_desc_tied_score': c, 'within': threshold, 'cross_block': full,
            'paired_upper_including_ties': [sum(s >= threshold for s in within), len(within)],
            'independent_upper_including_ties': [sum(f[i] * g[j] for i in f for j in g if i+j >= threshold), sum(f.values()) * sum(g.values())]}


def perm_sets(v):
    x = sorted(i for i in v if i is not None)
    fill = lambda a: dict(zip([i for i, n in enumerate(v) if n is not None], a, strict=True))
    return {k: order([d.get(i) for i in range(len(v))]) for k, d in
            [('observed', dict(enumerate(v))), ('sorted_positive', fill(x)), ('reversed_negative', fill(x[::-1]))]}


def edge_table(f, reverse=False):
    e = set()
    for line in f.read_text().splitlines():
        n, labels = line.split('\t')
        for q in labels.split(','):
            if q == '-':
                continue
            m = int(n), int(q)
            e.add(m[::-1] if reverse else m)
    return e


def edges_check(o, ids):
    heads = edge_table(o / 'vs.tsv', True)
    backs = edge_table(o / 'sv.tsv')
    a = {(n, p) for n, p in heads if n in ids}
    b = {(n, p) for n, p in backs if n in ids}
    cs = []
    for k in range(1, len(ids)):
        rotate = dict(zip(ids, ids[k:] + ids[:k], strict=True))
        cs.append(len(a & {(rotate[i], p) for i, p in b}))
    return {'eligible_rows': len(ids), 'edges_predicted': len(a), 'edges_printed_reverse': len(b), 'edges_agree': len(a & b),
            'exact_rows': sum({p for i, p in a if i == n} == {p for i, p in b if i == n} for n in ids),
            'nonzero_rotations': len(cs), 'rotations_max': max(cs),
            'only_forward': sorted(a-b), 'only_reverse': sorted(b-a)}


def main(o, m):
    assert digest(o / 'SHA256SUMS') == MANIFEST_SHA
    lock = {a: checks(o, a) for a in ['SHA256SUMS', 'LOCK', 'BIBLIOLOCK', 'CONTROLLOCK', 'EXTRA']}
    for n, sha in OWN_INPUT.items():
        assert digest(m/n) == sha
    v7 = (m / 'm30paper7.md').read_text().splitlines()
    with ZipFile(m / 'm30supp6.zip') as z:
        v6 = z.read('supplementary/RECIPE_FULL_BM_PARALLEL.md').decode().splitlines()
    with ZipFile(m / 'm30kb4.zip') as z:
        v4 = z.read('supplementary/RECIPE_AH_MAPPING.md').decode().splitlines()
    with ZipFile(m / 'm30kb2.zip') as z:
        ocr = z.read('references/medical_corpus/bhesajja_manjusa_reocr.txt').decode().split('\n')
    assert normalized(ocr[22736]) == 'varayogasaraya'
    assert 'fortyeightcikitsasorchapters' in normalized(ocr[22749])
    assert ''.join(re.findall(r'[0-9]', ocr[22793])) == '6612108'
    phys = {i: ('\n'.join(ocr[:i]).count('\f') + 1) for i in (64, 21814, 22737, 22745, 22794, 22820, 22873)}
    assert phys == {64: 3, 21814: 235, 22737: 243, 22745: 243, 22794: 243, 22820: 244, 22873: 244}
    b7, b6, b4 = table(v7,859,882), table(v6,1121,1145), table(v4,100,124)
    assert list(b7) == list(b6) == list(b4)
    chapters = {k: (ch(b6[k][2]), ch(b7[k][3], 'BM Ch.')) for k in b7}
    changes = {k: [b6[k][0], b7[k][0], *b] for k,b in chapters.items() if b[0] != b[1]}
    assert len(changes) == 7
    anchors = v6[1314].partition(' with: ')[2].partition('. ')[0].split(', ')
    assert len(anchors) == 12 and ', '.join(anchors) in v4[245]
    titles = {'V7': summary(find_headings(b7, anchors)), 'V4': summary(find_headings(b4, anchors))}
    assert titles['V7']['literal_primary'] == [4,4,4] and titles['V7']['three_explicit_equivalences'] == [7,7,7]
    assert titles['V4']['literal_primary'] == [5,4,4] and titles['V4']['three_explicit_equivalences'] == [8,7,7]
    vals = [v[1] for v in chapters.values()]
    a = [v[0] if len(v) == 1 else None for v in vals]
    schedules = {'strict': perm_sets(a)}
    for t in it.product(*[s or (None,) for s in vals]):
        k = '/'.join(str(n) for n, s in zip(t, vals) if len(s) > 1)
        schedules[k] = perm_sets(t)
    primary = schedules['strict']['observed']
    assert primary['pairs_n_asc_desc_tied_score'] == [17,69,64,3,5]
    assert primary['paired_upper_including_ties'] == [42,120]
    assert primary['independent_upper_including_ties'] == [21492,86400]
    assert {tuple(s['observed']['paired_upper_including_ties']) for k,s in schedules.items() if k != 'strict'} == {(43,120)}
    aa = a[:]; aa[list(b7).index('f115v')] = 56
    assert order(aa) == primary   # Annotation of a narrow sensitivity, not a repair of V7.
    cx = {k: edges_check(o,d) for k,d in [('locked_31', list(range(2,19)) + list(range(25,39))), ('all_40_secondary', list(range(1,41)))]}
    assert [cx['locked_31'][j] for j in ('edges_predicted','edges_printed_reverse','edges_agree','rotations_max')] == [32,29,28,1]
    v_to_s = defaultdict(list)
    for v_id, s_id in edge_table(o / 'vs.tsv'):
        v_to_s[v_id].append(s_id)
    s_order = pairs(q[0] for v_id, q in sorted(v_to_s.items()) if len(q) == 1)
    assert s_order == [35,338,254,3,84]
    retained = json.loads((o/'openers.json').read_text())
    by = retained['scores']
    assert retained['raw_db_sha'] != retained['manifest_db_sha'] and retained['collisions'] == {'pedala':['f103r','f108v']}
    assert {t: by[t]['opener_match'] for t in ('v17_assisted','v17_direct')} == {'v17_assisted':23, 'v17_direct':22}
    return {'manifest': MANIFEST_SHA, 'integrity_line_counts': lock, 'OCR_LF_to_1based_PDF_page_candidates': phys,
            'v6_to_v7_chapter_set_changes': changes, 'titles_counts_types_faces_injection': titles,
            'folded_orders': schedules, 'f115v_55_to_56_rank_sensitivity_unchanged': True, 'known_catalogue_links_not_MS408': cx, 'catalogue_single_links_n_asc_desc_tied_score': s_order,
            'opener_mechanical_source_replay': {'assisted':23,'no_lexicon':22,'DB_bytes_equal_to_manifest':False,'homograph_faces':retained['collisions']}}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('original', type=Path)
    cli.add_argument('source_dir', type=Path)
    cfg = cli.parse_args()
    print(json.dumps(main(cfg.original, cfg.source_dir), sort_keys=True, ensure_ascii=False, indent=2))
