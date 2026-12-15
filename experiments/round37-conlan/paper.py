from pathlib import Path
from hashlib import sha256
import re,os
def rows(f):
    from lxml import html
    d=html.fromstring(f.read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
    for e in d.xpath('//script|//style'):
        e.drop_tree()
    t=' '.join(d.text_content().split())
    # Anchor between numbered labels, excluding heading after each paragraph.
    m=re.findall(r'P([123]) L(\d\d) ([a-z ]+?)(?=P[123] L[0-9]{2}|Paragraph (?:Two|Three)|Conclusion)',t)
    assert len(m)==41 and [int(i)for p,i,s in m]==list(range(1,42))
    assert [int(p)for p,i,s in m]==[1]*15+[2]*10+[3]*16
    return [s.strip() for p,i,s in m]
def digest(a):return sha256(('\n'.join(a)+'\n').encode()).hexdigest()
if __name__=='__main__':
    z=rows(Path(os.environ.get('VM_CON','../lstrong/conlan.html')))
    print('all',digest(z))
    for n,t in enumerate((z[:15],z[15:25],z[25:])):
        print(n+1,digest(t))

