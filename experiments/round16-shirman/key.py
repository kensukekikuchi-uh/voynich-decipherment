"""Nonprobabilistic top-key necessary conditions, independent of learned software."""
import json,re,sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from source import examples,table,parse,variants
import fetch

def load_map(doc):
    rows=table(doc,'<h3>3.1 Core')
    assert len(rows)==24
    emissions={}
    for g,*tail in rows:
        k=g.replace(' (final)','_final').replace(' (medial)','_medial')
        emissions[k]={s.split(' ')[0].rstrip('-').replace('null','') for s in tail[:3]}
    js=json.loads(doc.split('<div class="json-box"><code>',1)[1].split('</code>',1)[0],parse_float=Decimal)
    for k,d in js['glyph_map'].items():
        assert k in emissions
        emissions[k].update(s.replace('null','') for s in d)
    for key,row in zip(('y_final','q','sh','o','cth','ii'),table(doc,'<h3>3.2 Abbreviation'),strict=True):
        assert set(s.strip('-') for s in row[2].split(' > '))<=emissions[key]
    return emissions,js

def units(word):
    gs=re.findall('cth|cph|cfh|ch|sh|ii|.',word)
    return ['y_final' if i==len(gs)-1 and g=='y' else 'y_medial' if g=='y' else g for i,g in enumerate(gs)]

def path(gs,s,emissions,relax_unknown):
    # Dynamic program over how much target text the first i glyph emissions can consume.
    points={0:[]}
    for i,g in enumerate(gs,1):
        if g not in emissions and not relax_unknown:return None
        result={}
        for j,prefix in points.items():
            opts=sorted(emissions[g]) if g in emissions else (s[j:z] for z in range(j,len(s)+1))
            for x in opts:
                if s.startswith(x,j):
                    result.setdefault(j+len(x),prefix+[x])
        if not result:return None
        points=result
    return points.get(len(s))

def score(src,tgt,emissions):
    gs=[g for w in src.split() for g in units(w)]
    unknown=sorted(set(gs)-emissions.keys())
    s=tgt.replace(' ','')
    main=path(gs,s,emissions,False)
    loose=path(gs,s,emissions,True)
    status='path' if main is not None else 'unknown_needed' if loose is not None else 'blocked'
    return {'status':status,'missing':unknown,'witness':main}

def stats(doc,js):
    # Separate arithmetic diagnostic (sections 2.7, 3.3) not evidence for or against language.
    d=js['confidence_components']
    weights=[Decimal(s) for s in re.findall(r'(0\.\d+)·',doc.split('Confidence =\n',1)[1].split('</code>',1)[0])]
    assert weights==[Decimal(s) for s in ['0.25','0.20','0.20','0.15','0.10','0.10']]
    vals=[d['coverage'],d['determinacy'],d['morph_parse'],1-d['js_div'],d['semantic_coherence'],d['ambiguity_inverse']]
    return {'reported':str(js['composite_confidence']),'computed':str(sum(a*b for a,b in zip(weights,vals))),'one_minus_js':str(1-d['js_div'])}

def check_solar(d):
    locs={'sun1':['f68r1.'+str(i) for i in [5,6,7]],'sun2':['f68r2.31'],'moon':['f68r2.6'],'stars':['f68r2.'+str(i) for i in range(7,31)]}
    targets={'shol','sholdy','shoshy'}
    result={}
    for name,ks in locs.items():
        available=[k for k in ks if k in d]
        out={'available':available}
        for variant,sep in [('dot',r'\.'),('comma',r'[.,]')]:
            out[variant]=[(k,t) for k in available for tok in re.split(sep,d[k].replace('<->','.')) for t in sorted(variants(tok)&targets)]
        out['substring']=[(k,t) for k in available for t in sorted(targets) if any(t in s for s in variants(d[k]))]
        result[name]=out
    return result

def main(src):
    fetch.run(src)
    doc=(src/'shir.html').read_text()
    emissions,js=load_map(doc)
    for x,y,expect in [('qok','conoc','path'),('ch','a','path'),('y','is','path'),('ch','et','blocked'),('kl','case','unknown_needed'),('kl','solo','blocked')]:
        assert score(x,y,emissions)['status']==expect
    examples_out=[]
    for sec,(raw,target) in enumerate(examples(doc),1):
        aligned=[dict(index=i,**score(x,y,emissions)) for i,(x,y) in enumerate(zip(raw.split(),target.split(),strict=True),1)]
        examples_out.append(dict(sec=sec,aligned=aligned,unaligned=score(raw,target,emissions),breakdown=dict(Counter(a['status'] for a in aligned))))
    other={'5.1_7_stores':('cthores','stores'),'5.3_1_conicitis':('qokedy','conicitis'),'5.3_3_cten':('cthain','cten'),'13_daiin_et':('daiin','et')}
    additional={key:score(x,y,emissions) for key,(x,y) in other.items()}
    answer={'examples':examples_out,'extra':additional,'diagnostic':stats(doc,js),'solar':{}}
    for file in sorted(src.glob('*.txt')):
        if file.name not in fetch.MANIFEST:continue
        for layer in ('H','F','U') if file.name.startswith('LSI') else [None]:
            d=parse(file,layer)
            ans=check_solar(d)
            answer['solar'][file.name+(':'+layer if layer else '')]=ans
    Path('key.json').write_text(json.dumps(answer,sort_keys=True,indent=2)+'\n')
    for x in examples_out:
        print(x['sec'],x['breakdown'],x['unaligned']['status'])
        print([s['status'] for s in x['aligned']])
    print(answer['diagnostic'],answer['extra'])
    for name,v in answer['solar'].items():print(name,[(k,len(d['available']),d['substring']) for k,d in v.items()])
if __name__=='__main__':
    main(Path(sys.argv[1]))
