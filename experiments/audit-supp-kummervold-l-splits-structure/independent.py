#!/usr/bin/env python3
"""Check the printed Kummervold graph and public alignment, without check.py."""
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

PDF_SHA='a4b8d18c7077c38f32114c3237d4c597b2bbf0eb5f7a29cfed2e3bc395299f3d'
INPUTS={
 'main.pdf':PDF_SHA,
 'RF1b-sta.txt':'81c331b7d8e76761e27d350c3b37ccfbe192848e6c8a227bcb5d40fb29259b17',
 'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
}
# Graph read from Fig. 3a, counting wall segments, not point contacts.
CONTACT_CENTERS={'Q':'O','S':'OA','N':'A','L':'OA','O':'AKD','A':'KD','K':'CEY','D':'CEY','E':'CY'}
WALL={frozenset([a,b]) for a,bb in CONTACT_CENTERS.items() for b in bb}
GLIDE_BASE={'EO','EA','CO','CA','CY','YC'}
GLIDE={frozenset(a) for a in GLIDE_BASE}
assert len(WALL)==19 and len(GLIDE)==5 and WALL.isdisjoint(GLIDE)
EXIT=set('YLNS')
# Visible, listed code entries in the PDF's Supplementary Table 2, not estimates for unlisted forms.
STA_FOR={'Q':'D1','S':'C2 C3','O':'A1 E1 F2','A':'A3','K':'Q1 Q2 P1 P2 Qa Pa',
 'C':'K1 L1','CK':'U1 U2 T1 T2','E':'J1 K2 M1','D':'B1','Y':'A2','L':'B2 C1 B3','N':'F1 G1 H1 B4'}
EVA_FOR={'Q':'q','S':'s','O':'o i ii','A':'a','K':'k t p f','C':'ch sh','CK':'ckh cth cph cfh',
 'E':'e ee eee','D':'d','Y':'y','L':'l r m','N':'in iin iiin g'}
M={ed:{a:k for k,t in table.items() for a in t.split()} for ed,table in [('STA',STA_FOR),('EVA',EVA_FOR)]}
CHOICE=re.compile('|'.join(sorted(M['EVA'],key=lambda a:(-len(a),a))))
LINE=re.compile(r'<(f([1-9][0-9]*)[rv][0-9]*)\.([0-9]+),[^,>]P0>\s*(.*)')
PAIR=re.compile(r'(?:[A-Z][0-9a-z])+')
ALPHABET=re.compile(r'[a-z]+')
CLEAN_WEAK=re.compile(r'[a-z]+(?:,[a-z]+)*')
LEAVES_PDF=re.compile(rb'\bf([1-9][0-9]{0,2})[rv][0-9]*\b',re.I)
LR={'STA':{'B2','C1'},'EVA':{'l','r'}}
MM={'STA':'B3','EVA':'m'}

def digest(x):return hashlib.sha256(x.read_bytes()).hexdigest()

def lines(path,treatment,space='hold'):
    # Tokenize inline comments and words rather than replacing arbitrary bracket endings
    # with letter-like characters; opaque content in brackets must be ineligible.
    tok=re.compile(r'\[[^\[\]]*\]|<[^<>]*>|[.,]|[^<\[.,]+')
    for raw in path.read_text(encoding='latin-1').splitlines():
        mat=LINE.fullmatch(raw)
        if not mat:continue
        f,num,locus,body=mat.groups()
        cur=[]; words=[]; segments=[]
        def word():
            if cur:
                words.append(''.join(cur))
                cur.clear()
        def seg():
            word()
            if words:
                segments.append(tuple(words))
                words.clear()
        for item in tok.findall(body):
            if item in ('<->',*(('<~>',) if treatment=='ivtff' else ())):seg()
            elif item.startswith('<'):continue
            elif item=='.' or item==',' and space=='split':word()
            elif item!=',' or space!='join':cur.append(''.join(item.split()))
        seg()
        yield f,int(num),int(locus),tuple(segments)

@lru_cache(maxsize=None)
def scan(w,ed):
    m=M[ed]
    if ed=='STA':
        if not PAIR.fullmatch(w):return ()
        signs=re.findall(r'..',w)
        if any(s not in m for s in signs):return ()
        return tuple((s,m[s]) for s in signs)
    if not ALPHABET.fullmatch(w):return ()
    pairs=[]; offset=0
    while offset<len(w):
        h=CHOICE.match(w,offset)
        if not h:return ()
        s=h.group(0)
        pairs.append((s,m[s]));offset=h.end()
    return tuple(pairs)

def ok(a,b,dir=False):
    ab=frozenset((a,b))
    return a==b or ab in WALL or ((a+b in GLIDE_BASE) if dir else (ab in GLIDE))

@lru_cache(maxsize=None)
def inspect(units,ed):
    letters=[]; indices={}
    for i,(s,mp) in enumerate(units):
        letters.extend(mp)
        indices[len(letters)-1]=i+1
    pairs=list(zip(letters,letters[1:]))
    invalid=[j for j,(a,b) in enumerate(pairs) if not ok(a,b)]
    od=Counter(words=1,steps=len(pairs),nonself=sum(a!=b for a,b in pairs),off=len(invalid),
      allowed_wall_or_self=sum(a==b or frozenset((a,b)) in WALL for a,b in pairs),
      directed_off=sum(not ok(a,b,True) for a,b in pairs),
      after_lclass=sum(letters[j]=='L' for j in invalid),
      lr_off=sum(j in indices and units[indices[j]-1][0] in LR[ed] for j in invalid),
      raw=not invalid,raw_s=not invalid and letters[-1] in EXIT,
      raw_direct=all(ok(a,b,True) for a,b in pairs),
      raw_nonexit_first_yln=len(units)>1 and not invalid and letters[-1] in 'YLN' and
                             all(k not in 'YLN' for k in letters[:-1]))
    # Only changes to written boundary at the violation; both resulting words must end at a legal exit.
    if all(j in indices for j in invalid):
        seams=[indices[j] for j in invalid]
        sub=[units[a:b] for a,b in zip([0,*seams],[*seams,len(units)])]
        if all(len(u)>=2 and u[-1][-1][-1] in EXIT for u in sub):
            if len(seams)==1:
                i,=seams
                s,mp=units[i-1]
                if s in LR[ed]:
                    od['lr_one']=1
                    repair=('l/r',sum(len(c[0]) for c in units[:i]))
                elif s==MM[ed]:
                    od['m_one']=1
                    repair=None
                elif mp[-1] in 'YNS':
                    od['yns_one']=1
                    repair=('Y/N/S',sum(len(c[0]) for c in units[:i]))
                else:
                    repair=None
                return od,repair
            if len(seams)>=2 and all(units[j-1][0] in LR[ed] for j in seams):
                od['lr_multi_'+str(len(seams))]=1
    return od,None

def measure(path,ed,excluded,treatment,space='hold'):
    tally=Counter(); anchors={}; sides=set(); all_sides=set(); positive=Counter()
    for f,num,line,spans in lines(path,treatment,space):
        if num in excluded:continue
        tally['rows']+=1
        all_sides.add(f)
        slot=0
        for words in spans:
            scans=[scan(w,ed) for w in words]
            for left,right in zip(scans,scans[1:]):
                if not (len(left)>=2 and len(right)>=2):continue
                if not all(inspect(w,ed)[0]['raw_s'] for w in [left,right]):continue
                ch,cls=left[-1]
                k='l/r' if ch in LR[ed] else 'm' if ch==MM[ed] else cls[-1]
                positive[k+'/paired']+=1
                if not ok(cls[-1],right[0][-1][0]):
                    positive[k+'/off_after_fusing_known_boundary']+=1
            for i,units in enumerate(scans):
                slot+=1
                tally['before_filter']+=1
                if not units:
                    tally['excluded_slots']+=1
                    continue
                sides.add(f)
                record,cut=inspect(units,ed)
                tally.update(record)
                if cut and 0<i<len(scans)-1 and scans[i-1] and scans[i+1]:
                    anchors[(f,line,slot)]=(*words[i-1:i+2],*cut)
    tally['sides']=len(sides)
    tally['sides_before_filter']=len(all_sides)
    for k,v in positive.items():
        tally['known_dot_'+k]=v
    return dict(sorted(tally.items())),anchors

def line_candidates(p,treatment):
    # Build substrings with explicit original boundaries, ending at illegible signs
    # or drawings; word starts remain marked even when intervening space is weak.
    ds={}
    for f,n,locus,segments in lines(p,treatment):
        runs=[]
        for s in segments:
            steps=[]; bs={}; pos=0
            for w in s:
                if not CLEAN_WEAK.fullmatch(w):
                    if steps:runs.append((''.join(steps),dict(bs)))
                    steps.clear(); bs.clear();pos=0
                    continue
                bs[pos]='strong'
                for j,sub in enumerate(w.split(',')):
                    if j:bs[pos]='weak'
                    steps.append(sub);pos+=len(sub)
            if steps:
                bs[pos]='strong'
                runs.append((''.join(steps),bs))
        ds[f,locus]=runs
    return ds

def align(a,ds,key):
    le,mid,ri,kind,index=a
    expect=le+mid+ri
    if key not in ds:return 'absent',()
    found=[]
    for content,mark in ds[key]:
        for m in re.finditer(f'(?={re.escape(expect)})',content):
            l=m.start()+len(le); r=l+len(mid)
            if any(mark.get(x)!='strong' for x in [m.start(),l,r,m.start()+len(expect)]):continue
            found.append((mark.get(l+index,'joined'),tuple(j-l for j in mark if l<j<r and j!=l+index)))
    if len(found)==1:return found[0]
    return ('no_exact' if not found else 'ambiguous'),()

def ai(a,ds):
    out=Counter()
    rows={}
    for loc,record in a.items():
        c={}
        for ed,s in ds.items():
            t,j=align(record,s,loc[:2]);c[ed]=(t,j)
            out[(record[3],ed,t)]+=1
            if j and t in ('joined','strong','weak'):
                out[(record[3],ed,'additional_offsets_among_'+t)]+=1
        rows[loc]=c
    return out,rows

def keyed(o):
    return {('/'.join(k) if not isinstance(k,str) else k):v for k,v in sorted(o.items())}

def check():
    base=Path(sys.argv[1])
    snap=Path(sys.argv[2])
    for n,h in INPUTS.items():
        assert digest(base/n)==h,n
    pdf=subprocess.check_output(['pdftotext','-layout',str(base/'main.pdf'),'-'])
    excluded={int(v) for v in LEAVES_PDF.findall(pdf)}
    frozen=json.loads((snap/'results.json').read_text())
    assert excluded==set(frozen['public_scope_exclusions'])
    assert {''.join(v) for edge in WALL|GLIDE for v in product(edge,edge) if len(set(v))==2}==set(frozen['exact_graph_edges_undirected'])
    pack={}
    for treatment in ['as-released','ivtff']:
        full={}
        x={}
        for file,ed in [('RF1b-sta.txt','STA'),('ZL3b-n.txt','EVA'),('IT2a-n.txt','EVA'),('RF1b-er.txt','EVA')]:
            res,anchors=measure(base/file,ed,excluded,treatment)
            full[file]=res
            x[file]=anchors
        ds={ed:line_candidates(base/file,treatment) for ed,file in [('IT2a','IT2a-n.txt'),('RF1b-EVA','RF1b-er.txt')]}
        a=x['ZL3b-n.txt']
        c,crows=ai(a,ds)
        both=Counter()
        for loc,ed in crows.items():
            if a[loc][3]!='l/r':continue
            both[(ed['IT2a'][0],ed['RF1b-EVA'][0])]+=1
        pack[treatment]={'corpora':full,'cross_exact_candidates':dict(Counter(v[3] for v in a.values())),
            'cross_counts':keyed(c),'joint_literal_lr_status':keyed(both)}
        if treatment=='as-released':
            fm={'RF1b-sta.txt':'RF1b-STA','ZL3b-n.txt':'ZL3b','IT2a-n.txt':'IT2a','RF1b-er.txt':'RF1b-EVA'}
            hk={'steps':'steps','nonself':'nonself_steps','off':'bad_steps','lr_off':'off_after_literal_l_r',
                'lr_one':'onecut_after_l_r','lr_multi_2':'twocut_after_l_r','before_filter':'transcribed_slots_before_filter',
                'raw':'raw_path','raw_direct':'raw_path_directed_shortcuts','raw_s':'raw_and_permissive_final',
                'words':'eligible_written_slots','raw_nonexit_first_yln':'raw_exit_stops_and_starts_elsewhere_among_2plus'}
            for name,fn in fm.items():
                expected=frozen['corpus'][fn]['primary_uncited_leaves_P0']['core']
                for h,fz in hk.items():assert full[name].get(h)==expected[fz],(name,h,full[name].get(h),expected[fz])
            pos=frozen['corpus']['RF1b-STA']['primary_uncited_leaves_P0']['known_strong_boundaries_glued_positives']
            for code,match in [('l/r','l_r'),('m','m'),('N','N'),('S','S'),('Y','Y')]:
                for check_key,expected_key in [('paired','positive_known_strong_graph_valid_pairs'),
                                              ('off_after_fusing_known_boundary','artificial_fusion_violates_graph')]:
                    assert full['RF1b-sta.txt'].get('known_dot_'+code+'/'+check_key,0)==pos[match].get(expected_key,0)
            for o in frozen['cross_eva']['candidate_positions']:
                key=o['face'],o['line'],o['pos']
                exact=a[key]
                assert exact[:3]==tuple(o[k] for k in ['left','unit','right'])
                assert exact[-1]==o['raw_cut_index']
                for ed,out in o['compare'].items():
                    ts,other=crows[key][ed]
                    gg={'no_exact':'no_anchored_exact_window','joined':'same_join_at_cut','strong':'strong_split_at_cut',
                      'weak':'weak_split_at_cut','ambiguous':'multiple_anchored_exact_windows','absent':'absent_locus'}
                    assert out['state']==gg[ts],(key,ed,out,ts)
                    assert tuple(out.get('other_internal_cuts',[]))==other,(key,ed,out,other)
            assert len(a)==len(frozen['cross_eva']['candidate_positions'])
    pack['ZL3b_tilde_drawing_marker_rows']=[raw.split('>')[0][1:].split(',')[0] for raw in
        (base/'ZL3b-n.txt').read_text(encoding="latin-1").splitlines() if '<~>' in raw]
    pack['caveat']='All cross states refer to the specified exact target offset. A joined target can have a different internal division. No transcriber or manuscript semantics inferred.'
    print(json.dumps(pack,sort_keys=True,indent=2))

if __name__=='__main__':
    check()
