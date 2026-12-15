from norm2 import *
import os,sys
from lxml import html
p=Path(os.environ.get('LF_ART','../lstrong/v38art.html'))
d=html.fromstring(p.read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
for x in d.xpath('//script|//style'):x.drop_tree()
s=' '.join(d.text_content().split())
m='Daniel Huerta Herráiz | LFV-X Lab | Julio de 2026'
n='Daniel Huerta Herráiz | LFV-X Lab | 30 de julio de 2026'
s=s[s.index(m):s.index(n)]
assert hc(s)=='53521351daf3fa89cdc83226889602b5f7835a7dec40c13b868a61401f91131a'
print(json.dumps(dict(length=len(s),normalized=hc(s),start={k:s.index(k) for k in ['1.2.1. MAGNITUD','1.5.1.','1.6.1.','17.1. TODO','19.1. MÓDULO','20. VERIFICACIÓN']}),indent=1))
