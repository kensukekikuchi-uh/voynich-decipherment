from pathlib import Path
import hashlib,json,subprocess,sys
BASE=Path(__file__).resolve().parent
SOURCES={
'ZL3b-n.txt':('https://www.voynich.nu/data/ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT2a-n.txt':('https://www.voynich.nu/data/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
'RF1b-e.txt':('https://www.voynich.nu/data/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
'RF1b-er.txt':('https://www.voynich.nu/data/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
'f67r1.json':('https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f67r1.json','11894a5c4a08e6934701ebb7c06bfe06edb8c484f8271ed39192433fec90b72c'),
'f67r2.json':('https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f67r2.json','b113359c323a7851a434bbb2256978996a31ce06e39526994ee1bc8543d12b37'),
'f68v2.json':('https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f68v2.json','76995f0ac575a9fd128b6025eff6e83cdaa7f064cdced706da120b9c52f90fcf'),
'f70r1.json':('https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f70r1.json','858f1fd90aadef37492e7845de10a6897fb0ae8a58b8b2d0289a496efa7f370f'),
'69_and70.jpg':('https://collections.library.yale.edu/iiif/2/1006199/full/2200,/0/default.jpg','88a84aba9b0f0498bc85f36080db77f34bbcb00f2325bfae75e9aa990d1eae7b'),
'67r.jpg':('https://collections.library.yale.edu/iiif/2/1006194/full/full/0/default.jpg','0518312a566ee713a46c9887d8b8b9d7141d14095e360661789c1dad9b5c0d1c'),
'68v.jpg':('https://collections.library.yale.edu/iiif/2/1006197/full/full/0/default.jpg','06d33798cd4f901771b9869078d3f29f7e7ef5a490a9abc6dd09f3a3adec867f'),
'well-41r-hi.jpg':('https://iiif.wellcomecollection.org/image/b19684915_ms_49_0085.JP2/full/3250,/0/default.jpg','20a8a52957ecdc8bcafe92fd05daec9fb9f4e9da2ddbc72d38e485bb3ca16afa')}
def data(n,fetch=False):
    p=next((b/n for b in [BASE/'inputs',BASE.parent,BASE.parent/'calendar'] if (b/n).is_file()),BASE/'inputs'/n)
    a,h=SOURCES[n]
    if fetch and not p.is_file():
        raw=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','120',a]);assert hashlib.sha256(raw).hexdigest()==h,n
        p.parent.mkdir(exist_ok=True)
        with p.open('xb') as out:out.write(raw)
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=h:raise ValueError(n)
    return raw
def record(n,r):
    (BASE/n).write_text(json.dumps(r,sort_keys=True,indent=2,ensure_ascii=True)+'\n')
if __name__=='__main__':
    for n,(u,h) in SOURCES.items():
        if '--manifest' in sys.argv:print(h,u)
        elif not n.endswith('.jpg') or '--images' in sys.argv:
            data(n,'--fetch' in sys.argv)
            print('OK',n)
