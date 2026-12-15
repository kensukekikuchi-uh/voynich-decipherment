"""Literal substring and location audit for Box 1, Box 7 and fixed publication examples."""
from propose import *
from cut import document
from revision import refs
from native import FILES,load
from project import render
import re,zipfile,csv,io
QS=['aishy','araishy','ydaraishy']
def occurrences(root,file):
    src=load(root,file,False)
    counts=collections.defaultdict(list)
    n=0
    for line in (root/file).read_text(encoding='latin1').splitlines():
        m=re.match(r'<(\w+\.\w+),([^>]+)>\s*(.*)$',line)
        if not m:continue
        n+=1
        loc,kind,t=m.groups()
        t=re.sub(r'<(?:!|%|\$)[^>]*>','',t)
        t=re.sub(r'<[^>]*>','|',t)
        t=re.sub(r'\[[^\]]*\]|\{[^}]*\}','?',t)
        for span in t.split('|'):
            # skip the entirety of each non-lowercase or ambiguous field
            pieces=re.split('[.,]',span)
            seq=[w if re.fullmatch('[a-z]+',w) else '?' for w in pieces]
            span2=''.join(seq)
            for query in QS:
                for j,w in enumerate(seq):
                    for k in range(w.count(query)):
                        counts[query+'_internal'].append([loc,kind,w,'whole' if w==query else 'part'])
                for j in range(len(seq)-1):
                    # cross-boundary possibilities tested once by their starting field
                    for p in range(max(0,len(seq[j])-len(query)+1),len(seq[j])):
                        if span2.startswith(query,sum(len(v) for v in seq[:j])+p):
                            counts[query+'_join'].append([loc,kind,'.'.join(seq)])
    assert len(src)==n
    return {'n_loci':n,'results':{k+g:counts[k+g] for k in QS for g in ['_internal','_join']}}
def native_checks(root,fetch):
    f={}
    for file in ('ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt'):
        text=load(root,file,fetch)
        t=text['f115r.36'].split('.')[2]
        assert t=='qoek'
        d={'f115r.36.word3':t,
           'f115r_whole_occurrences':[k for k,v in text.items() if k.startswith('f115r.') and t in v.split('.')],
           'f8r.13':text['f8r.13'],'f51v.8.end':text['f51v.8'].split('.')[-1],
           'f1r.6':text['f1r.6']}
        d['fixed_EVA_rank_diagnostic']={}
        for w in [t,d['f8r.13'],d['f1r.6']]:
            r=bytes(map(int,render(w)))
            d['fixed_EVA_rank_diagnostic'][w]={'raw':nums(r),'all_shift':nums(shift(r))}
        if not file.startswith('RF'):d['registered_queries']=occurrences(root,file)
        f[file]=d
    return f
def title(root):
    doc=document(root/'18404417.pdf')
    x=refs(doc,11,110);y=refs(doc,15,599)
    assert x==y[-len(x):]==[106,107,108,109,108,110,111,106]
    key=vkey(doc);rank=bytes(key[a] for a in x)
    printed=json.loads((HERE.parent/'round12-hindi-bridge'/'targets.json').read_text())['rechecked'][-1]
    return {'refs':x,'raw':nums(rank),'all_shift':nums(shift(rank)),'printed':printed}
def box_info(zfile):
    assert hashlib.sha256(zfile.read_bytes()).hexdigest()=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    # Ryan Allen glyph-map (CC BY 4.0); positions used as index, not independent semantic labels.
    with zipfile.ZipFile(zfile) as z:
        def table(n):return csv.DictReader(io.StringIO(z.read('glyph-map/'+n+'.tsv').decode()),delimiter='\t')
        pages={r['image']:{k:r[k] for k in ('iiif_image','sha256')} for r in table('pages') if r['image'] in ('f1r','f8r','f51v','f115r')}
        words={r['word_id']:[int(r['ink_'+k]) for k in ('x0','y0','x1','y1')] for r in table('words') if r['locus'] in ('f1r.5','f1r.6') or r['word_id'] in ('f8r.13.w1','f51v.8.w5','f115r.36.w3')}
        L=[(r['eva'],int(r['x0']),int(r['x1'])) for r in table('letters') if r['word_id']=='f1r.6.w1']
    assert ''.join(x[0] for x in L)=='ydaraishy'
    W=[words[f'f1r.5.w{i}'] for i in range(1,6)]
    return {'pages':pages,'ink_boxes_xyxy':words,'f1r.6_letter_x':L,'f1r.6_split_signed_gaps':[L[i][1]-L[i-1][2] for i in [2,4]],
            'f1r.5_ordinary_signed_gaps':[w[0]-v[2] for v,w in zip(W,W[1:])]}
if __name__=='__main__':
    root=Path(sys.argv[1])
    out={'Box1_vs_Box7':title(root),'corpus':native_checks(root,'--fetch' in sys.argv)}
    if len(sys.argv)>2 and sys.argv[2]!='--fetch':out['locator']=box_info(Path(sys.argv[2]))
    print(json.dumps(out,indent=1))
