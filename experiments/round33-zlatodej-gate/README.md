# f57v の4人と年号：一次記事の入力検査だけ（検証群に加えない）

**判定：鍵を外部追試できる問題まで定まらなかった。** 1453年と1456年の食い違いは公刊記事の照合結果であり、写本に3か6のどちらが見えるという報告ではない。**図の位置や古いチェコ語の読みをこちらで補わなかった。** この検査で解読した箇所はない。

## 提示された対応と、鍵から独立した照合先

Josef Zlatoděj は [2020年7月7日](<https://zlatodejblog.blogspot.com/2020/07/voynichuv-rukopis-strana-57v.html>) に4人を兄弟とした。[2026年10月30日](<https://medium.seznam.cz/clanek/josef-zlatodej-voynichuv-rukopis-folio-57v-340525>) には小さい輪から4つの記述を、以下の順に4兄弟の名前と生年に対応させた。図は [Yale所蔵 f57v、OID 1006187](https://collections.library.yale.edu/catalog/2002046?child_oid=1006187) の全体相当で、掲載写真に開始字・読み順・どの字や組合せを年に含めるかの図示は認めない。横に倒した5への言及はあるが、各年を文字列へ変換する操作はそこで固定できない。

|記事の輪|人物|記事の年|1904年の系譜事項|2018年の二次文献|
|---|---|---:|---:|---:|
|1|Jindřich V.|1453|1456-06-25|1456-06-25|
|2|Wok / Vok II.|1459|1459-07-18|1459-07-18|
|3|Petr IV.|1462|1462-01-17|1462-01-17|
|4|Oldřich III.|1471|1471-01-17|1471-01-17|

- [August Sedláček「z Rožmberka」1904年、Ottův slovník naučný XXII、p.32 左欄](https://archive.org/details/ottvslovnknauni36ottogoog/page/n52/mode/1up)。[原刷スキャン](<https://archive.org/download/ottvslovnknauni36ottogoog/page/n52.jpg>) の原寸画像 3656×5420、左上原点の矩形 (285,3310,1860,4160) を目視。Jan の息子4人が続く箇所。本文に現れる Vok と記事の Wok はこの比較で同一人物として数えた。出生時の一次記録という意味ではない。
- [Veronika Šubrtová、2018年、p.54（PDF 62）脚注256](<https://portal.upce.cz/StagPortletsJSR168/PagesDispatcherServlet?pp_destElement=%23ssSouboryStudentuDivId_434&pp_locale=en&pp_nameSpace=G12975&pp_page=souboryStudentuDownloadPage&pp_portlet=souboryStudentuPagesPortlet&pp_reqType=render&soubidno=62835#page=62>)。Březan『Život posledních Rožmberků』1985年第2巻pp.678–679の系図を典拠に挙げる。参照したのはŠubrtováの記載。1904年の本と原資料が相互独立とまでは仮定しない。

記事・系譜照合の範囲では第一の年だけが違う。残り3件の一致も、著者が知り得た家譜との一致にすぎず、新しい写本語を予測したことにはならない。転記誤りの可能性もある。

## 公刊された符号表で再生できる範囲

[2025年9月26日 §2](<https://medium.seznam.cz/clanek/josef-zlatodej-voynichuv-rukopis-kryptograficka-analyza-a-identifikace-histo-kontextu-192047>) の6群は UVWX、7群は OZ。[2025年10月8日の記事](<https://medium.seznam.cz/clanek/josef-zlatodej-voynichuv-rukopis-rozmberska-sifra-a-klic-k-rozlusteni-191448>)では6群 UVW、7群 XZ と掲載され、O をそのまま入力できない。ほかの6群は一致する。両表は暗号字形ごとの位置表ではなくラテン字のクラスである。**同じ数字のクラスに属することだけ**を検証した。

- 10月の記事が明示した Fqcce→Pisse の両辺はともに81335。任意の位置で同じクラス内の文字に書き換えられるなら、候補は 2×5×4×4×3 = 480 通りで、この中に Pisse がある。
- [2024年の著者記事末尾](<https://medium.seznam.cz/clanek/josef-zlatodej-ai-desifruje-voynichuv-rukopis-95037>)にて、語間固定・訂正後の otco otccq→otco otsca が明示される。9月版の表で両側が同じ7437 74331 に入り、23,040通り中の一つ。10月版を字面通り使うと O 未収録で未定義。両例とも著者の**置換段階**のみを扱い、音韻変化や現代語の義を同一視しない。これらは数字だけで許される綴りの数であって、言語として妥当な候補数ではない。
- 両表の値は1〜8であり、もし1文字1桁を直結する方式に限定するなら2番の末尾9が出せない。ただし原著者は f1v で葉の数の組合せから年を得る解釈も使う。f57v で直結を指定していないため、この条件は**主張全体の反証ではない**。いずれの表でも、EVA をそのまま同名のラテン字として計算する根拠はない。

再試行には、例えば年と名前をまだ読んでいない別面について、どの原字列を何単位に分け、どの向きに数値へ変換し、零・九・合成数をどう扱い、同数候補をどの規則で一意に選ぶのかが必要。この公刊組合せからは、成立する未知の年号の独立照合を開始できない。

## 再計算

Python 3.10+ のみで `python3 -B gate.py | cmp - report.json`。出力の rows は順に氏名、記事年、1904年、2018年。admitted_as_group_equivalence=false かつ source_assignment_count=null は未定義。原刷の目視値は手入力。面の写真を入力とするOCRや意味の機械判定は行わない。記事表と例示、学位論文に対する検証は公開ファイルを sources.json のキーに対応する名前で別ディレクトリに集め、lxml と pdftotext を用意し `python3 -B gate.py INPUT_DIR`。sources.sha256 は手元取得時の原ファイルのダイジェストで、動的記事は将来変わり得る。原資料は同梱しない。
