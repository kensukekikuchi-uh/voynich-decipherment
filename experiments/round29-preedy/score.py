"""Confirm frozen literal clock/planet projections, never reproduction of source documents.
python -B score.py INPUT/  where INPUT holds full.csv, simple.csv, main.csv.
"""
import json,sys,csv,io,hashlib,re
from pathlib import Path
from collections import defaultdict,Counter
from predict import GATES,PLANETS,HOLD,proj,checked
KEY={'midnight':'y','sunrise':'o','noon':'d','sunset':'n','mercury':'f','venus':'q','mars':'k','jupiter':'p','saturn':'t'}
WORDS=re.compile(r'\b('+'|'.join(KEY)+r')\b',re.I)
def parse_words(s):
    return ''.join(KEY[w.lower()] for w in WORDS.findall(s))
def broad(s):
    return ''.join('G' if c in GATES else 'P' if c in PLANETS else '?' for c in s)
def ed(a,b):
    v=list(range(len(a)+1))
    for i,y in enumerate(b):
        w=[i+1]
        for j,x in enumerate(a):
            w.append(min(w[-1]+1,v[j+1]+1,v[j]+(x!=y)))
        v=w
    return v[-1]
def audit(src):
    src=Path(src)
    h={'simple.csv':'67d85bf376c05697e9b282fe3aa782f23bc972de9afa5eea66345220ec7a7eca',
       'main.csv':'73bd097fad862fa1b1988b7d41589c6f1b85f4fec20b2f7a5b3ed04c272178dd',
       'full.csv':'39f415835caaed64e2678d9cac114802da6028c35d94fa759c81b06ffa1ea4b5'}
    tables={k:list(csv.reader(io.StringIO(checked(src/k,v)))) for k,v in h.items()}
    for k,cols,skip in [('simple.csv',[0],2),('main.csv',[0,5,10],4)]:
        read={row[j].strip():parse_words(row[j+1]) for row in tables[k][skip:] for j in cols}
        assert all(read[v]==v for v in KEY.values()), 'codebook not identical'
    fs=json.loads(checked('predictions.json','06bcf026da9321f6799de407834a0dc4e7f81c2bbac523a5485b7fef17fcaf89'))
    targets=defaultdict(list)
    excl=Counter()
    for i,x in enumerate(tables['full.csv'][3:],start=4):
        f='f'+x[0].lower().lstrip('f')
        if f not in HOLD+['f16r','f1v']:continue
        if f=='f16r' and x[2]!='10':continue
        if not x[2].isdigit():
            excl[f+'.'+x[2]]+=1;continue
        targets[f+'.'+x[2]].append((i,proj(x[4]),parse_words(x[18])))
    res={'nonnumeric_excluded':dict(excl)}
    for label,fols in [('calibration',['f1v']),('discovery',['f16r']),('primary',['f16v']),('extension',HOLD[1:]),('all_confirmatory',HOLD)]:
        keys=sorted((k for k in set(fs)|set(targets) if k.split('.')[0] in fols), key=lambda x:(x.split('.')[0],int(x.split('.')[1])))
        mismatch=[i for k in keys for i,a,b in targets[k] if a!=b]
        res[label]={'union_n':len(keys),'no_author_line':[k for k in keys if k not in targets],
                    'count_included_blocks':sum(len(targets[k]) for k in keys),
                    'author_glyph_name_mismatch_sheet_rows':mismatch}
        for e in ('ZL','IT'):
            s=res[label][e]={}
            for m,t in [('glyph',1),('literal',2)]:
                s[m]={}
                z=s[m]
                z.update({'matches':0,'coarse_matches':0,'sum_edit':0,'n_target':0,'n_pred':0,'guard_clean_n':0,'guard_clean_matches':0,'mismatch_lines':[],'no_source':[]})
                for k in keys:
                    q=fs.get(k,{}).get(e)
                    target=''.join(row[t] for row in targets[k])
                    pred=q['events'] if q else ''
                    if q is None:z['no_source'].append(k)
                    exists=q is not None and k in targets
                    ok=exists and pred==target
                    z['matches']+=ok
                    z['coarse_matches']+=exists and broad(pred)==broad(target)
                    z['sum_edit']+=ed(pred,target)
                    z['n_target']+=len(target)
                    z['n_pred']+=len(pred)
                    if q and not q['uncertain']:
                        z['guard_clean_n']+=1
                        z['guard_clean_matches']+=ok
                    if not ok:z['mismatch_lines'].append(k)
    # Prospective nominal pairs: report the concordance of the projected pair's order;
    # do not pretend that the projected location specifies a simultaneity.
    flags={}
    for k in sorted(set(fs)|set(targets)):
        if k.split('.')[0] not in HOLD:continue
        row={}
        for p in ['fy','qy','yf','yq']:
            point=[fs.get(k,{}).get(e,{}).get('events','').count(p) for e in ('ZL','IT')]
            loci=targets.get(k,[])
            nn=sum(b.count(p) for i,a,b in loci)
            n=''.join(b for i,a,b in loci).count(p)
            if max(point+[n])>0:
                row[p]={'ZL':point[0],'IT':point[1],'named_same_block':nn,'named_line':n,'named_block_spreadsheet_rows':[i for i,a,b in loci if p in b]}
        if row:flags[k]=row
    res['flags']=flags
    return res
if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1]),sort_keys=True,indent=1))
