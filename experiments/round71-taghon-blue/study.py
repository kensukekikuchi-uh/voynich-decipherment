from argparse import ArgumentParser
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
from math import log2
import json,re
import numpy as np
from PIL import Image
from scipy.ndimage import label

THIS=Path(__file__).resolve().parent
P=ArgumentParser()
P.add_argument('repo',type=Path,help='voynich-decipherment directory with fixed IVTFF and Yale manifest')
P.add_argument('src',type=Path,help='local Taghon primary-source snapshots')
P.add_argument('jpgs',type=Path,help='official 600-pixel Yale portraits named f1r.jpg etc')
P.add_argument('--only',choices=['palette','original','lexemes'])
A=P.parse_args()
EDITIONS={'ZL':A.repo/'ZL3b-n.txt','IT':A.repo/'calendar/IT2a-n.txt','RF':A.repo/'calendar/RF1b-e.txt'}
H=lambda b:sha256(b).hexdigest()
J=lambda p:json.loads(p.read_text())
L=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),.([A-Z]\w)>[ \t]*(.*)$')
F=re.compile(r'^<(f\d+[rv]\d*)>\s*(.*)$')
S=re.compile('[a-z]+')
D=re.compile('<[-~]>')
VOC=('key','keey','okey')
NAMED=('f38v','f47v','f50v','f96v')
ID=lambda f:int(re.match(r'f(\d+)',f)[1])
def episodes(v):
    b=EDITIONS[v].read_bytes()
    m={}; r=defaultdict(list)
    for l in b.decode('utf-8').splitlines():
        if f:=F.fullmatch(l):
            meta=dict(re.findall(r'\$(\w)=([^ <>]+)',f[2]));m[f[1]]=meta
        if w:=L.fullmatch(l):
            r[w[1]].append((int(w[2]),w[3],w[4]))
    return r,m,H(b)

def inventory():
    rs,mm,_=episodes('ZL')
    manifest=J(A.repo/'calendar/yale-manifest.json')
    lookup=defaultdict(set)
    for c in manifest['items']:
        ls=[k for z in c['label'].values()for k in z]
        for name in ls:
            if not re.fullmatch(r'\d+[rv]',name):continue
            b=c['items'][0]['items'][0]['body']
            if rid:=re.search(r'/iiif/2/(\d+)/',b['id']):lookup['f'+name].add(rid[1])
    q=[]; skipped=[]
    for name,m in mm.items():
        if m.get('I')!='H'or not any(kind=='P0'for r,kind,s in rs[name]):continue
        if not re.fullmatch(r'f\d+[rv]',name)or len(lookup[name])!=1:
            skipped.append(name);continue
        q.append((name,next(iter(lookup[name])),m))
    return q,skipped

def nlp_meta_H(x,f):
    return x['metadata'].get(f,{}).get('illustration')=='H'

def calc_original():
    p=J(A.src/'plant_analysis.json'); c=J(A.src/'color_crossref.json'); x=J(A.src/'voynich_nlp.json')
    plants=set(p['plant_features']);flowers={i for i,w in p['plant_features'].items()if'blue_flowers'in w}
    colors=set(c['color_tags']);blue={i for i,w in c['color_tags'].items()if 'B' in w}
    assert flowers==set(p['feature_enrichment']['blue_flowers']['folios'])
    z=defaultdict(Counter)
    for k in x['sentences']:z[k['folio']].update(k['words'])
    orig=[]
    for name,pool,pos in [('flower',plants,flowers),
        ('paint',colors&{i for i,m in x['metadata'].items()if m.get('illustration')=='H'and z[i]},blue)]:
        a,b=pool&pos,pool-pos
        words=lambda fs:sum(z[f].total()for f in fs)
        hits=lambda fs:{f:z[f]['key']for f in sorted(fs)if z[f]['key']}
        n1,n0=map(words,(a,b));p1,p0=map(lambda fs:sum(hits(fs).values()),(a,b))
        v1=p1/n1/(max(p0,.5)/n0)
        orig.append((name,dict(positive_hits=hits(a),negative_hits=hits(b),positive_words=n1,
                    negative_words=n0,positive_n=len(a),negative_n=len(b),log2_positive_vs_negative_rate=log2(v1),
                    capped_denominator_rate_ratio=v1, panel_fraction_denominator=len(colors)if name=='paint'else len(pool),
                    occurrence_fraction_divided_by_panel_fraction= (p1/(p1+p0)*len(colors)/len(blue) if name=='paint' else p1/(p1+p0)*len(pool)/len(a)))))
    assert dict(orig)['flower']['positive_hits']==dict(orig)['paint']['positive_hits']
    assert abs(dict(orig)['flower']['log2_positive_vs_negative_rate']-4.314551430278547)<1e-13
    assert abs(dict(orig)['paint']['occurrence_fraction_divided_by_panel_fraction']-2.52)<1e-13
    return {'classes':dict(orig),'flower_positives':sorted(flowers),'paint_positives':sorted(blue),'paint_catalogue_size':len(colors),
        'total_all_key':sum(v['key']for v in z.values()),
        'paint_tagged_not_scored_as_H_with_words':sorted(colors-{f for f in z if nlp_meta_H(x,f)and z[f]}),
        'shared_plant_and_color_catalogue':sorted(plants&colors),'shared_positive_pages':len(flowers&blue),
        'out_of_both_author_illustration_catalogues':sorted(set(f for f,j,h in inventory()[0])-plants-colors),
        'published_files_sha':{p.name:H(p.read_bytes())for p in sorted(A.src.glob('*'))if p.is_file()}}

CM=np.ones((3,3),int)
def biggest(mask):
    obj,_=label(mask,structure=CM)
    z=np.bincount(obj.reshape(-1))
    return int(max(z[1:],default=0))
def paint():
    pal={};missing=[]
    ix,no=inventory()
    for f,i,meta in ix:
        p=A.jpgs/(f+'.jpg')
        if not p.is_file():missing.append(f);continue
        b=p.read_bytes()
        with Image.open(p) as src:
            assert src.width==600 and src.format=='JPEG',(str(p),src.size,src.format)
            w,h=src.size
            coords=tuple(map(int,(w*.03,h*.03,w*.97,h*.97)))
            q=np.asarray(src.convert('RGB').crop(coords).convert('HSV'))
        hue,s,v=(q[:,:,k] for k in range(3))
        base=(s>=80)&(v>=60)
        a,b,c=((hue>=lo)&(hue<=hi)&base for lo,hi in [(130,184),(138,176),(124,184)])
        g=(hue>=57)&(hue<=119)&base
        pal[f]=dict(yale_id=i,sha256=H(p.read_bytes()),dims=[w,h],crop=list(coords),meta=meta,
             blue_pixels=int(a.sum()),max_blue=biggest(a),max_blue_narrow=biggest(b),
             max_blue_cyan_inclusive=biggest(c),max_green=biggest(g))
    seq={0:[],1:[]}
    for f,rec in sorted(pal.items(),key=lambda z:H(z[1]['yale_id'].encode())):
        x=int(rec['max_blue']>=32)
        if len(seq[x])<6:seq[x].append(f)
    sample=sorted(seq[0]+seq[1],key=lambda z:H(('plate:'+pal[z]['yale_id']).encode()))
    return dict(all_expected=len(ix),missing_imgs=missing,skipped_foldout_or_not_unique_canvas=no,
                distinct_cases=pal,validation_worksheet=sample)
def parsed(v,mode):
    rows,meta,h=episodes(v)
    p0={}; labels=[];target_prose=defaultdict(list)
    for f,rr in rows.items():
        x=Counter()
        for q,k,st in rr:
            if mode=='split':st=st.replace(',','.')
            if mode=='join':st=st.replace(',','')
            for seg,frag in enumerate(D.split(st),1):
                parts=re.sub(r'<[^>]*>','',frag).strip().split('.')
                for i,w in enumerate(parts,1):
                    if not S.fullmatch(w):continue
                    if k=='P0':
                        x[w]+=1
                        if w=='key':target_prose[f].append([q,seg,i])
                    if w=='key' and k.startswith('L'):labels.append([f,q,k,seg,i])
        if x:p0[f]=x
    return p0,labels,target_prose,meta,h
QUESTIONS=[
 ('blue_main','max_blue',32),('blue_16','max_blue',16),('blue_64','max_blue',64),
 ('blue_narrow','max_blue_narrow',32),('blue_cyan_inclusive','max_blue_cyan_inclusive',32),
 ('green_negative','max_green',32)]
def contrast(palette,source):
    data=palette['distinct_cases']
    ix,missing=inventory()
    u0=[z[0]for z in ix]
    output={}
    for v in EDITIONS:
        def stats(p0,fs):
            observed=[f for f in fs if f in p0]
            return {'faces':len(observed),'n_words':sum(p0[f].total()for f in observed),
               'vocab':{k:{'count':sum(p0[f][k]for f in observed),
                           'n_faces':sum(p0[f][k]>0 for f in observed)}for k in VOC}}
        ed={}
        for mode in ('strict','split','join'):
            p0,l,t,m,h=parsed(v,mode)
            cat={}
            for name,k,threshold in QUESTIONS:
                fc={f:color[k]>=threshold for f,color in data.items()if f in p0}
                alt={}
                for bloc,span in [('all',list(fc)),('early',list(f for f in fc if ID(f)<=57)),('later',list(f for f in fc if ID(f)>57)),
                                  ('outside_author_illustration_catalogues',[f for f in fc if f in source['out_of_both_author_illustration_catalogues']])]:
                    y=[f for f in span if fc[f]]; n=[f for f in span if not fc[f]]
                    alt[bloc]=dict(with_color=stats(p0,y),without_color=stats(p0,n))
                if mode=='strict' and name=='blue_main':
                    strata=defaultdict(list)
                    for f in fc:
                        strata['/'.join(m[f].get(k,'?')for k in ('Q','H','L'))].append(f)
                    alt['by_quire_hand_currier']={s0:{'with_color':stats(p0,[f for f in fs if fc[f]]),
                        'without_color':stats(p0,[f for f in fs if not fc[f]])}
                        for s0,fs in sorted(strata.items())}
                pair=[]
                for f,p in sorted(fc.items()):
                    g=f[:-1]+'v'
                    if not f.endswith('r') or g not in fc or fc[g]==p:continue
                    if any(m[f].get(k) is None or m[f][k]!=m[g].get(k)for k in ('H','L')):continue
                    if any(m[z].get('I')!='H'for z in [f,g]):continue
                    yes,no=(f,g)if p else(g,f)
                    pair.append([yes,no,p0[yes]['key'],p0[yes].total(),p0[no]['key'],p0[no].total()])
                cbs=Counter((p>0,q>0)for f,g,p,a,q,b in pair)
                odds_losses=cbs[True,False]+cbs[False,True]
                alt['same_leaf_different_color_same_HL']={'n':len(pair),'rows':pair,'yes_only':cbs[True,False],
                   'no_only':cbs[False,True],'both':cbs[True,True],'neither':cbs[False,False]}
                cat[name]=alt
            ed[mode]=dict(observed=cat,key_original_locus_in_P0=t,key_separate_label_locus=l,
                          all_eligible_counts=stats(p0,u0),input_sha=h,author_four_named_p0={f:t.get(f,[])for f in NAMED})
        output[v]=ed
    return output
if __name__=='__main__':
    if A.only=='lexemes':
        o={}
        for v in EDITIONS:
            p0,l,t,m,h=parsed(v,'strict')
            o[v]=dict(key_separate_label_locus=l, named={f:t.get(f,[])for f in NAMED})
    elif A.only=='palette':o=paint()
    elif A.only=='original':o=calc_original()
    else:
        orig=calc_original(); pal=paint()
        o=dict(original=orig,palette=pal,transfer=contrast(pal,orig))
    print(json.dumps(o,sort_keys=True,ensure_ascii=False,indent=2))
