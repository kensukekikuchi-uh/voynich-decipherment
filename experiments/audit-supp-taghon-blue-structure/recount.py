"""Independent recount of R71 on pinned manuscript, map, and manuscript-report inputs."""
import argparse, csv, json, math, re
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import numpy as np
from PIL import Image

def digest(p):return sha256(p.read_bytes()).hexdigest()

def largest_runs(pixels):
    # Run-length component tracking, separate from the frozen SciPy routine.
    # Two consecutive rows join on overlapping endpoints or a 1-pixel offset.
    parents={}; weights={}
    stamp=0
    def find(c):
        while parents[c]!=c:
            parents[c]=parents[parents[c]]
            c=parents[c]
        return c
    prior=[]
    for row in pixels:
        padded=np.r_[False,row,False]
        edges=np.flatnonzero(padded[1:] != padded[:-1])
        now=[]
        it=0
        for l,r in zip(edges[::2],edges[1::2]):
            u=stamp; stamp+=1
            parents[u]=u; weights[u]=int(r-l)
            while it<len(prior) and prior[it][1]<l:it+=1
            j=it
            while j<len(prior) and prior[j][0]<=r:
                _,_,v=prior[j]; a,b=find(u),find(v)
                if a!=b:
                    parents[b]=a
                    weights[a]+=weights.pop(b)
                j+=1
            now.append((l,r,u))
        prior=now
    return max(weights.values(),default=0)

def measure(path):
    with Image.open(path) as img:
        assert img.width==600 and img.format=="JPEG"
        w,h=img.size
        bbox=(int(0.03*w),int(0.03*h),int(0.97*w),int(0.97*h))
        vals=np.asarray(img.convert("RGB").crop(bbox).convert("HSV"))
    H,S,V=vals[:,:,0],vals[:,:,1],vals[:,:,2]
    base=(S>=80)&(V>=60)
    def range_stats(a,b):
        r=(H>=a)&(H<=b)&base
        return largest_runs(r),int(np.count_nonzero(r))
    a,ap=range_stats(130,184);b,bp=range_stats(138,176); c,cp=range_stats(124,184); g,gp=range_stats(57,119)
    return dict(sha256=digest(path),dims=[w,h],crop=list(bbox),blue_pixels=ap,
                max_blue=a,max_blue_narrow=b,max_blue_cyan_inclusive=c,max_green=g), dict(narrow_pixels=bp,cyan_inclusive_pixels=cp,green_pixels=gp)

def parse_transcript(path):
    rows=defaultdict(list); pages={}
    for raw in path.read_text().splitlines():
        if not raw.startswith('<f'):continue
        h,_,body=raw[1:].partition(">")
        f,sep,k=h.partition('.')
        if not re.fullmatch(r'f\d+[rv]\d*', f):continue
        if not sep:
            pages[f]={a:b for a,b in re.findall(r'\$(\w)=([^ <>]+)',body)}
        elif ',' in k:
            line,kind=k.split(',',1)
            if line.isdecimal() and len(kind)==3 and kind[1].isupper():
                rows[f].append((int(line),kind[-2:],body.lstrip()))
    return rows,pages

def tokrows(rows,mode,allow_label_scope):
    corp={}; cites=defaultdict(list); labels=[]
    for face,rr in rows.items():
        result=Counter()
        for number,role,line in rr:
            if role!='P0' and not role.startswith('L'):
                continue
            if mode=='split':line=line.replace(',','.')
            elif mode=='join':line=line.replace(',','')
            for idx,block in enumerate(re.split(r'<[-~]>',line),1):
                # Remove editorial notes outside editorial breaks.
                body=''.join(s for s in re.split(r'(<[^>]*>)',block) if not s.startswith('<'))
                for j,w in enumerate(body.strip().split('.'),1):
                    if not re.fullmatch('[a-z]+',w): continue
                    if role=='P0':
                        result[w]+=1
                        if w=='key':cites[face].append([number,idx,j])
                    else:
                        labels.append([face,number,role,idx,j,w,face in allow_label_scope])
        if result:
            corp[face]=result
    return corp,cites,labels

def stat(u,end):
    r=[u[f] for f in end if f in u]
    return dict(faces=len(r),n_words=sum(q.total() for q in r),vocab={x:dict(count=sum(q[x] for q in r),n_faces=sum(q[x]>0 for q in r)) for x in ('key','keey','okey')})

def main():
    p=argparse.ArgumentParser()
    for label in ('base','pack','cache'):
        p.add_argument(label,type=Path)
    a=p.parse_args()
    r=a.cache/'source'
    target=json.loads((a.pack/'RESULT.json').read_text())
    assert [largest_runs(np.asarray(v,bool)) for v in [[[0,1,0],[1,0,1],[0,1,0]],[[1,1,0,0],[0,0,0,1]]]]==[4,2]
    check={}
    for name,sha in target['original']['published_files_sha'].items():
        check[name]=digest(r/name)
        assert check[name]==sha
    pdf=digest(a.cache/'mccrone.pdf')
    assert pdf=='99aab11b73599e24d8391d24a36f45fed90c70dfc21861e0773e0bbff58af78b'
    assert digest(a.cache/'blind.png')=='d510e6029f6f2926e35d37e0ee39145a1ee811c4f4712c09271899749a404988'
    jd=lambda n:json.loads((r/n).read_text())
    nlp=jd('voynich_nlp.json')
    pldata=jd('plant_analysis.json')
    coldata=jd('color_crossref.json')
    plants=set(pldata['plant_features'])
    flowers={f for f,labels in pldata['plant_features'].items() if 'blue_flowers' in labels}
    tags=set(coldata['color_tags'])
    blue={f for f,v in coldata['color_tags'].items() if 'B' in v}
    orig_locs={}
    for item in nlp['sentences']:
        orig_locs.setdefault(item['folio'],[]).extend(item['words'])
    hits={f:ws.count('key') for f,ws in orig_locs.items() if 'key' in ws}
    ctr_tags={f for f in tags if f in orig_locs and nlp['metadata'][f].get('illustration')=='H' and orig_locs[f]}
    def tally(group):
        return [len(group),sum(len(orig_locs.get(k,[])) for k in group),sum(hits.get(k,0) for k in group),
                {k:hits[k] for k in group if k in hits}]
    joint=[]
    for tag,yes,no in [('flower',flowers,plants-flowers),('paint',blue & ctr_tags,ctr_tags-blue)]:
        x=tally(yes); y=tally(no)
        Z=target['original']['classes'][tag]
        assert x==[Z['positive_n'],Z['positive_words'],sum(Z['positive_hits'].values()),Z['positive_hits']]
        assert y==[Z['negative_n'],Z['negative_words'],sum(Z['negative_hits'].values()),Z['negative_hits']]
        joint.append((x,y))
    assert flowers <= blue and joint[0][0][-1]==joint[1][0][-1]=={'f38v':2,'f47v':1}
    assert tags-ctr_tags=={'f65r'} and len(tags)==126
    f,b=joint
    report_flower_log2=math.log2((f[0][2]/f[0][1])/(.5/f[1][1]))
    report_paint=(b[0][2]/(b[0][2]+b[1][2]))/(b[0][0]/len(tags))
    b_h_only=(b[0][2]/(b[0][2]+b[1][2]))/(b[0][0]/len(ctr_tags))
    word_rate=(b[0][2]/b[0][1])/(b[1][2]/b[1][1])
    assert abs(report_flower_log2-4.314551430278547)<1e-13 and abs(report_paint-2.52)<1e-13
    assert abs(word_rate-5.0016)<1e-12 and abs(b_h_only-2.5)<1e-12
    # Inspect the source programs as canonical hashed bytes only, never execute them.
    orig_h_lines={}
    for name in sorted(hits):
        found=[]
        for s in nlp['sentences']:
            if s['folio']!=name or 'key' not in s['words']:continue
            for j,l in enumerate(s['raw_lines'],1):
                if 'key' in l.split():found.append([s['unit'],j,[i+1 for i,w in enumerate(l.split()) if w=='key']])
        orig_h_lines[name]=found
    assert sum(hits.values())==15
    tagged_only_relax={f:[hits[f],b[0][2]-hits[f],b[0][2]+b[1][2]-hits[f]] for f in b[0][-1]}
    originals=dict(sets={'plants':len(plants),'paint_tagged':len(tags),'intersection':len(plants&tags),'h_with_text_tagged':len(ctr_tags),'positive_overlap':len(flowers&blue)},
                    flowers=[f[0],f[1]], paint=[b[0],b[1]],full_corps_key=sum(hits.values()),
                    source_log2_flower=report_flower_log2,source_paint=report_paint,rates_only_H_face_fraction=b_h_only,
                    rate_actual_tokens_paint=word_rate,raw_sourced_positions=orig_h_lines,
                    omit_positive_face_as_diagnostic=tagged_only_relax)

    mfile=a.base/'calendar/yale-manifest.json'
    assert digest(mfile)=='317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'
    pages=json.loads(mfile.read_text())
    iiif=defaultdict(set); labs=defaultdict(list)
    for layer in pages['items']:
        name=layer['label']['none'][0]
        if re.fullmatch(r'\d+[rv]',name):
            pics=[m['body']['id'] for page in layer['items'] for m in page['items']]
            r0={re.search(r'/iiif/2/(\d+)/',x)[1] for x in pics}
            iiif['f'+name].update(r0)
            labs['f'+name].append(len(pics))
    paths=dict(ZL=('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
               IT=('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
               RF=('calendar/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'))
    editions={}
    for k,(path,h) in paths.items():
        fpath=a.base/path
        assert digest(fpath)==h
        editions[k]=parse_transcript(fpath)
    zrows,zmeta=editions['ZL']
    herbals={f for f,m in zmeta.items() if m.get('I')=='H' and any(kind=='P0' for _,kind,_ in zrows[f])}
    chosen=sorted(f for f in herbals if len(iiif[f])==1)
    assert (len(herbals),len(chosen))==(128,119) and all(labs[f]==[1] for f in chosen)
    assert set(chosen)==set(target['palette']['distinct_cases'])
    assert herbals-set(chosen)==set(target['palette']['skipped_foldout_or_not_unique_canvas'])
    measured={}
    for f in chosen:
        met,_=measure(a.cache/'yale'/f'{f}.jpg')
        expected=target['palette']['distinct_cases'][f]
        assert all(met[k]==expected[k] for k in met) and expected['meta']==zmeta[f] and expected['yale_id'] in iiif[f]
        measured[f]=met
    optical_source_overlap={n:dict(Counter('manual:'+str(f in tag)+';optical:'+str(measured[f]['max_blue']>=32)
        for f in chosen if f in universe)) for n,tag,universe in [('flower', flowers, plants),('paint', blue, tags)]}
    C=['max_blue','max_green']
    co=Counter(''.join('+' if m[k]>=32 else '-' for k in C) for m in measured.values())
    refkeys=[('blue_main','max_blue',32),('blue_16','max_blue',16),('blue_64','max_blue',64),
             ('blue_narrow','max_blue_narrow',32),('blue_cyan_inclusive','max_blue_cyan_inclusive',32),('green_negative','max_green',32)]
    test={}
    for e,(rows,meta) in editions.items():
        test[e]={}
        for mode in ('strict','split','join'):
            d,locs,l=tokrows(rows,mode,set(chosen))
            frozen=target['transfer'][e][mode]
            assert dict(locs)==frozen['key_original_locus_in_P0'] and sum(q[5]=='key' for q in l)==0
            label_tallies=dict(all_ms_total=len(l),in_119_photo_scope=sum(q[6] for q in l),all_ms_loci=len({(q[0],q[1],q[2]) for q in l}),
                               by_ivtff_role=dict(Counter(q[2] for q in l)))
            checks={}
            for key,chan,size in refkeys:
                scoring={f: m[chan]>=size for f,m in measured.items() if f in d}
                yes=[k for k,c in scoring.items() if c]; no=[k for k,c in scoring.items() if not c]
                pair=[]
                for f in sorted(scoring):
                    v=f[:-1]+'v'
                    if not f.endswith('r') or v not in scoring or scoring[v]==scoring[f]:continue
                    a1,a2=meta[f],meta[v]
                    if any(k not in a1 or a1[k]!=a2.get(k) for k in ('H','L')) or {a1.get('I'),a2.get('I')}!={'H'}:continue
                    assert a1['H'] not in ('','?') and a1['L'] in ('A','B')
                    b,g=(f,v) if scoring[f] else (v,f)
                    pair.append([b,g,d[b]['key'],d[b].total(),d[g]['key'],d[g].total()])
                Y,N=stat(d,yes),stat(d,no)
                expected=frozen['observed'][key]
                assert Y==expected['all']['with_color'] and N==expected['all']['without_color']
                assert pair==expected['same_leaf_different_color_same_HL']['rows']
                checks[key]=dict(yes=Y,no=N,n_pairs=len(pair),hits_on_paired_leaves=[q for q in pair if q[2] or q[4]],
                  outside_both_illustration_catalogues=stat(d,[f for f in scoring if f not in plants|tags]))
            # Study's primary strict pairs did not silently include matching unknowns.
            test[e][mode]=dict(color=checks,labels=label_tallies,p0_whole_key_loci=dict(locs))

    controls={}
    for face,path in [('f26r',a.cache/'yale/f26r.jpg'),('f78r',a.cache/'f78r-600.jpg')]:
        score,detail=measure(path)
        prior=json.loads((a.pack/'PIGMENT-CONTROLS.json').read_text())[face]
        assert score['blue_pixels']==prior['blue_pixels'] and score['max_blue']==prior['max_h_component']
        assert score['sha256']==prior['sha256'] and score['dims']==prior['pixels']
        for e,(rows,_) in editions.items():
            words=[]
            for num,kind,l in rows[face]:
                # Join unimportant metadata, not the word groups split by the artwork.
                pcs=re.split(r'<[-~]>',l.strip())
                words.extend(t for part in pcs for t in re.sub(r'<[^>]*>','',part).split('.') if re.fullmatch('[a-z]+',t))
            assert prior['lexemes'][e]=={'clean_all_groups':len(words),'key':words.count('key')}
        controls[face]=dict(score=score,detail=detail)
    outside=set(chosen)-(plants|tags)
    out=dict(hashes=check,pdf_sha256=pdf,original=originals,colour_overlap=dict(co),optical_source_overlap=optical_source_overlap,all_scored=len(chosen),
      inventory_same_manifest_data=True,palette_compare={'matches':len(measured),'blank_or_missing':len(chosen)-len(measured)},
      test=test, controls=controls,
      outside_both_illustration_catalogues_artist_training_text={k:len(orig_locs.get(k,[])) for k in sorted(outside)},
      f47_pair_optical={f:measured[f] for f in ['f47r','f47v','f38r','f38v']})
    print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':main()
