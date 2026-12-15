"""Check Cambridge heading vs canvas and edition abbreviations; not automatic OCR."""
from pathlib import Path
import os,hashlib,json,xml.etree.ElementTree as ET
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H/'PLAN-source.md')=='f463372eb1627c25a5665899e471f7fe1a5d3afe74bec3662d262817a3901ade'
reg=json.loads((H/'bound.json').read_text())
meta=json.loads((H.parent/'round9-margin-lexicon'/'registered.json').read_text())
for name in ('mje-meta.xml','mje-manifest.json'):
 assert sha(D/name)==meta['inputs'][name]['sha256']
im=json.loads((D/'mje-manifest.json').read_text())['sequences'][0]['canvases']
xml=ET.parse(D/'mje-meta.xml')
cases=[('6r',13,'F'),('69r',139,'B'),('161r',323,'D')]
reader={'A':'sup','B':'base','C':'point','D':'base','E':'sup','F':'base','G':'point','H':'sup'}
target={'A':'sup','B':'base','C':'point','D':'base','E':'sup','F':'base','G':'point','H':'sup'}
out=[]
for n,c,r in cases:
 assert im[c-1]['label']==n
 assert '-%05d.jp2/'%c in reg['files'][reg['crops'][r]['source']]['url']
 candidates=[a for a in xml.findall('.//{*}msItem') if a.find('{*}locus[@from="'+n+'"]') is not None and 'synonyms' in a.findtext('{*}title','').lower()]
 assert len(candidates)==1
 a=candidates[0];p=a.find('{*}incipit')
 printed=p.find('{*}locus').text
 gloss=' '.join(''.join(p.itertext()).split())
 assert 'same hand' in ''.join(a.find('{*}note').itertext())
 assert 'id est' in gloss and r in reader and reader[r]=='base'
 out.append(dict(label=n,surface=c,incipit_nested_label=printed,form='id est',image=r,judgment=reader[r],printed_mismatch=(printed!=n)))
assert [d['printed_mismatch'] for d in out]==[False,False,True]
dest=H/'external.json'
dest.write_text(json.dumps(dict(confirmed=out,reader=reader,labels=target),indent=2)+'\n');print(sha(dest))

