"""Audit additions. Read-only. No new image votes or numeric readings."""
import hashlib, itertools, json, pathlib, re, sys

base, data = map(pathlib.Path, sys.argv[1:3])
rd = base / 'round40-hartlieb'
original = json.loads((rd / 'audit.json').read_text())
marks = json.loads((rd / 'marks.json').read_text())
ring = json.loads((rd / 'ring.json').read_text())
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(rd / 'SHA256SUMS') == 'aabe25da30fe16cfe1af857558a538d287f0fc0bed9a5252f1ef63a277bdc9d1'
aux = {
    'ma-screenshot-696.png': '977daedbb3bd76fcd0eb38fed09c88ff65045ec0049ad8f3bd4a2e98b587e69b',
    'm40cgm.json': 'f50bd18832b5b6d53e7e7c2d0e5e43cf99ede05dd82328fc60e8ba2de83a7e58',
    'm41v40.jpg': '2f56a5a269f0246ecc0fd3cc5794c9b20cb70d8fcb83e9443d7de10df5df6d5b',
    'm41v42.jpg': '5e6955b857754df03f40551811e0657efcce7d0a2c8bbfbcde3a959f5e345176',
    'RF1b-e.txt': 'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
    'IT2a-n.txt': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
}
assert {k:digest(data/k) for k in aux} == aux
window_y = marks['windows']
def scores(gs, mask, tol=75, xtop=260, mutual=True):
    out = []
    for g in gs:
        for i,y in enumerate(window_y):
            cart = itertools.product(marks['structure'][i], marks['language'][i])
            if any(ax < xtop and bx < xtop and at in mask and bt in mask and
                   abs(ay+y-g)<=tol and abs(by+y-g)<=tol and
                   (not mutual or abs(ay-by)<=tol)
                   for (ax,ay,at,_),(bx,by,bt,_) in cart):
                out.append(g)
                break
    return out
checks = {}
for name, mask in [('strict','F'),('also_tentative','FT')]:
    checks[name] = {
        'upper': scores(original['upper'],mask), 'post_r': scores(original['post'],mask)
    }
    q=original['strict' if mask=='F' else 'tentative_inclusive']
    assert checks[name] == {'upper': q['on_known_pairs'], 'post_r': q['on_post_pairs']}
sensitivity = {}
for xtop, tol in itertools.product([220,260,320,675],[50,75,95]):
    v={mask:[scores(original[key],mask,tol,xtop) for key in ['upper','post']]
       for mask in ['F','FT']}
    sensitivity[f'x<{xtop}; dy<={tol}'] = v
projection = {}
for p,step in itertools.product([4575,4615,4655],[190,195,200]):
    cells = [p+k*step for k in range(3,9)]
    projection[f'p={p};step={step}'] = scores(cells,'FT')
d=5785
band_coverage = {}
for y in sorted(window_y):
    a,b=max(d-75,y),min(d+76,y+660)
    if a<b:
        band_coverage[str(y)]=[a,b-1]
assert band_coverage == {'5110':[5710,5769],'5770':[5770,5860]}
def locus(path):
    line = next(l for l in path.read_text().splitlines() if l.startswith('<f57v.3,'))
    s=line.split('>',1)[1].strip()
    return re.sub(r'^<![^>]*>','',s)
zl = locus(base/'ZL3b-n.txt').split('.')
rf = re.split(r'[.,]', locus(data/'RF1b-e.txt'))
it = locus(data/'IT2a-n.txt').split('<->')
segments = {}
for key,arr in [('ZL3b-n',zl),('RF1b-e comma split',rf),('IT2a-n',it)]:
    seg={'positions':len(arr)}
    if len(arr)==68:
        quarters=[arr[i:i+17] for i in range(0,68,17)]
        seg.update(distinct_per_17=[len(set(z)) for z in quarters],
                   distinct_in_68=len(set(arr)),
                   slot4_slot12=[[z[3],z[11]] for z in quarters],
                   varying_slots=[j+1 for j in range(17) if len({z[j] for z in quarters})>1])
    segments[key]=seg
assert segments['ZL3b-n']['slot4_slot12']==ring['pair_4_12_runs']
assert all(a!=b for _,_,a,b in ring['over']) and ring['fits']==0 and len(ring['over'])==34
manifest=json.loads((data/'m40cgm.json').read_text())['sequences'][0]['canvases']
canvases={}
for i in (40,42,48):
    q=next(q for q in manifest if q['@id'].endswith(f'/canvas/{i}'))
    canvases[str(i)]=[q['label'],q['images'][0]['resource']['service']['@id']]
out={'mutual_75px':checks,'exploratory_geometry_sensitivity':sensitivity,
     'exploratory_post_projection_FT':projection,'y5785_band_split_inclusive':band_coverage,
     'literal_transcription_counts_not_graphemes':segments,'collisions_in_rotations':[34,34],
     'cgm7958_manifest':canvases}
print(json.dumps(out,indent=2,ensure_ascii=False))
