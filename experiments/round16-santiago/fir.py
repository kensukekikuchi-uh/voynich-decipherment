import fitz,os,re,sys
D=fitz.open(os.environ.get('SANTIAGO','..')+'/fir.pdf')
keys={
'TimesNewRomanPSMT': ('INTRODUZELo svil','updeaScnztmrgbhò',',qf.èF1498:QM’àC','AP;ù“H”273XVì50G','6By()é-É!kKûâîwÈ','x=[]Y<>j½?/"·JW'),
'TimesNewRomanPS-BoldMT':(' NuovRicetarFn(1','498)UOVECPTAIMSD','L0HGXÀZB.23567Q’','YÈ,ÌÒ[]ÉÙ?pdm“bl','gf'),
'TimesNewRomanPS-ItalicMT':('ad instelgorchUv','àp2umb.qf,L’AzXI','VNRFè4:M”TìxGCHy','PSD1OEù;Wék9/òÀZ','B()3-67058“j–w')}
assert all(len(r)==16 for rows in keys.values() for r in rows[:-1])
def decode(page):
    data=[]
    for tr in D[page-1].get_texttrace():
        if tr['font'] not in keys:continue
        codebook=''.join(keys[tr['font']])
        for c,_,(x,y),bb in tr['chars']:
            u=codebook[c-33] if 33<=c<len(codebook)+33 else '.' if c==32 else '?'
            if data and abs(data[-1][0]-y)<1.5:
                if x>data[-1][3]+1.5 and data[-1][2][-1]!=' ': data[-1][2]+=' '
                data[-1][2]+=u
                data[-1][3]=bb[2]
            else:data.append([y,x,u,bb[2],tr['size']])
    return [(round(y,1),round(size,2),' '.join(s.split())) for y,x,s,right,size in data if s.strip()]
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        data=decode(p)
        print(p,' '.join(s for _,_,s in data)[:115])
