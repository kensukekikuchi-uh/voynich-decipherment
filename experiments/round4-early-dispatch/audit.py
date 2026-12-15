"""Verify dates, inscriptions and documentary pointers, not automatically 'read' manuscripts.
Python >=3.10; no extra Python libraries. Run in a copy of this directory.
'fetch' uses curl for HTTPS and stores unmodified public data only in supplied folder.
'check' is strictly offline. It exports no archived correspondence or raw HTTP headers.
"""
from pathlib import Path
import base64,hashlib,html,json,re,sys,subprocess,zipfile
from email.utils import parsedate_to_datetime
from datetime import timezone
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

base = Path(__file__).resolve().parent
def sha(d): return hashlib.sha256(d).hexdigest()
def b32(d): return base64.b32encode(hashlib.sha1(d).digest()).decode()
def cdx(u):
    return 'https://web.archive.org/cdx/search/cdx?url='+quote(u,safe='')+'&output=json&filter=statuscode%3A200'
versions = {
 'latehis': ['19990203182716','19991011100444'],
 'letters': ['20001001205722','20001025154455','20001209214200']}
indices = {'latehis':'www.geocities.com/Athens/Delphi/8956/latehis.html','letters':'www.voynich.nu/letters.html'}
pref = 'https://historicka-korespondence.cz/projekty/korespondencni-site-pobelohorskych-ucencu-zemi-koruny-ceske/soupis-korespondence/?letter='
hk = 'https://ucenci.historicka-korespondence.cz/api/'
def ap(s): return 'https://archimede.imss.fi.it/kircher/'+s[:3]+'/large/'+s[4:]+'.jpg'
def rd(u): return 'https://www.ic.unicamp.br/~stolfi/voynich/mirror/reeds/'+str(u)+'.zip'
archives = {
 'hiko-kircher-1639.html':pref+'c0c88aaa-8e0d-4f3e-8871-35b76ea206fb',
 'hiko-kircher.json':hk+'facets?model=identity&query=Kircher',
 'hiko-more.json':hk+'facets?model=identity&query=Moretus',
 'hiko-KtoM-all.json':hk+'letters/?basic=1&limit=15&author=74&recipient=17',
 'hiko-MtoK-all.json':hk+'letters/?basic=1&limit=15&author=17&recipient=74',
 'hiko-moreto-39.json':hk+'letters/?basic=1&limit=15&author=17&after=1638-01-01&before=1640-01-01',
 'dbnl-passer.html':'https://www.dbnl.org/tekst/_gul005192801_01/_gul005192801_01_0007.php',
 'letters-current.html':'https://www.voynich.nu/letters.html',
 'sources-page.html':'https://www.voynich.nu/sources.html',
 'trivia.html':'https://www.voynich.nu/extra/trivia.html',
 'b-arch.jpg':ap('557-353r'),'557-353v.jpg':ap('557-353v'),
 'kircher-prague.gif':'https://www.voynich.nu/img/extra/lett_39a.gif',
 **{s+'.jpg':ap(s) for s in ['567-007r','567-007v','567-023r','567-023v']},
 **{'reeds%d.zip'%y:rd(y) for y in range(1998,2002)},
 **{k+'-index.json':cdx(v)+('&to=2006' if k=='letters' else '') for k,v in indices.items()}}
def derive(folder):
    captures={}
    for group,times in versions.items():
        rows=json.loads((folder/(group+'-index.json')).read_bytes())
        byts={v[1]:dict(zip(rows[0],v)) for v in rows[1:]}
        for t in times:
            row=byts[t]
            assert row['original'].replace(':80/','/').removeprefix('http://').removeprefix('www.')==indices[group].removeprefix('www.')
            captures[group+'-'+t+'.html']={'url':'https://web.archive.org/web/'+t+'id_/'+row['original'],'cdx_sha1base32':row['digest'],'time':t}
    return captures
def fetch(folder):
    folder.mkdir(parents=True,exist_ok=False)
    def get(item):
        name,url=item
        tgt=folder/name
        extras=['-D',str(tgt.with_suffix('.head'))] if name.startswith(('latehis-1','letters-2')) else []
        subprocess.run(['curl','-fsSL','--proto','=https','--max-time','120','--max-filesize','20000000','--retry','1',*extras,url,'-o',str(tgt)],check=True)
    with ThreadPoolExecutor(max_workers=3) as e:
        list(e.map(get,archives.items()))
        list(e.map(get,[(k,v['url']) for k,v in derive(folder).items()]))
def audit(folder):
    def raw(name): return (folder/name).read_bytes()
    def txt(name): return raw(name).decode('utf-8',errors='replace')
    def obj(name): return json.loads(raw(name))
    def clean(text): return ' '.join(html.unescape(re.sub('<[^>]+>', ' ',text)).split())
    report={'web':{},'list_notes':[],'catalog':{},'related':{}}
    files={}
    for k,v in archives.items():
        data=raw(k)
        files[k]=dict(url=v,bytes=len(data),sha256=sha(data))
    for name,c in derive(folder).items():
        b=raw(name)
        h=txt(name.replace('.html','.head'))
        def meta(field):
            return re.findall('^'+field+r':[ \t]+([^\r\n]+)',h,flags=re.I|re.M)[-1]
        mtime=parsedate_to_datetime(meta('memento-datetime')).astimezone(timezone.utc).strftime('%Y%m%d%H%M%S')
        assert mtime==c['time'] and len(b)==int(meta('x-archive-orig-content-length'))
        hits=[s for s,suf in [('raw',b''),('raw_plus_1_LF',b'\n')] if b32(b+suf)==c['cdx_sha1base32']]
        assert len(hits)==1,(name,hits)
        src=b.decode('latin1')
        stamp=re.search(r'Latest update: (\d{4}/\d\d/\d\d)',src).group(1)
        terms={k:[i for i,line in enumerate(src.splitlines(),1) if s.lower() in line.lower()] for k,s in {
            'apug_reference':'fol. 353', 'apug_reference_compact':'fol.353','verification_pending':'necessary to verify', 'moretus_prior_year':'in 1637 by', 'ack_gorman':'M.J. Gorman', 
            'imitative':'scriptura imitata simili', 'duration':'ante sesqualterum annum',
            'inference_from_silence':'ex eo colligo', 'receipt_report':'Pater Moretus mihi retulit', 
            'enclosure':'Adiungo hic aliquot lineas', 'earlier_writing':'ante missam similium',
            'editor_note':'are not included in this', 'day_in_dateline':'27 die Aprilis'}.items()}
        terms={k:v for k,v in terms.items() if v}
        report['web'][name]={**c,'edited_label':stamp,'origin_modified':meta('x-archive-orig-last-modified'),
                       'memento_utc':mtime,'cdx_match':hits[0],'line_numbers_1_based':terms,
                       'sha256_replayed':sha(b),'bytes':len(b)}
    w=report['web']
    assert len({v['sha256_replayed'] for k,v in w.items() if k.startswith('letters-')})==1
    for k,v in w.items():
        terms=v['line_numbers_1_based']
        if k.startswith('letters-'):
            assert [terms[t][0] for t in ['imitative','duration','inference_from_silence','receipt_report','enclosure','earlier_writing','editor_note','day_in_dateline']]==[227,234,265,280,419,421,430,449], terms
        else: assert 'enclosure' not in terms and (('moretus_prior_year' in terms)==('199910' in k))
    searches={}
    for year in range(1998,2002):
        with zipfile.ZipFile(folder/('reeds%d.zip'%year)) as z:
            data={n:z.read(n).decode('latin1') for n in z.namelist() if not n.endswith('/')}
            # Limited negative search: case-fold, collapse whitespace only, allow I/J.
            tests=[r'ad[ij]ungo hic aliquot',r'aliquot lineas scriptur',r'scripturae ignotae']
            searches[year]=dict(members=len(data),counts={p:sum(len(re.findall(p,' '.join(d.split()),re.I)) for d in data.values())for p in tests})
            for y,m,lo,hi,date,s,tag in [
                (1998,'1998.03.Mar',21015,21039,'1998-03-24','latehis.html','provisional_notice'),
                (1999,'99.Jun',1293,1323,'1999-06-20','latehis.html','update_notice'),
                (1999,'99.Jul',2457,2461,'1999-07-15','send transcriptions','copies'),
                (1999,'99.Aug',4702,4705,'1999-08-18','should have included','possible_enclosure'),
                (1999,'99.Oct',3557,3558,'1999-10-12','1637','retrojected_date')]:
                if year!=y:continue
                rows=data[m].splitlines()
                assert s in '\n'.join(rows[lo-1:hi])
                h=max(i for i,x in enumerate(rows[:lo],1) if x.startswith('Date:'))
                assert parsedate_to_datetime(rows[h-1][5:].strip()).date().isoformat()==date
                report['list_notes'].append(dict(year=y,section=m,lines_inclusive=[lo,hi],date_header_line=h,date_as_posted=date,flag=tag))
    report['limited_phrase_search']=searches
    assert any(d['id']==74 and 'Kircher, Athanasius' in d['label'] for d in obj('hiko-kircher.json'))
    assert any(d['id']==17 and 'Moretus, Theodor' in d['label'] for d in obj('hiko-more.json'))
    for f in ['KtoM-all','MtoK-all','moreto-39']:
        j=obj('hiko-'+f+'.json')
        assert len(j['data'])==j['meta']['total']
        report['catalog'][f]=dict(total=len(j['data']),details_1639=[{'date':x['dates']['computed'],'shelf':x['signatures'],'record':pref+x['uuid']}for x in j['data'] if x['dates']['computed'].startswith('1639')])
    page=txt('hiko-kircher-1639.html')
    for s in ['VI B 12 b, f. 73rv','12 Martij 1639','Josef Smolka and René Zandbergen','Národní knihovna České republiky']:
        assert s in clean(page),s
    for lng in ('CS','EN'):assert re.search('Abstract '+lng+r'\s*</td>\s*<td[^>]*>\s*</td>',page)
    report['catalog']['1639_record']=dict(dateline='12 Martij 1639',abstract_cs=False,abstract_en=False,bibliography2010=True)
    assert report['catalog']['KtoM-all']['details_1639'][0]['record']==archives['hiko-kircher-1639.html']
    assert [x['date'] for x in report['catalog']['moreto-39']['details_1639']]==['1639-02-05','1639-09-30']
    q=txt('dbnl-passer.html').split('id="p112">')[1].split('id="p116">')[0]
    for term in ['5 février 1639','30 septembre 1639']:assert term in clean(q)
    report['related']['DBNL_pp112_115']={p:len(re.findall(p,clean(q),re.I))for p in ['Kircher','Bar[e]?sch','Bar[s]?chius']}
    for file,checks in {
        'letters-current.html':['21 April 1639','first published in Smolka and Zandbergen (2010)'],
        'sources-page.html':['PUG. 557 f. 353. Prague, 27 April, 1639.'],
        'trivia.html':['20 June 1999', 'in 1970']}.items():
        assert all(a in clean(txt(file)) for a in checks), file
    return files,report
def dump(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,indent=2)+'\n'
if __name__=='__main__':
    mode,loc=sys.argv[1:]
    folder=Path(loc).expanduser()
    if mode=='fetch':
        fetch(folder)
        print('Public sources saved. Next: check.')
    elif mode in ('check','record'):
        files,report=audit(folder)
        if mode=='record':
            for k,v in [('sources.json',files),('audit.json',report)]:
                with open(base/k,'x',encoding='utf8') as stream:stream.write(dump(v))
        else:
            old=json.loads((base/'sources.json').read_text())
            for item in files:
                if old[item]!=files[item]:
                    print('Unmatched source bytes (not an exact replay):',item)
            assert json.loads((base/'audit.json').read_text())==json.loads(dump(report))
            print('Documentary audit matches. This checks marker locations, not readings of handwritten images.')
    else:raise ValueError('fetch | check | record')
