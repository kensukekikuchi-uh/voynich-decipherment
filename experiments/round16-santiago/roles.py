"""A narrow literal lexicon. Extra renderings extend historical documents only.
Suffix zx marks our own notation for abbreviated units in the two edited texts.
This is not Santiago's unavailable tagset. Named units, compounds and clauses
are not medical instructions. Tests do not concern efficacy.
"""
import re,unicodedata
groups={
'I':"""
aceto acoro acqua agarico albume allume aloe altea ammoniaco aneto appio asaro biacca brodo butiro canfora canna carne cavoli cenere cera cinamomo croco erbe herba herbe euforbio eupatorio farina fichi fiengreco fieno finocchio fiori foglie galle giglio gomma incenso ireos iusquiamo latte lauro lino litargirio mandole mastice mele menta mirabolani mirra mirto nardo nitro noce olibano olio oppio pane papavero pece pepe piombo piretro polvere rabarbaro radice radici rosa rose ruta salcio sale seme semenza siroppo spica sugna sugo sughi uova uovo vino viole zuccaro zucchero
""",
'V':"""
applica bevuto bollire cola componi crivella cuoci cuocilo disfaccia getta gettali lava leva mescola metti metta mettivi pesta piglia pone poni quoci recipe togli trita ungi
""",
'M':"""ana dram dramma dramme libra libre oncia oncie scrop""",
'N':"""
bocca budelli capelli capi capo collo corpo dente denti dita dito fegato fronte gambe giunture lingua mani matrice milza naso nervi occhi occhio orecchio peli pelle petto piedi polmone rene reni sangue stomaco vena vene ventre vescica
""",
'A':"""
abbruciato bianca bianchi bianco buona buono calda caldi caldo chiara chiaro comune cotta cotte cotti cotto crudo dolce dolci fina forte fredda fredde freddi freddo nero puro rosata rosato secca secco tiepido trite trito vecchio verde violato viva
"""}
def base(s):
 return ''.join(x for x in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(x))
aliases={
'acqua':'aqua acque aque',
'olio':'oyo oio oglio ollio',
'latte':'lacte late',
'uovo':'uova ovo ova uovi',
'appio':'apio',
'mele':'miele mielle miel',
'zucchero':'zuccharo zucaro zuccaro zucharo çucharo çucaro zucchari',
'rosa':'rose roxa roxe',
'sugo':'sughi sugho sugo suchi',
'radice':'radici radixe radixi',
'seme':'semi',
'semenza':'semence semença semençe',
'erbe':'herba herbe erba',
'fiori':'fior fiore',
'foglie':'foglia foie foia',
'mandole':'mandorle mandolle',
'aceto':'axedo acedo axeto',
'pepe':'pevre',
'gomma':'goma',
'ruta':'ruda',
'mirra':'mira',
'aneto':'anedo',
'aloe':'alloe',
'litargirio':'litargiro',
'siroppo':'sciroppo siropo siroppi',
'noce':'noxe',
'biacca':'biaccha',
'metti':'meti metta metilo metillo metille mettivi',
'cuoci':'quoci cuocilo coce coci quoçi',
'bollire':'bolire',
'pesta':'pestale',
'poni':'pone',
'getta':'gettali',
'dramma':'dram dramme drame drachma drachme drama drzx dramzx',
'libra':'libre libbre libbra lire lira libzx lbzx',
'oncia':'oncie onza onça onçe onçi onzi onzio onzie onzx ozzx onczx',
'scrop':'scrupolo scrupoli scrzx',
'bocca':'bocha boccha',
'dente':'denti',
'occhio':'occhi ochii ochi',
'capo':'capi',
'vena':'vene',
'stomaco':'stomego stomacho',
'dito':'dita',
'rene':'reni',
'bianco':'bianca bianchi bianche biancho biancha bianch',
'buono':'buona bono bona bon buon',
'caldo':'calda caldi calde',
'freddo':'freddi fredde fredda',
'cotto':'cotta cotte cotti',
'chiaro':'chiara chiare',
'dolce':'dolci dolçe',
'rosato':'rosata roxado roxada rosado rosada',
'secco':'secca secha seccho secche sechi',
'trito':'trite triti',
'nero':'nera neri nere',
'verde':'verdi'}
GROUP={base(t):g for g,ls in groups.items() for t in ls.split()}
assert len(GROUP)==sum(len(ls.split()) for ls in groups.values())
RENAME={base(t):base(u) for u,vs in aliases.items() for t in vs.split() if base(t) not in GROUP or GROUP[base(t)]==GROUP[base(u)]}
assert all(w in GROUP for w in RENAME.values())
def classify(s):
 w=RENAME.get(base(s),base(s))
 return (GROUP.get(w,'?'),w)
CLAIMS=('VI','IM','MI','VN')
SPECIFIC=('IA',)

