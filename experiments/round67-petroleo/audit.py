"""R67. Test the petroleum rival under the 2024 tables; never assign semantics by a suffix."""
import os,re,hashlib,json,gzip,unicodedata
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='8dee12b014f7f6cc6088ae9162233e118cc2077176141e47d1af882673bb36c0'
assert digest(Path('TRANSFER.md').read_bytes())=='71f194371cf091cfa55ee33842768bcc4f3af67c30ed6f124481d0e5743933da'
import csv,io
def get(k):
    base=Path(os.environ.get('BALNEA_DATA',str(inputs))) if src[k]['kind']=='balnea' else inputs
    b=(base/k).read_bytes()
    assert digest(b)==src[k]['sha256'],k
    return b
def rows(k):
    return get(k).decode('latin1').splitlines()
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def norm(s):
    return mac(s).replace('h','').replace('j','i')
g='[aeio]*'
def records(lines):
    for lnum,l in enumerate(lines,1):
        tags=l[76:100].split()
        if not tags or tags[0] not in ('N','ADJ','V'):continue
        stems=[l[i:i+19].strip().lower() for i in range(0,76,19)]
        yield lnum,stems,tags
def endings(lines):
    val=[]
    for n,l in enumerate(lines,1):
        k=l.split('--')[0].split()
        if not k or k[0] not in ('N','V','ADJ'):continue
        p={'N':6,'ADJ':7,'V':8}[k[0]]
        e=k[p+2] if int(k[p+1]) else ''
        if len(e)!=int(k[p+1]):
            # Nov 2016 non-target entry, N 2 7 GEN, length 2 conflicting with 'yos'.
            assert n==242 and k[:3]==['N','2','7'] and e=='yos'
            continue
        val.append((n,k[:p],int(k[p]),e.lower()))
    return val
def declension(tags,ending):
    pos,a,b,g=tags[:4]
    if ending[0]!=pos or ending[1] not in ('0',a) or ending[2] not in ('0',b):return False
    if pos=='N':return ending[5] in (g,'X') or (ending[5]=='C' and g!='N')
    if pos=='ADJ':return g=='X' or ending[6] in (g,'X')
    return True


# Liberal directed envelopes. They test exclusion, not the author's full grammar.
R='r{1,2}'; W='[uvbyo]'; M='(?:gn|mn|mm|nn|m|n)'; X='(?:x|xs|c|g|k|q|t|th|dz|ts)'
base=g+'[bfp]'+g+X+g+R+g+'l{1,2}'+g
unpref={'pchdain':base+'o'+g,'pchdol':base+W+g+M+g}
lexkeys={**unpref,**{'o'+k:g+W+t for k,t in unpref.items()}}
pat={**lexkeys,'dar':g+'l{1,2}'+g+'a'+R+g}
rx={k:re.compile(v) for k,v in pat.items()}
target='petroleo petrolo petroleum petrolum pigrello pigrellum hilaria halare exhilarat exhilarando'.split()
def compatible(w):
    return [k for k,x in rx.items() if x.fullmatch(norm(w))]
def lex(kd,ki):
    d=list(records(rows(kd)));ei=endings(rows(ki))
    @lru_cache(None)
    def acc(t):
        return [(n,e,index,end) for n,e,index,end in ei if declension(t,e)]
    val={k:defaultdict(list) for k in lexkeys};dar=defaultdict(set);forms=defaultdict(list)
    for n,s,t in d:
        for sn,e,index,end in acc(tuple(t[:4])):
            if not index or index>4 or s[index-1] in ('','-','zzz'):continue
            w=s[index-1]+end
            if 'r' not in w or 'l' not in w or not re.fullmatch('[a-z]+',w):continue
            if w in target:forms[w].append([n,sn,e])
            v=norm(w)
            if rx['dar'].fullmatch(v):dar[w].add(n)
            if not set('bfp')&set(v):continue
            for k in lexkeys:
                if rx[k].fullmatch(v):
                    val[k][n].append({'stems':s[:2],'pos':t[:4],'word':w,'inflection':sn,'ending':e})
    same={k:sorted(val[k+'ol'].keys() & val[k+'ain'].keys()) for k in ('pchd','opchd')}
    same['literal_mix']=sorted(val['pchdol'].keys() & val['opchdain'].keys())
    return {'regular_heads':Counter(t[0] for n,s,t in d),'direct':{w:forms[w] for w in target},
      'envelope':val,'common_head_ids':same,'dar_competitors':{w:sorted(ns) for w,ns in sorted(dar.items())}}
def derive():
    lines=rows('m60hisADDONS.LAT')
    ell=[(i+1,' '.join(lines[i+1].split())) for i,l in enumerate(lines) if l.strip()=='SUFFIX ell']
    assert len(ell)==3 and all(str(q).startswith('N 2 N ') for i,q in ell)
    di=rows('m60hisDICTLINE.GEN')
    assert di[30516][:19].strip()=='piger' and di[30516][19:38].strip()=='pigr' and di[30516][76:].strip().startswith('ADJ')
    assert di[30361][:19].strip()=='petrole' and 'G X X E K' in di[30361]
    file=rows('m67inflections_package.ads');file2=rows('m67dictionary_package.ads')
    assert 'post 15th' in file[804] and 'uncommon' in file[815] and 'Calepinus Novus' in file2[123]
    end=endings(rows('m60hisINFLECTS.LAT'))
    agree=[(n,' '.join(e),'pigrell'+z) for n,e,i,z in end if e[0]=='ADJ' and e[1]=='1' and e[2] in ('0','1','2')
           and e[4]=='S' and e[6]=='POS' and z in ('o','um') and i==2]
    return {'native_ell':ell,'adjective_counterfactual':agree,'word_30362_codes':['G:post15','E:uncommon','K:Calepinus Novus']}
def raw(key):
    if key.endswith('.gz'):
        for row in gzip.decompress(get(key)).decode('latin1').splitlines():
            m=re.match(r'<([^;>]+);H>\s+(\S.*)',row)
            if not m:continue
            tag,s=m.groups(); face=tag.split('.')[0]
            s=s.rstrip().split('%')[0].strip()
            yield (face,tag,'P0' if '.P.' in tag else 'other','?','?',False,s.endswith('='),s.replace('!','').rstrip('-='))
    else:
        q=h='?'
        for row in rows(key):
            if re.match(r'<([^,.>]+)>\s+<!',row):
                meta=dict(re.findall(r'\$([A-Z])=([^> ]+)',row))
                q,h=meta.get('Q','?'),meta.get('H','?')
            m=re.match(r'<([^,>.]+\.\d+),.(\w+)>\s*(.*)',row)
            if not m:continue
            tag,kind,s=m.groups()
            face=tag.split('.')[0]
            for hh in re.findall(r'<@H=([^>]+)>',s):h=hh
            s=re.sub('<![^>]*>|<@H=[^>]*>','',s)
            yield (face,tag,kind,q,h,'<%>' in s,'<$>' in s,s.replace('<%>','').replace('<$>','').strip())
def parse(key,weak):
    return [(f,t,k,q,h,start,end,(s.replace(',','.') if weak else s).split('.'))
        for f,t,k,q,h,start,end,s in raw(key)]
def scan(lines):
    hits={k:[] for k in lexkeys}
    faces=Counter(f for f,*_ in lines)
    for i,(f,t,k,q,h,start,end,a) in enumerate(lines):
        for j,w in enumerate(a):
            if w not in hits:continue
            nxt=a[j+1:j+3] if j+1<len(a) else []
            where='within' if nxt else 'none'
            if not nxt and not end and k=='P0' and i+1<len(lines) and lines[i+1][0]==f and lines[i+1][2]=='P0' and not lines[i+1][5]:
                nxt=lines[i+1][-1][:2];where='next_line'
            hits[w].append([t,k,j+1,h,where,nxt])
    return {'loci':len(lines),'rosette_alias_loci':{k:n for k,n in faces.items() if k.startswith(('fRos','f85v','f86r'))},
            'hits':hits}
def pairs(lines,wrap=True,noinitial=False):
    for i,(f,t,k,q,h,start,end,a) in enumerate(lines):
        if k!='P0':continue
        for j,w in enumerate(a):
            if noinitial and start and not j:continue
            if j+1<len(a):v=a[j+1];loc='inside'
            elif wrap and not end and i+1<len(lines) and lines[i+1][0]==f and lines[i+1][2]=='P0' and not lines[i+1][5]:
                v=lines[i+1][-1][0];loc='next'
            else:continue
            if re.fullmatch('[a-z]+',w) and re.fullmatch('[a-z]+',v):
                yield w,v,t,j+1,h,loc,q
def facing(a,b):
    x=re.fullmatch(r'f(\d+)v\.\d+',a);y=re.fullmatch(r'f(\d+)r\.\d+',b)
    return bool(x and y and int(x[1])+1==int(y[1]))
def control(lines,wrap=True,noinitial=False):
    p=list(pairs(lines,wrap,noinitial))
    fr=Counter();left=defaultdict(list);right=defaultdict(list)
    for w,v,t,j,h,loc,q in p:
        for band in (['all','Q20'] if q=='T' else ['all']):
            fr[(band,'*')]+=1;fr[(band,v)]+=1
        if w.endswith('ol') and len(w)>=4:left[w[:-2]].append((v,t,j,h,loc,q))
        if w.startswith('o') and w.endswith('ain') and len(w)>=6:right[w[1:-3]].append((v,t,j,h,loc,q))
    # Denominator with at least one readable successor on both sides.
    stems=sorted(left.keys() & right.keys())
    # Broader denominator without a requirement of readable successor.
    words={w for f,t,k,q,h,start,end,a in lines if k=='P0' for j,w in enumerate(a)
        if re.fullmatch('[a-z]+',w) and not (noinitial and start and not j)}
    broad=sorted(w[:-2] for w in words if len(w)>=4 and w.endswith('ol') and 'o'+w[:-2]+'ain' in words)
    groups=defaultdict(Counter);yes=defaultdict(lambda:defaultdict(set));xamples=[]
    for c in stems:
        for a in left[c]:
            for b in right[c]:
                bands=['all']
                if a[3]==b[3] and a[3] in '12345':bands.append('same_hand')
                if a[5]==b[5]=='T':bands.append('both_Q20')
                if a[1].split('.')[0]!=b[1].split('.')[0]:bands.append('different_face')
                if facing(a[1],b[1]):bands.append('v_to_next_r')
                if a[4]=='inside' and b[4]=='next':bands.append('inside_next')
                for band in bands:
                    groups[band]['pairs']+=1;yes[band]['eligible'].add(c)
                    if a[0]==b[0]:
                        groups[band]['same']+=1;yes[band]['same'].add(c)
                        if a[0]=='dar':
                            groups[band]['dar']+=1;yes[band]['dar'].add(c)
                if a[0]==b[0]:xamples.append((c,a,b))
    return {'all_stems':broad,'scorable_stems':stems,
            'successor_dar':{b:[fr[(b,'dar')],fr[(b,'*')]] for b in ['all','Q20']},
            'pair_stats':groups,'distinct_stem_stats':{b:{t:len(z) for t,z in w.items()} for b,w in yes.items()},
            'shared_pairs':xamples}

def other():
    chapter={}
    for k in src:
        if not re.fullmatch('B[0-9]+t.html',k):continue
        s=get(k).decode('utf8',errors='replace')
        tok=re.findall(r'<a id="\d+" name="" class="" title="" href="http://mlat.uzh.ch/\?w=[^<>]+?>([^<>]+?)<',s)
        title=re.findall(r'<span class="diss_titel">([^<>]*)<',s)
        if not tok:raise ValueError(k)
        terms=[(j+1,w) for j,w in enumerate(tok) if re.search(r'hilar|petrol|ole(um|o)|olivum',w,re.I)]
        chapter[k]={'n':len(tok),'hits':terms,'titles_with_hits':[t for t in title if re.search('hilar|petrol|ole(um|o)|olivum',t,re.I)]}
    assert len(chapter)==30
    s=get('m67petanc.htm').decode()
    loc=[]
    for p in re.finditer(r'>petroleo<',s):
        part=s[:p.start()]
        loc.append([re.findall('data-n="([^"]+)',part)[-1], re.findall(r'>([a-zA-Z]+)</span>',part[-400:])[-1]])
    plaque=[{i:q[i] for i in ['id','token','x_px','y_px','angle_deg']} for q in csv.DictReader(io.StringIO(get('m67placa.csv').decode())) if q['id'] in ['42:0','42:1','42:2']]
    return {'balnea':chapter,'balnea_body_total':sum(ch['n'] for ch in chapter.values()),'tractatus_modern_only':loc,'locator':plaque}
def main():
    for k in src:
        if 'sha256' in src[k] and k!='m18Eger2.html':get(k)
    a=Path('article.json').read_bytes()
    assert digest(a)=='3d393f28525e06dc240ee39a6893a0be7a0ced699df56347bb851c14c7f6cade'
    art=json.loads(a)
    at={f:v['aligned'][str(j)] for f,v in art.items() if 'aligned' in v for j in v['hits'].get('dar',[])}
    pages=['m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt','RF1b-er.txt','text16e6.evt.gz']
    scanout={}
    for key in pages:
        scanout[key]={}
        for m in (False,True):
            scanout[key]['weak_split' if m else 'strong']=scan(parse(key,m))
    controls={}
    for k,w,s in [('strong',True,False),('no_wrap',False,False),('no_paragraph_start',True,True),('weak_split',True,False)]:
        controls[k]=control(parse(pages[0],k=='weak_split'),w,s)
    result={'regex':pat,'test_cases':{w:compatible(w) for w in target},'article_dar':at,
            'WW2016':lex('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT'),
            'comparison':lex('m38whitaker.txt','m38inflect.txt'),
            'ell':derive(),'source':other(),'transcription':scanout,'controls':controls}
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

