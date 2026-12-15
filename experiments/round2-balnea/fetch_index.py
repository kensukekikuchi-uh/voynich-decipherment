from fetch import *
import html
index='https://www.monumenta.ch/latein/codex_content.php?c=119&lang=+1'
get(('Bindex.html',index,index))
s=(D/'Bindex.html').read_text()
chapters=[int(i) for i in re.findall(r'>(\d+)v:&nbsp;</a>',s) if int(i)<=35]
assert len(chapters)>=25
sql='https://www.monumenta.ch/latein/textsyn.php?tabelle=Petrus_de_Ebulo&id=&linkname=cbo0135&prefix=&bildnummer={}&suffix=v&column=&row=001&s_id=&string=&from_year=&to_year=&number=&codices=&looked_up_codices=&codex_content=&looked_up_codex_contents=&last_bisid=&last_bisstring=&last_vor=&binary=&satz=&hilite_id=&msize=medium&fsize=&domain=&lang=+1&inframe=1&hide_apparatus=1&hide_links=&hide_links_per_word=&show_trace=1&error_msg='
# Standard frames returned by the site's edition; no private data.
run([(f'B{i}t.html',sql.format(i),index) for i in chapters],'BT')
