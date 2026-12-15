"""R64: adjacent pair at §§4.4–4.5 of Hamidullin 2017 vs. readings, Latin surface constraints and WW stems. No semantic inference."""
import os,re,hashlib,json,gzip,unicodedata
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='8b2d7f106306b67513df6e14c2a8bcf686e87d64bb044863348639b776ee400b'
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
def pattern(token):
    # Same relaxed per-symbol encoder as R62/R63, expanded for the two requested tokens only.
    seq={'pshodaiin':['[fp]','[fp][aeio]+r{1,2}','[vbuy]','l{1,2}','o'],
         'qoorar':['[kqc]','[vbuy]','[vbuy]','r{1,2}','a','r{1,2}']}
    return re.compile(g+g.join(seq[token])+g)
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


for k,v in src.items():
    if 'sha256' in v:get(k)
left='pshodaiin';right='qoorar';lp=pattern(left);rp=pattern(right)
controls=['piperulo','piper','piperque','cavaverare','cavavere','cavaverunt','cavare','excavavere','trivit']
def pages():
    out={}
    st=defaultdict(dict)
    def run(k,book):
        hits=[];seen=Counter();n=0
        for key,txt in book.items():
            row=re.split(r'([.,|])',txt.strip('.,| '))
            n+=sum(bool(w) for w in row[0::2])
            for j,w in enumerate(row[0::2]):
                i=j*2
                if w not in (left,right):continue
                a=1 if w==left else -1
                c=i+2*a
                sep,word=(row[i+a],row[c]) if 0<=c<len(row) else ('','')
                seen[w]+=1
                if w==left and sep=='.' and word==right:seen['pair']+=1
                hits.append([key,j+1,w,sep,word])
        out[k]={'rows':len(book),'nonempty_fields':n,'exact':[seen[w] for w in (left,right,'pair')],'hits':hits}
    for k,v in src.items():
        if v['kind']!='ivtff':continue
        b={}
        for row in rows(k):
            m=re.match(r'<(f\d+[rv]\d*\.\d+),.[A-Za-z0-9]+>\s*(.*)',row)
            if not m:continue
            loc,t=m.groups()
            assert loc not in b
            b[loc]=re.sub(r'<(?:[%$]|![^>]*)>','',t).replace('<->','|')
        run(k,b)
    for row in gzip.decompress(get('text16e6.evt.gz')).decode('latin1').splitlines():
        m=re.match(r'<(f[0-9]+[rv]\d*\.[A-Za-z0-9]+\.\d+);(.)>\s+(\S.*)',row)
        if m:
            loc,ed,t=m.groups()
            t=re.sub('[!%]','',t).rstrip('-=')
            t=re.sub(r'-?\{(?:plant|crease)[^}]*\}','|',t)
            t=re.sub(r'\{[^}]*\}','',t)
            assert loc not in st[ed]
            st[ed][loc]=t
    for ed,b in sorted(st.items()):run('Stolfi-'+ed,b)
    return out

def lex(kd,ki,ka,kw):
    code=' '.join(get(kw).decode('latin1').lower().split())
    for p in ['pdl_part := (n, suffix.entr.target.n);','pdl_key := suffix.entr.target_key;', 'pdl_key = 0','ir.key = 2','pdl_part.n.gender']:
        assert p in code,p
    aff=rows(ka)
    rules=[(i,v.split()[1],aff[i].split()) for i,v in enumerate(aff,1)
           if v.split() in [['SUFFIX','ell'],['SUFFIX','ul'],['SUFFIX','ar']] and aff[i].split()[0] in ('N','X')]
    assert [r[0] for r in rules]==[723,726,729,759,762,765,768,906,909]
    assert all(r[2][1]=='2' and r[2][-1]=='0' for r in rules)
    assert all('gender of root' in aff[i+1] for i,sfx,t in rules if t[:3]==['N','2','N'])
    end=endings(rows(ki))
    @lru_cache(None)
    def legal(t):
        return [(i,x,key,e) for i,x,key,e in end if declension(t,x)]
    ok=lambda s:s and s not in ('zz','zzz') and s.isalpha() and s.isascii()
    stems=[(n,st,tuple(tags[:4])) for n,st,tags in records(rows(kd))]
    def route(branch):
        first=branch in ('ordinary_N','diminutive_gen','ul_ADJ')
        pt=lp if first else rp
        forms=set();fits=set();roots=set();sigs=set();traces=set();unique_features=set()
        def check(w,n,st,rd,af,tag,il,x,ek,e):
            fresh=w not in forms
            if fresh:
                forms.add(w)
                if pt.fullmatch(norm(w)):fits.add(w)
            if w in fits:
                roots.add(n)
                sigs.add(' '.join(x[3:]))
            if w in controls:
                traces.add((w,n,st,' '.join(rd),af,il,ek,e,' '.join(tag),' '.join(x)))
            if branch=='ordinary_V' and st=='cavav' and x[5]=='IND' and x[3]=='PERF' and x[-2]=='3' and x[-1]=='P':
                unique_features.add((w,n,il))
        for n,ss,rd in stems:
            if branch.startswith('ordinary_'):
                if rd[0]!=branch[-1]:continue
                for il,x,ek,e in legal(rd):
                    if (rd[0]=='N' and ek not in (1,2)) or ek<1:continue
                    st=ss[ek-1]
                    if not ok(st):continue
                    check(st+e,n,st,rd,None,rd,il,x,ek,e)
            elif rd[1:3]!=('9','8') and ok(ss[1]):
                st=ss[1]
                for af,sfx,t in rules:
                    if t[0] not in ('X',rd[0]):continue
                    tag=tuple(t[2:-1])
                    choice='ar_'+tag[0] if sfx=='ar' else ('ul_ADJ' if tag[0]=='ADJ' else 'diminutive_gen')
                    if branch!=choice:continue
                    if branch=='diminutive_gen' and not (rd[3]==tag[3] or rd[3]=='C' and tag[3] in 'MF'):continue
                    for il,x,ek,e in legal(tag):
                        if not target_accepts(int(t[-1]),ek):continue
                        check(st+sfx+e,n,st,rd,af,tag,il,x,ek,e)
        result={'slot':left if first else right,'vocab':len(forms),'compatible_types':len(fits),'compatible_lex_rows':len(roots),
                'compatible_ending_tags':sorted(sigs),'control_traces':sorted(traces)}
        if len(fits)<=20:result['compatible_surfaces']=sorted(fits)
        if unique_features:result['cavav_3pl']=sorted(unique_features)
        return result
    return {'stems':dict(Counter(rd[0] for n,ss,rd in stems)),
        'trace_order':'surface, dict row, stem, root, suffix row, ending row, ending key, suffix of final inflection, paradigm, inflection',
        'routes':{k:route(k) for k in ['ordinary_N','diminutive_gen','ul_ADJ','ordinary_V','ar_N','ar_ADJ']}}

def ud():
    by={}
    for k,v in src.items():
        if v['kind']!='UD':continue
        n=0; leftn=Counter();rightv=Counter();lem=[];pairs=[];exact=[];adj=0
        prev=None;sid=None;strict=Counter(); folded=Counter()
        for row in get(k).decode('utf-8').splitlines():
            if not row:
                sid=None;prev=None;continue
            if row.startswith('# sent_id = '):sid=row[12:]
            r=row.split('\t')
            if len(r)!=10 or not r[0].isdigit():continue
            w=mac(r[1]);lemma=mac(r[2]); n+=1
            if w in controls:strict[w]+=1
            for t in controls:
                if w.replace('v','u')==t.replace('v','u'):folded[t]+=1
            if lemma in ('piper','cavo','excavo') or w=='trivit':
                lem.append([sid,r[0],r[1],r[2],r[3],r[5],r[6],r[7]])
            g=norm(w); a=r[3]=='NOUN' and bool(lp.fullmatch(g))
            b=r[3]=='VERB' and bool(rp.fullmatch(g))
            if a:leftn[w]+=1
            if b:rightv[w]+=1
            if prev:
                numeral,w1,pos,a1=prev
                if w1=='piperulo' and w in ('cavaverare','cavavere'):exact.append((sid,numeral,w1,w))
                if pos=='NOUN' and r[3]=='VERB':
                    adj+=1
                    if a1 and b:pairs.append((sid,numeral,w1,w))
            prev=(r[0],w,r[3],a)
        by[k]={'tokens':n,'NOUN_VERB':adj,'surface_exact':strict,'fold_uv_secondary':folded,'NOUN_compatible':leftn,'VERB_compatible':rightv,
               'compatible_pairs':pairs,'exact_pairs':exact,'controls_sid_id_form_lemma_POS_feats_head_rel':lem}
    tot={'NOUN_VERB':sum(t['NOUN_VERB'] for t in by.values()),'tokens':sum(t['tokens'] for t in by.values())}
    for label in ('surface_exact','fold_uv_secondary','NOUN_compatible','VERB_compatible'):
        tot[label]=dict(sum((t[label] for t in by.values()),Counter()))
    for label in ('compatible_pairs','exact_pairs'):tot[label]=sum(len(t[label]) for t in by.values())
    return {'combined':tot,'by_file':by}

def docs():
    ref=json.loads(get('m64bsb0.json'))['sequences'][0]['canvases'][337]
    assert ref['images'][0]['resource']['@id']==src['m64b338.jpg']['url']
    def part(k,start,stop):
        x=get(k).decode('utf-8').split(start)[1].split(stop)[0]
        return ' '.join(re.sub('<[^>]*>',' ',x).split())
    f=part('m64fab.htm','id="P125-B"','id="P126-A"')
    j=part('m64jn.htm','name="s152"','name="s153"')
    assert b'jonst152.jpg' in get('m64frm.htm') and b'Merian, 1650.' in get('m64frm.htm')
    assert f.count('quia antiqui profunde petras pro suis mortuis sepeliendis cavaverunt.')==1
    assert j.count('quas ex cavavere scrobibus.')==1
    return {'bsb_canvas':338,'fabri_P125_B_exact_clause':1,'jonston_s152_typed_split':1,
            'printed_word_images':'see OBSERVATIONS.md; image bytes checked, no OCR inferred'}
def main():
    a_2016=lex('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT','m60hisADDONS.LAT','m60his_words_engine-word_package.adb')
    a_later=lex('m38whitaker.txt','m38inflect.txt','m60whiadd','m60_words_engine-word_package.adb')
    vals={'witness_schema':'counts = first, second, exact adjacent pair. Hit: row, 1-based field, form, intervening separator, right neighbor for first / left for second.',
        'witnesses':pages(),'relaxed_patterns':[lp.pattern,rp.pattern],
        'controls_first_second':{w:[bool(p.fullmatch(norm(w))) for p in (lp,rp)] for w in controls},
        'WW_2016':a_2016,'WW_later':a_later,'UD':ud(),'printed_controls':docs()}
    print(json.dumps(vals,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()

