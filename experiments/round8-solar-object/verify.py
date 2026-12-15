#!/usr/bin/env python3
"""Exact-token test of fixed co-referential solar writing roles, no crib search."""
import argparse
import collections
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
TOP = ['f68r1.5','f68r1.6','f68r1.7']
LOWER, MOON = 'f68r2.31','f68r2.6'
STARS = [f'f68r2.{i}' for i in range(7,31)]
EXPECT = dict(zip(TOP + [LOWER,MOON] + STARS, ['@Pb','+Pb','+Pb','@Cc','@Cc']+['@Ls']*24))
ENTRY = re.compile(r'^<(f68r[12]\.[0-9]+),([^>]+)>\s*(.*?)\s*$')
STRICT = re.compile(r'[a-z]+')

def locus(text):
    got = {}
    for l in text.splitlines():
        m = ENTRY.match(l)
        if not m or m[1] not in EXPECT:
            continue
        k, role, entry = m.groups()
        if k in got or role != EXPECT[k]:
            raise ValueError((k, role, 'Duplicate or wrong locus type'))
        assert role == EXPECT[k]
        # IVTFF layout/comment markup only, not alternate readings in square
        # brackets, Latin/rare character encodings beginning @, or unknown ?/*.
        entry = re.sub(r'(?<=[a-z])<![^>]*>(?=[a-z])', '~', entry)
        entry = re.sub(r'<[%$]>|<![^>]*>', '', entry)
        got[k] = entry
    if got.keys() != EXPECT.keys():
        raise ValueError(('Missing/extra locus',list(EXPECT.keys()-got.keys()),list(got.keys()-EXPECT.keys())))
    return got

def tokens(entry, comma_sensitivity=False):
    # Split only at certain top-level spaces; an entire [reading:alternate]
    # is still a single uncertain chunk even if dots or commas occur inside.
    sep = set('. ' + (',' if comma_sensitivity else ''))
    chunks = ['']
    depth = 0
    for char in entry:
        if char in sep and not depth:
            chunks.append('')
        else:
            chunks[-1] += char
        if char == '[':
            depth += 1
        elif char == ']':
            depth -= 1
        assert depth >= 0
    assert depth == 0
    chunks = [c for c in chunks if c]
    return [c for c in chunks if STRICT.fullmatch(c)], sum(not STRICT.fullmatch(c) for c in chunks)

def compare(got, read_commas):
    entries = {k:tokens(v,read_commas) for k,v in got.items()}
    top = [w for k in TOP for w in entries[k][0]]
    annulus, moon = entries[LOWER][0], entries[MOON][0]
    starlabs = [entries[k][0] for k in STARS]
    h = len(annulus)
    size = len(STARS)
    stars = []
    if 0 < h <= size:
        repeated = starlabs+starlabs
        stars = [
            sorted(set(top).intersection(w for group in repeated[i:i+h] for w in group))
            for i in range(size)
        ]
    hits = sorted(set(top)&set(annulus))
    return {
        'inside_face':top,'opposite_sun_annulus':annulus,'wrong_crescent_annulus':moon,
        'strict_sizes':{'face':len(top),'sun':h,'crescent':len(moon)},
        'excluded_chunks':{'face':sum(entries[k][1] for k in TOP),'sun':entries[LOWER][1],
                           'crescent':entries[MOON][1],
                           'stars':sum(entries[k][1] for k in STARS)},
        'star_slots_available':sum(bool(s) for s in starlabs),
        'star_slots_multiple':sum(len(s)>1 for s in starlabs),
        'face_vs_sun_shared':hits, 'face_vs_crescent_shared':sorted(set(top)&set(moon)),
        'star_windows':{
             'starts_in_fixed_locus_order':size if stars else 0,
             'size_in_slots':h,
             'overlap_count_histogram':dict(sorted(collections.Counter(map(len,stars)).items())),
             'windows_at_least_as_high_as_sun':sum(len(w)>=len(hits) for w in stars),
             'shared_words_any_window':sorted({w for window in stars for w in window}),
             'span_nonempty_slots_min_max':(min(sum(bool(s) for s in (starlabs+starlabs)[i:i+h]) for i in range(size)), max(sum(bool(s) for s in (starlabs+starlabs)[i:i+h]) for i in range(size))) if stars else None
        }
    }

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--zl',type=pathlib.Path,default=HERE.parent/'ZL3b-n.txt')
    p.add_argument('--it',type=pathlib.Path,default=HERE.parent/'calendar/IT2a-n.txt')
    p.add_argument('--out',type=pathlib.Path,default=HERE/'result.json')
    args = p.parse_args()
    result = {
        'comparison':'f68r1 solar group to f68r2 own solar ring, same original sheet',
        'letter_hand':'Both classified as Davis Hand 4 by the cited catalogue; same original authorship is not demonstrated',
        'independent_quire_observation':'Q14 upper-left Sun: no eligible visible native writing inside it or an immediately bound ring',
        'literal_cross_quire_prediction_tested':False,
        'external_source_passes':'W.73 f3r posed discs 6/6, f5r authority 2/2 between harmony and orbit diagrams, f5v distinct heldout 1/1 left axis; no VMS textual relation presumed',
        'editions':{}
    }
    for name, path in [('ZL',args.zl),('IT',args.it)]:
        data = locus(path.read_text(encoding='utf-8-sig',errors='strict'))
        result['editions'][name] = {
            'certain_space_only':compare(data,False),'commas_permissive_sensitivity':compare(data,True)}
    pth = args.out
    pth.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    for k,d in result['editions'].items():
        for kind,p in d.items():
            print(k, kind, p['strict_sizes'], p['face_vs_sun_shared'], p['face_vs_crescent_shared'], p['star_windows']['overlap_count_histogram'])

if __name__=='__main__':
    main()
