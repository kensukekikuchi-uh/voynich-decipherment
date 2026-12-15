"""Retrieve public inputs only by explicit invocation. All hashes cover complete bytes."""
import json,hashlib,urllib.request,sys,os,subprocess
from pathlib import Path
import concurrent.futures
from rank39 import BASE,H,digest
from verify39 import BOUND,VM
from latin39 import ZSHA
M=Path(os.getenv('M39',BASE));Q=Path(os.getenv('VOY_MARG_DATA',BASE))
URLS={
 "a39_0.html": "https://www.academia.edu/59376525/An_Examination_of_Folios_4r_4v_of_the_Voynich_Manuscript_from_the_Perspective_of_Vulgar_Latin_and_a_Possible_Connection_to_Sanskrit",
 "a39_1.html": "https://www.academia.edu/44018083/A_Proposed_Mapping_of_the_Voynich_Alphabet_to_an_Indo_European_Language",
 "a39_2.html": "https://www.academia.edu/42941517/A_Quantitative_Study_of_the_Voynich_Manuscript_through_the_Kolmogorov_Smirnov_Test",
 "a39_3.html": "https://sites.google.com/asdrp.org/downing/voynich",
 "a39_4.html": "https://www.academia.edu/40504861/An_Application_of_Data_Mining_And_Frequency_Analyses_to_Determine_Source_Languages_of_the_Voynich_Manuscript",
 "a39_gc.txt": "https://www.voynich.nu/data/voyn_101.txt",
 "a39_ho.html": "https://www.thelatinlibrary.com/horace/carm2.shtml",
 "a39_href.pdf": "https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/images/f/f2/Project_Final_Yaxin_Hu-a1672395.pdf",
 "a39_ttc.xml": "https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/master/data/phi0893/phi001/phi0893.phi001.perseus-lat2.xml"
}
EXPECTED={'a39_0.html':'12d1bf59829af1df0fa1e71f9a1d32fde223c365625b03151037735b9cec90ab',
'a39_1.html':'8aeaded984090276d3b1e79a1a4ff36c9125c1ca491c3aa319df8c6103a572c3',
'a39_2.html':'91bbffc771fb9fad72aafd75e0cb2385a67499def5a3eef06f384ae82bef97f8',
'a39_3.html':'78a63155a9836b51ddb54d71decc460fa745c334899e32071f4ab83346854196',
'a39_4.html':'327c837a898c6efab8261bc69420eaed4e1d872deec1d9de3fe9097112a3bc6c',
'a39_gc.txt':'f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e',
'a39_href.pdf':'b7306f6822a13342de47472a5928ea89cf22a5c82fed9d59b8e541927b8a6608',
'a39_ttc.xml':'ddac1805d6120b78db476ac94c4d88b066b1fcd7676cd520e6abd927360655dc',
'a39_ho.html':'7e1059e360b8b80df56a7dd04c37929a12c11b4903a4c5c6196c17d935e45314'}
def catalogue():
    for n,url in URLS.items():
        yield BASE/n,url,EXPECTED[n],n[4].isdigit()
    for ed,h in BOUND.items():
        fname=ed+'-n.txt'
        yield VM/fname,'https://www.voynich.nu/data/'+fname,h,False
    yield Q/'m26alc.zip','https://zenodo.org/records/21065898/files/alcorpus_0.4.0.zip?download=1',ZSHA,False
    yield M/'glyph.zip','https://ryanallen.com/voynich/glyph-map/glyph-map.zip','d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e',False
    src={d['url']:d['sha256'] for d in json.loads((H/'locations.json').read_text()).values()}
    src.update({d['source']:d['sha'] for d in json.loads((H/'rows.json').read_text()).values() if d['target']})
    src['https://collections.library.yale.edu/iiif/2/1006084/full/full/0/default.jpg']='e0e966c2a24f6b434b34cd1e1d4ee9aef2cec281c6ad071847e8e8b50d799acb'
    for u,h in sorted(src.items()):
        assert u.startswith('https://collections.library.yale.edu/iiif/2/')
        yield M/(u.split('/')[5]+'.jpg'),u,h,False
def get(spec):
    p,url,h,doc=spec
    if doc and '--authors' not in sys.argv:return
    if not p.exists() and '--fetch' in sys.argv:
        assert url.startswith('https://')
        bb=subprocess.check_output(['curl','--fail','-sSL','--retry','1','--max-time','360',url])
        if digest(bb)!=h:raise ValueError(f'Changed bytes: {p.name} {digest(bb)} vs {h} ({url})')
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(bb)
    assert digest(p.read_bytes())==h,p
if __name__=='__main__':
    data=list(catalogue())
    if '--list' in sys.argv:
        print(json.dumps({p.name:dict(url=url,sha256=h,raw_dynamic_document_only=d) for p,url,h,d in data},indent=1))
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as e:
            list(e.map(get,data))
        print('inputs verified',sum(not d or '--authors' in sys.argv for p,u,h,d in data))
