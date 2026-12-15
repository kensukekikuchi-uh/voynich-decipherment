"""Public archive corroboration and two position boxes: no interpretation by OCR.
Run from a clean copy adjacent to audit.py; does not require any other work product."""
import sys,re,json,subprocess
from pathlib import Path
from audit import cdx,b32,sha,dump,archives,base
documents=[('latin','20260308125232','neal-2026.html','neal-way.json'),
           ('notes','20260314123806','neal-notes-2026.html','neal-notes-way.json'),
           ('english','20250915084554','neal-english-2025.html','neal-english-way.json')]
epmc='https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=EXT_ID:11609557%20AND%20SRC:MED&format=json'
def run(path,method):
    records={}
    def get(n,u):
        f=path/n
        if method=='fetch':
            if f.exists():raise FileExistsError(f)
            subprocess.run(['curl','-fsSL','--proto','=https','--max-time','120','--retry','1','--max-filesize','2000000',u,'-o',str(f)],check=True)
        return f.read_bytes()
    for kind,t,n,index in documents:
        orig='philipneal.net/voynichsources/barschius_1637_'+kind+'/'
        search=cdx(orig)
        cdx_rows=json.loads(get(index,search))
        [hit]=[r for r in cdx_rows[1:] if r[1]==t and r[2]=='http://'+orig]
        link='https://web.archive.org/web/'+t+'id_/'+hit[2]
        data=get(n,link)
        assert b32(data)==hit[5]
        ls=data.decode().splitlines()
        assert '1637' in ls[216]
        records[kind]={'url':link,'cdx_query':search,'sha1base32_cdx_match':hit[5],'sha256':sha(data),'title_year_line':217}
        markers={'english':{234:'transcribed in part',237:'decided to repeat',243:'I here append',249:'1639 27 April'},
                 'notes':{219:'reached its destination',222:'the messenger'},
                 'latin':{228:'per Reuerendum Patrem Moretum',246:'scriptura imitata simili',248:'ante sesqualterum annum',253:'proxima uice',254:'ex eo colligo',255:'altera more',256:'Moretus mihi retulit',283:'Adiungo hic aliquot lineas',284:'ante missam',289:'1639. 27 die Aprilis'}}[kind]
        for i,part in markers.items():assert part in ls[i-1],(kind,i)
        records[kind]['checked_lines']=list(markers)
    item=json.loads(get('pubmed-europe.json',epmc))['resultList']['result'][0]
    assert item['pmid']=='11609557' and item['pubYear']=='1972'
    records['fletcher']={'url':epmc,**{k:item[k]for k in ['pmid','title','authorString','journalTitle','journalVolume','pubYear','pageInfo']}}
    image=path/'b-arch.jpg'
    assert sha(image.read_bytes())==json.loads((base/'sources.json').read_text())[image.name]['sha256']
    records['APUG557f353r']={'url':archives[image.name],
       'crop_LTRB_pixels_halfopen':{'earlier_uice_line':[704,1707,1226,1810],'tentative_uice_line':[672,1813,1195,1926]},
       'conjecture_not_used_for_dating':True}
    return records
if __name__=='__main__':
    mode,loc=sys.argv[1:]
    if mode not in ['fetch','check','record']:raise ValueError(mode)
    data=run(Path(loc),mode)
    target=base/'crosscheck.json'
    if mode=='record':
        with target.open('x',encoding='utf8') as f:f.write(dump(data))
    else:
        assert json.loads(target.read_text())==data
        print('CDX matches three Neal texts. Visual readings not verified automatically.')
