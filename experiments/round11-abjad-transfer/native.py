"""MS 408, diplomatic coverage and source-vs-redrawing.
Input Arg1: an external directory containing the two PDF versions and four IVTFF texts.
Fetch public research material only if --fetch explicitly provided. Never run downloaded code.
"""
from predict import *
from score import revision
import csv,unicodedata
HERE=Path(__file__).resolve().parent
FILES={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
'GC2a-n.txt':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'}
def load(root,k,fetch):
 p=root/k
 if fetch and not p.exists():
    b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','125','https://www.voynich.nu/data/'+k])
    assert sha(b)==FILES[k]
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_bytes(b)
 assert sha(p.read_bytes())==FILES[k]
 s=p.read_text(encoding='latin1')
 out={}
 for line in s.splitlines():
    m=re.match(r'<(\w+\.\w+),[^>]+>\s*(.*)$',line)
    if m:
        k,w=m.groups();assert k not in out
        w=re.sub(r'<(?!->)[^>]*>','',w).replace('<->','.')
        out[k]=w
    elif line.startswith('<') and not re.match(r'<\w+>\s+',line):raise ValueError(line)
 return out

def coverage(txt):
 panel=collections.defaultdict(collections.Counter)
 for k,s in txt.items():
    loc=k.partition('.')[0]
    if not re.search('[a-z]',s):continue
    # Ambiguous fields or unclear readings are not expanded. Alternative brackets
    # replaced by # so we do not count even a literal substring inside alternatives.
    ta=re.sub(r'\[[^\]]*\]','?',s)
    a=ta.split('.');b=re.split('[.,]',ta)
    c=panel[loc]
    c['literal_words']+=sum(bool(re.fullmatch('[a-z]+',w)) for w in a)
    c['dot']+=a.count('daiin')
    c['comma']+=b.count('daiin')
    c['substring']+=sum(w.count('daiin') for w in b)
 def agg(ps):
    return {'n':len(ps),**{m:[sum(panel[p][m] for p in ps),sum(panel[p][m]>0 for p in ps)] for m in ('dot','comma','substring')}}
 missing=[p for p in panel if not panel[p]['substring']]
 return {'panels':agg(panel),'first':dict(panel['f1r']),'panel_counts':dict(panel),
 'without_literal_substring':missing,
 'of_100_or_more_clear_words':agg([p for p in panel if panel[p]['literal_words']>=100]),
 'most_clear_words_without_substring':sorted(missing,key=lambda v:-panel[v]['literal_words'])[:6]}

# Proposed EVA equivalents of the *pictures* in the three published examples,
# not sound values. See original Table 2 p.32, and visual comparison with photos.
EVA={107:'a',108:'r',109:'o',110:'sh',111:'e',112:'y',121:'t',122:'ch',123:'d',
     124:'iin',125:'k',126:'s',127:'g',134:'l',137:'qo',140:'i',141:'m'}
CODES={c:i for i,u in json.loads((HERE/'ranks.json').read_text()).items() for c in u}
LOCI=[(4,'f78v.7',18,604,658,452,506),(5,'f65r.1',19,293,332,141,180),(2,'f66r.82',17,227,268,100,141)]
def boxes(v,doc,txt):
 key=templ(doc)
 out={}
 for b,k,pg,y1,j1,y3,j3 in LOCI:
    y,j=(y1,j1) if v==1 else (y3,j3)
    page=doc[pg-1]
    pics=[ref for ref,x,yy in sorted(images(page,60,555),key=lambda a:a[1]) if abs(yy-y)<4]
    dic,diag=classify(doc,key,pics);ids=tuple(dic[n] for n in pics)
    choices=rankset(ids,key)
    words=[w for xx,yy,_,_,w,*rest in sorted(page.get_text('words'),key=lambda a:-a[0]) if abs(yy-j)<1]
    literal='.'.join(CODES[x] for w in words for x in unicodedata.normalize('NFKC',w) if x not in ' ،◌' and unicodedata.category(x)!='Mn')
    assert literal
    r={'v1_page':pg,'image_refs':pics,'first':choices[0],'permitted':choices,'printed':literal,'first_hit':choices[0]==literal}
    if v==1:
        r['sensitivity_hit']=literal in sensitivity(ids,key)
        r['picture_EVA']=''.join(EVA[z] for z in ids)
        r['editions']={name:expr[k] for name,expr in txt.items()}
        r['same_GC_untested']={name:r['picture_EVA']==re.sub('[.,]','',expr[k]) for name,expr in txt.items() if not name.startswith('GC')}
    out[str(b)]=r
 return out
def run(root,fetch):
 t={k:load(root,k,fetch) for k in FILES}
 d=source(root/'11180632.pdf',fetch);e=revision(root/'11206387.pdf',fetch)
 c={name:coverage(w) for name,w in list(t.items())[:2]}
 u,v=[set(k['panel_counts']) for k in c.values()]
 joint={m:sum(all(x['panel_counts'][p][m]>0 for x in c.values()) for p in u&v) for m in ['dot','comma','substring']}
 return {'coverage':c,'both':{'n':len(u&v),**joint},'v1':boxes(1,d,t),'v3':boxes(3,e,t)}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1]),'--fetch' in sys.argv),sort_keys=True,indent=1))
