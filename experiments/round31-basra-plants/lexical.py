"""Compare direct names with an independent published index. This is not a
dictionary of 15th-century medicinal names; all exclusions and normalizations
are recorded here. Whole normalized LHS only, without discretionary assignment."""
from common import *
import html,unicodedata
from collections import Counter
def cleanline(blob):
 return ' '.join(html.unescape(re.sub(r'<[^>]*>','',blob)).split())
def chunks(s):
 z=re.split(r'<(?:br|p|/p|div|/div|hr|tr|/tr)\b[^>]*>',s,flags=re.I)
 return [cleanline(a) for a in z if cleanline(a)]
def roman(txt):return re.sub('[^a-z]','',unicodedata.normalize('NFKD',txt).lower())

B=Path(os.environ['VM_BS'])
materialize({'historical':B})
z=chunks((B/'sinhalese.html').read_text('latin1'))
assert z[2].startswith('Sinhalese index') and z[477].startswith('REFERENCES')
data=z[4:477]
h=digest(json.dumps(data,ensure_ascii=False,separators=(',',':')).encode())
assert h=='7dc34752d3e4b9c7a992b686ec52107e9328315573f073d17f47749be93469f3'
t=['uga','ulula','ulu','attikka','nuga','bulu','mahanuga']
out={k:[]for k in t}
sensitivity={};miss=[];L=[];N=Counter()
for i,line in enumerate(data,5):
 a=line.split('->')
 N[str(len(a)-1)]+=1
 if len(a)<2:miss.append([i,'no arrow']);continue
 k=roman(a[0])
 if not k:
  miss.append([i,'no initial Latin name']);continue
 L.append(k)
 if k in out:
  target=a[-1].split('<-')[0].strip()
  out[k].append((i,' '.join(target.split()[:2])))
assert all(out[k]for k in ('attikka','nuga','bulu')) # name extraction; not all species assignments agree.
# Diagnostic quality check: include name in middle on row 198; check isolated
# roman segments for excluded aliases. These are NOT substituted as exact hits.
for k in t:
 seen=[]
 for i,line in enumerate(data,5):
  left=line.split('->')[0]
  if i==198:left=line.split('->')[1]
  lc=''.join(ch for ch in unicodedata.normalize('NFKD',left).lower()if not unicodedata.combining(ch))
  if k in re.split('[^a-z]+',lc):seen.append(i)
 sensitivity[k]=seen
stated={'attikka':'Ficus racemosa','nuga':'Ficus benghalensis','bulu':'Terminalia bellirica'}
r={'source_body_digest':h,'body_size':len(data),'raw_spellings':out,
   'distinct_taxon_labels_on_matched_rows':{k:len({v for i,v in u})for k,u in out.items()},
   'arrows_per_item':N,'excluded':miss,'eligible':len(L),'distinct_keys':len(set(L)),
   'correct_control_taxa_by_literal_index_spelling':{k:any(org==v for i,org in out[k])for k,v in stated.items()},
   'full_roman_piece_anywhere_in_lhs_diagnostic':sensitivity}
# Textual names below are direct visual checks of the listed pages. Cases
# and old Latin spelling are preserved; diacritics normalized in vernacular column.
r['manual_scan_audit']=[
 ['tri2n172.jpg','159','Bulu','T. belerica',[142,271,1760,511]],
 ['tri4n97.jpg','86','Maha-nuga','F. benghalensis',[118,945,1790,1186]],
 ['tri4n98.jpg','87','Nuga','F. altissima var. Fergusoni',[95,2570,1750,2970]],
 ['tri4n107.jpg','96','Attika','F. glomerata',[122,1060,1860,1280]],
 ['cln461.jpg','222','nuga-gaha','ficus bengalensis',[77,1840,1180,2185]],
 ['cln873.jpg','428','Bulu','terminalia belerica',[85,2504,1225,2785]],
 ['cln889.jpg','436','attikka','ficus glomerata',[32,178,1210,545]]]
dump(r)
