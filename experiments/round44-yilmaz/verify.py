"""Checks verified output fingerprints without downloading or executing external code."""
from pathlib import Path
import hashlib, json
def load(nm):return json.loads(Path(nm+'.json').read_text())
def main():
    i=load('input');t=load('trace');b=load('burden');m=load('mapping');v=load('cover');r=load('repeat')
    assert i['pairs']=='6bd85a7709e8811f47e8fdcea72854efffd54d7e4ba4f330d5653d3ba574133c'
    assert i['different_letters']==[] and i['different_spacing_or_letters']==[29,32,35]
    for name,p0,all_n in [('zl',76,100),('it',51,54),('rf',49,62)]:
        u=t[name]['split'];g=u['groups']['eva']
        assert (g['n'],g['length'],g['screened'])==(100,529,88)
        assert not any(g[k]for k in ['panel','face','book','individual_face','cond_book','literal_book','wide_face','wild_face'])
        for mode in ['split','join']:
            h=t[name][mode]
            for col in ['eva','glyph','eva0','glyph0']:
                assert not h['groups'][col]['book']
            assert not h['groups']['any']['literal_book']
        assert [u['controls'][k]['locus']for k in ['P0','all']]==[p0,all_n]
        assert [u['controls'][k]['negative_face']for k in ['P0','all']]==[0,0]
        for w in ['bito','bity','pete']:
            assert v['lexical'][name][w]['loci_with_literal']==0
    assert m['right']['B']['rows'][10]['absent']==['U+10C0D']
    exact=[2,3,20,29,30,31,32,33,35,41,42,44,57,58,61,73,75,76,78,94]
    more=[13,15,22,28,37,39,46,47,48,67,69,70,79,85,92,96,97]
    assert [x['id']for x in m['right']['B']['rows']if x['strip']]==exact
    assert [x['id']for x in m['right']['B']['rows']if x['bag']]==sorted(exact+more)
    for c in ['right','left']:
        g=m[c]['C']['summary']['nolatin'];assert (g['n'],g['strip'],g['bag3'])==(63,0,0)
    assert r['eva']['k']==50 and r['eva']['cert'][0]['indices']==[361,479] and r['ge']==0
    assert b['all']['either']['incompatible_pairs']==62 and b['all']['either']['disjoint']==19
    assert [v[k+'_either']['minimum']for k in ['all','clean','direct_unseen','simple']]==[26,22,10,2]
    for x in v['examples']:
        assert not any(x[k]or x['plus_earlier'][k]for k in ['common','reverse'])
    for group in ['all','clean','direct_unseen','simple']:
        for branch in ['any','either']:
            c=v[group+'_'+branch];nodes=set(c['allow'])
            edges={(x['n'],x['m'])for x in b['all_alignments']if x['n']in nodes and x['m']in nodes and not x[branch]}
            assert edges=={tuple(e)for part in c['components']for e in part['edges']}
            # Branch recursively on the endpoints rather than enumerate subsets as cover.py does.
            def alt(es):
                if not es:return 0
                return 1+min(alt([e for e in es if u not in e])for u in es[0])
            for part in c['components']:
                assert all(set(e)&set(part['min_witness'])for e in part['edges'])
                assert len(part['min_witness'])==alt(part['edges'])==part['min']
            assert sum(p['min']for p in c['components'])==c['minimum']
    print("OK: tables, manuscript traces, mapping, repeated windows, exhaustive vertex bounds.")
if __name__=='__main__':main()
