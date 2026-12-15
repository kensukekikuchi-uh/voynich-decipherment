"""Independent R61 audit; match the published audit's necessary rule only."""
import argparse, csv, gzip, hashlib, json, re, unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from lxml import html

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def flatten_text(x):
    x=x.casefold().replace('æ','ae').replace('œ','oe')
    return ''.join(c for c in unicodedata.normalize('NFD',x) if not unicodedata.combining(c))
def spelling(x): return re.findall('[a-z]+',flatten_text(x))
def reduce_orthography(name):return name.replace('h','').replace('j','i')
geo_sections=('P','L','R','I','M','O','C')
targets={('f36r',1):1,('f14v',1):1,('f24v',1):-1,('f47r',1):1,('f47r',8):6,('f113r',1):1}
listed=('petrasila','faliscorio','petrafila')

def parse_places(text):
    doc=html.fromstring(text)
    allr=defaultdict(list)
    for head in doc.xpath('//h4[@id]'):
        tb=head.xpath('following-sibling::div[1]/table')
        # In the frozen catalogue each section heading precedes a table wrapper.
        if not tb: continue
        section=head.attrib['id']
        for row in tb[0].xpath('.//tr[td/strong]'):
            cols=row.xpath('./td')
            if len(cols)!=3: continue
            coord=cols[0].text_content().strip()
            name=cols[2].text_content()
            allr[section].append((coord,name))
    return allr
def indices(rows):
    idx={'whole':defaultdict(list),'piece':defaultdict(list)}
    for k,loc,word in rows:
        ss=spelling(word)
        if not ss: continue
        idx['whole'][''.join(ss)].append([k,loc])
        for p in sorted(set(ss)):
            idx['piece'][p].append([k,loc])
    return idx
def tokens(x,partition='ordinary',retain_unknown=False):
    fields=[]
    for a in re.split(r'(<[^>]+>)',x):
        if a in ('<->','<~>'):
            fields.append('.')
        elif not a.startswith('<'):
            fields.append(a)
    s=''.join(fields)
    s=s.replace('{plant}','.').replace('!','')
    if not retain_unknown:s=s.replace('%','')
    return [x for x in re.split(r'[.=-]' if partition=='dot' else r'[.,=-]',s) if x]
def get_fields(v, k, t):
    if k==('f47r',8):
        ww=tokens(v,'dot')
        if t=='RF1b-e.txt':
            assert ww[-2]=='cht,chy,kchar'
            return [ww[-2]]
        return ww[-3:-1]
    ww=tokens(v)
    pos=targets[k]
    return [ww[pos-1 if pos>=1 else pos]]
def mapbits(a, drop_v):
    # Necessary conditions as frozen by R61: distinct from full original key.
    # Internally each piece is matched via a scanner; free a/e/i/o runs are made explicit.
    V='[aeio]*'
    C='[gxc]'; K='[cqk]'; M='[mn]'; P='[pf]'
    R='r{1,2}'; S='s{1,2}'; D='[td]'; W='[uybv]'
    B='u?' if drop_v else '[aeiou]'
    table={
        'o':W,'e':'[tc]','l':M,'d':'l{1,2}','r':R,'p':P,'f':S,'q':K,'k':D,'x':'(?:z|ss)',
        'm':R+B+S,'t':M+V+M,'ch':'[tcqgkx]'+V+R,'sh':P+('[aeio]*' if drop_v else '[aeio]+')+R,
        'ckh':D+V+R,'cth':M+V+M+V+R,'cph':P+R,'cfh':S+V+R,
        'ckhh':D+V+C+V+R,'cthh':M+V+M+V+C+V+R,'cphh':P+V+C+V+R,'cfhh':S+V+C+V+R,
        'oi':'u','oin':'u'}
    for s,v in [('a','a'),('ai','i'),('aii','o'),('aiii','e'),('an','a'),('ain','i'),('aiin','o'),('aiiin','e'),('oiin','io')]:
        table[s]='' if drop_v else v
    table['y']=table['s']='state'
    ret=[]
    j=0
    while j<len(a):
        k=min(j+5,len(a))
        while k>j and a[j:k] not in table:
            k-=1
        if k==j:return None
        t=a[j:k]
        if t=='s':w=(B+M) if k==len(a) else C
        elif t=='y':
            w=(K+('u?' if drop_v else '[ou]')+M) if j==0 and k!=len(a) else (B+S if k==len(a) else S)
        else:w=table[t]
        if w:ret.append(re.compile(w))
        j=k
    return tuple(ret)

@lru_cache(None)
def endpoint_free(s,i):
    inds=[i]
    while i<len(s) and s[i] in 'aeio':
        i+=1; inds.append(i)
    return tuple(inds)

def accepts(parts,value):
    s=reduce_orthography(value)
    prev={0}
    for r in parts:
        nex=set()
        for i in prev:
            for a in endpoint_free(s,i):
                for b in range(a,len(s)+1):
                    if r.fullmatch(s,a,b) is not None:
                        nex.add(b)
        if not nex:return False
        prev=nex
    return any(len(s) in endpoint_free(s,i) for i in prev)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('pack', type=Path); cli.add_argument('inputs', type=Path)
    arg=cli.parse_args(); prod=arg.pack;r=arg.inputs
    needs=json.loads((prod/'sources.json').read_text())
    official={k:sha(r/k) for k,v in needs.items() if 'sha256' in v}
    assert all(z==needs[k]['sha256'] for k,z in official.items())
    old=json.loads((prod/'results.json').read_text())
    groups={}
    index={}
    town=json.loads((r/'m61town.geojson').read_bytes())
    assert town['type']=='FeatureCollection' and len(town['features'])==1293
    rows=[('city',str(i),f['properties']['nomePolygono']) for i,f in enumerate(town['features'],1)]
    assert all(spelling(q) for _,_,q in rows)
    index['FM']=indices(rows); groups['FM']=Counter({x:len(rows) for x in ('city',)})
    all_section={}
    for k in ('117','118'):
        allr=parse_places((r/f'm61o{k}.html').read_bytes())
        all_section[k]={x:len(y) for x,y in allr.items()}
        assert sum(all_section[k].values())=={'117':1376,'118':1359}[k], all_section[k]
        rows=[(x,*y) for x in geo_sections for y in allr[x]]
        groups[k]=Counter(i[0] for i in rows)
        index[k]=indices(rows); 
    assert groups==old['by_section'],groups
    assert {k:{mode:len(vals) for mode,vals in v.items()} for k,v in index.items()}==old['unique']
    for b,v in index.items():
        for mode,m in v.items():
            for x in listed:
                assert m.get(x,[])==old['exact'][b][mode][x]
    fmbanner=html.parse(str(r/'m61fm.htm'))
    banner=[x.strip() for x in [e.text_content() for e in fmbanner.xpath('//p')] if 'Esplora 1296 città.' in x]
    assert banner
    ydate=json.loads((r/'m61atlas.json').read_bytes())
    entry=next(x for x in ydate['structures'] if x['label'].startswith('Italiae Novissima Descriptio'))
    jj=next(v for v in ydate['sequences'][0]['canvases'] if v['@id'] in entry['canvases'])
    assert jj['@id'].endswith('/26629096') and jj['label']=='190'
    assert [d['value'] for d in ydate['metadata'] if d['label']=='Impressum']==['[Antwerpen] : [Plantin], [1595]']
    uw={x['label']:x['value'] for x in json.loads((r/'m61uwmeta.json').read_bytes())['fields']}
    assert uw['Publication Date']=='1579' and '1579' in uw['Original Source']
    editions=defaultdict(dict)
    # We do not join a figure interrupt before splitting even where the frozen preparer does.
    pfx=re.compile(r'^<(\w+)\.P\.(\d+);([^>])>\s*(.+)$')
    for line in gzip.decompress((r/'text16e6.evt.gz').read_bytes()).decode('latin-1').splitlines():
        m=pfx.fullmatch(line)
        if m:
            f,n,ed,src=m.groups()
            editions[ed][f,int(n)]=src
    for file,d in needs.items():
        if d['kind']!='ivtff':continue
        for s in (r/file).read_bytes().decode('latin-1').splitlines():
            if not s.startswith('<'):continue
            a,_,z=s.partition('>')
            loc,sep,tag=a[1:].partition(',')
            if not (sep and tag.endswith('P0') and '.' in loc):continue
            f,n=loc.split('.')
            if not n.isdecimal():continue
            editions[file][f,int(n)]=z.strip()
    witness=[]
    for (f,n),k in targets.items():
        ww={}
        for ver,sub in editions.items():
            if (f,n) not in sub:continue
            body=sub[f,n]
            picked=get_fields(body,(f,n),ver)
            ww[ver]=dict(chosen=picked,split=[z for p in picked for z in p.split(',')])
            if f=='f24v':ww[ver]['final_dot_group']=tokens(body,'dot')[-1]
        witness.append(ww)
    assert witness==old['witnesses']
    separate_stems=[jj['H']['chosen'][0] for jj in witness]
    locH=editions['H']
    controls=[]
    for j,((f,n),pos) in enumerate(targets.items()):
        chosen=separate_stems[j]
        hit=[]
        for (folio,line),body in locH.items():
            if folio!=f:continue
            z=tokens(body)
            for i,t in enumerate(z,1):
                if (f,line) in targets and i==(targets[f,line] if targets[f,line]>=1 else len(z)):
                    continue
                if len(t)==len(chosen) and re.fullmatch('[a-z]+',t) and any(h in t for h in 'ptkf'):
                    hit.append([line,i,t])
        controls.append(hit)
        assert len(hit)==old['visible']['matched_controls'][j]['eligible']
    search={t for v in witness for z in v.values() for t in z['split']}|{rr[2] for g in controls for rr in g}
    modes={}
    for mode in ('visible','consonants'):
        res={}
        v=mode=='consonants'
        for word in sorted(search):
            d=mapbits(word,v)
            if d is None:
                res[word]=None
            else:
                matches={typ:{b:{name:refs for name,refs in catalogue[typ].items() if accepts(d,name)} for b,catalogue in index.items()} for typ in ('whole','piece')}
                res[word]=dict(**matches,claim_matches=[x for x in listed if accepts(d,x)])
            if word in old[mode]['readings']:
                o=old[mode]['readings'][word]
                if o is None: assert res[word] is None
                else:
                    for k in ('whole','piece'):
                        # Person/title typography can put equal names into
                        # differently ordered sections; compare annotation multisets.
                        assert {b:{n:sorted(z) for n,z in h.items()} for b,h in res[word][k].items()} == {b:{n:sorted(z) for n,z in h.items()} for b,h in o[k].items()},(mode,word,k)
                    assert res[word]['claim_matches']==o['claim_matches']
        for j,g in enumerate(controls):
            prior=old[mode]['matched_controls'][j]
            assert sum(res[w] is not None for _,_,w in g)==prior['mapped']
            for typ in ('whole','piece'):
                for key in ('117','118','FM','any'):
                    hits=sum(res[w] is not None and bool(res[w][typ][key] if key!='any' else any(res[w][typ].values())) for _,_,w in g)
                    assert hits==prior['hits'][typ][key],(mode,j,typ,key)
        modes[mode]={'selection': [res[w] for w in separate_stems],
          'nb_controls_with_globally_pinned_match':sum(bool(res[w] and any(res[w]['whole'].values())) for g in controls for _,_,w in g),
          'news':{w:res[w] for w in ('char','pchar','pachr','kchar','cht','chy','okaiin','ckheod','chokain')}}
    # Clear edition changes must be kept separate, even where the claimed output is the same.
    assert not accepts(mapbits('qorain',False),'curo')
    printforms=Counter()
    # Direct pinned UD counts, counted within genuine sentence blocks.
    queried={'petrasila','curo','aegrosoriam','faliscorio','petrafila'}
    n=0; np=0; hits={x:[] for x in queried}
    checks=[('petrasila','curo'),('curo','aegrosoriam')]
    paired={z:{'physical':0,'without_punct':0} for z in checks}
    per_corpus={}
    for filename,v in needs.items():
        if v['kind']!='UD':continue
        counts=Counter()
        for part in re.split(r'\n\s*\n',(r/filename).read_text()):
            lines=part.splitlines()
            prefix=next((s.split('=',1)[1].strip() for s in lines if s.startswith('# sent_id =')),None)
            xs=[]
            for l in lines:
                c=l.split('\t')
                if len(c)!=10 or not c[0].isascii() or not c[0].isdigit():continue
                t=flatten_text(c[1]); ispunct=c[3]=='PUNCT'
                xs.append((t,ispunct))
                n+=1; counts['syntactic_position']+=1
                if ispunct:np+=1; counts['UPOS_PUNCT']+=1
                if t in queried:
                    printforms[t]+=1
                    hits[t].append([filename,prefix,c[0]])
            for typ,seq in [('physical',[s for s,b in xs]),('without_punct',[s for s,b in xs if not b])]:
                co=Counter(zip(seq,seq[1:]))
                for z in checks:paired[z][typ]+=co[z]
        per_corpus[filename]=dict(counts)
    for key,v in old['2024_followup']['literal'].items():assert printforms[key]==v
    assert n==old['2024_followup']['count'] and all(v==0 for a in paired.values() for v in a.values())
    out=dict(input_hashes=official,map_index_rows={k:dict(c) for k,c in groups.items()},all_Ortelius_section_rows=all_section,
             index_unique={k:{mode:len(vals) for mode,vals in v.items()} for k,v in index.items()},
             map_metadata=dict(e_rara=old['atlas'],UW_1579=uw['Publication Date'],FM_banner=1296, 
                 FM_downloaded_geometry=len(town['features'])),
             map_exact_spelling=old['exact'],maps=modes, controls=controls,witness=witness,
             followup_UD=dict(positions=n,PUNCT=np,non_punct=n-np,literal=hits,
               pairs={'+'.join(k):v for k,v in paired.items()},corpora=per_corpus))
    print(json.dumps(out,sort_keys=True,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
