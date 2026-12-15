"""Document the extra check prompted by Step I/II: a vowel-only expansion must keep each consonant."""
from check import *
from collections import Counter
import unicodedata,difflib
def read():
    raw=(DATA/'att2.html').read_bytes().decode('cp1251')
    ol=re.findall(r'<ol\b[^>]*>(.*?)</ol>',raw,re.I|re.S)
    data=[[' '.join(html.unescape(re.sub('<[^>]*>',' ',part)).split()) for part in re.split(r'<li\b[^>]*>',body,flags=re.I)[1:]] for body in ol[1:3]]
    assert all(len(v)==6 for v in data)
    # independent extraction directly via browser-like parser; global sequences, including first broken li
    dom=lxml.html.fromstring((DATA/'att2.html').read_bytes())
    for v,node in zip(data,dom.xpath('//body/ol')[1:3]):
        assert ''.join(''.join(v).split())==''.join(node.text_content().split())
    return data
def inspect():
    I,II=read()
    vowels='АЕЄИІЇОУЮЯЬЪ'
    letters=lambda s:''.join(c for c in s.upper()if c.isalpha()and c not in vowels)
    upper=lambda s:''.join(c for c in s if c.isupper() and c not in vowels)
    def changes(x,y):
        return [{'op':op,'I0':i,'II0':j,'old':x[i:k],'new':y[j:m]}for op,i,k,j,m in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes()if op!='equal']
    for line in I+II:
        assert letters(line)==dark(line)
    out={'lines':[]}
    for n,(a,b) in enumerate(zip(I,II),1):
        x,y=letters(a),letters(b)
        info=dict(row=n,counts=[len(x),len(y)],three_anchor_match=cy(a)==cy(b),all_match=x==y,uppercase_consonants_match=upper(a)==upper(b),distance=ref(x,y),edits_one_alignment=changes(x,y),lowercase_consonants=[c for c in b if c.islower()and letters(c)],uppercase_vowels=[c for c in b if c.isupper()and c in vowels])
        if n in [2,3]:
            assert x[15:19]=='КБЗЙ'
            info['same_offsets_1based_16_19']=[x[15:19],y[15:19]]
            if n==3:assert x[:15]==y[:15] and x[19:]==y[19:]
        out['lines'].append(info)
    out['global_distance']=ref(letters(''.join(I)),letters(''.join(II)))
    out['chart_group_projection']={'alphabet':'ВЛКХ','I':len(cy(''.join(I))),'II':len(cy(''.join(II)))}
    out['components']={'casefold_letters_discarded':sorted(c for c in set(''.join(I+II).upper()) if c.isalpha()and not letters(c))}
    out['p0_counts']={}
    for src in sources:
        rows=[l for l in (R/src).read_text(encoding='latin1').splitlines()if l.startswith('<f18r.')]
        pc=[line for line in rows if ',+Pc>'in line]
        out['p0_counts'][src]={'total':len(rows),'p0':sum('P0>' in line for line in rows),'pc':len(pc),'excluded_pc_projection':[''.join(c for c in v.split('>')[1] if c in 'old')for v in pc]}
    return out
if __name__=='__main__': print(json.dumps(inspect(),indent=2,ensure_ascii=False))
