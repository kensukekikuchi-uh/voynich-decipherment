"""Two external heading series; conditional contradiction, not a reading."""
from collections import Counter
from pathlib import Path
import hashlib,re,json
root=Path(__file__).resolve().parent
inputs=['ZL3b-n.txt','structure/IT2a-n.txt','structure/RF1b-e.txt','structure/VT0e-n.txt']
series={
 'E':('34r 34v 35r 35v 36r 36v 37r 37v'.split(),'P59r P59v P60rL P60rR P60v P61rL P61rR P61v'.split()),
 'N':('1v 2r 2v 3r 3v 4r 4v 5r 5v'.split(),'E66vR E67rL E67rR E67vL E67vR E68rL E68rR E68vL E68vR'.split())
}
out={}
for src in inputs:
    raw=(root.parent/src).read_bytes()
    samples=dict(re.findall(r'^<f(\d+[rv])\.1,@P0>\s+(?:<%>)?([^\.\s<]+)',raw.decode('utf-8',errors='replace'),re.M))
    data=out[src]={'sha256':hashlib.sha256(raw).hexdigest()}
    counts={}
    for heading,(faces,peers) in series.items():
        words=[samples[f] for f in faces]
        # Composite c-initial groups and uncertain glyphs are left unassigned,
        # even when another transcription supplies a choice.
        init=[x[0] if x[0] in 'pkt' else '?' for x in words]
        counter=counts[heading]=Counter(i for i in init if i!='?')
        data[heading]=dict(zip(faces,zip(peers,words,init)))
        data[heading+'_counts']=counter
        data[heading+'_constant_start_possible']=len(counter)<=1
    keys=set(counts['E'])&set(counts['N'])
    data['shared_EVA_initials_conflict_if_context_free_decode']=sorted(keys)
    data['minimum_disagreements_if_context_free_decode']=sum(min(counts[h][k] for h in ('E','N')) for k in keys)
    print(src,counts,sorted(keys),data['minimum_disagreements_if_context_free_decode'])
(root/'page_initials.json').write_text(json.dumps(out,indent=2)+'\n')
