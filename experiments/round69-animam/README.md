# 二語そろえば読めたと言えるか：f37r 第8行

**かなり有利な例を選んだ。** [Hamidullin, *Note on the Voynich Manuscript* 2.14, §4](https://www.academia.edu/118585077/Note_on_the_Voynich_Manuscript_2_14) の #50–51 は `@tal eseor` → `Animam permovēre.`。目的語＋他動詞の不定法で「魂を揺り動かす」と読める形。著者自身の英訳は、活気を生み出すという意訳。語末を一つ替えた比較句 **animum permovere**（心を動かす）なら実際の中世写本で読めた。だが、**ヴォイニッチ写本のほうで確認できるのは違う一字**であり、著者の動詞自体も、公開した長母音の制約をそのまま課すと出てこない。

## 一字の違いはどこで確かめられるか

- [MS 408 f37r.8 付近](https://collections.library.yale.edu/iiif/2/1006146/1060,1170,870,340/full/0/default.jpg)：左の小丸に続く長い二本柱、低い **a** らしい角、左下へ細く払う字までが `otal`。赤い房と茎を挟んで右のやや高い行頭が `shor`。墨は絵をまたがない。ZL/IT/VT/RF-e/RF-er と Stolfi/H はすべてこの順・同じ2群（5・6番目）だが、これは同じ資料の読み。VTは中間の図を記さない。直前が `shory` なら、著者のように一つ前でも同じ動詞を繰り返す余地があるが、ZL/RFは橋の異読がある。
- [f16r.8 末](https://collections.library.yale.edu/iiif/2/1006104/1084,982,570,197/full/0/default.jpg) の第5群は全版 **otol**。匿名化した小字比較でもここは2人ともo。f37rはa寄りと、a寄りだが保留に分かれた。著者が f16r #51 に置く読みは「大きな」に相当する別語 `Māgnum` で、後続は `daiin`。このoをf37rに移せない。
- ZLのP0本文は弱い区切りを語内に残すと31,579群で、otal 105、otol 58、tal 9、tol 24、shor 83、shory 5。予告した4語×2語の順で同じ転写行に並ぶのは **当のf37rだけ**。絵を挟まない条件ならZLではこれも落ちる。全版、弱い間隔を全部分割／結合しても新しい位置は出ない。札や本文以外の同じ行も含めて再走査した。改行越しや行番号をまたいで接続していない。図を挟む箇所の語順については [実測と独立目視](OBSERVATIONS.md) を参照。

## 歴史的な対照はどこまで合ったか

[ゲラシウスから司教ホノリウスへの書簡、Collectio Avellana 96.6](https://cts.perseids.org/read/latinLit/stoa0045a/stoa001/opp-lat1/96.1-96.6)（Günther校訂、CSEL 35 p.400 行15）。`certe si quid est, quod ualeat animum permouere` の最後で、animum は動詞の対象、不定法は ualeat に掛かる。「心を動かしうるものが何かあるとすれば」に当たる。単独の二語より構文上の根拠が多い。

- [Vat. lat. 3787 f.83r 右欄](https://digi.vatlib.it/view/MSS_Vat.lat.3787/0173)（[全解像度](https://digi.vatlib.it/iiifimage/MSS_Vat.lat.3787/Vat.lat.3787_0173_fa_0083r.jp2/full/full/0/default.jpg)）の行頭に `animū ꝑmouere`。末尾はuに横棒。次のpの下行脚を短線が横切り、続く m 自体は別に見える。
- [Vat. lat. 4961 f.54r 右欄](https://digi.vatlib.it/view/MSS_Vat.lat.4961/0117)（[全解像度](https://digi.vatlib.it/iiifimage/MSS_Vat.lat.4961/Vat.lat.4961_0117_fa_0054r.jp2/full/full/0/default.jpg)）では行中。最初の切片では p を pro とも仮読されたため、同じ紙面の他の per、pro、無略の p と伏せて比較。両者が対象を per と同じ横棒型に分類した。[MGH Clavis](https://data.mgh.de/databases/clavis/wiki/index.php/Collectio_Avellana) が示すとおり後者は前者の系統なので **出典は一つ**。pの後に m を書いており、sh 一字で perm という仮説の直接の類例でもない。

事前に二通りの名詞と二通りの動詞を定め、原順の連続だけを検索。長短と大文字小文字を畳み、u/vの違いは一致とするが原転記は残し、句読点越し・他語の挿入・逆順を許さなかった。校訂電子版 [CSEL 開発版](https://github.com/OpenGreekAndLatin/csel-dev/tree/2813e3a52b4206df0324299e5110e5bd0d95cee4) の271 XML（本文 p/l 計97,514区画、注等を除外）に animam 2,619、animum 692、permouere 6、feruere 27。該当は上記1件。[CLTK Latin Library](https://github.com/cltk/lat_text_latin_library/tree/76229acaf02efd1964ac32009408a90b6f279758) の2,141 txtにも animam 1,755、animum 2,654、permo[u/v]ere 計9、fer[u/v]ere 計61があるが、四つの句は0。後続の辞書由来25×9綴りの再検査でも同じ1件のみ。電子テキストには時代・重複・見出し・区画内改行や異読の限界がある。検索漏れもありうる。**見つからない句の不成立や用例の一意性は結論しない**。

## 著者の規則で本当に一意になるか

1. @ は文頭扱いしないための印と仮定し捨てる。t を [%M%M]（%は任意の母音列）とすれば `a-n-i-m`、残りの a l は a m。a→o と替えると [W] で u を取れる。語頭二本柱の前の小丸が単語とは言えないことと、発音しないことは別問題。末尾 ry の扱いも本文自体が未決とするため、前語が終止かどうかは確定しない。
2. `eseor`＝比較上の `shor` は、sh に [P%RM]、o に [W]、r に [R] を当て、欠けた母音を括ると `perm(o)v(ē)r(e)`。公刊の整列可能な9列の eseor は5/5すべて同じ動詞（f2r #10,43、f16r #14、f37r #35,51）。f37r #49 の eseory も同じ。f36r #10 は記号26群と訳24群で除外。**著者の読みは一貫しても、その答えに手で合わせた位置は独立な正答データにはならない**。
3. [#] に語尾の長母音を許さない表1と、第二活用の不定法を -ēre と掲げる表4をともに文字どおりに課すと、(ē) を挿せず著者の例は通らない。ē を語幹側に移す、活用を替える、量を無視する等なら事情は変わる。出版テキストの表は崩れているので、これは厳格に解した場合の感度である。
4. [Whitaker’s Words](https://github.com/mk270/whitakers-words/tree/9f9151f09c7b663add142452f69c9eced3142ca9) の2016年版と別の固定版の直接活用表で、形だけの候補9綴りから DEP を除くと6。p/f と r の間に母音を一つ以上要求すると **fervere, permovere, pervehere**。長い語尾も落とせないときは **fervere**（第三活用の行）と **pervehere**。前者は自動詞で animam を対象に取れず、対格主語なら支配文脈が必要。後者は h を無視し `per-v(ee)-r(e)` として通り、「魂を運び届ける」のような目的語＋他動詞不定法を作れる。これも史料でこの句を確認したという主張ではない。語を組み立てられることと、写本からその意味を回収できることは別だ。

従って、原例を肯定するにも、実例のある別句に差し替えるにも根拠が足りない。次に必要なのは、同じ綴り・語尾・目的語の別箇所を **著者が訳を選ぶ前に** 特定できる根拠である。

## 再計算

- [初期計画](PLAN.md)、[行計測](GEOMETRY.md)、[葉を除く感度](SENSITIVITY.md)、[追加の活用・語句検査](CHECKS.md)、[現物観察と限界](OBSERVATIONS.md)。
- Python 3.12 + Pillow。sources.json の published 以外は公刊ファイルを同名で `inputs/`（または環境変数 VOY_MARG_DATA の下）に用意。ZIP は展開不要。写真や公刊全文は同梱しない。CPUのみ、ネット書込みなし。上流ZIPの再生成でハッシュが変われば停止する。結果の再計算と匿名シートの検算はこのフォルダで `python check.py`。シートは一時ファイルで原画を切り出すだけ。フォントはLinuxのDejaVu Sans、画素ハッシュはPillowや圧縮環境に依存。
- article.json は R65で採録した記号とラテン語の各列の長さ、結合ハッシュ、対象位置、二行分の記号ハッシュ。別途同じ §4 採録（各面 `{"c":[記号…],"l":[ラテン…]}`）を持つ場合は `python article.py < 採録.json`。本文全体の再採録なしでも、抽出表からの照合・集計は動く。親フォルダにR65があれば列ハッシュを再照合する。公開資料の画像をパッケージに複製しない。

