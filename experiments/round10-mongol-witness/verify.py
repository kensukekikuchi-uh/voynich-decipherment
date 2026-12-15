"""Limited historical check of the two strongest published plant examples.
The manuscript/edition readings are direct visual observations in scans.tsv,
not OCR. Only HCM query extraction, hashes and derived counts are automated.
Python 3.9+ stdlib; optional --fetch requires curl. Never execute HTML.
"""
import re,html,hashlib,sys,subprocess,csv,json,argparse
from pathlib import Path
from urllib.parse import quote

HERE=Path(__file__).resolve().parent
QUERIES=["shugai","šugai","šuγai","šugay","šuγay","suγai","šuγa","šuga","anar","širal","artemisia","mugwort","wormwood","shugaig","sugai","dolody","doloγan"]
N_PAGES=[1,2,2,1,1,2,3,3,2,1,1,1,1,1,2,1,1]
TARGET=set(QUERIES)|{'siraljin','širaljin','siraljitai-du','aanar','šugaig','šuγaig','suγaig','sugaig','sugay','suγay'}
assert len(QUERIES)==len(N_PAGES)

def sha(data):
    return hashlib.sha256(data).hexdigest()
def freeze(obj):
    return sha(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode())
def parse(data):
    raw=html.unescape(data.decode('utf-8'))
    header=re.search(r'<p class="tf_count">([^<]+)',raw)[1]
    if header=='Nothing found.':
        assert '<tbody class="lex_entry' not in raw
        return [],0,0
    low,high,n,total=map(int,re.fullmatch(r'(\d+)–(\d+) of (\d+) \(total (\d+) lemmas\)',header).groups())
    table=raw.split('id="lex_table"')[1].split('</table>')[0]
    out=[]
    for part in re.findall(r'<tbody class="lex_entry[^"]*">(.*?)</tbody>',table,re.S):
        lemma=re.search(r'href="/lemma/[^"]+">([^<]+)',part)[1]
        pos=re.search(r'class="m_inline lex_pos_cell"[^>]*>([^<]*)<',part)[1]
        nf=int(re.search(r'class="lex_nforms">(\d+)',part)[1])
        sub=re.findall(r'class="lex_sub_name"[^>]*>([^<]+)',part)
        forms=[(w,int(c)) for w,c in re.findall(r'class="lex_form">([^<]*)</span>\s*<span class="lex_fc">(\d+)',part)]
        assert len(forms)==part.count('class="lex_form">')and len({w for w,c in forms})==nf,(lemma,nf,len(forms))
        out.append((lemma,pos,sub,forms))
    assert high-low+1==len(out),(len(out),low,high)
    return out,n,total

def get(fn,url,fetch):
    if not fn.exists() and fetch:
        assert url.startswith('https://')
        data=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','90',url])
        fn.parent.mkdir(parents=True,exist_ok=True)
        fn.write_bytes(data)
    return fn.read_bytes()

def dump(rows):
    return ''.join('\t'.join(map(str,row))+'\n' for row in rows)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('--fetch',action='store_true',help='On missing files only, retrieve public editions and search result pages via curl')
    parser.add_argument('--record',action='store_true',help='Construct snapshot files; do not use when verifying the shipped snapshot')
    args=parser.parse_args()
    witness={}
    for r in csv.DictReader((HERE/'scans.tsv').open(),delimiter='\t'):
        if r['file'] in witness:continue
        data=get(args.cache/r['file'],r['url'],args.fetch)
        assert sha(data)==r['sha256'],r['file']
        witness[r['file']]=r['sha256']
    manifests=[['file','raw_SHA256','ordered_table_SHA256','url']]
    counts=[['query','pages','lemmas','displayed_forms','exact_lemmas','exact_sublemmas','exact_forms','other_target_forms']]
    for i,(q,k) in enumerate(zip(QUERIES,N_PAGES)):
        url='https://mongoliancorpus.org/lexicon?q='+quote(q,safe='')
        total=[]
        for p in range(1,k+1):
            u=url+('&page='+str(p) if p>1 else '')
            fn=f'test/Q{i}'+(f'-{p}' if p>1 else '')+'.html'
            data=get(args.cache/fn,u,args.fetch)
            rows,n,size=parse(data)
            assert not n or size==17825,(q,size)
            manifests.append([fn,sha(data),freeze(rows),u]);total.extend(rows)
        assert len(total)==n, (q,len(total),n)
        lem=[];sublem=[];hit=[];other=[];nf=0
        for l,pos,sub,forms in total:
            if l==q: lem.append(f'{l}:{pos}')
            if q in sub:sublem.append(f'{l}:{q}:{pos}')
            for w,c in forms:
                nf+=1
                if w in TARGET:(hit if w==q else other).append(f'{l}:{pos}:{w}:{c}')
        counts.append([q,k,n,nf,*[';'.join(z) or '-' for z in [lem,sublem,hit,other]]])
    if args.record:
        (HERE/'query_files.tsv').write_text(dump(manifests))
        (HERE/'results.tsv').write_text(dump(counts))
    else:
        old=[row.split('\t') for row in (HERE/'query_files.tsv').read_text().splitlines()]
        assert len(manifests)==len(old)
        diff=[]
        for a,b in zip(manifests,old):
            assert (a[0],a[2:])==(b[0],b[2:]),a[0]+' ordered table changed'
            if a[1]!=b[1]:diff.append(a[0])
        if diff: print('HTML raw bytes changed, semantic rows unchanged:',diff)
        assert dump(counts)==(HERE/'results.tsv').read_text()
    print(f'{len(witness)} PDFs checksum-verified; {len(manifests)-1} pages parsed for {len(counts)-1} queries.')
if __name__=='__main__':main()
