"""Display-layer diagnosis. Does not modify any corpus, ordinal or locked primary result."""
from chains import *
import lxml.html as html
import subprocess
from collections import defaultdict,Counter
def get_raw():
    v=json.loads(blob('42japi.json'))['article']['body_html']
    z=html.fromstring(v)
    slots={};f=n=None
    for el in z.xpath('//h2|//h3|//li[strong]'):
        t=el.text_content().strip()
        if el.tag=='h2':
            m=re.search(r'\bf7\d[rv]\b',t);f=m[0]if m else None;n=None
        elif el.tag=='h3':
            m=re.fullmatch(r'Line\s*(\d+)',t);n=int(m[1])if m else None
        elif t.startswith('概念マッピング:'):
            assert f in SHOW and n and (f,n)not in slots
            slots[f,n]=markup(el)
    return slots
def markup(el):
    assert el[0].tag=='strong' and el[0].text_content()=='概念マッピング:'
    assert not (el.text or '').strip()
    b=el[0].tail or ''
    def visit(c):
        assert c.tag=='em'
        return '⟪'+(c.text or '')+''.join(visit(q) for q in c)+'⟫'+(c.tail or '')
    b+=''.join(visit(c)for c in el[1:])
    return b.strip()
def marker(s,mark):
    return s.replace('⟪',mark).replace('⟫',mark)
def render(s,mark):
    result={}
    for f in SHOW:
        keys=[k for k in s if k[0]==f]
        input_md='\n'.join('- **概念マッピング:** '+marker(s[k],mark) for k in keys)+'\n'
        doc=subprocess.run(['pandoc','-f','commonmark','-t','html','--sandbox','--wrap=none'],
                input=input_md.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True).stdout.decode()
        found=html.fromstring(doc).xpath('//li')
        assert len(found)==len(keys),(f,len(found),len(keys))
        for k,el in zip(keys,found):
            try:result[k]=(markup(el)==s[k])
            except AssertionError:result[k]=False
    return dict(matched=sum(result.values()),total=len(result),failed=[line(k)for k,v in result.items()if not v])
def outputs(raw,mark):
    return {k:marker(z,mark).split() for k,z in raw.items()}
def trim(ref):
    return {k:[q.strip('*')for q in z] for k,z in ref.items()}
def effect(ref,raw,m,d,prior,mark):
    inferred=trim(outputs(raw,mark)); y=test(m,inferred,d,prior)
    old={k:grade(ref[k],m.get(k,[]),d) for k in ref}
    diff=[]
    for k in ref:
        assert len(ref[k])==len(inferred[k])
        for i,(a,b) in enumerate(zip(ref[k],inferred[k]),1):
            if a==b:continue
            diff.append(dict(k=line(k),slot=i,was_echo=a.startswith('['),
                  now_exact_echo=(i<=len(m.get(k,[])) and b=='['+m[k][i-1][0]+']'),
                  prior_pass=old[k]['lit_ok']))
    return dict(redo=render(raw,mark),changed=diff,
        verdict={g:dict(literal_ok=q['literal_ok'],strong=q['strong'],rows=q['rows'],known=q['cov_lit_ok'],
                        echoed=q['cov_echo_lit_ok'],wrong=q['wrong_lit_ok'], informative=q['literal_ok_info'],
                        n_echoes=q['primary_echoes'])for g,q in y.items()},
        still_failed=y['all']['mismatches'])
def inspect(ref,raw,m,d,tab):
    full=outputs(raw,'*');current=trim(full)
    matched=[];not_equal=[];overs={};initial=[]
    for k,ans in current.items():
        w=m.get(k,[]);r=grade(ans,w,d)
        if r['lit_ok']:matched.append(k)
        else:not_equal.append(k)
        for i,(v,g,h,j,t) in enumerate(w,1):
            if v.startswith('*'):initial.append(dict(k=line(k),pos=i,t=t,pass_row=r['lit_ok']))
        if len(w)==len(ans)+1:
            eligible=[];all_lit=[]
            for i,x in enumerate(w):
                a=grade(ans,w[:i]+w[i+1:],d)
                if a['lit_ok']:all_lit.append(i+1)
                if a['both']:eligible.append(i+1)
            stars=[i for i,x in enumerate(w,1) if x[0].startswith('*')]
            permitted=set(stars)&set(eligible)
            verdict=('all' if permitted and permitted==set(eligible) else 'some' if permitted else 'none')
            overs[line(k)]=dict(initial_positions=stars,positions_lit=all_lit,positions_strong=eligible,initial_required=verdict)
    residual=[dict(row=i,folio=row['folio'],slot=row['line_initial'],id=row['line_number'],
             transcriber=row['transcriber'],unit=row['placement'],
             eq_99_echo=('['+row['word']+']'==ref['f75v',99][0]))
             for i,row in tab if not re.fullmatch('[0-9]+',row['line_number'])]
    consistency={}
    for t,tok in [('omit_metadata',current),('keep_metadata',full)]:
        tab1=defaultdict(Counter);allc=set()
        for k in matched:
            for pair,out in zip(m[k],tok[k]):
                tab1[pair[0]][out]+=1;allc.add(out)
        ambig=[(key,v)for key,v in tab1.items()if len(v)>1]
        consistency[t]=dict(types=len(tab1),recur=sum(sum(v.values())>1 for v in tab1.values()),
               tokens=sum(sum(v.values())for v in tab1.values()),distinct_output=len(allc),conflicts=len(ambig),
               exact_tradeoff=sum(sum(v.values())-max(v.values())for _,v in ambig),
               conflict_ids=[digest(x)for x,v in sorted(ambig)])
    return dict(initial=initial,overlength=overs,nondecimal=residual,consistency=consistency)
def main():
    assert sha256(Path('report.json').read_bytes()).hexdigest()=='72ad816a508de7b07c34217b431ca34b86cc1e91fac9e021abbe4c1fc5195bf2'
    a,k=obtain();raw=get_raw()
    b=trim(outputs(raw,''))
    assert a==b
    known=learn(a,merged(source()))
    prior=json.loads((PRE/'result.json').read_text())['index']['per_line']
    _,ev,tab=long_table(N[0]);m=passage(ev,'index')
    v={t:effect(a,raw,m,known,prior,mark) for t,mark in [('asterisk','*'),('underscore','_'),('visible','')]}
    v['diagnostics']=inspect(a,raw,m,known,tab)
    v['counts']=dict(em=sum(z.count('⟪')for z in raw.values()),rows=sum('⟪' in z for z in raw.values()))
    print(json.dumps(v,ensure_ascii=False,indent=1))
if __name__=='__main__':main()
