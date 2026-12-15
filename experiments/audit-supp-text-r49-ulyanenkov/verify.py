"""Independent checks on frozen scope and official print-image provenance."""
import csv, hashlib, json, pathlib, re, sys
from collections import Counter

base, raw, added = map(pathlib.Path, sys.argv[1:4])
study = base/'round49-ulyanenkov'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(study/'SHA256SUMS') == '835b8e708a400fb979b2d94f8f708e3c6d75cb6b24d4e240616fb973e0ef6e10'
with (study/'sources.tsv').open(encoding='utf-8',newline='') as f:
    orig=list(csv.DictReader(f,delimiter='\t'))
seen=0
manifest_notes={}
for e in orig:
    digest=e['sha256']
    if e['file']=='baker-mirror.html':
        assert digest=='902f4f8b7f790838d4ed2906722646da09e2bc124aee1c8fd0b5f7baf395762' and len(digest)==63
        corrected='902f4f8b7f790838d4ed2906722646da09e2bc1246aee1c8fd0b5f7baf395762'
        manifest_notes[e['file']]={'printed_length':len(digest),'correct_as_in_original_script':corrected}
        digest=corrected
    if digest=='—': continue
    assert re.fullmatch('[a-f0-9]{64}',digest)
    loc=raw/e['file']
    if not loc.is_file():loc=base/e['file']
    assert sha(loc)==digest, loc
    seen+=1
assert seen==10
more={
 'well-volume-manifest':'ceb74e3a1fdf6dde9525b08ca8099c90ed2e4c79bfbd5df521746b2b8f94147f',
 'baker-1576-canvas-71.jpg':'8fa1f5584d37f541fb060f80bf0d5dcc40d71ea7587138514b3a4843483425cb',
 'baker-1576-canvas-101.jpg':'be62a57da5a35a4eed335d7187c8418a137be7d2487b2ad76a10ab6a9ca10a8e',
 'tcp':'c5448f14584b9f2a7ab89de680407b262393920bb50d2db121e423dc19933783',
}
assert {k:sha(added/k) for k in more}==more
manifest=json.loads((added/'well-volume-manifest').read_text())
out={'hashed_original_sources':seen,'original_source_manifest_typos':manifest_notes,'print_canvases':{}}
for ordnum,prints,display in [(71,'19r','36'),(101,'34r','66')]:
    record=manifest['items'][ordnum-1]
    assert record['id'].endswith(f'_{ordnum:04}.jp2')
    assert record['label']['none']==[display]
    q=record['items'][0]['items'][0]['body']
    from PIL import Image
    with Image.open(added/f'baker-1576-canvas-{ordnum}.jpg') as im:
        assert im.size==(q['width'],q['height'])==(1338,1914)
    out['print_canvases'][str(ordnum)]={
        'manifest_label':display,'printed_foliation_manually_seen':prints,'image_id':q['id']}
T=(added/'tcp').read_text(encoding='utf-8')
p=re.compile(r'<pb\b[^>]*>',flags=re.I)
paragraphs=list(p.finditer(T))
for needle,expected in [('Crooked Body or Retort','19'),('named Retortes','34')]:
    m=re.search(needle,T)
    q=[b.group() for b in paragraphs if b.start()<m.start()][-1]
    assert f'n="{expected}"' in q
    out.setdefault('tcp_text_controls',{})[needle]=q
scope={'f13r','f13v','f39r','f39v','f105r','f105v'}
literal=re.compile(r'(?<![a-z])s[.,]?h[.,]?c[.,]?p[.,]?h[.,]?y?(?![a-z])')
versions={'ZL':'ZL3b-n.txt','IT':'structure/IT2a-n.txt'}
for k,path in versions.items():
    face=Counter(); words=0; cy=Counter(); morecount=0; variants=0; core_bit={}
    for line in (base/path).read_text(encoding='latin-1').splitlines():
        if 'P0>' not in line or not line.startswith('<f'):continue
        tag,txt=line[1:].split('>',1)
        loc=tag.split(',')[0]; pg=loc.split('.')[0]
        if loc in {'f11v.1','f11r.5'}:core_bit[loc]=txt.strip()
        if pg not in scope:continue
        face[pg]+=1
        morecount+=txt.count('shcph')
        variants+=len(literal.findall(txt))
        clean=re.sub(r'^\s*(?:<%>)|(?:<\$>)\s*$','',txt).strip()
        tokens=[x for x in re.split(r'\.|<->',clean) if re.fullmatch('[a-z]+',x)]
        words+=len(tokens)
        cy.update('y' if x.endswith('y') else 'not_y' for x in tokens if len(x)==6)
    assert list(core_bit['f11v.1'].removeprefix('<%>').split('.'))[1]=='shcphy'
    assert not morecount and not variants
    out.setdefault('six_faces',{})[k]={'P0_lines':dict(sorted(face.items())),
        'strict_tokens':words,'six_eva_length_y':[cy['y'],sum(cy.values())],
        'literal_shcph_substrings':morecount,'punctuation_only_sensitivity_hits':variants,
        'other_side_f11r.5_group5':core_bit['f11r.5'].removeprefix('<%>').split('.')[4]}
assert out['six_faces']['ZL']['strict_tokens']==1027 and out['six_faces']['IT']['strict_tokens']==1188
a=json.loads((study/'align.json').read_text())
for k in ['folio_canvas_approx_crop_relation','figure_87_calibration']:
    left=a[k]['62A']['box']; right=a[k]['62B']['box']
    def area(b):return (b[2]-b[0])*(b[3]-b[1])
    ix=max(0,min(left[2],right[2])-max(left[0],right[0]))
    iy=max(0,min(left[3],right[3])-max(left[1],right[1]))
    out.setdefault('geometric_overlap_on_R49_coordinates',{})[k]=round(ix*iy/(area(left)+area(right)-ix*iy),6)
print(json.dumps(out,indent=2,ensure_ascii=False))
