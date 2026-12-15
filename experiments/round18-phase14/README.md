# 同じ語が三つ並ぶ原画と、特定の四語を前提にした訳の区別

**原画で同じ形が三つ続く箇所はある。ところが「二つ」と「三つ」を別の意味に読み分ける根拠として提示された四語の並びは、調べた3転写のどこにも見つからなかった。** 反復の存在と、反復が何を数えているかは別の問題。

比較したのは Lackadaisical Security Linguistics Division が2025年8月22日付の [Phase 14 の例](https://github.com/Lackadaisical-Security/Voynich-Script-Decoded/blob/c499311b8fb43351c91b03908948eaa9b1cdd18a/VOYNICH_PHASE_14_TRANSLATION_MATRIX.md#L97-L172) に原文として示した3列と管の札4件、および [Phase 19 の二語](https://github.com/Lackadaisical-Security/Voynich-Script-Decoded/blob/c499311b8fb43351c91b03908948eaa9b1cdd18a/VOYNICH_PHASE_19_COMPLETE_LEXICON.md#L186) と [四語](https://github.com/Lackadaisical-Security/Voynich-Script-Decoded/blob/c499311b8fb43351c91b03908948eaa9b1cdd18a/VOYNICH_PHASE_19_COMPLETE_LEXICON.md#L243) の区別。後者では複数の処理回数に結び付け、単なる再構成ではなく観察として提示している。ここで扱うのは**その読みの入力が、指定場所にあるか**だけ。特定の物質・操作の実在、著者の意図、言語全体の正否を判定したものではない。

## 原画から区別できる点

EVA は字形を比較するための転写記号。読み方や発音ではない。A を `qokeedy`、B を `dal` とすると、検査する四語は **A A B A**。A A があれば次に必ず B A が来る、という主張ではない。

* [指定の f25v（全7行）](https://collections.library.yale.edu/iiif/2/1006123/710,320,1810,630/full/0/default.jpg) の4行目は、冒頭2群とも長い下向きの画・丸・高い柱がある。ただしその後の形が違い、3転写とも `qokaiin.qokcho`。指定7語に含まれる異なり5種中、完全な独立語は0種だった。
* [f77r.19（上から2行目）](https://collections.library.yale.edu/iiif/2/1006212/340,1080,1970,230/full/0/default.jpg) には A A がある。続くのは `qokar.qokeey`。これは前の別説の検査で既知の箇所であり、新規の的中ではない。
* [f108v.40 の中央の行](https://collections.library.yale.edu/iiif/2/1006265/888,2448,829,132/full/0/default.jpg) は3版とも **A A A**。間に B は挟まらない。第三群にも先頭の長い下向きの画・丸・高い柱、右の8形と下尾が見える。探索後の原画確認として、仮説・転写を伏せた切片だけを別の2人のモデル読者に読ませた。第2・3群は両者とも A、第1群は1人が小字一つを留保。第4群には高い柱があるが、柱の種類と弧数は一致しない（[読影記録](readers.md)）。**第4群の細かい読みまで写真で確定したわけではない。**
* 各版の A A は10面17行、重なりを許して18窓。上の三連続が2窓になる。3版共通16行。残りは [f75r.39](https://collections.library.yale.edu/iiif/2/1006208/609,2690,531,164/full/0/default.jpg) を ZL だけ、[f103r.37](https://collections.library.yale.edu/iiif/2/1006254/1266,2164,483,146/full/0/default.jpg) を IT と VT だけが採用。いずれも第2群中の二つの小弧を独立と取るか横でつながると取るか（ee / ch）の差。18件を3倍せず、版ごとに集計。
* 同一行に次の2語が明瞭に残る窓は IT/VT で各16、ZL で14。各版の続きはすべて相異なり、B A は0。右側が欠けた窓は分母に入れない。連続する3語を含むので独立試行ではない。これだけから推定確率は出さない。どの版でも、全行を横断し空白を消した各面で調べ直しても四語と七語は0。VTでは全225区画の境界まで消した191,545英字でも四語は0。

## 残る位置での検査

表の順は [IT2a](https://www.voynich.nu/data/IT2a-n.txt) ／ [VT0e](https://www.voynich.nu/data/VT0e-n.txt) ／ [ZL3b](https://www.voynich.nu/data/ZL3b-n.txt)。IT・VTはともにEvaT、ZLはEva-。3冊の独立した原本でも3人が独立に読んだ結果でもない。対象語の未加工の短い引用は [事前固定票](PLAN.md) を参照。

|指定場所|分母（各版）|一致した原文|空白無視の最小編集数|
|---|---:|---:|---:|
|f25v、7語|7行|0／0／0|25／25／25|
|f25v、先頭4語のみ|7行|0／0／0|16／16／16|
|[f58r](https://collections.library.yale.edu/iiif/2/1006188/full/full/0/default.jpg)、5語|41行|0／0／0|10／10／10|
|[f67r1](https://collections.library.yale.edu/iiif/2/1006194/full/full/0/default.jpg) 左の円周、5語|3環|0／0／0|14／14／13|
|別の図 [f70v2](https://collections.library.yale.edu/iiif/2/1006200/1384,1166,1200,1200/full/0/default.jpg) 円周、同じ5語（補助）|3環|0／0／0|16／16／15|

最小編集数は、区切りを消した指定範囲の**不明箇所をまたがない任意の連続部分**との挿入・削除・置換の最小合計。EVA英字単位で、1編集＝1筆画とは限らない。判読不能部分を都合よく読まないため、未観測文字を含む全ての仮想読みの下限ではない。f58r では5種中4種は実在するが並びが一致せず、`dain` は独立形として見つからない。`daiin` に置換して数えていない。f67r1 の3環は5種中1種のみ。19行すべてに広げても列全体は一致しない。 [折り畳み図の位置](https://www.voynich.nu/q09/index.html) と[魚の図](https://www.voynich.nu/q10/index.html)を区別。著者が f67r1 に魚座という名称を使ったことと、その場所に魚が描かれていることは同じではない。別の魚図を使った取り直しは検算で、主検査の代替ではない。

[**f77v 上部の図**](https://collections.library.yale.edu/iiif/2/1006213/0,0,2861,770/full/0/default.jpg) も区別が必要。対象の4語は、管・浴槽などを含む6か所の Lt 札（最上部5群と下方1群）に1件もない。絵のそばの人物札 Ln を加えた8か所、札内の空白を除いた部分一致でも0。順序は指定していない。一方、通常の本文では候補 `qokain` が独立語として4／4／5**行**に見える（同一行の反復はここだけ1行と計上）。下の文章にある語を上の絵に付けられた札として扱うと、見かけ上の一致が生じてしまう。上部の5群の配置は別調査 [round14-pahlavi-transfer](../round14-pahlavi-transfer/README.md) の読影記録も利用。今回の検査への未知資料として再利用してはいない。

## 同じプロジェクトの後の資料

[2025年11月27日付全文資料の f25v](https://github.com/Lackadaisical-Security/Voynich-Script-Decoded/blob/c499311b8fb43351c91b03908948eaa9b1cdd18a/voynich_translation_full.md#L22513-L22607) では、転写欄の7行は IT の山括弧注記だけを除いた列と各行同じ。 [f77v の6つの Lt 欄](https://github.com/Lackadaisical-Security/Voynich-Script-Decoded/blob/c499311b8fb43351c91b03908948eaa9b1cdd18a/voynich_translation_full.md#L46211-L46305) も、掲載順とは別に行番号で照合すると IT と各行同じ。これも8月の例とは合わない。あくまで**後から確認した書誌上の不一致**で、訂正の有無や何から転写したかは判断していない。IT の `<->` を無文字にした場合は前後が結合して見えるので、これを別の原文発見と数えていない。掲載行番号と IT 由来の照合用 SHA256 は checks.json、単位は改行を除く1行の英字列（ピリオド込み）。著者側のソフトや辞書は使用せず、資料を同梱していない。

## 再検査

- 先に PLAN.md と SHA256 を固定。f77r と過去の f77v 図位置、魚図の既知性あり。新たな写真確認・11月資料の版内照合は事後の検算であり未知データの予測ではない。
- 1つの [IVTFF](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf) locus 内の点区切り完全一致が基本。コンマを挟む両語は保留し、すべて切る／すべて結ぶ感度検査を併記。円周 Cc は末尾から先頭へ戻る場合も検査。本文・札・異種行を連結する検算は許し過ぎるため意味の証拠にはしない。記号転写の役割が区別された5,215／5,207／5,385行、各225／225／227面区画。
- 角括弧異読の全選択と、未知文字・拡張記号を無文字または任意の1英字にできる追加検算も一致0。大きな欠損は障壁とし、任意の長さの欠落や未転写の行、回転方向変更、別の文字体系の可能性まで除外していない。句を挿入した陽性対照、原画 f77r.19 の対照、転写の再パース、全 VT 無区切り照合を verify.py と audit.py で検査。`results.json` には継続可能な窓と右続の明瞭な2語を列挙。語位置は各分割方式の1始まり。
- 写真は Yale University, Beinecke Rare Book and Manuscript Library, MS 408。切り出し位置の手掛かりは [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)、原位置は Voynichese Project、nablator・christopear・Shlomo1・EMZS・powder9、Apache 2.0）。ここでは数値座標を拡張・再配置し、原寸写真を目視。作者の承認を意味しない。
- 8月の2報・11月の資料は表示日で区別。比較したスナップショットは Git SHA `c499311b8fb43351c91b03908948eaa9b1cdd18a`。ブラウザ表示で行番号が出ない時は原文の行を使う。3ファイルの SHA256 は順に `6c03408d18f555d53e5185ef17671fe62389fdf9150257b7761cd6158972c9aa`、`8a85390579e76b7d8afac95b62b0bdcbad4090755a6cfef4c3dbe2e0f7ef5688`、`5e3876d2b4c31b77870b58ad483a414fb1209ae51ba2b288b8836455662008cc`。
- Python 3.10+ 標準ライブラリと curl（未取得の場合）。このフォルダーのコピーで実行。既存版との不一致時は中断し、出力を正規版と誤認しないようにする。--all で原図と IVTFF 仕様も検査。通常の計算は転写3点だけで再現できる。

```sh
sha256sum -c PLAN.sha256
python3 -B fetch.py ./data --download
python3 -B audit.py ./data
python3 -B verify.py ./data
sha256sum -c SHA256SUMS
```
