"""Direct comparison of the three cited MS408 f16r lines.
No proposed new sound values. No semantic data or therapeutic advice.
"""
from blind import *
import html,hashlib,collections
def load_old(D):
    raw=(D/'comment2013.html').read_text(encoding='utf8')
    def comment(text,num):
        t=text.split('#comment-'+str(num)+'"><time',1)[1].split('class="comment-content">',1)[1].split('</div>',1)[0]
        return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>',' ',t))).strip()
    earlier=comment(raw,1872)
    mention=comment(raw,1895)
    anchor=comment((D/'comment2023.html').read_text(encoding='utf8'),5068)
    chunk13=earlier.split('where they seem to read, “')[1].split('”')[0].replace(' (the h needs a downstroke added)','')
    assert '5 more instances' in mention and 'h-s-h-e-s-h' in anchor
    code=load16(D/'ninja2016.html')
    target=chunk13.split()
    assert len(target)==10
    inv={v:k for k,v in S.items()}
    assert all(len(p)==1 for p in inv if p not in ('ng','dw'))
    def part(t):
        v=t.replace('(een)','X').replace('(u/v)','u')
        return ''.join(inv[c] if c!='X' else 'K' for c in v)
    c13=[part(x)for x in target]
    assert [eva(s)for s in c13]=='ychykchy dychy kchy shcthy shtshy oktchokyd qokchkor dl dy shey'.split()
    return {'hash_comment_plain':{str(i):hashlib.sha256(t.encode()).hexdigest()for i,t in ((1872,earlier),(1895,mention),(5068,anchor))},
          'p2013':c13,'p2016':code}
def load16(f):
    t=f.read_text(encoding='utf8')
    assert '22-08-2016, 10:19 PM' in t
    t=re.sub(r' +',' ',html.unescape(re.sub(r'<[^>]*>','',t)))
    z=[v.strip()for v in t.splitlines()if v.strip()]
    k=z.index('...9 19h19')
    raw=[z[k].lstrip('.')]+z[k+1:k+3]
    j=z.index('...9 19h19',k+1)
    after=[z[j].lstrip('.')]+z[j+1:j+3]
    assert raw==['9 19h19','891oh19 #K9 #k#9 #o k1oh98','4oh1oy 8e 89 #c9']
    assert after==[raw[0],raw[1].replace('891oh','8919h'),raw[2]]
    assert 'nsre(ya)' in t and 'presr(u/v)'in t
    return {'written':raw,'amended':after}
def reduce16(s):
    return ''.join(s).replace(' ','')
def variants(lines_):
    a,b,c=lines_
    assert b.replace(' ','').startswith('891o')
    j=b.index('o')
    return {'written':[a,b,c],'amended':[a,b[:j]+'9'+b[j+1:],c]}
def dist(a,b):
    z=list(range(len(b)+1))
    for i,s in enumerate(a,1):
        w=[i]
        for j,t in enumerate(b,1):
            w.append(min(w[-1]+1,z[j]+1,z[j-1]+int(t!=s)))
        z=w
    return z[-1]
def summary(u,claims):
    w=claims['p2013']
    xx=[w[0],' '.join(w[1:6]),' '.join(w[6:])]
    n=claims['p2016']
    results={}
    for key,l in variants(u).items():
        t=reduce16(l)
        ans={'atom_spaced':l,'atom_count':len(t),'letter_repr_by_line':[sound(v.replace(' ','')) for v in l]}
        for k,z in [('2013as2025',xx),('2016printed',n[key])]:
            ans[k]={'expected_atom_count':len(reduce16(z)),
                'continuous_exact':t==reduce16(z),
                'edit_distance':dist(reduce16(z),t),
                'same_breaks':l==z,
                'per_line_diff':[dist(a.replace(' ',''),b.replace(' ',''))for a,b in zip(z,l)]}
        results[key]=ans
    return results
def info(t,claims):
    # z = normalized paragraph-level EVA with dots preserved; commas are one optional split.
    res={}
    for o in ('small','large'):
        g=[]
        for i,s in enumerate(t):
            z=words(s,o)
            a=[glyphs(x) for x in z]
            if None in a:return {'reason':'unsupported grapheme'}
            a=' '.join(a)
            if i==0:
                j=0
                for cut in range(len(a)-1,-1,-1):
                    j+=int(a[cut]!=' ')
                    if j==6:break
                a=a[cut:]
            g.append(a)
        res[o]=summary(g,claims)
    return res
def external(p,targets):
    e=[]
    for target in targets:
        d=collections.defaultdict(list)
        for face,ls in p.items():
            for loc,role,z in ls:
                for ix,w in enumerate(words(z),1):
                    if w==target:
                        d['at_subject'if face=='f16r' else 'other'].append([loc,ix,role])
        e.append({'word':target,'found':d,'n_other':len(d['other'])})
    return e
def run(D,M):
    h=doc(D/'pub.html');c=claims(h)
    cl=load_old(D)
    old=(D/'old16').read_bytes()
    assert hashlib.sha256(old).hexdigest()=='e529d974522846a6e7475c1a7969c5a6e5eeb4f6a7da40b5f39222ddf7d438a8'
    cases={}
    for tag in ('H','F','C'):
        z=[]
        for i in (11,12,13):
            m=re.search(r'<f16r.P2\.'+str(i)+';'+tag+r'> +([^\s]*)',old.decode('latin1'))
            z.append(m[1].split('-{plant}')[0].rstrip('=').replace('!',''))
        cases['old_'+tag]={'verbatim_field':z,'whole':info(z,cl)}
    x1=eva(cl['p2013'][6]);x2=eva(cl['p2016']['written'][2].split()[0])
    assert x1=='qokchkor'and x2=='qokchor'
    for f in FILES:
        data=lines(M/f)
        z=[(loc,raw)for loc,role,raw in data['f16r'] if role[1:]=='P0'][-3:]
        assert [loc for loc,s in z]==['f16r.'+str(i)for i in [11,12,13]]
        s=[r for _,r in z]
        cases[f]={'verbatim_field':s,'whole':info(s,cl),'all_locus_hits':external(data,[x1,x2])}
        if f.startswith('ZL'):
            cases[f]['one_printed_alternative_ch_only']=info([x.replace('[{oh}:ch]','ch')for x in s],cl)
    s=' '.join(''.join(chr(ord(x)-61440) if 61440<=ord(x)<61696 else x for x in h[774]).split())
    assert 'qokchor 0.0002 9 4oh1oy pres/r/(u/v)'in s
    return {'document':cl,'comparison':cases,'appendix_C_774':'qokchor, 9, 4oh1oy, pres/r/(u/v)'}
if __name__=='__main__':
    print(json.dumps(run(Path(sys.argv[1]),Path(sys.argv[2])),indent=1,ensure_ascii=False))

