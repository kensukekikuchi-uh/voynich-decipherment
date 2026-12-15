"""Load public digital editions as paired glyph strings; no markup directives are executed.
Python 3.11+. The XML corpora are NOT redistributed. Use fetch.py for provenance and hashes.
"""
from __future__ import annotations
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from xml.etree import ElementTree as ET
import unicodedata as ud
import json,re,zipfile,html
from dataclasses import dataclass

HERE=Path(__file__).resolve().parent
def sha(b):return sha256(b).hexdigest()
def check(p,v):
    z=sha(Path(p).read_bytes())
    if z!=v: raise ValueError((p,'SHA256 mismatch. Review version before rerunning.',z))
    return Path(p)
def stable(string):return sha(string.encode())
def read_vms(p):
    return check(p,'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc').read_text('latin1').splitlines()
def getgroups():
    return json.loads(check(HERE/'r2_folds.json','466e277eeecfeedb5978abd5010bcec7299bc3b1a0e594152b9b42e16c3fbf0b').read_text())
def write(p,x):
    Path(p).write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def phases(groups,name):
    a=sorted(set(groups),key=lambda x:stable('MS408|abbr|1|'+name+'|'+x))
    return {x:('fit' if i<len(a)//2 else 'test') for i,x in enumerate(a)}

@dataclass(frozen=True)
class Line:
    group:str
    key:str
    words:tuple # tuples (expanded, generic, omitted, direct), same tokenization
    bits:int=0
    def get(self,i):
        return tuple(x[i] for x in self.words)

def visnorm(s):
    # explicit overline, not a macron produced by decomposition of Latin letters
    s=s.lower().replace('\u0304','~').replace('\u0366','o').replace('\u0364','e').replace('ſ','s').replace('ß','ss').replace('ð','d').replace('þ','t').replace('ȝ','z').replace('æ','ae').replace('œ','oe')
    return re.sub('[^a-z~\ue100-\ue3ff]','',ud.normalize('NFKD',s))
def norm(s):return visnorm(s).translate(str.maketrans('jkvw','icuu'))
def vw(p,strict=False):
    group=getgroups();out=[]
    for row in read_vms(p):
        m=re.fullmatch(r'<([^>,.]+)\.([^>]+),.(P.)>\s*(.*)',row)
        if not m:continue
        pg,n,t,body=m.groups();g=group[pg]
        if g['phase']!='test' or strict and t!='P0':continue
        s=re.sub(r'<[^>]*>','',re.sub(r'<[~-]>','.',body)).strip()
        cells=[w for w in s.split('.') if w]
        if len(cells)<4 or not all(re.fullmatch('[dseayqoirlnmfpktgch]+',w.replace(',','')) for w in cells):continue
        words=[]
        for cell in cells[1:-1]:
            if strict:cell=re.sub(r'^qo(?=[a-z])','Q',cell).replace('ch','C').replace('sh','S')
            words.append((cell.replace(',',''),)*4)
        out.append(Line(g['bifolium'],pg+'.'+n,tuple(words)))
    return out

def macro(a,b):
    if '~' not in a:return False
    # only a single inserted e/m/n per marked letter, before or after that letter
    if not re.fullmatch(r'(?:[a-z]~?)+',a) or len(a)!=len(b):return False
    tst=re.sub(r'([a-z])~',r'(?:\1[emn]|[emn]\1)',a)
    return bool(re.fullmatch(tst,b))
def germ_word(token):
    d=norm(token.get('utf'));a=norm(token.get('ascii'));u=d.replace('~','')
    if not u:return None
    if macro(d,a):return (a,d,u,d)
    return (u,)*4
def pages(root):
    locs={};cur=None;line=None;tm={}
    for elem in root.find('layoutinfo'):
        if elem.tag=='page':cur=elem.get('no');side=elem.get('side','')
        if elem.tag=='line':locs[elem.get('range').split('..')[0]]=(cur,side,elem.get('id'))
    page=None
    for tok in root.iter('token'):
        spots=[]
        for d in tok.findall('tok_dipl'):
            if d.get('id') in locs:page=locs[d.get('id')]
            if page is None:raise ValueError(tok.attrib)
            spots.append(page)
        tm[tok.get('id')]=(spots[0],spots[-1])
    return tm
def german(p,conservative=False):
    root=ET.parse(p);tm=pages(root);info=Counter();lines=defaultdict(list)
    for tok in root.iter('token'):
        start,end=tm[tok.get('id')];info['tokens']+=1
        if start!=end:info['spanning_tokens_skipped']+=1;continue
        if conservative and start[0] in ['055','056']:continue
        for a in tok.findall('tok_anno'):
            if conservative and a.get('utf').lower() in ('o','c\u0301'):continue
            word=germ_word(a)
            if not word:continue
            info['lexical']+=1
            info['any_macron']+=int('\u0304' in a.get('utf'))
            info['selected_macron']+=int(word[0]!=word[1])
            lines[start].append(word)
    data=[Line(x[0],''.join(x),tuple(w[1:-1])) for x,w in lines.items() if len(w)>=4]
    return data,dict(info)

def ppea(p):
    info=Counter();out=[];root=ET.parse(p);leaf=None
    def flatten(node):
        if node.tag in ['note','del','reg','corr','rdg','supplied','gap','ref','ptr']:return ''
        if node.tag=='space':return ' '
        contents=(node.text or '')+''.join(flatten(x)+(x.tail or '') for x in node)
        if node.tag=='expan':
            x=norm(contents)
            if not x:return ''
            info['expan_tags']+=1
            return '{'+x+'}'
        return contents
    for el in root.iter():
        if el.tag=='milestone' and el.get('unit')=='fol.':
            leaf=re.sub(r'[rv]$','',el.get('n'))
        if el.tag!='l' or not leaf:continue
        info['verse_lines']+=1
        if el.find('.//lb') is not None:info['with_lb_excluded']+=1;continue
        words=[]
        for w in flatten(el).split():
            x=norm(w);y=norm(re.sub(r'\{[a-z]+\}','~',w));z=y.replace('~','') or '~'
            if x and y:words.append((x,y,z,y))
        if len(words)>=4:out.append(Line(leaf,el.get('id'),tuple(words[1:-1])))
    return out,dict(info)

def french(p):
    z=zipfile.ZipFile(p)
    defs=[]
    for name in ('abbreviations_french.dtd','abbreviations.dtd'):
        # Only read static markup strings, do not execute external entity references.
        defs+=re.findall(r'<!ENTITY ([^\s]+) "([^"]*)">',z.read(name).decode())
    dtd=dict(defs[::-1]);s=z.read('ECMEN_ParisBnFMssFr.xml').decode()
    strip=lambda text:html.unescape(re.sub(r'<[^>]+>','',text))
    sig={};ex={};info=Counter();out=[]
    def sym(m):
        shape=strip(m[1])
        if not shape:return ''
        return sig.setdefault(shape,chr(0xe100+len(sig)))
    def expand(m):
        entity=m[1]
        if entity in ['apos','#x0303']:return ''
        if entity not in dtd:raise ValueError(entity)
        v=dtd[entity]
        orig=re.search(r'<orig>(.*?)</orig>',v)
        if orig:return strip(orig[1])
        info['explicit_abbreviations']+=1
        a=norm(strip(re.search(r'<expan>(.*?)</expan>',v)[1]))
        y=re.search(r'<abbr>(.*?)</abbr>',v)[1]
        y=norm(strip(re.sub('<am>(.*?)</am>',sym,y)))
        if not a or not y:raise ValueError((entity,v,a,y))
        tag=chr(0xe500+len(ex));ex[tag]=(a,y)
        return tag
    for d in s.split('<TEI ')[1:]:
        dt=re.search(r'<origDate[^>]*>',d)
        ys=list(map(int,re.findall('"([12]\\d{3})',dt[0] if dt else '')))
        if not ys or min(ys)<1300 or max(ys)>1499:continue
        name=re.findall(r'<idno[^>]*>([^<]+)</idno>',d)[0];info['dated_candidates']+=1;line=0
        for b in re.findall(r'<body\b[^>]*>(.*?)</body>',d,re.S):
            b=re.sub(r'<(note|del|fw|supplied|corr)\b[^>]*>.*?</\1>',' ',b,flags=re.S)
            for t in re.split(r'<lb\b[^>]*>',b)[1:]:
                line+=1;info['line_breaks']+=1;words=[];ex.clear()
                if re.search(r'<(gap|choice)\b',t):continue
                raw=re.sub(r'&([^;\s]+);',expand,re.sub(r'<[^>]+>','',t))
                for w in raw.split():
                    a=norm(''.join(ex[ch][0] if ch in ex else ch for ch in w))
                    y=norm(''.join(ex[ch][1] if ch in ex else ch for ch in w))
                    g=re.sub('[\ue100-\ue3ff]','~',y);plain=g.replace('~','') or '~'
                    if a and y:words.append((a,g,plain,y))
                if len(words)>=4:out.append(Line(name,name+':'+str(line),tuple(words[1:-1])))
    info['distinct_am_mark_types']=len(sig)
    return out,dict(info)
