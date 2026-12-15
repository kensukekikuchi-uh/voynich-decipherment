#!/usr/bin/env python3
"""Nonauthor check. Read frozen reports and exact sources; write nothing."""
from collections import defaultdict
from functools import cache
from fractions import Fraction
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import unicodedata

LUNAR_SHA = 'f610ac5846660e2556b9c23bca76de54427fa63a80ba519257fb8b01230f8f4e'
SINHALA_SHA = '60a06a3e3f8c5a978fcb1ce853e554c8cb4f5939251324cb332c5c17d122430f'
MOON = ('f68r1.37', 'f68r2.6', 'f68r3.22')
SLOTS = tuple(f'f67r2.{i}' for i in range(52, 64))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def lock(folder, target):
    assert sha(folder/'SHA256SUMS') == target
    members = (folder/'SHA256SUMS').read_text().splitlines()
    for line in members:
        h, f = line.split(None, 1)
        assert sha(folder/f) == h, f
    return len(members)

def lunar(folder, root, image_dir):
    data = {}
    if image_dir:
        from PIL import Image
        d = Path(image_dir)
        total = 0
        for ix, row in enumerate((folder/'images.tsv').read_text().splitlines()):
            if ix == 0: continue
            alias, folio, h, w, a, _ = row.split('\t')
            p = d/(alias+'.jpg')
            assert sha(p) == h and Image.open(p).size == (int(w), int(a)), alias
            total += 1
        data['physical_image_sha_and_size_checked'] = total
    previous = json.loads((folder/'result.json').read_text())
    for key, fn, h in (
        ('ZL', 'ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
        ('IT','IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')):
        p = root/fn
        assert sha(p) == h
        rows = {s.split(',', 1)[0][1:]: s[s.index('>')+1:].strip() for s in p.read_text(encoding='latin1').splitlines() if s.startswith('<f') and ',' in s and '>' in s}
        data[key] = {}

        def words(s, mode):
            s = re.sub(r'\[[^]]*\]|@\d+;', '?', re.sub('<[^>]*>', '', s.replace('<->', '.')))
            kept = []; unknown = 0
            for unit in s.split('.'):
                parts = [x.strip() for x in unit.split(',') if x.strip()]
                if mode=='strict' and ',' in unit: unknown += len(parts); continue
                if mode=='join': parts = [''.join(parts)] if parts else []
                for part in parts:
                    if part.isascii() and part.isalpha() and part.islower(): kept.append(part)
                    else: unknown += 1
            return kept, unknown

        for mode in ('strict','split','join'):
            m = {loc:words(rows[loc],mode) for loc in MOON+SLOTS}
            pairs = [[i,j,sorted({x for x in m[i][0] if len(x)>=4} & set(m[j][0]))] for a,i in enumerate(MOON) for j in MOON[a+1:]]
            assert not set(m[MOON[0]][0]) & set(m[MOON[1]][0])
            assert all(not l[-1] for l in pairs)
            repeated = defaultdict(set)
            turbid = set()
            for loc in SLOTS:
                seq, unknown = m[loc]
                if unknown or not seq: turbid.add(loc)
                for s in seq:
                    if len(s)>=4: repeated[s].add(loc)
            max_known = max((len(s) for s in repeated.values()), default=0)
            max_any = max((len(s|turbid) for s in list(repeated.values())+[set()]))
            counts = {s:[len(m[s][0]), m[s][1]] for s in MOON}
            ck = previous[key][mode]
            k = ck['small_faces_upper_bound']
            assert ck['moon_counts_tokens_masked'] == counts
            assert sorted(turbid) == k['loci_uncertain']
            assert (max_known,max_any)==(k['max_observed_single_word_slots_min4'],k['max_even_if_every_uncertain_slot_conceals_same_word'])
            data[key][mode]={'range_counts':counts,'all_pair_literal_min4_empty':True,
                             'captions':12,'maximum_visible':max_known,'upper_on_list_only':max_any,
                             'unknown_loci':sorted(turbid)}
    return data

def asci(w):
    return ''.join(c for c in unicodedata.normalize('NFKD', w.casefold()) if 'a' <= c <= 'z').replace('w', 'v')

@cache
def edits(a,b):
    if not a or not b:
        return len(a)+len(b)
    if a[0] == b[0]:
        return edits(a[1:],b[1:])
    return 1+min(edits(a[1:],b),edits(a,b[1:]),edits(a[1:],b[1:]))

def rank(m,input_ids,index_set):
    scores = [r[i-1] for r,i in zip(m,input_ids)]
    rotations = [sum(r[(d*(i-1)+shift)%27] for r,i in zip(m,input_ids)) for d in (1,-1) for shift in range(27)]
    identity = sum(scores)
    result = {'cost_sum':identity,'n_exact':scores.count(0),
            'n_unique_best':sum(x==min(r) and r.count(x)==1 for r,x in zip(m,scores)),
            'rotation_better':sum(v<identity for v in rotations),'rotation_tied':rotations.count(identity)}
    if not index_set: return result
    def branch_count(k, limit):
        # Completely independent check of the frozen forward-distribution DP.
        # For any remaining column set, suffix assignment bounds are exact. A whole
        # branch can be rejected or accepted (by factorial) without enumerating it.
        n=len(k)
        rows = sorted(k,key=lambda r:(max(r)-min(r),-r.count(min(r))),reverse=True)

        def choices(mask):
            while mask:
                low=mask & -mask; yield low, low.bit_length()-1; mask ^= low

        @cache
        def bounds(mask):
            if mask == 0: return (0,0)
            i=n-mask.bit_count()
            a=[]; b=[]
            for bit,j in choices(mask):
                u,v=bounds(mask^bit)
                a.append(rows[i][j]+u); b.append(rows[i][j]+v)
            return min(a),max(b)

        @cache
        def go(mask,budget):
            lo,hi=bounds(mask)
            if budget<lo: return 0
            if budget>=hi: return math.factorial(mask.bit_count())
            i=n-mask.bit_count()
            return sum(go(mask^bit,budget-rows[i][j]) for bit,j in choices(mask))
        mask=(1<<n)-1
        return go(mask,limit-1),go(mask,limit)
    reduced = [[r[j-1] for j in input_ids] for r in m]
    lower,total = branch_count(reduced,identity)
    result.update({'assignments_better':lower,'assignments_tied':total-lower,
                   'assignments_at_least_as_close':total,'assignments_total':math.factorial(len(reduced))})
    return result

def sin(folder, src, manual):
    files={}
    for row in (folder/'sources.txt').read_text().splitlines():
        _,n,h,_ = row.split()
        assert sha(src/n) == h, n
        files[n]=h
    tr=json.loads(manual.read_text())
    tr={name:dict(enumerate((asci(s) for s in vals),1)) for name,vals in tr.items()}
    # Consecutive pipe table travels by source order, not by a numeric folio assertion.
    lines = [l for l in (src/'m30paper7.md').read_text().splitlines()[721:734] if l.startswith('| `')]
    target={}
    pali={}
    confirmed=[]
    for l in lines:
        a,b,i,cf,*_ = l.strip('|').split('|')
        i=int(i)
        assert i not in target
        target[i]=asci(a)
        pali[i]=asci(b.split('(')[0])
        if cf.strip()=='**CONFIRMED**': confirmed.append(i)
    ids=tuple(target)
    assert len(ids)==13 and len(confirmed)==5
    data={'V7':target,'Pali':pali,**tr}
    altcfg=json.loads((folder/'control.json').read_text())
    data['Alternative']={i:altcfg['selection'][str(i)]['chosen'] for i in ids}
    dist0=json.loads((folder/'distance.json').read_text())
    dist1=json.loads((folder/'control_dist.json').read_text())
    official={**json.loads((folder/'stats.json').read_text()), **altcfg['scores']}
    published={**dist0['dist'],**dist1['dist']}

    def matrix(ar,br,mode,subset=ids):
        def cost(a,b):
            if mode=='DROP_ALL_H_NOT_PHONOLOGY':
                a,b=a.replace('h',''),b.replace('h','')
            raw=edits(a,b)
            return raw if mode=='ABSOLUTE_LEV' else round(Fraction(1000*raw,max(len(a),len(b))))
        return [[cost(data[ar][i],data[br][j]) for j in range(1,28)] for i in subset]
    verification={}
    for f in (dist0,dist1):
        for k,h in f['hashes'].items():
            got=hashlib.sha256(' '.join(data[k].values()).encode()).hexdigest()
            assert got==h,k
            verification[k]=h
    v={}
    for label, frozen in published.items():
        a,b=label.split(' to ')
        m=matrix(a,b,'BASE')
        assert m==frozen
        res=rank(m,ids,True)
        ck=official[label]
        assert [res[k] for k in ['cost_sum','n_exact','n_unique_best','rotation_better','rotation_tied']]==[ck[k] for k in ['sum_cost','n_exact','n_unique_best','n_circle_better','n_circle_tied']]
        assert res['assignments_at_least_as_close']==ck['assignment']['at_least_as_close']
        assert res['assignments_tied']==ck['assignment']['tied']
        assert res['assignments_better']==ck['assignment']['better']
        assert res['assignments_total']==ck['assignment']['total']
        v[label]=res
    extra={}
    for mode in ('BASE','ABSOLUTE_LEV','DROP_ALL_H_NOT_PHONOLOGY'):
        for subset, used in [('all_13',ids),('published_confirmed_only',tuple(confirmed))]:
            for a in ('V7','Alternative','Pali'):
                for b in ('Bell','Sh'):
                    extra[f'{mode}|{subset}|{a}->{b}']=rank(matrix(a,b,mode,used),used,False)
    return {'n_external_input_hashes':len(files),'normalized_source_hashes':verification,
            'verified_frozen_matrix_count':len(v),'confirmed_ids_in_original_paper':confirmed,
            'observed_scope_only':{'available_passage_positions':altcfg['slots'],'eligible_decoded_types':altcfg['types'],
                          'key_rederived_positions_reported_and_replayed':sum(x['n_key_equal'] for x in altcfg['selection'].values())},
            'recalculated':v,'post_hoc_checks_no_reselection':extra}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('research',type=Path)
    parser.add_argument('exact_public_input_dir',type=Path)
    parser.add_argument('four_transcribed_lists_json',type=Path)
    parser.add_argument('--lunar-images',type=Path)
    args=parser.parse_args()
    lr=args.research/'round33-lunar-attachment'
    sr=args.research/'round33-sinhala'
    out={'pinned_frozen_member_count':{'lunar':lock(lr,LUNAR_SHA),'sinhala':lock(sr,SINHALA_SHA)},
         'lunar':lunar(lr,args.exact_public_input_dir,args.lunar_images),
         'sinhala':sin(sr,args.exact_public_input_dir,args.four_transcribed_lists_json)}
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))

if __name__=='__main__': main()
