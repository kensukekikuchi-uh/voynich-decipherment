"""R61 offline source audit, Python 3.12. Not a language model or decoder."""
import os,re,gzip,json,hashlib,unicodedata,html
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
root=Path(os.environ.get('VOY_MARG_DATA','inputs'))
s=json.load(open('sources.json'))
def digest(b):return hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='db6824b357b80f64abac57f411e98b513e38aeda660698a8a55d375092c6d604'
def get(k):
    b=(root/k).read_bytes()
    assert digest(b)==s[k]['sha256'],k
    return b
for k,v in s.items():
    if v.get('kind') in ['Yale','map']:get(k)
def ascii_lower(x):
    return ''.join(c for c in unicodedata.normalize('NFD',x.casefold().replace('æ','ae').replace('œ','oe')) if not unicodedata.combining(c))
def norms(x):
    return x.replace('j','i').replace('h','')
def names():
    j=json.loads(get('m61town.geojson'))
    assert len(j['features'])==1293
    for i,f in enumerate(j['features'],1):
        yield 'FM','city',str(i),f['properties']['nomePolygono']
    for e in ['117','118']:
        text=get('m61o'+e+'.html').decode()
        count=0
        for row in text.splitlines():
            if row.startswith('<h4 id='):section=row.split('"')[1]
            m=re.fullmatch(r'<tr><td [^>]*><strong>(.*?)</strong></td><td>.*?</td><td>(.*?)</td></tr>',row.strip())
            if m:
                count+=1
                if section in {'P','R','L','C','I','O','M'}:
                    yield e,section,m[1],html.unescape(re.sub(r'<[^>]+>','',m[2]))
        assert count==text.count('<tr><td')=={'117':1376,'118':1359}[e]
def newindex():return {cat:defaultdict(list) for cat in ('whole','piece')}
idx={book:newindex() for book in ('FM','117','118')}
catcount=defaultdict(Counter)
for book,sec,ref,z in names():
    catcount[book][sec]+=1
    parts=re.findall('[a-z]+',ascii_lower(z))
    if not parts:continue
    idx[book]['whole'][''.join(parts)].append((sec,ref))
    for p in sorted(set(parts)):idx[book]['piece'][p].append((sec,ref))
assert ('P','D3') in idx['117']['whole']['petrafila']
assert ('P','D3') in idx['118']['whole']['petrasila']
# The rules below allow any unwritten a/i/e/o (never u) and any vowel length.
# The presence of a u may not be ignored for purposes of matching. In relaxed
# mode explicit a/e/i/o, including the obligatory vowel after sh, may disappear.
g='[aeio]*'
def pattern(token,consonants=False):
    req=not consonants
    P='[fp]';K='[kqc]';C='[xgc]';X='[gcxtkq]';D='[dt]'
    S='s{1,2}';R='r{1,2}';M='[mn]'
    B='[aeiou]' if req else 'u?'
    d={'k':D,'t':M+g+M,'d':'l{1,2}','l':M,'p':P,'f':S,'r':R,'q':K,'e':'[ct]',
       'x':'(?:z|ss)','o':'[vbuy]','ch':X+g+R,'sh':P+('[aeio]+' if req else g)+R,
       'm':R+B+S,'cth':M+g+M+g+R,'ckh':D+g+R,'cfh':S+g+R,'cph':P+R,
       'cthh':M+g+M+g+C+g+R,'ckhh':D+g+C+g+R,'cfhh':S+g+C+g+R,'cphh':P+g+C+g+R,
       'oin':'u','oi':'u'}
    for t,z in {'a':'a','ai':'i','aii':'o','aiii':'e','an':'a','ain':'i','aiin':'o','aiiin':'e','oiin':'io'}.items():
        d[t]=z if req else ''
    seq=[]
    keys=sorted(d,key=len,reverse=True)
    rest=token
    while rest:
        a=next((i for i in keys if rest.startswith(i)),rest[0])
        first=rest==token;rest=rest[len(a):]
        if a=='y':
            if first and rest:seq.append(K+('[ou]' if req else 'u?')+M)
            elif not rest:seq.append(B+S)
            else:seq.append(S)
        elif a=='s':seq.append(C if rest else B+M)
        elif a in d:
            if d[a]:seq.append(d[a])
        else:return None
    return re.compile(g+g.join(seq)+g if seq else g)
anchors=['petrasila','faliscorio','petrafila']
def scan(word,c=False):
    p=pattern(word,c)
    if p is None:return None
    hit=lambda x:bool(p.fullmatch(norms(x)))
    out={'pattern':p.pattern,'claim_matches':[a for a in anchors if hit(a)]}
    for t in ['whole','piece']:
        part=out[t]={b:{n:refs for n,refs in i[t].items() if hit(n)} for b,i in idx.items()}
        assert set(part)==set(idx)
        out['shared_'+t]=sorted(set(part['FM'])&(set(part['117'])|set(part['118'])))
    return out
@lru_cache(None)
def lookup(x,c):return scan(x,c)
spec=[('f36r',1,1),('f14v',1,1),('f24v',1,-1),('f47r',1,1),('f47r',8,6),('f113r',1,1)]
targets=['pchafdan','pdychoiin','okokom','pchair','chtchyf','pchesfchy']
folia={w[0] for w in spec}
texts=defaultdict(dict)
for r in gzip.decompress(get('text16e6.evt.gz')).decode('latin-1').splitlines():
    m=re.fullmatch(r'<(f\d+[rv])\.P\.(\d+);(.)>\s*(.*)',r)
    if m and m[1] in folia:texts[m[3]][m[1],int(m[2])]=m[4]
for k,v in s.items():
    if v['kind']=='ivtff':
        for r in get(k).decode('latin1').splitlines():
            m=re.fullmatch(r'<(f\d+[rv])\.(\d+),.P0>\s*(.*)',r)
            if m and m[1] in folia:texts[k][m[1],int(m[2])]=m[3]
assert re.search('=$',texts['H']['f47r',5])
def tokenize(x,comma=True):
    # A plant interruption is a physical split (not a licence to join).
    y=re.sub(r'<[^>]*>','',x).replace('!','').replace('%','').replace('{plant}','.')
    return [z for z in re.split('[.,=-]' if comma else '[.=-]',y) if z]
def target(x,folio,line,pos):
    if (folio,line)==('f47r',8):
        y=tokenize(x,False)
        return y[-2:-1] if ',kchar' in y[-2] else y[-3:-1]
    t=tokenize(x)
    return [t[pos-1 if pos>0 else pos]]
readings=[]
for f,l,p in spec:
    row={}
    for k,v in texts.items():
        if (f,l) in v:
            z=v[f,l];a=target(z,f,l,p)
            row[k]={'chosen':a,'split':[r for q in a for r in q.split(',')]}
            if f=='f24v':row[k]['final_dot_group']=tokenize(z,False)[-1]
    readings.append(row)
assert [r['H']['chosen'][0] for r in readings]==targets
variant=sorted({w for r in readings for rr in r.values() for w in rr['split']})
def diagnose(c):
    tests={x:lookup(x,c) for x in variant}
    comparisons=[]
    def has(z,typ,b):
        return (z and (z[typ][b] if b in idx else any(z[typ].values())))
    for n,(f,l,p) in enumerate(spec):
        x=targets[n]
        ctl=[]
        for (ff,ll),raw in texts['H'].items():
            if ff!=f:continue
            line=tokenize(raw)
            for i,word in enumerate(line,1):
                if any((ff,ll,i)==(aa,bb,cc if cc>0 else len(line)) for aa,bb,cc in spec):continue
                if re.fullmatch('[a-z]+',word) and len(word)==len(x) and re.search('[ptkf]',word):
                    ctl.append((ll,i,word))
        candidates=[lookup(y,c) for ll,i,y in ctl]
        counts={q:{b:sum(bool(has(z,q,b)) for z in candidates) for b in [*idx,'any']} for q in ('whole','piece')}
        comparisons.append(dict(H=x,at=spec[n],eligible=len(ctl),mapped=sum(z is not None for z in candidates),
          distinct=len({w for _,_,w in ctl}),hits=counts,unmapped=[(l,i,w) for (l,i,w),z in zip(ctl,candidates) if z is None],
          whole_hits=[(l,i,w,{a:sorted(zi) for a,zi in z['whole'].items()}) for (l,i,w),z in zip(ctl,candidates) if has(z,'whole','any')]))
    return dict(readings=tests,matched_controls=comparisons)
def suffix():
    lines=lambda k:get('m60his'+k).decode('latin1').splitlines()
    rec=lines('DICTLINE.GEN')
    base=[i for i,r in enumerate(rec,1) if r[19:38].rstrip().lower()=='falisc' and r[76:].split()[:3]==['N','2','1']]
    ori=lines('ADDONS.LAT')
    hits=[i+1 for i,r in enumerate(ori) if r.strip()=='SUFFIX ori' and ori[i+1].split()==['N','2','N','2','2','N','t','0']]
    endings={i:r.split()[3] for i,r in enumerate(lines('INFLECTS.LAT'),1)
             if re.match(r'^N\s+2 0 (DAT|ABL) S X\s+2 1 o\b',r)}
    assert base and hits and set(endings.values())=={'DAT','ABL'}
    return dict(stem_rows=base,ori_derived_noun_row=hits,o_rows=endings,spelling='falisc'+'ori'+'o',
                exact_literal_in_dict={a:sum(a in r.lower() for r in rec) for a in anchors})
def verify_atlas():
    m=json.loads(get('m61atlas.json'))
    k=next(a for a in m['structures'] if a['label']=='Italiae Novissima Descriptio [Karte]')
    a=next(c for c in m['sequences'][0]['canvases'] if c['@id']==k['canvases'][0])
    assert a['label']=='190' and a['@id'].endswith('/26629096')
    return {'canvas':a['@id'],'page':a['label'],'date':m['metadata'][2]['value'],'object':m['metadata'][6]['value']}
def followup():
    terms=['petrasila','curo','aegrosoriam','faliscorio','petrafila']
    def row():return {x:0 for x in terms}
    exact=row(); allwords=0
    pairs=[(terms[0],terms[1]),(terms[1],terms[2])]
    keep=[0,0]
    drop=[0,0]
    for f,r in s.items():
        if r['kind']!='UD':continue
        prev=prevb=''
        for line in get(f).decode().splitlines():
            if line.startswith('# sent_id') or not line.strip():prev=prevb=''
            cols=line.split('\t')
            if len(cols)!=10 or not cols[0].isdigit():continue
            allwords+=1
            z=ascii_lower(cols[1])
            if z in terms:exact[z]+=1
            if (prev,z) in pairs:keep[pairs.index((prev,z))]+=1
            prev=z
            if cols[3]!='PUNCT':
                if (prevb,z) in pairs:drop[pairs.index((prevb,z))]+=1
                prevb=z
    assert allwords==903662
    return {'inside_one_sentence':{'adjacent':keep,'skip_punct':drop,'pairs':pairs},
            'count':allwords,'literal':exact,'2017_qorain_curo':bool(pattern('qorain').fullmatch('curo'))}
def judgments():
    import sys
    sys.dont_write_bytecode=True
    import letters,letters2
    result={}
    for b,plate,choices in [('117',letters,['fssffsfsssff','fssffsfsssff']),('118',letters2,['sfff sfss ssss'.replace(' ',''),'sfff sfss ssss'.replace(' ','')])]:
        expected=[]
        for k in plate.keys:
            if k=='D3':
                expected.append('?')
            else:
                n=re.sub('[^a-z]','',k.lower())
                assert any(a=='P' for a,q in idx[b]['whole'][n])
                assert 'f' in n or 's' in n
                expected.append('f' if 'f' in n else 's')
        assert len(plate.keys)==12
        result[b]={'order':plate.keys,'control_key':''.join(expected),'target':plate.keys.index('D3')+1,'votes':choices,
            'target_votes':[q[plate.keys.index('D3')] for q in choices],
            'controls':[sum(q==e for q,e in zip(row,expected,strict=True)) for row in choices]}
    return result

if __name__=='__main__':
    assert digest(Path('FOLLOWUP.md').read_bytes())=='8d03a2a59aa71f59940de062125a76c6e4ad4c5ee5d4f404932d7e74f2c92645'
    a,b=diagnose(False),diagnose(True)
    assert a['readings']['pchafdan']['claim_matches']==['petrasila']
    assert a['readings']['pdychoiin']['claim_matches']==['faliscorio']
    out={'2024_followup':followup(),'blind':judgments(),'atlas':verify_atlas(),'dictionary_components':suffix(),'by_section':catcount,
         'unique':{b:{q:len(i) for q,i in j.items()} for b,j in idx.items()},
         'exact':{b:{q:{x:i.get(x,[]) for x in anchors} for q,i in j.items()} for b,j in idx.items()},
         'loci':spec,'witnesses':readings,'visible':a,'consonants':b}
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))

