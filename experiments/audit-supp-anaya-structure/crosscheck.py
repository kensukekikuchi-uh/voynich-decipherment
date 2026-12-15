#!/usr/bin/env python3
"""Separate parser for Anaya audit; outputs counts and only the fixed example loci."""
import argparse,hashlib,re,collections,json,unicodedata
from xml.etree import ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

p=argparse.ArgumentParser();p.add_argument('research_root');p.add_argument('cappelli');args=p.parse_args();root=Path(args.research_root)
paths={
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'RF':('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
 'GC':('calendar/GC2a-n.txt','b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'),
 'CD':('calendar/CD2a-n.txt','edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5'),
}
fixed=list(zip(('f70v2','f70v1','f71r','f71v','f72r1','f72r2','f72r3','f72v3','f72v2','f72v1','f73r','f73v'),
               ((2,20),(2,11),(2,11),(2,11),(2,11),(7,21),(2,13),(2,19),(2,19),(2,21),(6,21),(6,21))))
S={(f,i)for f,(a,b)in fixed for i in range(a,b+1)};assert len(S)==174

def scrub(l):
    l=l.strip();l=l.replace('<->','.').replace('<~>','.')
    return re.sub(r'<([^<>]+)>',lambda m:'' if m[1].startswith(('!','@H=')) or m[1] in ('%','$') else '?',l)

def summarize(v,pin):
    f,expected=pin; b=(root/f).read_bytes();assert hashlib.sha256(b).hexdigest()==expected
    # Parse header and field separately; prove first inter-Cc set equals frozen range.
    A={}; C=collections.defaultdict(list)
    for ln in b.decode('latin1').splitlines():
        if not ln.startswith('<f') or '>'not in ln: continue
        head,w=ln[1:].split('>',1)
        m=re.fullmatch(r'(f\w+)\.(\d+),.(\w{2})',head)
        if m:
            page,n,typ=m.groups(); k=page,int(n);assert k not in A
            A[k]=(typ,scrub(w));C[page].append((k,typ))
    start,end=('4','9') if v in ('GC','CD') else ('q','y')
    al='[A-Z0-9]+' if v=='CD' else '[a-zA-Z0-9]+' if v=='GC' else '[a-z]+'
    intern={}
    for f,ls in C.items():
        if f not in {x[0]for x in fixed}:continue
        cs=[i for i,(_,typ)in enumerate(ls)if typ=='Cc']
        if len(cs)>=2:intern[f]={k for k,t in ls[cs[0]+1:cs[1]]if t=='Lz'}
    present={k:A[k][1]for k in S if k in A and A[k][0]=='Lz'}
    if present: assert set().union(*intern.values())==set(present)
    c={k:u.split('.') for k,u in present.items()if all(re.fullmatch(al,a)for a in u.split('.'))}
    weak=set(present)-set(c)
    miss=S-set(present)
    kinds=collections.Counter()
    for k in weak:
        for reason,t in [('weak-comma',','),('reading-alternatives','['),('ligature-mark','{'),('question','?'),('encoded-char','@'),('star-or-percent','*')]:
            if t in present[k]:kinds[reason]+=1
    def cpair(f):
        h=collections.Counter()
        for ss in c.values(): h.update({x[0]+x[-1]for x in f(ss)})
        return h
    whole=cpair(lambda ss:[''.join(ss)]); anyw=cpair(lambda ss:ss); first=cpair(lambda ss:ss[:1])
    pair=start+end; lit='4o8o89'if v=='GC' else '4O8O89'if v=='CD' else 'qodody'
    def cap(vals):
        if not vals:return None
        n=max(vals.values()); return {'pair_assignments':sorted(k for k,v in vals.items()if v==n),'observed':n,'plus_all_unknown':n+len(weak)+len(miss)}
    return {'panels_with_adjacent_Cc':len(intern),'defined_label_slots':len(S),'recorded_star_labels':len(present),'certain':len(c),'missing':len(miss),
       'uncertain':len(weak),'uncertainty_flags_not_disjoint':kinds,
       'starts_literal_q':sum(ss[0][0]==start for ss in c.values()),'ends_literal_y':sum(ss[-1][-1]==end for ss in c.values()),
       'both_literal':whole[pair],'literal_loci':[f'{f}.{i}'for (f,i),ss in sorted(c.items())if ss[0][0]+ss[-1][-1]==pair],
       'known_q_seen_anywhere':[f'{f}.{i}'for (f,i),seq in sorted(present.items())if start in re.sub(r'@\d+;','',seq)],
       'literal_anywhere_upper':len(weak)+len(miss)+sum(start in ''.join(ss) and end in ''.join(ss)for ss in c.values()),
       'any_single_fixed_pair':{'whole_label':cap(whole),'first_word':cap(first),'any_component_word':cap(anyw)},
       'f33v_test':{'lines':sum(f=='f33v'for f,_ in A),'inner_literal':sum(lit in w for (f,_),(_,w) in A.items()if f=='f33v'),
          'joined_separator_literal':sum(lit in re.sub(r'[.,]','',w)for (f,_),(_,w)in A.items()if f=='f33v'),
          'fixed4_start':A.get(('f33v',4),(None,''))[1].split('.').count({'ZL':'qokar','IT':'qokor','GC':'4ohay','CD':'4OFAR','RF':'qokar'}[v])}}

f=Path(args.cappelli);assert hashlib.sha256(f.read_bytes()).hexdigest()=='af1316fa3666bf4f1561ee45777290b191a35f1b91d37f4843ede7f3e7722115'
# Read XLSX built-in XML, not via original openpyxl implementation.
XNS='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
from io import BytesIO
with ZipFile(f) as public:
 with ZipFile(BytesIO(public.read('cappelli.xlsx'))) as xls:
    shared=[]
    if 'xl/sharedStrings.xml'in xls.namelist():
        shared=[''.join(t.text or '' for t in x.iter(XNS+'t'))for x in ET.fromstring(xls.read('xl/sharedStrings.xml'))]
    sheet=ET.fromstring(xls.read('xl/worksheets/sheet1.xml'))
    rows=[]
    for r in sheet.iter(XNS+'row'):
        z={}
        for k in r.iter(XNS+'c'):
            ref=re.match('[A-Z]+',k.attrib['r'])[0];v=k.find(XNS+'v'); tag=k.attrib.get('t')
            if tag=='inlineStr':val=''.join(u.text or '' for u in k.iter(XNS+'t'))
            elif v is None: val=''
            else: val=shared[int(v.text)]if tag=='s' else v.text
            z[ref]=val
        rows.append(z)
assert [rows[0].get(c) for c in 'ABCDEFG']==['id','page_id','characters','transcription','category','period','language']
fold=lambda z: ''.join(c for c in unicodedata.normalize('NFKD',z.lower())if 'a'<=c<='z')
L=[r for r in rows[1:]if r.get('G')=='latin']
# Conditions match the labelled control. These are repertory spellings, not full medieval signs.
allowed=set('acdefghiklmnpqrstxy')
sample=[r['C'].lower()for r in L if re.search(r'(?<![IVXL])XV(?![IVXL])',r.get('F','')or '')and 1<=len(r.get('C','')or '')<=3 and set(r['C'].lower())<=allowed]
def plant(s):return 'q'+''.join('o'+c for c in s)+'y'
def filter_(r):
 a=1 if r[0]=='q'else 0;b=len(r)-1 if r[-1]=='y'else len(r)
 return ''.join(c for c in r[a:b]if c!='o')
E=[]
for n in range(1,4):
 k=0;t=0
 for s in sample:
    q=plant(s);q=q[n:]+q[:n]
    k+=filter_(q)==s;t+=(q[0]+q[-1]=='qy')
 E.append([n,k,t])
D=[r for r in L if fold(r.get('C','')or '')=='dd']
out={'external_certain_literal_examples':{'latin_rows':len(L),'dd_rows':len(D),'dd_expansions_matching_duo_or_de_deca':sum(bool(re.search(r'\b(duo|de[\s-]*deca)\b',r.get('D','')or '',re.I))for r in D),'fixture_6092_is_listed_dd_dentur':any(r.get('A')=='6092' and r.get('D')=='dentur'for r in D)},
    'synthetic_positive':{'n':len(sample),'distinct':len(set(sample)),'exact':sum(filter_(plant(s))==s for s in sample),'rotations_shift_recovered_wrapped':E},
    'transcriptions':{v:summarize(v,paths[v])for v in paths}}
print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
