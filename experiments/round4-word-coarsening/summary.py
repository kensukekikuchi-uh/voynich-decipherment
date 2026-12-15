"""No corpora or nonstandard packages needed. Reproduce high-level counters from saved outputs."""
import json,gzip,hashlib,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(name):
    data=(HERE/name).read_bytes()
    if name.endswith('.gz'):data=gzip.decompress(data)
    return json.loads(data)
def extent(seq):
    u=list(seq);return [min(u),max(u)]
def tally(a):
    return {key:sum(z['bound'][key]>0 for z in a)for key in a[0]['bound']}
def pool(a):
    return dict(n=len(a),exclusions=tally(a),
                candidate_ranges={k:extent(t['donor'][k]for t in a)for k in ('adj','adjA','adjB','line','cross','types')},
                forced_alignment={k:extent(t['paired'][k]for t in a)for k in a[0]['paired']})
def report():
    allx=read('all.json.gz');synth=read('synthetic.json.gz')
    mask=read('masks.json');audit=read('audit.json')
    o=dict(primary={},artificial={},complete_windows={},audit=audit,small=read('toy.json'))
    for tag,units in allx.items():
        out=o['primary'][tag]={}
        for s in ('M','T','sheets'):
            group=[v for u,v in units.items()if u==s or (s=='sheets'and '/' in u)]
            stats=out[s]={}
            if s!='sheets':
                stats.update(quota=mask['frames'][tag][s]['quota'],cipher=units[s]['cipher'])
            for n in (1,12):
                a=[rec for v in group for draws in v['results'].values()for rec in draws[:n]]
                stats['first'if n==1 else 'all12']=pool(a)
    for key in ('aliases','merged'):
        a=[z[key]for c in synth.values()for z in c.values()]
        t={k:sum(v['paired'][k]for v in a)for k in('heldout_correct','heldout_known','aligned_min')}
        t['heldout_total']=sum(v['cipher']['nB']for v in a)
        t['known_conflicts']=sum(v['paired']['aligned_min']>0 for v in a)
        o['artificial'][key]=dict(n=len(a),exclusions=tally(a),**t)
    for key,file in [('free','envelope.json'),('fixed','masked.json')]:
        w=read(file)['by_group']
        for name,group in w.items():
            ds=group['sources'];m={a:b for a,b in ds.items()if 'maximum'in b and a!='F120plus'}
            z=o['complete_windows'].setdefault(name,dict(obs=group['observed']))
            z[key]=dict(references=len(m),windows=sum(a['starts']for a in m.values()),
                      largest=max(a['maximum']for a in m.values()),min_exception=min(a['min_exception']for a in m.values()),
                      adversary=ds['F120plus']['maximum'])
            if key=='fixed':
                z[key].update(missed=sum(a['not_ruled_out']for a in m.values()),
                             adversary_missed=ds['F120plus']['not_ruled_out'])
    assert sum(s['sheets']['all12']['n']+s['M']['all12']['n']+s['T']['all12']['n']for s in o['primary'].values())==audit['verification']['passages']
    assert len(o['complete_windows'])==24
    return o
if __name__=='__main__':
    j=report();data=json.dumps(j,sort_keys=True,indent=2)+'\n'
    if '--check'in sys.argv:
        assert (HERE/'summary.json').read_text()==data
        print('Verified summary, 4800 passage/mask comparisons + 176 artificial comparisons; independent corpus check: verify.py')
    else:
        (HERE/'summary.json').write_text(data)
        for n,v in j['complete_windows'].items():
            if n in ('ZL_M','ZL_MB','ZL_T','ZL_TB','same_M','same_T'):print(n,v)
        for s,g in j['primary']['ZL'].items():
            print(s,g['first']['exclusions'],g['all12']['exclusions'])
        print(j['artificial'])

