"""Count maximal [a-z] runs; deliberately no regex or IVTFF parser."""
from pathlib import Path
import csv,collections,hashlib,json,sys
from decimal import Decimal, getcontext
def report(root):
    x=root/'lex.csv';y=root/'LSI_ivtff_0d.txt'
    assert hashlib.sha256(x.read_bytes()).hexdigest()=='af7319bea8f26c455542c72f897b831ef7573dabb492d8ba11b1e6e4fb5706a3'
    raw=y.read_bytes();assert hashlib.sha256(raw).hexdigest()=='3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa'
    text=raw.decode('utf-8',errors='ignore')
    counts=collections.Counter()
    b=[]
    for c in text+'\n':
        if 'a'<=c<='z':b.append(c)
        elif b:
            counts[''.join(b)]+=1;b=[]
    n=counts.total()
    with x.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    names=[r['EVA Token'] for r in rows]
    abs_err=[];rel_err=[];ordinary=0;getcontext().prec=60
    for row in rows:
        token=row['EVA Token'];v=counts[token];a=int(row['Abs Frequency Corrected']);r=row['Rel Frequency Corrected']
        abs_err.append(abs(a-v));rel_err.append(abs(Decimal(v)/Decimal(n)-Decimal(r)))
        ordinary+=(float(r)==v/n)
    return dict(total=n,distinct=len(counts),rows=len(names),uniqueRows=len(set(names)),lexOnly=len(set(names)-set(counts)),sourceOnly=len(set(counts)-set(names)),
                exactAbs=abs_err.count(0),worstAbs=max(abs_err),exactFloat=ordinary,relWithin1e_15=sum(x<Decimal('1e-15') for x in rel_err),maxRelDiff=str(max(rel_err)),
                bytes_ignored=len(raw)-len(text.encode('utf-8')),sumMatched=sum(counts[q] for q in set(names)))
if __name__=='__main__':
    print(json.dumps(report(Path(sys.argv[1])),sort_keys=True,indent=1))

