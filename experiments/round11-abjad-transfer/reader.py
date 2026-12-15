import sys,csv,unicodedata,json,hashlib
from pathlib import Path
old=Path(sys.argv[1])
assert hashlib.sha256(old.read_bytes()).hexdigest()=='e63db62b3e76d8d758d13e2e345bbf8fac2fd19f0d95fa6f016d74d521a25ffe'
codes={c:i for i,u in json.loads((Path(__file__).parent/'ranks.json').read_text()).items() for c in u}
def compact(raw):
    first=raw.split(' (')[0].split(' =')[0]
    return '.'.join(codes[x] for x in unicodedata.normalize('NFKC',first) if x not in ' ◌' and unicodedata.category(x)!='Mn')
print('id\tabjad\tflag')
for i,row in enumerate(csv.DictReader(old.open(),delimiter='\t')):
    k='34.%02d'%(i+1) if i<22 else '35.%02d'%(i-21)
    note={'34.02':'alternative-after-parenthesis,retain-first','34.09':'dotted-circle-kasra-not-letter','34.12':'yeh-variant','34.14':'alternative-after-equal,retain-first','34.16':'ha-form','35.03':'ha-form-and-dotless-nun','35.06':'madda','35.07':'yeh-variant','35.10':'alternative-after-equal,retain-first'}.get(k,'-')
    print(k,compact(row['primary_rtl']),note,sep='\t')
