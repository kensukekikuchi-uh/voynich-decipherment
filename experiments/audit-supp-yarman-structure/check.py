"""Independent R56 verification: Poppler, XPath, per-L anchored literal matching; no author's code."""
import csv
from collections import Counter
import hashlib
import itertools as it
import json
from pathlib import Path
import re
from string import ascii_lowercase as low, ascii_uppercase as up
import subprocess
import sys
import unicodedata as ud
import zipfile
from lxml import etree

data, frozen = (Path(s) for s in sys.argv[1:3])
manifest = json.loads((frozen / "sources.json").read_text())
hash_bytes = lambda x: hashlib.sha256(x).hexdigest()
for name, d in manifest["inputs"].items():
    assert hash_bytes((data / name).read_bytes()) == d["sha256"], name
archive = zipfile.ZipFile(data / "m56y.zip")
members = {Path(n).name: archive.read(n) for n in archive.namelist() if not n.endswith("/")}
for n, digest in manifest["members"].items():
    assert hash_bytes(members[n]) == digest, n
normalize = lambda s: ud.normalize("NFKC", s)
strip = str.maketrans(low, up, "., \t\n\r")
fix = lambda s: normalize(s).translate(strip)
special = {"e": ("ITH", "IS"), "d": ("EY", "E"), "p": ("SOU", "SON")}
sentinels = dict(zip(special, "\ueff1\ueff2\ueff3"))
rules = [
    tuple(next(csv.reader([line.rstrip(",")[:-1]], skipinitialspace=True)))
    for line in members["evaFontCSS.css"].decode("utf-8-sig").splitlines()
    if line.startswith('"') and line.rstrip(",").endswith('")')
]
assert len(rules) == len(dict(rules)) == 116
assert all(fix(dict(rules)[k]) == v[0] for k, v in special.items())
def render(s, with_anchors=False):
    for key, val in rules:
        s = s.replace(key, sentinels.get(key, val) if with_anchors else val)
    return normalize(s)
def leaf_text(el):
    return ''.join(el.xpath('.//text()[not(ancestor::comment)]'))
def segments(line):
    for u in line.xpath("node()"):
        if isinstance(u, etree._ElementUnicodeResult):
            yield (str(u),)
        elif u.tag == "choice":
            yield tuple(leaf_text(c) for c in u.findall("unclearAlt"))
        elif isinstance(u.tag, str) and u.tag != "comment":
            yield (leaf_text(u),)
def raw_lines(n):
    for seq, el in enumerate(etree.fromstring(members[n]).xpath('//surface//line'), 1):
        s = next(el.iterancestors('surface'))
        name = (s.get('surfaceN') or s.get('surfaceNros')) + "." + (el.get('lineN') or el.get('lineNros'))
        yield seq, name, el, tuple(segments(el))
def display(s, choice=True):
    return ''.join(x[0] if len(x) == 1 else ("⟦" + " / ".join(x) + "⟧" if choice else "⟦⟧") for x in s)
def variants(s):
    return {''.join(xs) for xs in it.product(*s)}
def occurrences(s, q):
    return sum(s.startswith(q, i) for i in range(len(s)))
queries = ("IHΣ", "IΣ", "THEOU", "THEOS", "YIOS", "YIOU", "KYRIE")
def counts(t):
    return [occurrences(t, q) for q in queries]
xmls = ('ZL3b-n.xml', 'ZL3b-n_updated.xml', 'herbal.xml')
pdfs = ('ZL3b-n.pdf', 'ZL3b-n_updated.pdf', 'Herbal.pdf')
rows = {n: list(raw_lines(n)) for n in xmls}
ctr = {}
for x, p in zip(xmls, pdfs):
    a = rows[x]
    pdf = subprocess.check_output(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"], input=members[p]).decode("utf8")
    c = counts(normalize(pdf))
    d = [(seq, n, e, display(s)) for seq, n, e, s in a]
    reconstructed = counts("\n".join(render(t) for seq, n, e, t in d))
    assert c == reconstructed
    ctr[p] = dict(pdf_Poppler=c, XML_XPath=reconstructed,
                  choices=sum(len(e.xpath('.//choice')) for seq, n, e, s in a),
                  without_choices=sum(occurrences(render(display(s, False)), "KYRIE") for seq, n, e, s in a),
                  only_132_to_U201E=sum(occurrences(render(t.replace('@132;', '\u201e')), "KYRIE") for seq, n, e, t in d),
                  revert_U201E_to_132=sum(occurrences(render(t.replace('\u201e', '@132;')), "KYRIE") for seq, n, e, t in d),
                  YIOU_locus=[[seq,n] for seq,n,e,t in d if 'YIOU' in render(t)],
                  YIOU_locus_without_choices=[[seq,n] for seq,n,e,s in a if 'YIOU' in render(display(s, False))],
                  only_162_136_to_cp1252=sum(occurrences(render(t.replace('@162;@136;', '¢ˆ')), "YIOU") for seq,n,e,t in d),
                  revert_cp1252_162_136=sum(occurrences(render(t.replace('¢ˆ', '@162;@136;')), "YIOU") for seq,n,e,t in d),
                  YIOU_ligature_input_sites=[[seq,n,needle] for seq,n,e,s in a
                                   for r in map(leaf_text,e.xpath('.//ligature'))
                                   for needle in ('¢ˆ','@162;@136;') if needle in r])
old, new, herb = (rows[n] for n in xmls)
assert [(i,n) for i,n,_,_ in old] == [(i,n) for i,n,_,_ in new]
pops = {}
for label, file in [('ZL','m47fixzl.txt'), ('RF','RF1b-e.txt'), ('IT','IT2a-n.txt'), ('VT','VT0e-n.txt')]:
    located = []
    for line in (data / file).read_text(encoding='latin1').splitlines():
        m = re.match(r'^<([^,>]+),([^>]+)>\s+(.*)', line)
        if m: located.append((m[1], m[2], m[3]))
    pops[label] = located
L0 = [(n, display(s)) for seq,n,el,s in new if n.startswith("f49v.") and "#L0" in el.get("rendition","").split()]
j = dict(L0)
zf = [(n, bytes(re.sub(r'@(\d+);', lambda m: chr(int(m[1])), v), 'latin1').decode('cp1252'))
      for n, typ, v in pops['ZL'] if n in j and typ.endswith('L0')]
assert zf == L0 and [n for n,v in L0] == ['f49v.'+str(i) for i in range(1, 52, 2)]
table = re.findall(r'^([^\n]) +-> (\S+)$', members['README.md'].decode('utf-8-sig'), re.M)
assert [(k, normalize(t)) for k, t in table] == [(s, render(s)) for n,s in L0]
target = fix(re.search(r'IHΣ, IESIOIS[^\x60]+(?=\x60)', members['README.md'].decode('utf-8-sig'))[0].replace('!', ''))
opts = [special.get(s, (fix(render(s)),)) for n,s in L0]
rules_applied = {5:1, 9:1, 13:1, 16:1, 20:1, 22:1}
literal, repaired = (''.join(v[m.get(i,0)] for i,v in enumerate(opts,1)) for m in ({},rules_applied))
assert repaired == target
all_paths = list(it.product(*opts))
fixed_choices = [''.join(o) for o in all_paths if all(len({o[i] for i,(_,g) in enumerate(L0) if g==key}) == 1 for key in special)]
targets = ("KYRIEELEISON", "KYRIIOISELEISON", "ELEISON", "KYRIEELEHSON", "EL", "ELE", "ELEI")
sample = dict(lengths=[len(literal),len(repaired)], mark_count=len(L0),
              local_paths=len(all_paths), local_distinct=len({''.join(p) for p in all_paths}),
              local_exact=sum(''.join(p)==target for p in all_paths),
              uniform_paths=len(fixed_choices), uniform_exact=fixed_choices.count(target),
              variants_hit={q:sum(q in ''.join(p) for p in all_paths) for q in targets[:4]},
              published_example_hit={q:occurrences(repaired,q) for q in (*targets[:4], "KYRIIOIS")})
location=[]
for (index, v, el, s), (_, _, oldel, olds) in zip(new, old):
    r = display(s)
    if "\u201e" not in r:
        continue
    sourcelig = [leaf_text(leg) for leg in el.xpath('.//ligature[not(ancestor::choice)]') if '\u201e' in leaf_text(leg)]
    assert len(sourcelig) == 1 and r.count('\u201e') == 1 and '@132;' in display(olds)
    location.append(dict(locus=v, seq=index, source_ligature=sourcelig[0], beginning=r.startswith("c\u201e"),
                         paragraph_milestone=el.find("milestone-start") is not None,
                         rendition=el.get("rendition"), adjacent_EVA_IDs={
                             edition:re.findall(r'@(132|133|168|196|216);',
                                               next(a for n,p,a in instances if n==v and p.endswith('P0')))
                             for edition,instances in pops.items()}))
set132={k:sorted({n for n,p,t in v if '@132;' in t}) for k,v in pops.items()}
f8v = {
    k: re.findall('@(132|133|168|196|216);', next(t for n,p,t in a if n=='f8v.1' and p.endswith('P0')))
    for k,a in pops.items()
}
probe_id=[132,133,168,196,216]
id_rule={k:render(bytes([k]).decode('cp1252')) for k in probe_id}
assert sorted(d["locus"] for d in location)==set132["ZL"]
def atoms(raw, free):
    w = render(raw, with_anchors=free).translate(strip)
    alt = {sentinels[k]:v for k,v in special.items()}
    return [alt.get(c, (c,)) for c in w]
# All queries here have exactly one L. Find that L and verify both halves independently
# across whole adjacent atoms. Match can begin/end inside an atom (so two-letter EL is handled).
def commit_end(remaining, row, j, step):
    if not remaining: return True
    if not 0 <= j < len(row): return False
    for opt in row[j]:
        if step < 0: opt = opt[::-1]
        if opt.startswith(remaining) or (remaining.startswith(opt) and commit_end(remaining[len(opt):], row, j+step, step)):
            return True
    return False
def hit(row, q):
    left,right = q.split("L")
    for i,v in enumerate(row):
        if v != ("L",): continue  # alternate readings declared above never include L
        if commit_end(left[::-1], row, i-1,-1) and commit_end(right,row,i+1,1): return True
    return False
eligible=paths_n=max_paths=0
eligible_p0=paths_p0=0
l_lines=set()
l_variants=0
l_loci_density=Counter()
enclosed = {q:{'literal':[],'alternatives':[]} for q in targets}
pairs = {q:[] for q in targets[:4]}
n_same_face_nop0filter = n_both_p0slashA = 0
last = None
for seq,n,e,s in new:
    if n in j and '#L0' in e.get('rendition','').split(): continue
    candidate = variants(s)
    paths_n += len(candidate)
    max_paths = max(max_paths,len(candidate))
    eligible += 1
    p0 = '#P0' in e.get('rendition','').split()
    eligible_p0 += p0
    paths_p0 += len(candidate) if p0 else 0
    by_path = [atoms(v,True) for v in sorted(candidate)]
    literal_path = [[(x[0],) for x in y] for y in by_path]
    assert {''.join(x[0] for x in y) for y in literal_path} == {''.join(x[0] for x in atoms(v,False)) for v in candidate}
    extra_l=sum(("L",) in path for path in by_path)
    if extra_l:
        l_lines.add((seq,n))
        l_variants+=extra_l
        l_loci_density[n.split('.')[0]]+=1
    for q in targets:
        if any(hit(slot,q) for slot in literal_path):enclosed[q]['literal'].append([seq,n])
        if any(hit(slot,q) for slot in by_path):enclosed[q]['alternatives'].append([seq,n])
    # Adjacent paragraph-internal XML text nodes, restricted to physically plausible P-line/P-line
    # roles. Sensitivity only. Not an independent test of singing, just last→first on fixed order.
    face=n.split('.')[0]
    phraserole=any(t in ("#P0","#P1","#Pt") for t in e.get("rendition","").split())
    if last and last[0] == face:
        n_same_face_nop0filter += 1
        if phraserole and last[4] and e.find('milestone-start') is None:
            n_both_p0slashA += 1
            K = 15  # max query length; no empty rendered atoms
            combined = [a[-K:]+b[:K] for a,b in it.product(last[3],by_path)]
            for q in targets[:4]:
                if any(hit(slot,q) for slot in combined): pairs[q].append([last[2],n])
    last=(face,seq,n,by_path,phraserole)
print(json.dumps(dict(
    query_order=queries, headline_counts=ctr, f49v=sample,
    keywords=location, ID_132_loci=set132, rf_only=sorted(set(set132['RF'])-set(set132['ZL'])),
    RF_only_image_transcript_8v_1=f8v, ID_mapping=id_rule,
    transfer=dict(eligible=eligible, distinct_local_choice_input_paths=paths_n, maximum_paths_per_line=max_paths,
                  P0_eligible=eligible_p0, P0_paths=paths_p0, line_elements_with_L=len(l_lines),
                  paths_with_L=l_variants, faces_with_L=len(l_loci_density), L_loci=sorted(l_lines), hits=enclosed,
                  sensitivity_same_face_xml_adjacent=n_same_face_nop0filter,
                  sensitivity_both_P_line_roles_no_new_milestone=n_both_p0slashA,
                  sensitivity_pair_hits=pairs)
), ensure_ascii=False, indent=2))
