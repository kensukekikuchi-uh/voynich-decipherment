"""Offline consistency and optional source-cache verification. Network is opt-in."""
from pathlib import Path
import json,sys,hashlib,os,re,html,collections
from PIL import Image
D=Path(os.environ.get("BALNEA_CACHE","/tmp/voy_balnea"))
def read(p):return json.loads(Path(p+'.json').read_text())
def check_cache(download):
    rows=[]
    for name in 'AP M V MC BT indices poems'.split():
        p=Path('sources_'+name+'.json')
        if p.exists():rows+=read('sources_'+name)
    if download:
        from fetch import get
        for r in rows:
            if not (D/r['file']).exists():get((r['file'],r['url'],r['reference']))
        for r in read('sources_UV'):
            f=f"U{7+2*r['number']:02d}.html"
            if not (D/f).exists():get((f,r['url'],r['url']))
        if not (D/'Bindex.html').exists():
            index=read('sources_BT')[0]['reference']
            get(('Bindex.html',index,index))
    checks=[]
    for r in rows:
        f=D/r['file']
        if not f.is_file():checks.append((f.name,'missing'));continue
        if hashlib.sha256(f.read_bytes()).hexdigest()!=r['sha256']:checks.append((f.name,'different bytes'))
        if f.suffix=='.jpg':
            im=Image.open(f)
            if list(im.size)!=r['size']:checks.append((f.name,'different dimensions'))
            im.verify()
    for r in read('sources_UV'):
        f=D/f"U{7+2*r['number']:02d}.html"
        if not f.is_file():checks.append((f.name,'missing'));continue
        cap=re.search('id="footer">([^<]*)',f.read_text())
        desc=html.unescape(cap[1].strip()) if cap else ''
        if hashlib.sha256(desc.encode()).hexdigest()!=r['sha256_text']:checks.append((f.name,'caption changed'))
    print('cache',len(rows),'raw sources +',len(read('sources_UV')),'caption fingerprints;',len(checks),'warnings',checks[:10])
    if checks:raise SystemExit('Re-check changed documents before using redownloaded sources.')
def checks():
    obs=read('observations');O=read('order');S=read('symptoms');N=read('rescan');X=read('expansion');B=read('bifolia')
    assert [len(obs[k]) for k in 'VMA']==[20,30,35]
    assert all(len({r['sha256'] for r in read('sources_'+k)})==n for k,n in zip(('V','M','AP','BT'),(20,30,35,30)))
    assert all(k['image'].endswith('f'+k['folio']+'.jp2') for k in read('sources_UV'))
    assert O['controls']['topic']['qualifying_pairs']==14 and O['controls']['first19']['qualifying_pairs']==9
    assert all(not r['eligible'] for r in O['target'].values())
    assert [O['target'][k]['even_with_no_order_qualifying_pairs'] for k in ['M','A']]==[1,0]
    assert S['main']['terms']==53 and S['main']['links']==204
    assert S['main']['control']['all']['stem_hits']['GZ']['observed']==160
    assert S['main']['control']['all']['stem_hits']['total_links']==176
    assert all(min(r['free']['p'],r['GZ']['p'])>.05 for k in N for r in N[k].values())
    assert X['positive']==72 and B['tests']['random_exhaustive_yes']+B['tests']['random_exhaustive_no']==1400
    for t in ['ZL','ZL_split','IT','VT']:
        assert all(not r['possible'] for r in B['results'][t].values())
        assert not B['first']['transcriptions'][t]['windows_not_removed']
    assert any(r['possible'] for r in B['results']['RF'].values())
    assert all(r['fixed_start_1']==k for r,k in [(S['main']['target']['ZL']['exact']['A'],10),(S['main']['target']['ZL']['exact']['M'],8)])
    H=read('headers');AO=read('all_orders');SC=read('survivors')
    assert H['paired_text_checks']==435 and H['rubrics']==dict(de=34,extra=1)
    assert H['repeated']['Est']==[3,13,15,20,22,25,29]
    assert all(min(H['chapter_openings'][a]['max_equal_openings'])>=3 for a in 'AM')
    assert sum(AO['test_cases'])==1600
    for src in ['ZL','ZL_split','IT','VT','RF']:
        q=AO['tests'][src]
        assert sum(r['retained'] for r in q['A'].values())==(141 if src=='RF' else 0)
        assert sum(r['retained'] for r in q['M'].values())==({'ZL':12,'ZL_split':12,'RF':240}.get(src,0))
    for src in SC:
        assert sum(len(x) for x in SC[src].values())==12
        assert not any(t['with_length'] for r in SC[src].values() for t in r)
    print('offline invariants OK')
if __name__=='__main__':
    checks()
    if '--cache' in sys.argv or '--fetch' in sys.argv:check_cache('--fetch' in sys.argv)

