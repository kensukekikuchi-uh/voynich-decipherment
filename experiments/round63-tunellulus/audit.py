"""R63: §4.4 of Hamidullin 2017 vs. readings, Latin surface constraints and WW stems. No semantic inference."""
import itertools,os,re,hashlib,json,gzip,unicodedata,html
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='6c21435b3694d9ad607397cee46d4744bcde27d305093b688143aaef8d8eac07'
def get(k):
    b=(inputs/k).read_bytes()
    assert digest(b)==src[k]['sha256'],k
    return b
def rows(k):
    return get(k).decode('latin1').splitlines()
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def norm(s):
    return mac(s).replace('h','').replace('j','i')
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
def target_accepts(tk,ek):
    return tk==ek or ek==0 or (tk==0 and ek in [1,2])


core='podaiin ockhody pydaiin techdy koldody pshodaiin'.split()
escape={2,3,4}  # zero-based positions of printed @, conditional use only
latin='puello hydrulis pisello annotatorellus tunellulus piperulo'.split()
pair='koldal';extra='tunellam'
def fit(v,t):
    p=pattern(v)
    return bool(p and p.fullmatch(norm(t)))
def grid(a):
    M=[[int(fit(v,t)) for t in latin] for v in a]
    hist=Counter(sum(M[i][j] for i,j in enumerate(perm)) for perm in itertools.permutations(range(6)))
    return {'rows':a,'by_latin':M,'identity':sum(M[i][i] for i in range(6)),'permutations':hist}
def clean(o):
    return [v[1:] if i in escape and v.startswith('o') else v for i,v in enumerate(o)]
ref='f54r.1 f54r.2 f58r.26 f82v.1 f99v.14 f102r1.8 f89v1.5'.split()
ref2='f54r.P.1 f54r.P.2 f58r.P.26 f82v.L1.1 f99v.L2.0 f102r1.P.4 f89v1.P1.1'.split()
slot=(0,-2,5,0,0,0,0)
jars='f99v.1 f99v.14 f99v.25 f99v.36'.split()
jars2='f99v.L1.0 f99v.L2.0 f99v.L3.0 f99v.L4.0'.split()
def sample():
    out={}
    def write(tag,g,ids,js):
        picked=[g[r][j] if r in g else None for r,j in zip(ids,slot)]
        if not any(picked) and not set(js)&set(g):return
        f={'picked':picked,'raw f54.2':g.get(ids[1]),'raw f89v1 first two':g[ids[-1]][:2] if ids[-1] in g else None}
        def select(v):
            if any(c in v for c in '*?@!') or not pattern(v):return None
            return [fit(v,'tunellulus'),fit(v[1:] if v.startswith('o') else v,'tunellulus')]
        f['f99v vessel reading; shape fit as-is/without initial o (diagnostic on controls)']=[
            [j,g[j][0],select(g[j][0])] for j in js if j in g]
        if all(v and pattern(v) for v in picked[:6]):
            f['retain_o']=grid(picked[:6])
            f['conditional_at']=grid(clean(picked[:6]))
        if tag in ['m47fixzl.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt','RF1b-er.txt','H']:
            forms=sorted(set(core+[('o'+core[i]) for i in escape]+['sockhody','akaldody',pair]))
            occ={t:[[r,j+1] for r,arr in g.items() for j,a in enumerate(arr) if t==a] for t in forms}
            f['exact_word_counts']={t:len(v) for t,v in occ.items()}
            f['exact_word_loci_singletons_or_pairs']={t:v for t,v in occ.items() if len(v)<3}
        out[tag]=f
    for k,v in src.items():
        if v['kind']!='ivtff':continue
        g={}
        for row in rows(k):
            m=re.match(r'<(f\d+[rv]\d*\.\d+),.[A-Za-z0-9]+>\s*(.*)',row)
            if not m:continue
            ident,t=m.groups()
            t=re.sub(r'<(?:[%$]|![^>]*)>','',t)
            g[ident]=re.split('[.,]',t.replace('<->','.'))
        write(k,g,ref,jars)
    s=defaultdict(dict)
    for line in gzip.decompress(get('text16e6.evt.gz')).decode('latin1').splitlines():
        m=re.match(r'<(f[0-9]+[rv]\d*\.[A-Za-z0-9]+\.\d+);(.)>\s+(\S.*)',line)
        if m:
            loc,e,raw=m.groups()
            body=re.sub('[!%]','',raw).rstrip('-=').replace('-{plant}','.')
            body=re.sub(r'\{[^}]*\}','',body)
            s[e][loc]=re.split('[.,]',body.strip(" .,"))
    for e,groups in sorted(s.items()):write(e,groups,ref2,jars2)
    return out

terms=latin+[extra,'tunellum','tunellus','tunellula','thymelaeam']
# Author's six cores, the nominal bridge, nearest alternatives.
checks=core+[pair,'sockhody','opydaiin','otechdy','okoldody','akaldody','teeedy']
pats={v:pattern(v) for v in checks}
@lru_cache(maxsize=200000)
def signatures(w):
    s=norm(w)
    return tuple(t for t,r in pats.items() if r.fullmatch(s))
def lex(kd,ki,ka,kw):
    code=' '.join(get(kw).decode('latin1').lower().split())
    for p in ['pdl_part := (n, suffix.entr.target.n);','pdl_key := suffix.entr.target_key;', 'pdl_key = 0','ir.key = 2','pdl_part.n.gender']:
        assert p in code,p
    aff=rows(ka)
    rules=[(i,v.split()[1],aff[i].split()) for i,v in enumerate(aff,1)
           if v.split() in [['SUFFIX','ell'],['SUFFIX','ul']] and aff[i].split()[0]=='N']
    assert [r[0] for r in rules]==[723,726,729,759,762,765,768]
    assert all(r[2][:2]==['N','2'] and r[2][-1]=='0' for r in rules)
    assert all('gender of root' in aff[i+1] for i,sfx,t in rules if t[2]=='N')
    end=[z for z in endings(rows(ki)) if z[1][0] in ('N','ADJ') and z[2] in (1,2)]
    @lru_cache(None)
    def legal(t):
        return [(i,x,key,e) for i,x,key,e in end if declension(t,x)]
    def ok(s):return s and s not in ('zz','zzz') and s.isalpha() and s.isascii()
    stems=[(n,st,tuple(tags[:4])) for n,st,tags in records(rows(kd)) if tags[0]=='N']
    seen=defaultdict(lambda:defaultdict(set)); size={};paths=defaultdict(set)
    exact=defaultdict(list); access=defaultdict(set)
    prim=defaultdict(set); brid=defaultdict(set)
    def check(kind,form,n,st,rd,af,tag,il,x,ek,e):
        # Surface forms only. Trace candidate IDs; no ranking from frequencies.
        matches=signatures(form)
        if not matches and form not in terms:return
        for v in matches:
            seen[kind][v].add(form)
            paths[(kind,v)].add(n)
        if form in terms:
            exact[form].append((kind,n,st,' '.join(rd),af,il,ek,e,' '.join(tag),' '.join(x)))
            access[kind].add(form)
        if kind=='ordinary' and pair in matches and rd[3]=='F' and x[3:5]==['ACC','S']:
            prim[(st,n)].add(form)
        nom_m=(tag[0]=='N' and tag[3]=='M') or (tag[0]=='ADJ' and x[5]=='M')
        if core[4] in matches and nom_m and x[3:5]==['NOM','S']:
            brid[(kind,st,n)].add(form)
    for branch in ['ordinary','diminutive_gen','diminutive_no_gen','ul_ADJ']:
        forms=set()
        for n,ss,rd in stems:
            if branch=='ordinary':
                for il,x,ek,e in legal(rd):
                    st=ss[ek-1]
                    if not ok(st):continue
                    w=st+e
                    if w not in forms:forms.add(w)
                    check(branch,w,n,st,rd,None,rd,il,x,ek,e)
            elif rd[1:3]!=('9','8') and ok(ss[1]):
                st=ss[1]
                for af,sfx,t in rules:
                    tag=tuple(t[2:-1])
                    if (branch=='ul_ADJ')!=(tag[0]=='ADJ'):continue
                    if branch=='diminutive_gen' and not (rd[3]==tag[3] or rd[3]=='C' and tag[3] in 'MF'):continue
                    for il,x,ek,e in legal(tag):
                        if not target_accepts(int(t[-1]),ek):continue
                        w=st+sfx+e
                        if w not in forms:forms.add(w)
                        check(branch,w,n,st,rd,af,tag,il,x,ek,e)
        size[branch]=len(forms)
    def bridge(kind):
        b={(st,n):t for (k,st,n),t in brid.items() if k==kind}
        return {'nom_m_sing':[[st,n,sorted(fs)] for (st,n),fs in sorted(b.items())],
            'shared_stems':sorted({s for s,n in prim}&{s for s,n in b}),
            'shared_entries':sorted(set(prim)&set(b))}
    return {'noun_roots':len(stems),'slot_order':checks,'latin_list':terms,
            'ordinary_koldal_acc_f_sing':[[st,n,sorted(fs)] for (st,n),fs in sorted(prim.items())],
            'by_route':{k:{'vocabulary':v,'attainable_6':[int(w in access[k]) for w in latin],
                'candidate_types':[len(seen[k][w]) for w in checks],
                'candidate_stem_rows':[len(paths[k,w]) for w in checks],
                'small_sets_exhaustive':{w:sorted(seen[k][w]) for w in checks if 0<len(seen[k][w])<=12},
                'koldody_bridge':bridge(k)} for k,v in size.items()},
            'trace_order':'route dictionary_line stem original suffix_line inflection_line ending_key ending output_POS ending_tags',
            'traces':exact}
def ud():
    by={}
    for k,v in src.items():
        if v['kind']!='UD':continue
        total=0;cnt=Counter();d=defaultdict(Counter)
        for l in get(k).decode('utf-8').splitlines():
            r=l.split('\t')
            if len(r)!=10 or not r[0].isdigit():continue
            total+=1
            w=mac(r[1])
            if w in terms:cnt[w]+=1
            if r[3]!='NOUN' or not (w.isascii() and w.isalpha()):continue
            for j in signatures(w):d[j][w]+=1
        by[k]={'total':total,'targets':cnt,'noun_hits':d}
    return {'combined_tokens':sum(d['total'] for d in by.values()),
            'combined_targets':sum((r['targets'] for r in by.values()),Counter()),'by_file':by}
def records_check():
    for k,v in src.items():
        if v.get('kind')=='Yale':get(k)
    def stripped(k):return ' '.join(re.sub('<[^>]+>',' ',get(k).decode('utf-8')).split())
    get('m63pad.pdf')
    wt=stripped('m63reg.htm').split('XXXI. VV. ABBATI DE DEREFORDIA,')[1].split('XXXII. CORCAIEN. EPISCOPO')[0]
    assert 'anno 1199' in wt and 'unum tunellum vini rubei' in wt
    dt=stripped('m62deed1.htm')
    assert 'portare tunellam vini' in dt
    return {t:[wt.lower().split().count(t),dt.lower().split().count(t)] for t in [extra,'tunellum','tunellus','tunellulus','tunellula']}
def main():
    a=sample()
    r={'core':grid(core),'named_latin':latin,'witnesses':a,'controls_regesta_DEEDS':records_check(),
        'Latin_UD':ud(),
        '2016':lex("m60hisDICTLINE.GEN","m60hisINFLECTS.LAT","m60hisADDONS.LAT","m60his_words_engine-word_package.adb"),
        'later':lex("m38whitaker.txt","m38inflect.txt","m60whiadd","m60_words_engine-word_package.adb"),
        'regex':{t:p.pattern for t,p in pats.items()}}
    assert r['core']['identity']==6
    for k in ['H','IT2a-n.txt','VT0e-n.txt','m47fixzl.txt']:
        assert a[k]['retain_o']['identity']==2 and a[k]['conditional_at']['identity']==5
    assert a['RF1b-er.txt']['conditional_at']['identity']==4
    assert a['m47fixzl.txt']['exact_word_loci_singletons_or_pairs']['ockhody']==[['f50r.2',3],['f89v2.22',1]]
    for book in ('2016','later'):
        z=r[book]['by_route']
        assert z['ordinary']['attainable_6']==[1,0,0,0,0,0]
        assert z['diminutive_gen']['attainable_6']==[0,1,1,1,1,1]
        b=z['diminutive_gen']['koldody_bridge']
        assert b['shared_stems']==['tunell'] and not b['shared_entries']
        assert z['diminutive_no_gen']['koldody_bridge']['shared_stems']==['thymelae','tunell']
        assert z['diminutive_gen']['small_sets_exhaustive']['pshodaiin']==['piperulo']
    return r
if __name__=='__main__':print(json.dumps(main(),indent=2,ensure_ascii=False,sort_keys=True))
