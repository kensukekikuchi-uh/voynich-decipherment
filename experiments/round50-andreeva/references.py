"""Separate the web figure, its caption, the cited digitization, and the independent Greek print."""
from core import *
from lxml import html,etree as T
import fitz
source='https://7universum.com/ru/social/archive/item/20693'
url='https://7universum.com/pdf/social/9(124)/Andreeva.files/image00'
anchor='https://ia802907.us.archive.org/16/items/de-materia-medica/'
archive='https://archive.org/download/de-materia-medica/'
pdf='scribd-download.com_dioscorides-de-materia-medica.pdf'
ref={}
def fixed(key,p,h,link,relax=False):
 assert p.is_file()and (relax or sha(p)==h),key
 ref[key]=dict(sha256=h,url=link)
 if not relax:ref[key]['bytes']=p.stat().st_size
def load():
 prior=get(R/'round49-roncero/SOURCES.json')
 for k,v in FILES.items():fixed('R:'+str(v.relative_to(R)),v,prior[k]['sha256'],prior[k]['url'])
 for name in ['C:45Dio.xml','C:45Wellmann.pdf']:
  v=get(R/'round45-niidome/SOURCES.json')[name]
  fixed(name,C/name[2:],v['sha256'],v['url'])
 fixed('C:50fig1.jpg',C/'50fig1.jpg','b5cb74fedd49b7ed23548ed8a96726857b5bb296b53b3fee4aaeb9eba887ab48',url+'1.jpg')
 fixed('C:50fig2.jpg',C/'50fig2.jpg','45bc5b0c47c57e95dabaf43934b21d0cbe57e744218785532028f528b1422b4c',url+'2.jpg')
 fixed('C:50dio.pdf',C/'50dio.pdf','51c364409fa84126efb59697e0aaee2eddbd50fc1c54a290b8099307b7e59470',archive+pdf)
 fixed('C:50f19r.jpg',C/'50f19r.jpg','c05e13bd154a93d77e2f601f11d9bd886fdf4524a49dbae0339b0bd864f7283c','https://collections.library.yale.edu/iiif/2/1006110/full/full/0/default.jpg')
 fixed('C:50gzip.htm',C/'50gzip.htm','c8ec1977a0deae5878e6ba536171ae54de250787dfddce0bb4e5f3bc9278f6eb',source,True)
 fixed('C:50dia_meta.json',C/'50dia_meta.json','d31b53e8c2bbf3adcbbcfeec2ecbad6f3e14492f2652cce1e4b67956c0af020e','https://archive.org/metadata/de-materia-medica',True)
 x=html.fromstring((C/'50gzip.htm').read_text())
 article=x.xpath('//article')[0]
 z=lambda e:' '.join(e.text_content().split())
 assert '10.32743/UniSoc.2025.124.9.20693' in z(article)
 e=article.xpath('div[@class="article_content"]')[0]
 digest=hashlib.sha256(z(e).encode()).hexdigest()
 assert digest=='fcd3e3c1924fe810c21435645c11d84a1e28efb5664a203d482c9e2160006217'
 ref['C:50gzip.htm']['normalized_body']=digest
 assert e.xpath('.//img/@src')==[url[len('https://7universum.com'):]+str(i)+'.jpg'for i in (1,2)]
 assert 'Ландыш майский'in z(e[17]) and '[2, с. 57]'in z(e[18]) and '[1, с. 636]' in z(e[18])
 assert all(v in z(e[20])for v in ['двадцати','Одиннадцать','14 слов','четырех текстах'])
 assert anchor+pdf in z(e[31])and '1547' in z(e[31])and 'С.О. Зотов'in z(e[31])and '2021'in z(e[31])
 a=get(C/'50dia_meta.json')
 assert a['metadata']['identifier']=='de-materia-medica'
 m=[v for v in a['files']if v['name']==pdf][0]
 assert m['source']=='original' and int(m['size'])==(C/'50dio.pdf').stat().st_size
 assert m['sha1']==hashlib.sha1((C/'50dio.pdf').read_bytes()).hexdigest()
 ref['C:50dia_meta.json']['matching_file_sha1']=m['sha1']
 ref['C:50dio.pdf']['cited_url']=anchor+pdf
 chosen=get(R/'round19-linear-leaf/images.json')
 for k,v in chosen.items():fixed('D:m19imgs/'+k+'.jpg',D/'m19imgs'/(k+'.jpg'),v['sha256'],v['url'])
 save('SOURCES.json',ref)
def compare():
 with fitz.open(C/'50dio.pdf') as d:
  assert d.page_count==960
  assert 'First published in 2000' in d[1].get_text() and 'Tess Anne Osbaldeston'in d[1].get_text()
  assert '1655 John Goodyer' in d[5].get_text()
  a={}
  for n,title,items in [
   (636,'4-85. EPHEMERON',['SUGGESTED:', 'Lily of The Valley','E phemerum','leaves','stalk','flowers','seed','root']),
   (672,'4-122. ION',['SUGGESTED:', 'Neglected Violet','I on','leaf','stalks','root','flower','grows'])]:
   s=' '.join(d[n+30].get_text().split())
   assert ' '+str(n)in s
   t=s[s.index(title):][:350]
   p=[t.index(w)for w in items]
   assert p==sorted(p)
   a[n]=dict(PDF=n+31,English=title,offsets=dict(zip(items,p)))
 p=T.parse(str(C/'45Dio.xml'))
 with fitz.open(C/'45Wellmann.pdf')as d:
  for n,chapter,labels,pp in [
   (636,'84',['ἐφήμερον','φύλλα','καυλὸν','ἄνθη','καρπὸν','ῥίζα'],[244,245]),
   (672,'121',['ἴον','φύλλον','καυλίον','ῥίζης','ἀνθύλλιον','φύεται'],[270])]:
   e=p.xpath('//*[@subtype="book" and @n="4"]/*[@subtype="chapter" and @n="'+chapter+'"]')[0]
   nums=[b.get('n') for b in e.xpath('preceding::*[local-name()="pb"][1]')]+[b.get('n')for b in e.xpath('.//*[local-name()="pb"]')]
   assert pp==list(map(int,nums))
   T.strip_elements(e,'{*}note',with_tail=False)
   s=' '.join(''.join(e.itertext()).split())[:220]
   z=[s.index(v)for v in labels]
   assert z==sorted(z)
   for page in pp:assert str(page) in d[page+27].get_text()[:32]
   a[n].update(dict(Greek='IV.'+chapter,first_words=dict(zip(labels,z)),Wellmann=pp,WellmannPDF=[page+28 for page in pp]))
 save('chapters.json',a)
if __name__=='__main__':load();compare();print(len(ref),'pinned materials')
