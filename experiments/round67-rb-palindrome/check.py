"""Fixed paired shape test. Does not infer a meaning or report generic languages."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from fractions import Fraction
from argparse import ArgumentParser
import json
import re

HOME=Path(__file__).resolve().parent
PRED=re.compile(r'qok([a-z]{1,8})y\Z')
TOK=re.compile(r'[a-z]+\Z')
BODY=re.compile(r'^<(f\d+[a-z]*[0-9]*)\.(\d+),(.)([A-Z][a-z0-9])>\s*(.*)$')
PAGE=re.compile(r'^<(f[^.>,]+)>\s*(?:<!(.*?)>)?\s*$')
VARS=re.compile(r'\$([A-Z])=([^ >]+)')
CLEAN=re.compile(r'<![^>]*>|<[%$]>|<@[A-Z]=[^>]*>')
DRAW=re.compile(r'<[-~]>')
LABEL_TYPES=set('La Lc Lf Ln Lp Ls Lt Lz'.split())
ALL=set(('qokeedy','qokedy','choldaiin','sholdaiin','chol','daiin','chol.daiin','okeedo','oteedo',
     'otoopo','eeoldoee','oldaiin','eeoldaii','oldoee'))
FORMATS={'full_t_o':lambda s:'ot'+s+'o','keep_k_o':lambda s:'ok'+s+'o',
         't_keep_y':lambda s:'ot'+s+'y','keep_k_y':lambda s:'ok'+s+'y'}

@dataclass(frozen=True)
class Row:
    f:str; position:int; type:str; text:str; scribe:str; sector:str; language:str
    @property
    def ref(self):
        return f'{self.f}.{self.position}'
    @property
    def late(self):
        return int(re.match(r'^f(\d+)',self.f)[1])>=57

def parse(text):
    state={}; selected=[]; current=None
    for x in text.splitlines():
        if x.startswith('#') or not x.strip(): continue
        if x.startswith('/'):
            raise ValueError('Unexpected wrapped IVTFF row')
        if m:=PAGE.fullmatch(x):
            current=m[1]
            state=dict(VARS.findall(m[2] or ''))
            continue
        if m:=BODY.fullmatch(x):
            f,k,fake,t,p=m.groups()
            assert f==current,(f,current)
            if fake=='!': continue
            state.update(re.findall(r'<@([A-Z])=([^>]+)>',p))
            selected.append(Row(f,int(k),t,CLEAN.sub('',p).strip(),state.get('H','?'),state.get('I','?'),state.get('L','?')))
    return selected

def segments(row,spacing):
    for seq in DRAW.split(row.text):
        if spacing=='split': seq=seq.replace(',','.')
        elif spacing=='join': seq=seq.replace(',','')
        elif spacing!='strict': raise ValueError(spacing)
        yield [x if TOK.fullmatch(x) else None for x in seq.split('.') if x]

def lookup(x,t,s):
    return t=='P0' and x.type=='P0' or t=='Lbl' and x.type in (LABEL_TYPES|({'L0'} if s else set()))

def roles(rows,spacing,labels0,start):
    out={i:[] for i in ('P0','Lbl')}
    for a in rows:
        if start!='all' and a.late!=(start=='late'): continue
        for kind in out:
            if not lookup(a,kind,labels0): continue
            for sub in segments(a,spacing):
                out[kind].extend((a,w) for w in sub if w)
    return out

def fixed_strings(rows,spacing):
    matches={}
    for row in rows:
        for seg in segments(row,spacing):
            words=[x for x in seg if x]
            hits=Counter(x for x in words if x in ALL)
            hits['chol.daiin']+=sum(a=='chol' and b=='daiin' for a,b in zip(seg,seg[1:]))
            for x,n in hits.items():
                if n<=0:continue
                d=matches.setdefault(x,{'P0':Counter(),'L_primary':Counter(),'L0':Counter(),'other':Counter(),'locations':[],'num_loci':0,'P0_by_currier':Counter()})
                if row.type=='P0':kind='P0';d['P0_by_currier'][row.language]+=n
                elif row.type in LABEL_TYPES:kind='L_primary'
                elif row.type=='L0':kind='L0'
                else:kind='other'
                d[kind][row.type]+=n
                d['num_loci']+=1
                if x not in ('chol','daiin','qokeedy','qokedy') or len(d['locations'])<12:
                    d['locations'].append([row.ref,row.type,n])
    return {w:matches.get(w,{}) for w in sorted(ALL)}

def transfer(rs):
    source=[]; allp=set()
    lab=[]
    for a,w in rs['P0']:
        allp.add(a.f)
        if m:=PRED.fullmatch(w): source.append((a,w,m[1]))
    for a,w in rs['Lbl']:
        lab.append((a,w))
    source_stems=set(z for a,w,z in source)
    source_folios=defaultdict(set)
    labels_idx=defaultdict(list)
    for a,w,z in source:source_folios[a.f].add(z)
    for a,w in lab:labels_idx[w].append(a)
    shared_faces=allp & {a.f for a,w in lab}
    same_n=sum(len(source_folios[f]) for f in shared_faces)
    output={}
    for name,cvt in FORMATS.items():
        data=[]
        for stem in sorted(source_stems):
            predicted=cvt(stem)
            yy=labels_idx.get(predicted,[])
            if yy:
                data.append({'stem':stem,'predicted':predicted,
                            'locations':sorted(a.ref for a in yy),
                            'same_face':sorted(a.ref for a in yy if stem in source_folios[a.f]),
                            'input_location_count':len({a.ref for a,w,z in source if z==stem}),
                            'first_input_locations':sorted({a.ref for a,w,z in source if z==stem})[:8]})
        output[name]={'source_types_with_any_exact_label':len(data),
                      'label_tokens_matched':sum(len(a['locations']) for a in data),
                      'same_face_label_tokens':sum(len(a['same_face']) for a in data),
                      'source_face_type_pairs_matched':sum(len({x.split('.')[0] for x in a['same_face']}) for a in data),
                      'matched':data}
    # Fixed logical inverse creates at most one source type for each label.
    reverse={}
    for kind,cvt in FORMATS.items():
        pref=cvt('')[0:2]; end=cvt('')[-1]
        opp=[(a,w) for a,w in lab if w.startswith(pref) and w.endswith(end) and 1<=len(w[2:-1])<=8]
        reverse[kind]={'label_opportunity_tokens':len(opp),'label_opportunity_types':len({w for a,w in opp})}
    return {'source_eligible_tokens':len(source),'source_eligible_types':len(source_stems),'P0_and_label_faces':len(shared_faces),
            'source_face_type_pairs_eligible':same_n,'label_tokens':len(lab),'P0_tokens':len(rs['P0']),
            'q_starts_labels':sum(w.startswith('q') for a,w in lab),'q_starts_P0':sum(w.startswith('q') for a,w in rs['P0']),
            'tests':output,'reverse_opportunity':reverse}

def reflect(x):
    return [(i+1,a,b) for i,(a,b) in enumerate(zip(x,x[::-1])) if i<len(x)//2 and a!=b]

def map_conflict(xs):
    links=defaultdict(set)
    for x in xs:
        for i,(a,b) in enumerate(zip(x,x[::-1])):
            links[a].add(b)
    return {k:sorted(v) for k,v in sorted(links.items()) if len(v)>1}

def base_prediction():
    roots=('oteedo','eeoldoee','otoopo','okeedo')
    return {'published_examples':{'ot+eed+o':'qo+k+eed+y','ee+ol+d+oee':'ch+ol+d+aiin'},
            'reflections':{x:reflect(x) for x in roots},
            'joint_involution_conflict_first_two':map_conflict(roots[:2]),
            'common_equivalence_allowed':'t/d/l/p'}
def compare_mirror(items,transform):
    buckets=defaultdict(lambda:(Counter(),Counter()))
    obs=0; n=0; examples=[]
    for x,w in items:
        if not 5<=len(w)<=12: continue
        d=len(w)//2
        u=transform(w[:d][::-1]);v=transform(w[-d:])
        n+=1
        if u==v:
            obs+=1
            if len(examples)<15: examples.append((x.ref,w))
        l,r=buckets[(x.scribe,x.sector,len(w))]
        l[u]+=1;r[v]+=1
    exp=sum((Fraction(sum(k*r[x] for x,k in l.items()),sum(l.values())) for l,r in buckets.values()),Fraction())
    return {'observed':obs,'eligible':n,'expected_fixed_halves':float(exp),
            'bucket_count':len(buckets),'first_examples':examples}

def hist(rows):
    assert len(rows)==5 and all(len(r)==5 for r in rows)
    mat=''.join(rows)
    tr=[''.join(row[i] for row in rows) for i in range(5)]
    return {'rows':rows,'cols':tr,'transpose_mismatch_cells':sum(x!=y for x,y in zip(mat,''.join(tr))),
            'half_turn_mismatch_cells':sum(x!=y for x,y in zip(mat,mat[::-1])),
            'center':mat[12]}
def main():
    p=ArgumentParser();p.add_argument('--inputs',type=Path,default=HOME.parent);args=p.parse_args()
    info=json.loads((HOME/'sources.json').read_text())
    out={}
    for nm,obj in info.items():
        if not 'path' in obj: continue
        raw=(args.inputs/obj['path']).read_bytes()
        assert sha256(raw).hexdigest()==obj['sha256'],nm
        d=parse(raw.decode('utf-8-sig'))
        out[nm]={'fixed':{s:fixed_strings(d,s) for s in ('strict','split','join')},
                 'transfers':{},'mirror':{}}
        for sp in ('strict','split','join'):
            for l0 in (False,True):
                for w in ('all','early','late'):
                    k=f'{sp}/{int(l0)}/{w}'
                    ctx=roles(d,sp,l0,w)
                    out[nm]['transfers'][k]=transfer(ctx)
                    if sp=='strict' and l0 is False:
                        out[nm]['mirror'][w]={r:{'identity':compare_mirror(v,lambda x:x),
                                                 'join_tdlp':compare_mirror(v,lambda x:re.sub('[tdlp]','d',x))}
                                               for r,v in ctx.items()}
    print(json.dumps({'shapes':base_prediction(),'editions':out,
                      'historical':{'Magdalene_F_3_21_photo':hist('sator arepo tenet opera rotas'.split()),
                                    'Egerton_catalogue_as_grid':hist('sator arepo tenet spera rotas'.split())}},
                     ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
