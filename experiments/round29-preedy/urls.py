"""Print URL inventory; no network access or copying is performed. See SOURCES.md."""
KEY='https://docs.google.com/spreadsheets/d/e/2PACX-1vQPqvGKr5N0flRCPpKzyRwJCw1DRAYnULOiH3hhQFBrZQU1awAqjXxM1vv6HeUxLC0eu08JzuRfWFiI/'
RAW='https://docs.google.com/spreadsheets/d/e/2PACX-1vR-EPy4KGRryOJgCFWJj7Ya7lwLmc-lhe-cvL9Y6JYPPZ_sDf6s7fIxbB3upylslf9EAminMZGw-3bl/'
WINDOW='https://docs.google.com/spreadsheets/d/e/2PACX-1vTgwn3Ew7sYjS8qXwXmDsGQenB7aoTRRuwX50KnzLHmRqkYKz_YCykA9Spo5NqgyS0C87QPkHeqlzTQ/'
def tab(base,gid):return base+f'pub?gid={gid}&single=true&output=csv'
src={
'ZL3b-n.txt':'https://www.voynich.nu/data/ZL3b-n.txt',
'IT2a-n.txt':'https://www.voynich.nu/data/IT2a-n.txt',
'main.csv':tab(KEY,477789757),
'simple.csv':tab(KEY,976246716),
'full.csv':tab(RAW,620577919),
'16v-doc2.html':'https://docs.google.com/document/d/e/2PACX-1vSYdA1myLl8KY2Dik9FT6myYXf6oFrnwqkStp81Kk-TVyfL-C_kcqZ-e54YlFq-yMNWL1mmOqIEtWv2/pub?embedded=true',
'16r-old-position.html':'https://docs.google.com/document/d/e/2PACX-1vS7nn3Ldzoi8NEHXh9_qfGxPVdwK3Re4ZO5EtQvroLV5NAhHSGGmSLNX-tBS5NbRcuj_pVcG6NJv9VY/pub?embedded=true',
'21r-doc2.html':'https://docs.google.com/document/d/e/2PACX-1vR7b5aX3H-tszxJ7jcXs9J17_VtSg3uP1KnW3jLLI3oM2uopnDuXnEF3NG7g0a8hLr_hqjmLvrFOT_f/pub?embedded=true',
'21r.csv':WINDOW+'pub?output=csv',
'21r-windows.csv':tab(WINDOW,2066990880),
}
for y,ephem,path in [(1399,288665926,668369532),(1400,1068335141,1796517387),(1401,1081157217,1631721336)]:
    src[f'21r-E{y}.csv']=tab(WINDOW,ephem)
    src[f'21r-P{y}.csv']=tab(WINDOW,path)
if __name__=='__main__':
    for k,v in src.items():print(k,v,sep='\t')
