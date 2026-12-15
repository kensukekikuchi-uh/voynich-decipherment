from pathlib import Path
import hashlib,subprocess,sys
BASE=Path(__file__).resolve().parent
URL={
'57crop.jpg':('https://collections.library.yale.edu/iiif/2/1006187/650,165,2100,2550/1850,/0/default.jpg','69073530ff46dfee2924d6baa0e148c6ee61750b36ae7c5f2894825e0cbb7e5f'),
'57r.jpg':('https://collections.library.yale.edu/iiif/2/1006186/full/1400,/0/default.jpg','1ae14a444f09d3eab397c888ac8f39f6a37ab59916b041fa31663ffaa31b5756'),
'67r.jpg':('https://collections.library.yale.edu/iiif/2/1006194/full/full/0/default.jpg','0518312a566ee713a46c9887d8b8b9d7141d14095e360661789c1dad9b5c0d1c'),
'67v.jpg':('https://collections.library.yale.edu/iiif/2/1006195/full/full/0/default.jpg','4799e8ebd8d968ea28dae919cfb86065566662b4e77c8b429d12e3e6e685638b'),
'68r.jpg':('https://collections.library.yale.edu/iiif/2/1006196/full/full/0/default.jpg','4b0f31d1e08b8f026886aa599232b7dfcd33417b1eef43a44e619c3ebd21faa5'),
'68v.jpg':('https://collections.library.yale.edu/iiif/2/1006197/full/full/0/default.jpg','06d33798cd4f901771b9869078d3f29f7e7ef5a490a9abc6dd09f3a3adec867f'),
'ms438-p52.jpg':('https://iiif.wellcomecollection.org/image/b19672676_ms_438_0012.JP2/full/1050,/0/default.jpg','e4606a8dd8ce87d9cd0d9cce2c06ee01d5427a477d43297b7a70ce58514bc9f9'),
'geo103r.jpg':('https://digi.ub.uni-heidelberg.de/diglitData/image/cpg832/4/103r.jpg','a843aa4b28cdc3e6df3416d9ec8830d90d8777261e01473279ea377d8c0040b1'),
'oresme69.jpg':('https://commons.wikimedia.org/wiki/Special:FilePath/Oresme%20Spheres%20%28detail%29.jpg?width=650','3bc6f7a3d74f60acc2e26f7c832b6e284e94bf73b77f90ca914c42cd63ba3760'),
'gwara.pdf':('https://www.fragmentology.ms/article/download/gwara-kwakkel/2827/4481','e0e5e0244fcbc45d9e0a7a0369f40d7e8171469aba5ddbb4a6c8bf647be229e2'),
}
def path(name,fetch=False):
    p=BASE/'inputs'/name
    if fetch and not p.exists():
        url,want=URL[name]
        b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','150',url])
        if hashlib.sha256(b).hexdigest()!=want:raise ValueError('Changed upstream: '+name)
        p.parent.mkdir(exist_ok=True)
        with p.open('xb') as f:f.write(b)
    if hashlib.sha256(p.read_bytes()).hexdigest()!=URL[name][1]:raise ValueError('Changed file: '+name)
    return p
if __name__=='__main__':
    for name,(url,h) in URL.items():
        if '--manifest' in sys.argv:print(h,url)
        else:path(name,fetch='--fetch' in sys.argv);print('OK',name)
