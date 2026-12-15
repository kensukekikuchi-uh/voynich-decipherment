"""Source plate: unchanged Yale photograph regions and adjacent analytical annotations."""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import os,sys,hashlib,io
from urllib.request import Request,urlopen
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
url='https://collections.library.yale.edu/iiif/2/1006213/full/full/0/default.jpg'
if len(sys.argv)>1 and sys.argv[1]!='--fetch':p=Path(sys.argv[1])
else:p=D/'f77v.jpg'
if not p.is_file() and '--fetch' in sys.argv:
 D.mkdir(parents=True,exist_ok=True)
 with urlopen(Request(url,headers={'User-Agent':'VoynichControl/1.0'}),timeout=100)as r:b=r.read()
else:b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='e2e2f629753bfe6a9c111d8157ac63cfc4524966cbf367ddaaffece07cffdab2'
if not p.is_file():p.write_bytes(b)
im=Image.open(io.BytesIO(b));assert im.size==(2861,3697)
card=Image.new('RGB',(1440,1390),'#faf9f4');d=ImageDraw.Draw(card)
blue='#103754';red='#9a472e';gray='#424951';sea='#076e78'
def label(x,y,t,z=29,c=blue,m=False):
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf' if m else os.environ.get('JP_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'),z,index=0)
 d.text((x,y),t,fill=c,font=font,anchor='lt')
label(52,35,'f77v ｜ 上部は、5つの図札に分かれている',42)
label(54,105,'上段の左から3か所、下段の左から2か所を順に並べると、論文の7語に近い。',29,gray)
panel=im.crop((190,82,2720,679))
card.paste(panel.resize((1336,315),Image.Resampling.LANCZOS),(52,162))
label(53,505,'位置・記録番号',23,gray);label(338,505,'写本の字形',23,gray);label(747,505,'字形の転記（EVA）',23,gray);label(1109,505,'論文の記号（V）',23,gray)
rows=[
 ('上段 左  .1',(818,140,1147,267),'okain ykal','oBam yHat'),
 ('上段 中  .3',(1729,114,1970,228),'olkeedal','otBaNat'),
 ('上段 右  .5',(2216,116,2511,213),'orchedal','orShNat'),
 ('下段 左  .2',(874,366,1186,487),'otol shedy','oMot dhNy'),
 ('下段 右  .4',(1838,313,2072,443),'otolor','oMotor')]
for i,(a,b,t,v) in enumerate(rows):
 y=550+136*i
 d.line((52,y,1388,y),fill='#c7c5c0',width=2)
 label(55,y+49,a,30,blue)
 q=im.crop(b)
 card.paste(q,(325+(348-q.width)//2,y+(136-q.height)//2))
 label(749,y+51,t,34,red if i==1 else sea,True);label(1114,y+51,v,34,blue,True)
d.line((52,1230,1388,1230),fill='#c7c5c0',width=2)
label(52,1255,'EVAはIT・VTの転記。ZLの .5 は先頭が o / a の二択。上段中央は補助表を使っても1記号違う。',23,gray)
label(52,1300,'記録番号は転写の整理順。写真から、5か所を必ず一文として読むとは決められない。',23,gray)
label(52,1343,'Yale University Library, Beinecke MS 408, 1006213  /  J. M. Herrmann, arXiv:1709.01634v2 §3.4',19,gray)
card.save(H/'plate.png',optimize=True)
