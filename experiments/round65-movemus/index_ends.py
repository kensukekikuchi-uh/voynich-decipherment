"""With manually entered article strings as JSON, regenerate only indices and checksums, not article text."""
import unicodedata,hashlib,json,sys
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def positions(x,t):
    return [i for i,w in enumerate(x,1) if mac(w).endswith(t)]
def sig(x):return hashlib.sha256(' '.join(x).encode()).hexdigest()
def encode(d):
    out={}
    for k,v in d.items():
        c,l=v['c'],v['l']
        out[k]=dict(lengths=[len(c),len(l)],sha256=[sig(c),sig(l)],ly=positions(c,'ly'),mus=positions(l,'mus'),mis=positions(l,'mis'),nus=positions(l,'nus'),nis=positions(l,'nis'))
    return out
if __name__=='__main__':
    print(json.dumps(encode(json.load(sys.stdin)),indent=2))

