"""Reproduction note with a single primary-source crop and two unchanged-coverage controls."""
import io,json,hashlib,os,sys,re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'));D.mkdir(exist_ok=True,parents=True)
J=lambda f:json.loads((H/f).read_text());a=J('results.json');b=J('blind_m15.json');v=J('variants.json')
assert v['f1r1_first'][1:]==[b['first']['morph'],b['first']['gloss']]
N=a['parsed_rows'];HIT=a['all']['dict_hit']
assert N==b['all']['n'] and HIT==b['all']['lookup']==a['rotated_meanings']['hits']==a['rotated_meanings']['token_meanings_changed']
url='https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg'
f=Path(sys.argv[1])if len(sys.argv)>1 and sys.argv[1]!='--fetch' else D/'yale1r.jpg'
if not f.exists()and '--fetch'in sys.argv:
 with urlopen(Request(url,headers={'User-Agent':'VoynichControl/1.0'}),timeout=120)as r:s=r.read()
else:s=f.read_bytes()
assert hashlib.sha256(s).hexdigest()=='d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf'
if not f.exists():f.write_bytes(s)
im=Image.open(io.BytesIO(s));assert im.size==(2972,3766)
dark='#153047';mid='#365265';hot='#ad492b';teal='#006b72';beige='#faf7f0'
panel=Image.new('RGB',(1560,1190),beige);d=ImageDraw.Draw(panel)
def t(x,y,w,z,color=dark,code=False):
 path='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'if code else os.environ.get('JP_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
 ft=ImageFont.truetype(path,z)
 assert x+d.textlength(w,font=ft)<1530,(w,d.textlength(w,font=ft))
 d.text((x,y),w,font=ft,fill=color,anchor='lt')
t(64,43,'f1r の第1語 ｜ 論文の訳を公開データから出せるか',48)
t(64,127,'写本の文字を fachys と転記した後、論文の例と公開プログラムの処理が分かれる。',31,mid)
panel.paste(im.crop((480,297,829,594)),(64,217))
t(64,539,'Yale MS 408    f1r.1',25,mid,True)
t(484,225,'論文の逐語釈',26,mid)
t(484,275,'[f + to bind + ys]',41,teal,True)
t(1041,280,'中央は「結びつける」',30,teal)
d.line((484,357,1494,357),fill='#d3ccc0',width=2)
t(484,398,'公開CSVの実際の分割',26,mid)
t(484,448,'[NONE] + fachy + s',41,hot,True)
t(1041,453,'中央は辞書に未登録',30,hot)
t(484,532,'接頭辞 f と接尾辞 ys が規則になく、仮に取り除いても ach が辞書にない。',27,mid)
d.line((64,629,1494,629),fill='#bcb3a6',width=2)
t(64,681,'訳をすべて別の見出しに移しても、辞書の命中率は同じ',38)
for i,label in enumerate(('配布された辞書','全500項の訳を1項ずつずらす')):
 y=784+i*94
 t(64,y,label,29)
 d.rectangle((538,y-2,1034,y+33),fill='#ded8cb')
 d.rectangle((538,y-2,538+round(496*HIT/N),y+33),fill=teal)
 t(1074,y,f'{HIT:,}/{N:,}   {100*HIT/N:.2f}%',28,teal,True)
t(64,990,'85.95% は「分割した語幹が表にあった割合」。意味を正しく読めた割合ではない。',31)
t(64,1060,'対象：Matsumoto 公開版 v1.0.1  /  01 と 03 の該当処理を独立実装し、配布 CSV 全行・別実装の集計と照合。',23,mid)
t(64,1110,'原画像：Yale University Library, Beinecke MS 408, 1006076    /    論文：10.5281/zenodo.22113996',22,mid)
panel.save(H/'first.png',optimize=True)
