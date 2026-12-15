#!/usr/bin/env python3
"""Fixed graphic comparison; no interpretation is scored as language truth."""
import argparse, collections, hashlib, json, re
from pathlib import Path

INPUTS={
 'ZL3b':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT2a':('calendar/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'RF1b':('calendar/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
}
CORE={'u':'q','s':'o','t':'k','T':'t','a':'d','n':'y','q':'a','S':'ii','θ':'n','Θ':'in','i':'i'}
MORE={'d':'l','b':'ch','l':'r','e':'ee','r':'e','h':'sh','k':'s'}
P56_CONS=(('1-second-with-T',1,'special',( 'chchsty',)),('1-second-without-T',1,'special',('chchsy',)),
 ('4-initial',4,'first',('qot','chor','chor','chokor')),('10-threespaces',10,'last',('r','ok','aiin')),
 ('10-joined',10,'last',('r','okaiin')),('12-whole',12,'whole',('sh','cho','kchey','qokokchy')),
 ('13-literal',13,'first',('okchy','chokch','eo')),('17-initial',17,'first',('chokeey','qokcheey')),
 ('19-last',19,'whole',('otchey','keol','daiin')))
P78=('okchdldlo','okchdy')
EXACT=('ok','ot','qok','qot','aiin','okaiin','otaiin','qokaiin','qotaiin','daiin','ches','raiin',*P78)
PAIRS={'st_qist':tuple((a,'aiin') for a in ('ok','ot','qok','qot')), 'brk_qist':(('ches','aiin'),),
       'usten_lqist':tuple((a,'raiin') for a in ('qokeey','qoteey')),
       'full_usten_kqd_lqist':tuple((a,'sal','raiin') for a in ('qokeey','qoteey'))}
FACES=('f56r','f56v','f28v','f29v','f78r','f78v','f82r','f82v','f35v','f66v','f71r')
RX=re.compile(r'^<(f(?:\d+[rv]\d*|Ros))\.(\d+),.([A-Za-z][A-Za-z0-9]+)>\s+(.*)$')
META=re.compile(r'^<(f\d+[rv]\d*)>.*?\$L=([AB])')
LET=re.compile('c[kftp]h|ch|sh|[a-z]')

def trans(w,more=True):
    m=({**CORE,**MORE} if more else CORE)
    return ''.join(m.get(c,'['+c+']') for c in w)

def rows(s,mode):
    for line in s.splitlines():
        m=RX.match(line)
        if not m:continue
        f,i,c,a=m.groups()
        remains=re.sub(r'<-[^<>]*>','|',a)
        remains=re.sub(r'<[^<>]*>','',remains)
        remains=re.sub(r'\s+','',remains)
        if mode=='split':remains=remains.replace(',','.')
        if mode=='join':remains=remains.replace(',','')
        yield f,int(i),c,[tuple(w for w in p.split('.') if w) for p in remains.split('|')],a

def seqpoints(ss, options):
    ans=[]
    for f,i,c,parts,a in ss:
        for k,p in enumerate(parts,1):
            for x in options:
                for j in range(len(p)-len(x)+1):
                    if p[j:j+len(x)]==x:ans.append([f,i,c,k,j+1,'.'.join(x)])
    return ans

def positioned(part,rule,x):
    if rule=='whole':return part==x
    if rule=='first':return part[:len(x)]==x
    if rule=='last':return part[-len(x):]==x
    if rule=='special':return len(part)>=2 and part[1:2]==x
    raise ValueError(rule)

def encode_counts(data,kind,txt='any', lang=None):
    all_forms=collections.Counter(w for f,i,c,parts,a in data for p in parts for w in p if re.fullmatch('[a-z]+',w) and (txt=='any' or c==txt) and (lang is None or kind.get(f)==lang))
    N=sum(all_forms.values()); first={};end={};also={}
    for pfx in ('q','o','d','y'):
        cs=[(w,n) for w,n in all_forms.items() if len(LET.findall(w))>=2 and LET.findall(w)[0]==pfx]
        first[pfx]=sum(n for w,n in cs)
        also[pfx]={
           'matched_tokens_global':sum(n for w,n in cs if w[1:] in all_forms),
           'types':len(cs),'matched_types_global':sum(w[1:] in all_forms for w,n in cs),
           'occurrence_anywhere_in_glyph_token':sum(n for w,n in all_forms.items() if pfx in LET.findall(w)),
           'not_initial_but_present':sum(n for w,n in all_forms.items() if pfx in LET.findall(w)[1:]),
        }
    for w,n in all_forms.items():
        c=LET.findall(w)[-1];end[c]=end.get(c,0)+n
    def fam(rex):return sum(n for w,n in all_forms.items() if re.match(rex,w))
    return {'groups':N,'types':len(all_forms),'first_multiglyph':first,'prefix_comparisons':also,'ends':dict(sorted(end.items())),
            'stem_occurrence_exact':{w:all_forms[w] for w in EXACT},
            'root_prefix_broad':fam(r'q?o[kt]'),'most_common':all_forms.most_common(8)}

def variants(text):
    labs={m[1]:m[2] for line in text.splitlines() if (m:=META.match(line))}
    output={}
    for mode in ('retain','split','join'):
        a=list(rows(text,mode));ret={}
        for f in FACES:
            rs=[r for r in a if r[0]==f];sp={}
            for label,ln,rule,x in P56_CONS:
                sp[label]=[
                    {'class':c,'segments':p,'match': bool(p) and positioned(p[0] if rule!='last' else p[-1],rule,x)} for ff,ii,c,p,raw in rs if ii==ln and c=='P0']
            s=[r for r in rs if r[2]=='P0']; rr=[r for r in rs if r[2].startswith('L')]
            ret[f]={'p0_groups_literal':sum(len(p) for ff,ii,c,parts,raw in s for p in parts),
                    'label_groups_literal':sum(len(p) for ff,ii,c,parts,raw in rr for p in parts),
                    'p0_exact':{w:seqpoints(s,((w,),)) for w in EXACT},
                    'label_exact':{w:seqpoints(rr,((w,),)) for w in EXACT},
                    'p0_sequences':{k:seqpoints(s,x) for k,x in PAIRS.items()},
                    'labels':[[i,c,p]for ff,i,c,p,raw in rr],
                    'p56_anchors':sp if f in ('f56r','f56v','f28v','f29v') else {}}
        output[mode]={'p0_all':encode_counts(a,labs,'P0'),'p0_A':encode_counts(a,labs,'P0','A'),
                      'p0_B':encode_counts(a,labs,'P0','B'),'anywhere':encode_counts(a,labs),
                      'sources':ret, 'n_faces_in_currier':dict(collections.Counter(labs.values())),
                      'all_p0_sequences_count':{k:len(seqpoints([r for r in a if r[2]=='P0'],xs)) for k,xs in PAIRS.items()},
                     }
    return output

def count_arabic(s):
    lines=[]
    for l in s.splitlines():
        if not l.strip() or l.lstrip().startswith('#'):continue
        l=re.sub(r'^\d+\|\d+\|','',l)
        lines.append(l)
    raw=[w for l in lines for w in l.split()]
    aa=[]
    for w in raw:
        chars=''.join(c for c in w if '\u0621'<=c<='\u064a')
        if chars:aa.append(chars)
    return {'verses':len(lines),'words':len(aa),'final_nun':sum(w.endswith('ن') for w in aa),
       'final_mim':sum(w.endswith('م') for w in aa), 'diacritic_nunation':sum(any(c in w for c in 'ًٌٍ') for w in raw),
       'explicit_title_plus_justice':sum(len(re.findall(r'(?:^|\s)ست\s+(?:ال)?قسط(?:\s|$)',' '.join(''.join(c for c in w if '\u0621'<=c<='\u064a') for w in l.split()))) for l in lines)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--voynich',type=Path,default=Path(__file__).resolve().parents[1]);ap.add_argument('--tanzil',type=Path,required=True);a=ap.parse_args()
    src=a.tanzil.read_bytes(); assert hashlib.sha256(src).hexdigest()=='228df2a717671aeb9d2ff573002bd28d6b3f973f4bc7153554e3a81663d67610'
    control=count_arabic(src.decode('utf-8'))
    output={'core':CORE,'calibrated_secondary':MORE,'fixed_sanity':{k:trans(k) for k in ('stbadads','stban','stqSθ','ustqSθ','aqiΘ','bbkTn','brk','lqSθ')},'tanzil_simple_clean':control,'transcriptions':{}}
    for vr,(fn,sha) in INPUTS.items():
        b=(a.voynich/fn).read_bytes();assert hashlib.sha256(b).hexdigest()==sha,(vr,'hash mismatch')
        output['transcriptions'][vr]=variants(b.decode())
    print(json.dumps(output,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
