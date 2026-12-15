from norm2 import *
import sys, shutil
def make(k):
    x=parse('ZL',k)
    return {row:t for row,t in x.items()if any(w.startswith('qok')for w in t)}
if __name__=='__main__':
    d=Path(sys.argv[1])
    d.mkdir(parents=True,exist_ok=False)
    for k in ('bbfjb','bbfjj','bbfbj'):
        dst=d/(k+'.json')
        dst.write_text(json.dumps(make(k),separators=(',',':'))+'\n')
        print(k,sha256(dst.read_bytes()).hexdigest())
    shutil.copyfile('checksum-settings.json',d/'checksum-settings.json')
