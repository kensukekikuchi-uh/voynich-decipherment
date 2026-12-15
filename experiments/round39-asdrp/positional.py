"""Unplanned diagnostics: geometry confound, box overlap and raw inventory."""
from verify39 import *
def run():
    data=json.loads((H/'rows.json').read_text())
    target=json.loads((H/'locations.json').read_text())
    for w,row in target.items():
        if w in ('f5v.5','f9r.5'):
            data[w]={'target':int(row['id'].split('.w')[-1]),'xy':row['xyz']}
    overlap={}
    for k,d in data.items():
        if not d['target']:continue
        q=d['xy']
        z=[(i+1,j+1)for i,j in itertools.combinations(range(len(q)),2)
                         if q[i][0]<=q[j][0] and q[j][2]<=q[i][2] or
                            q[j][0]<=q[i][0] and q[i][2]<=q[j][2]]
        if z:overlap[k]=z
    check={}
    for ed in ('IT2a','ZL3b'):
        txt=(VM/(ed+'-n.txt')).read_bytes()
        assert digest(txt)==BOUND[ed]
        r={}
        for k in ('f5v.5','f9r.5','f28r.1','f52r.1','f56v.15'):
            s,=[line for line in txt.decode('latin1').splitlines() if line.startswith('<'+k+',')]
            d=data[k];j=d['target']-1;bounds=d['xy']
            prev=bounds[j][0]-bounds[j-1][2] if j else None
            r[k]={'figure_breaks':s.count('<->'),'after_break':int('<->otchol' in s),
                      'after_break_candidates':[m.group(1) for m in re.finditer('<->([a-z]+)',s)],
                      'previous_space_px':prev}
        check[ed]=r
    # Distinguish v101 raw row numbers from normalized row numbers.
    raw=stream()[1]
    return dict(overlapping_x=overlap,conditional=check,
         after_break_controls_at_f28r=check['IT2a']['f28r.1']['figure_breaks']-1,
         raw_f1r7=tokens(next(t for loc,t in raw if loc=='1r.7'),'split').index('ok1oe')+1,
         adapted_f1r8={ed:ivt(ed)['1r.8'].split('.')[3]for ed in BOUND})
if __name__=='__main__':print(json.dumps(run(),indent=1))
