#!/usr/bin/env python3
"""Fill omitted proof files and one nested manifest in the uniquely materialized TEMP overlay only."""
import argparse, hashlib, json, pathlib, shutil, tempfile

EXPECTED_A049_PIN='b5552e6176c701b07188526ce542d89a58cce47b'

def sha(b):return hashlib.sha256(b).hexdigest()
def sums(file):
    return {p:h for h,p in (l.split('  ',1) for l in file.read_text().splitlines())}
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('stage',type=pathlib.Path)
p.add_argument('upstream',type=pathlib.Path)
a=p.parse_args()
base=a.stage.resolve()
assert base.is_relative_to(pathlib.Path(tempfile.gettempdir()).resolve()) and base.parent.name.startswith('voy-remed-a.')
info=json.loads((base/'stage-evidence.json').read_text())['A049']
assert info['pin']==EXPECTED_A049_PIN
anchor=base/'A049'/'overlay'/'round18-chornyi-transfer'
clean=base/'A049'/'experiments'/'round18-chornyi-transfer'
assert sha((clean/'SHA256SUMS').read_bytes())==info['archive_manifest_sha256']
joint=sums(clean/'UPSTREAM-SHA256SUMS.txt')
dep=anchor.parent/'round17-chornyi'
dep_raw=dep/'UPSTREAM-SHA256SUMS.txt'
dep_filtered=dep/'SHA256SUMS'
dep_wanted=sums(anchor/'START')['../round17-chornyi/SHA256SUMS']
assert sha(dep_raw.read_bytes())==dep_wanted
assert sha((a.upstream/'round17-chornyi'/'SHA256SUMS').read_bytes())==dep_wanted
for file,h in sums(dep_raw).items():
    assert sha((dep/file).read_bytes())==h, file
log={'additional_A049_own_markers':{},'nested_manifest':{
    'archive_filtered_sha256':sha(dep_filtered.read_bytes()),'exact_required_sha256':dep_wanted},
    'scope':'temporary overlay only; original checkout and original manifests kept'}
for n in ['ANCHOR','READERS']:
    assert not (clean/n).exists() and not (anchor/n).exists()
    b=(a.upstream/'round18-chornyi-transfer'/n).read_bytes()
    assert sha(b)==joint[n]
    (anchor/n).write_bytes(b)
    log['additional_A049_own_markers'][n]={'sha256':sha(b), 'bytes':len(b)}
saved=dep.parent.parent/'archived-round17-SHA256SUMS.txt'
assert not saved.exists()
shutil.copyfile(dep_filtered,saved)
shutil.copyfile(dep_raw,dep_filtered)
assert sha(dep_filtered.read_bytes())==dep_wanted
print(json.dumps(log,indent=2,sort_keys=True))
