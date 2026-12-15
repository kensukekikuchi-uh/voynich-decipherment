#!/usr/bin/env python3
"""Exact first-line compatibility and conditional held-out transfer; not the TACL solver."""
from collections import Counter, defaultdict
from functools import lru_cache
from html import unescape
from itertools import combinations, permutations, product
import hashlib, json, math, random, re, statistics, sys, unicodedata
from pathlib import Path

SRC = {
    "paper": "1f172d0af13cd1b2be3b261201d9a6ab03342f7c8fb4829d168c7d50e87818a6",
    "CD": "edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5",
    "witness": "d2f5337123bc2f9f303dad98838f4923b1689213d75ca007951e56d13f258519",
    "annotation": "7f3a744bc38d2a774cde5217988f73e082ebf7704be6b2e4ec1613607bc928f4",
}
CIPHER = "VAS92 9FAE AR APAM ZOE ZOR9 QOR92 9 FOR ZOE89".split()
FONT_LITERAL = "המצות ועשה לה הכהן איש אליו לביחו ו עלי אנשיו".split()
# Zandbergen's independently published cross-line arrangement and differing tav.
PRIOR = [x if i!=6 else "לביתו" for i,x in enumerate(FONT_LITERAL)]
WORDS = "הצר איכר אור אויר אש".split()
FINAL = str.maketrans('ךםןףץ','כמנפצ')
BASE = ''.join(chr(i) for i in range(0x5D0,0x5EB)).translate(FINAL)
BASE = ''.join(sorted(set(BASE)))
assert len(BASE)==22
ORDER = {a:k for k,a in enumerate(BASE)}
HEBREW_RE=re.compile(r"[\u05d0-\u05ea]+")
ASSESS = {"f26r":"B Herbal", "f107v":"B Recipes (preplanned)",
          "f75r":"B biological (availability addendum)", "f6r":"A herbal"}

def check(path: str,key: str) -> bytes:
    z=Path(path).read_bytes()
    h=hashlib.sha256(z).hexdigest()
    if h!=SRC[key]:
        raise ValueError(f"{key} digest {h} != {SRC[key]}")
    return z

def equality(assign,c,p):
    return all(x in assign for x in c) and Counter(assign[x] for x in c)==Counter(p)

def exact_solutions(pairs):
    groups=[]
    for c,p in pairs:
        ca,pa=Counter(c),Counter(p)
        if sorted(ca.values())!=sorted(pa.values()): return []
        weights=set(ca.values())
        per_weight=[(sorted(x for x,n in ca.items() if n==v),
                     sorted(x for x,n in pa.items() if n==v))
                    for v in sorted(weights)]
        groups.append((len(ca), math.prod(math.factorial(len(cc)) for cc,pp in per_weight),per_weight))
    # Static order independent of which completion is preferred.
    groups.sort(key=lambda a:(a[1],a[0],a[2]))
    found=set()
    def dfs(j, m):
        if j==len(groups):
            found.add(tuple(sorted(m.items())))
            return
        used=set(m.values())
        opts=[]
        for cc,pp in groups[j][2]:
            known={m[x] for x in cc if x in m}
            if not known<=set(pp) or len(used.intersection(pp))>len(known):
                return
            remx=[x for x in cc if x not in m]
            remy=[y for y in pp if y not in known]
            assert len(remx)==len(remy)
            opts.append([(list(zip(remx,w))) for w in permutations(remy)])
        for combo in product(*opts):
            nx=dict(m)
            for items in combo: nx.update(items)
            dfs(j+1,nx)
    dfs(0,{})
    return [dict(x) for x in sorted(found)]
    
def omission(pairs):
    for no in range(3):
        ks=[]
        for removed in combinations(range(len(pairs)),no):
            hits=exact_solutions([x for i,x in enumerate(pairs) if i not in removed])
            if hits:
                ks.append({"dropped_1based":[j+1 for j in removed],
                           "num_maps":len(hits),"known_domains":[sorted(x) for x in hits[:1]]})
        if ks: return {"minimum_removals":no,"cases":ks}
    return {"minimum_removals":None,"within_cap":False}

def font_checks(data):
    import fitz
    pdf=fitz.open(stream=data,filetype="pdf")
    p=pdf[9]
    enc=pdf.xref_object(113)
    stm=pdf.xref_stream(101)
    assert b'(wxybl)' in stm and b'(twvmh)' in stm and b'(Nhkh)' in stm
    assert '118 /tsadi /vav /het /yod' in enc
    assert '116 /tav' in enc and '78 /nunfinal' in enc
    assert all(x in p.get_text() for x in ('VAS92','המ'+'צות','לביחו'))
    return {"pdf_page":10,"printed_page":84,"font":"F72 / CJHebLSm",
            "content_object":101,"encoding_object":113,
            "disputed_word_bytes":"wxybl","variant_byte_120_glyph":"het",
            "first_word_bytes":"twvmh","distinct_byte_116_glyph":"tav",
            "final_nun_byte_78_glyph":"nunfinal"}

HEAD=re.compile(r"^<(f\d+[rv]\d*)>\s*<!\s*(.*)>$")
ROW=re.compile(r"^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.+)$")
def fields(inp):
    headers,rows={},defaultdict(dict)
    for l in inp.splitlines():
        if n:=HEAD.fullmatch(l):
            headers[n[1]]={k:v for k,v in re.findall(r"\$(\w)=(\w)",n[2])}
        if m:=ROW.fullmatch(l):
            f,num,b=m.groups()
            assert int(num) not in rows[f]
            rows[f][int(num)]=b
    return headers,rows

def passage(rows,mode='hold'):
    out=[]
    for i,raw in sorted(rows.items()):
        # Distinguish a drawing intrusion from layout annotations.
        raw=raw.replace('<->','.' if mode=='split-drawing' else '?')
        raw=re.sub(r"<[^>]*>","",raw).strip().replace("!","")
        raw=re.sub(r"\[[^\]]*\]","?",raw)
        if mode=='split-comma': raw=raw.replace(',', '.')
        elif mode=='join-comma': raw=raw.replace(',', '')
        for j,w in enumerate(raw.split("."),1):
            if w:
                out.append((i,j,w,re.fullmatch(r'[A-Z0-9]+',w) is not None))
    return out

def alphabet(s):
    return ''.join(sorted(s,key=ORDER.__getitem__))

def witness(data):
    o=json.loads(data)
    lines=o['he']
    assert len(lines)==23 and all(isinstance(x,str) for x in lines)
    words=[]
    for src in lines:
        x=unescape(re.sub(r"<[^>]*>",' ',src))
        # Non-Hebrew combining diacritics are irrelevant to the alphabet.
        x=''.join(k for k in unicodedata.normalize('NFKD',x) if not unicodedata.combining(k))
        words.extend(w.translate(FINAL) for w in HEBREW_RE.findall(x))
    d=defaultdict(set)
    for w in words: d[alphabet(w)].add(w)
    return {"ref":o['ref'],"version":o['heVersionTitle'],"versionSource":o['heVersionSource'],
            "license":o['heLicense'],"sections":len(lines)},words,dict(d)

def signature_options(a,maps_normalized):
    assert maps_normalized
    return set(alphabet(''.join(m[x] for x in a)) for m in maps_normalized)

def score(positions,maps,historical):
    common=set.intersection(*(set(k) for k in maps))
    maps=[{k:v.translate(FINAL) for k,v in m.items()} for m in maps]
    tally={"slots":len(positions),"syntactically_unscored":0,"mapping_unscored":0,
           "fully_mapped_profiles":0,"unambiguous_profiles":0,
           "chapter_any":0,"chapter_all":0,"chapter_unique_surface_for_all_maps":0,
           "hits_any":{k:[] for k in WORDS},"hits_all":{k:[] for k in WORDS}}
    target={w:alphabet(w.translate(FINAL)) for w in WORDS}
    absent=set()
    mapped_lengths=Counter()
    for i,j,w,good in positions:
        if not good:
            tally['syntactically_unscored']+=1;continue
        if not set(w)<=common:
            tally['mapping_unscored']+=1
            absent|=set(w)-common
            continue
        tally['fully_mapped_profiles']+=1
        mapped_lengths[len(w)]+=1
        opts=signature_options(w,maps)
        tally['unambiguous_profiles']+=len(opts)==1
        hist=[historical.get(a,set()) for a in opts]
        tally['chapter_any']+=any(hist)
        tally['chapter_all']+=all(hist)
        tally['chapter_unique_surface_for_all_maps']+=bool(all(hist) and len(set.union(*hist))==1)
        for term,key in target.items():
            if key in opts:tally['hits_any'][term].append([i,j,w])
            if opts=={key}:tally['hits_all'][term].append([i,j,w])
    tally['unmapped_symbols']=sorted(absent)
    tally['fully_mapped_profile_length_counts']=dict(sorted(mapped_lengths.items()))
    return tally

def null(positions,maps,historical):
    # Fixed cipher support AND fixed Hebrew support, hence no extra target's
    # unavailable consonant appears only in the control and inflates it.
    support=set.intersection(*(set(k) for k in maps))
    mk=[{k:v.translate(FINAL) for k,v in m.items()} for m in maps]
    usable=Counter(t for i,j,t,good in positions if good and set(t)<=support)
    counter=defaultdict(int)
    for token,f in usable.items():
        so=tuple(sorted(signature_options(token,mk)))
        counter[so]+=f
    out_support=sorted(set.union(*(set(m.values()) for m in mk)))
    observed_targets={alphabet(w) for w in WORDS if set(w)<=set(out_support)}
    def totals(translation):
        a=b=0
        for profiles,n in counter.items():
            nxt=[alphabet(w.translate(translation)) for w in profiles]
            a+=n*(any(w in historical for w in nxt))
            b+=n*(any(w in observed_targets for w in nxt))
        return a,b
    rc=random.Random(4861137)
    draws=[]
    for _ in range(8192):
        pool=list(out_support)
        rc.shuffle(pool)
        draws.append(totals(str.maketrans(''.join(out_support),''.join(pool))))
    native=totals({})
    def describe(k):
        o=native[k]; v=sorted(t[k] for t in draws)
        return {"observed":o,"min":v[0],"median":statistics.median(v),"max":v[-1],
                "mean":round(statistics.mean(v),5),"at_least_observed":sum(t>=o for t in v)}
    return {"masked_slots_eligible":sum(usable.values()),"supported_alphabet":''.join(out_support),
            "draws":len(draws),"chapter_any_null":describe(0),"author_words_any_null":describe(1)}

def synthetic(topic_words):
    secret=dict(zip(BASE,'RXWJIGLH4Q53PM6ONKECFY'))
    assert len(secret)==22
    enc=lambda w: ''.join(secret[a] for a in w[::-1])
    dec={v:k for k,v in secret.items()}
    pairs=[(enc(w),w) for w in topic_words[:72]]
    assert len(pairs)==72 and all(equality(dec,*p) for p in pairs)
    ks=exact_solutions(pairs[:36])
    assert ks and all(equality(m,*q) for q in pairs[:36] for m in ks)
    eligible=[p for p in pairs[36:] if set(p[0])<=set.intersection(*(set(m) for m in ks))]
    assert all(any(equality(m,*q) for m in ks) for q in eligible)
    x=next(iter(secret.values()))
    assert exact_solutions([(x,'א'),(x,'א')]) and not exact_solutions([(x,'א'),(x,'ב')])
    return {"source":'first 72 historical witness tokens',
            "whole_known_true_key_recovered_bags":72,
            "first36_solutions":len(ks),"held_36_eligible":len(eligible),
            "held_36_any_exact":sum(any(equality(m,*q) for m in ks) for q in eligible),
            "held_36_all_exact":sum(all(equality(m,*q) for m in ks) for q in eligible),
            "forced_single_character_inconsistency_rejected":True}

def main(paths):
    pdf,cd,j,prior=[check(s,k) for s,k in zip(paths,('paper','CD','witness','annotation'))]
    hist_info,source_words,bag=witness(j)
    head,rows=fields(cd.decode('ascii'))
    assert passage(rows['f1r'])[:10]==[(1,i+1,x,True) for i,x in enumerate(CIPHER)]
    raw=list(zip(CIPHER,FONT_LITERAL))
    prior_pairs=list(zip(CIPHER,PRIOR))
    visual_order=FONT_LITERAL[1:]+FONT_LITERAL[:1]
    keys=exact_solutions(prior_pairs)
    # Multiset overlap rejects the literal pair even for a deterministic
    # many-to-one map, so long as occurrences cannot be inserted or deleted.
    asserted_single_witness_collision = tuple(
        tuple((Counter(a[0]) & Counter(a[6])).elements())
        for a in (CIPHER, FONT_LITERAL)
    )
    assert len(asserted_single_witness_collision[0])==2 and len(asserted_single_witness_collision[1])==1
    assert not exact_solutions(raw) and len(keys)==4
    same={x:keys[0][x] for x in keys[0] if len({m[x] for m in keys})==1}
    out={"primary_font":font_checks(pdf),
        "across_line_pair_lengths":[[len(c),len(a)] for c,a in raw],
        "types_in_cipher":len(set(''.join(CIPHER))),
        "exact_print_across_line_count":0,
        "visual_top_row_then_wrap_unequal_lengths":[i+1 for i,(c,p) in enumerate(zip(CIPHER,visual_order)) if len(c)!=len(p)],
        "literal_pair_first_seventh_shared_symbol_witness":[sorted(x) for x in asserted_single_witness_collision],
        "one_or_two_omission_sensitivity":omission(raw),
        "prior_tav_edit_exact_keys":keys,"prior_tav_edit_forced_chars":same,
        "prior_exact_keys_if_finals_merged_before_injective_fit":len(exact_solutions([(x,t.translate(FINAL)) for x,t in prior_pairs])),
        "calibration_first_line_class":head['f1r'],
        "transfer_status":{}}
    pooled=[]
    for f,label in ASSESS.items():
        if f not in rows:
            out['transfer_status'][f]={"scope":label,"present":False}
            continue
        a=passage(rows[f])
        out['transfer_status'][f]={"scope":label,"metadata":head[f],"present":True,
          "first72":score(a[:72],keys,bag),"whole_P0":score(a,keys,bag),
          "first72_sensitivity":{
              mode:score(passage(rows[f],mode)[:72],keys,bag)
              for mode in ('split-comma','join-comma','split-drawing')}}
        pooled+=a[:72]
    ns=null(pooled,keys,bag)
    out['witness_source']={**hist_info,"tokens":len(source_words),"types":len(set(source_words)),
         "unique_alphagram_profiles":len(bag),"collision_profiles":sum(len(t)>1 for t in bag.values()),
         "registered_forms_in_witness":{x:source_words.count(x) for x in WORDS}}
    sp=set(ns['supported_alphabet'])
    out['author_terms_letters_missing_from_projected_key']={x:sorted(set(x)-sp) for x in WORDS}
    out['conditional_lexical_null_on_pooled_first_72s']=ns
    out['synthetic_control']=synthetic(source_words)
    return out

if __name__=='__main__':
    if len(sys.argv)!=5:sys.exit('python verify.py paper.pdf CD2a-n.txt witness.json prior-align.jpg')
    print(json.dumps(main(sys.argv[1:]),ensure_ascii=False,indent=2))
