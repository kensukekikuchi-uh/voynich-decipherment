"""Record context and vocalized orthography in this particular modern edition. Not a Voynich reading."""
import historic as h
import re,html,json,unicodedata
from collections import Counter
VOWEL=r'[א-ת\u0591-\u05BD\u05BF\u05C1-\u05C2\u05C4-\u05C5\u05C7]+'
def vocal(s):
 w=re.findall(VOWEL,html.unescape(re.sub('<[^>]*>','',s)))
 return [x for x in w if h.clean(x)]
def main():
 data=json.loads((h.D/'historic.json').read_text())
 texts={}
 for book in h.BOOK:
  _,rows,meta=h.get(book)
  assert meta==data['anchors'][book]
  texts[book]=rows
 judgments=[];ct=Counter()
 for a in data['occurrences']:
  book,c,v,r=a['loc'].split('.')
  text=texts[book][int(c)-1][int(v)-1][int(r)-1]
  words=h.clean(text);letters=vocal(text)
  assert words==[h.clean(x)[0]for x in letters]
  k=a['form'];i=a['start']-1
  assert (i,k) in list(h.search(words))
  if a['split']!='test':continue
  if k=='בערב':value='plague' if a['loc']=='Exodus.9.30.1' else 'evening/eve'
  elif k=='בערבי':value='eve (plural)' if a['loc']=='Leviticus.25.7.1' else 'Arabic marker'
  elif k=='בלשון_יון':value='Greek marker'
  elif k=='בלשון_ערבי':value='Arabic marker'
  else:raise AssertionError(k)
  ct[k+' '+value]+=1
  # Classification is from inspected local context; electronic vowels provide a second check on the same edition only.
  if k=='בערב':assert ('ֹ'in letters[i])==(value=='plague')
  if k=='בערבי':assert ('ֵ'in letters[i])==(value=='eve (plural)')
  judgments.append(dict(loc=a['loc'],start=i+1,form=k,as_vocalized=' '.join(letters[i:i+1+k.count('_')]),context=value))
 assert ct['בערב evening/eve']==48 and ct['בערבי Arabic marker']==6
 result={'summaries':ct,'readings':judgments}
 dst=h.D/'readings.json';text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
 if dst.exists():assert text==dst.read_text()
 else:dst.write_text(text)
 print(ct)
if __name__=='__main__':main()
