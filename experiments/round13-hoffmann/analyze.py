"""Deterministic Chapter 2 algorithm and unaltered illustrative locations. No biological instructions.
Usage: python -B analyze.py <Academia-public-HTML-saved> <directory-containing-IVTFF-files>
"""
from grid2 import *
import collections,itertools,math,random,statistics
from functools import lru_cache
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round8-solar-object'))
from verify import tokens
FILES={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
       'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
ROMAN=['I','II','III','IV','V','VI']
def appendices(pages,chapter):
 r={"A":range(504,614),"B":range(614,621)}[chapter]
 a=[];b=[]
 for i in r:
  cs=pages[i].strip().split('\n\n')
  if i in [504,614]:ws=cs[-3].splitlines()+cs[-1].splitlines();answers=cs[-2]
  else:ws=cs[0].splitlines();answers=cs[1]
  assert all(re.fullmatch('[a-z]+',x) for x in ws)
  a+=ws
  for v in answers.splitlines():
   q=v.split()[0]
   if q in ('special',):continue
   if q=='?':
    assert not b[-1][1],b[-1];continue
   if re.fullmatch('[IV ]+',v):b[-1][1]+=v.split()
   else:b.append([q,[],i])
 assert len(a)==len(b)=={"A":2247,"B":127}[chapter]
 return [(w,s,cls,i) for w,(s,cls,i) in zip(a,b,strict=True)]

def ordered(g,p):
    return ('/'.join(eva(v) for v in p if v),[ROMAN[j] for j,v in enumerate(p) if v])
def appraisal(g,rows,mode=0,verbose=False):
    entries=[]
    for w,s,cla,pnum in rows:
        parses=g.parses(w,mode)
        top=g.best(parses)
        def same(q):return ordered(g,q)==(s,cla)
        d={'word':w,'article_sheet':pnum,'declared_vacant':len(cla)==0,'chapter_3_list':w in EXCEPTIONS,
           'spelling_rejoins':w==s.replace('/',''),'column_count_ok':len(cla)==s.count('/')+1,
           'any':bool(parses),'multiple':len(parses)>1,'multiple_I':len({p[0]for p in parses})>1,
           'printed_division':any(ordered(g,p)[0]==s for p in parses),
           'printed_roles':any(map(same,parses)),
           'preferred_division':any(ordered(g,p)[0]==s for p in top),
           'preferred_roles':any(map(same,top)),
           'preferred_single':len(top)==1}
        entries.append(d)
    z={'n':len(entries),'types':len(set(x[0] for x in rows)),
       'flags':{k:sum(d[k] for d in entries) for k in entries[0] if k not in ('word','article_sheet')},
       'unregistered':len({x[0] for x in rows if glyphs(x[0]) is None})}
    if verbose:
        z['no_parse']=[q['word'] for q in entries if not q['any']]
        z['spelling_not_preserved']=[q['word'] for q in entries if not q['spelling_rejoins']]
        z['question_marks']=[q['word'] for q in entries if q['declared_vacant']]
        if len(rows)<200:
            z['unaccounted']=[{'sheet':i,'key':w,'printed':s,'groups':cla,'preferred':[pretty(p)for p in g.best(g.parses(w))]} for (w,s,cla,i),d in zip(rows,entries) if not d['preferred_roles']]
    return z
def native(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==FILES[path.name]
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        m=re.fullmatch(r'<(\w+\.\w+),([^>]+)>\s*(.*)',line)
        if not m:continue
        loc,role,s=m.groups()
        if role[1] not in 'LP':continue
        s=re.sub(r'(?<=[a-z])<![^>]*>(?=[a-z])','~',s.replace('<->','.'))
        s=re.sub(r'<[%$]>|<![^>]*>','',s)
        ww,miss=tokens(s)
        yield loc,role,ww,miss
def eval_native(path,g,appendix):
    c=collections.defaultdict(collections.Counter)
    seen=collections.Counter()
    hits=[]
    labelset=set()
    roles={}
    L={**{'f89r2.'+str(z):'f89r2-4' for z in range(29,35)},
       'f99r.13':'f99r-row2-2',**{'f99r.'+str(v):'f99r-container2-'+str(v-19)for v in range(19,28)},
       'f99r.12':'f99r-row2-1','f99r.14':'f99r-row2-3'}
    @lru_cache(None)
    def parse(w):return g.parses(w),g.best(g.parses(w))
    for loc,r,ww,miss in native(path):
        group=c[r[1]]
        if loc in L:
            roles[loc]={'role':r,'test':L[loc],'words':[g.summary(w) for w in ww],'excluded':miss}
        group['excluded']+=miss
        for w in ww:
            if r[1]=='L':labelset.add(w)
            z,top=parse(w)
            event={'exact_token':w=='otal','any_herb':any(eva(p[0])=='otal'for p in z),
              'preferred_herb':bool(top) and {eva(p[0])for p in top}=={'otal'}}
            if any(event.values()):
                seen[w]+=1
                hits.append({'loc':loc,'role':r,'word':w,**event})
            group['n']+=1
            group['glyphs_known']+=int(bool(glyphs(w)))
            group['any_parse']+=int(bool(z))
            for k,v in event.items():group[k]+=int(v)
    assert roles.keys()==L.keys(),sorted(set(L)-roles.keys())
    unlabeled=sorted(labelset-appendix)
    eligible=[x for x in unlabeled if len(glyphs(x) or '')>=2]
    holdout={'all_clear_label_types':len(labelset),'not_in_A_B':len(unlabeled),
             'unknown_glyph_inventory':sum(glyphs(w)==None for w in unlabeled),
             'two_glyph_plus_unlisted_types':len(eligible),
             'accepted':sum(bool(parse(w)[0])for w in eligible),
             'many_names_legal':sum(len({p[0]for p in parse(w)[0]})>1 for w in eligible),
             'exact_herb_examples':[w for w in eligible if any(eva(p[0])=='otal'for p in parse(w)[1])]}
    return {'fixed_roles':dict(sorted(roles.items())),'all':dict(c),'hit_words':dict(sorted(seen.items())),
            'label_hits':[h for h in hits if h['role'][1]=='L'],
            'all_hits':hits,'new_label_types':holdout,'control':control(g,eligible)}
def control(g,eligible):
    # Condition on prior method being able to tokenize original. Give each
    # distinct form equal weight. Enumerate through eight interior glyphs;
    # use a fixed Monte Carlo sample only for longer forms.
    def one(w):
        code=glyphs(w)
        if len(set(code[1:-1]))<2:return
        begin,inner,end=code[0],code[1:-1],code[-1]
        take= len(inner)>8
        def altered():
            if take:
                r=random.Random('Hoffmann-10:'+w)
                for _ in range(4096):yield begin+''.join(r.sample(inner,len(inner)))+end
            else:
                for y in sorted(set(itertools.permutations(inner))):yield begin+''.join(y)+end
        hits=den=skip=0
        for cand in altered():
            if cand==code:continue
            e=eva(cand)
            if glyphs(e)!=cand:
                skip+=1;continue
            hits+=bool(g.parses(e))
            den+=1
        if den:return bool(g.parses(w)),hits/den,take,den,skip
    z=[v for w in eligible if (v:=one(w))]
    return {'n':len(z),'accepted':sum(w[0]for w in z),'expected_after_interior_shuffle':round(sum(w[1]for w in z),5),
            'stochastic_long_strings':sum(w[2]for w in z),'altered_denominator':sum(w[3]for w in z),'ambiguous_reparse_skips':sum(w[4]for w in z)}
def run(pages,root):
    for n,h in [(92,'096cecfebff6560c305bf289cbb9109fdf92da3377407e527ba07522649058eb'),(93,'64c1a8207db489026fdd3a819a14155b50dc89956ab105c072fc4ad304d43a59')]:
        assert hashlib.sha256(pages[n].encode()).hexdigest()==h
    tag=''.join(chr(ord(k)+0xf000) for k in 'okae')
    assert all(tag in pages[i] for i in [93,142,183])
    assert all('Mentha viridis' in pages[i] for i in [142,183])
    assert 'Mentha piperita' in pages[93]
    g=Grammar(pages)
    keys=set()
    out={'code_counts':[len(g.base),len(g.I)],'source_cases':['p93','p142','p183'], 'legacy':['f89r2.L4.2 L variant', g.summary('atalsy')], 'section3_conflicts':{'text_terminal_glyphs':eva('1csc'),'appendix_summary_glyphs':eva('#csc'),'appendix_summary_EVA':'shes','appendix_rows':{}}, 'difference_printed_EVA':[sorted(eva(v)for v in g.I-Grammar(pages,printed=True).I),sorted(eva(v)for v in Grammar(pages,printed=True).I-g.I)]}
    for k in ['A','B']:
        rows=appendices(pages,k)
        keys.update(row[0]for row in rows)
        out['section3_conflicts']['appendix_rows'][k]=[row for row in rows if row[0] in ('shes','shese','chese')]
        out['section3_conflicts']['appendix_rows'][k+'_test']=[row for row in rows if row[0] in ('otal','otalsy','otalam')]
        gg=g if k=='B' else Grammar(pages,extra=False)
        out[k]={'strict':appraisal(gg,rows,0,True),'column_clean':appraisal(gg,[r for r in rows if r[0]==r[1].replace('/','') and len(r[2])==r[1].count('/')+1]),'allow_IV_V_y':appraisal(gg,rows,1),
             'all_ordered':appraisal(gg,rows,2),'alternative_printed_ykeeo':appraisal(Grammar(pages,k=='B',True),rows),
             'extra_I_only_difference':appraisal(Grammar(pages,k!='B'),rows)['flags']['any']}
    out['native']={n:eval_native(root/n,g,keys)for n in FILES}
    assert out['difference_printed_EVA']==[['yteeo'],['ykeeo']]
    assert all(g.summary(w)['preferred']==[s]for w,s in [('otal','1:ot 4:a 5:l'),('otalsy','1:otal 6:sy'),('otalam','1:otal 4:a 5:m')])
    return out
if __name__=='__main__':
    print(json.dumps(run(doc(sys.argv[1]),Path(sys.argv[2])),indent=1))

