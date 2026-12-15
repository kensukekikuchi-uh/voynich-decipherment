# Basra の「同じ概念が並ぶ」という照合を、元の文字と本の活字まで戻す

**結果**　公開された旧DBと辞書規則から「5概念一致」を1件作れる。しかし対応を1語につき1項目までにすると0件。最初の1つの手稿語の注釈に別ページの情報まで混ざっていた。候補語を形から読む規則だけに戻すと「4概念一致」が1件残るが、それは円周の別々の環などを合わせた106語の集合で、原本の単一の行・環ではない。**この手続きだけで独立に確定した手稿語はない。** 別文化の資料がテーマを共有する可能性と、特定の語をこの意味だと読めることは別の問いである。

## 入力版・検査単位

* [Basra V7](https://doi.org/10.5281/zenodo.20198001) の [本文](https://zenodo.org/api/records/20198001/files/paper_v7.md/content) 345行付近、[MANIFEST](https://zenodo.org/api/records/20198001/files/MANIFEST.md/content) 8–20行の対象は d32bc5e・DB先頭ハッシュ9de4c703。ここで確認した同梱の旧 voynich_v4_release.zip には translation/voynich_v20_corpus.db（947e429d…）がある。一方、Team B が用いた inputs/voynich_v20_corpus_teamb_working.db は照合できなかった。**旧同梱DBの再計算であり、未入手の版の数値を誤りとはしない。** [旧配布V2](https://doi.org/10.5281/zenodo.20023733) の Bhesajjamañjūsā（BM）OCRを使用。全ファイル指紋は sources.txt、個別メンバーは replica.json の inputs。
* V4 teamb/scripts の formula_null_suite.py と ordered_formula_suite.py の表をデータとして取り出し、手稿側は folio, section, line_no ごとに position 順。4,345群。向こうは Python splitlines()（改ページも区切る）で連続3行を1行ずつずらす。先行R30の別検査と行番号を混用しない。BM側で2分類以上の窓795、順序列が3つ以上の窓162。数えるのは「どれかの窓と合う手稿側の群数」で、独立な対訳数ではない。
* U3/4/5 は異なる分類が順不同で少なくとも3/4/5共有されること。O3/4 は該当しない語を抜き、一つの語の複数のタグは表の順に置き、隣り合う同一タグを畳んだ後、連続する3/4分類の列が共有されること。したがって原語が3/4語連続する必要はない。archived は coalesce(decoded_v20, decoded_v17, decoded_v15) の値と meaning_fixed、meaning の両注釈をすべて使う。decode はこの coalesce だけ、v17 は decoded_v17 だけ、gloss は両注釈だけ。計算は原著コードを実行しない実装と別実装で下記20個を照合した。

|条件|U3|U4|U5|O3|O4|
|:---|---:|---:|---:|---:|---:|
|V7記載（異なる版）|1027|137|未照合|174|1|
|旧同梱集計|789|63|1|137|0|
|archived 再計算|779|72|1|133|0|
|decode|228|11|0|31|0|
|v17|155|1|0|21|0|
|gloss|475|31|1|56|0|

旧集計と同じ種でBM側のラベルを120回置換。旧集計と回ごとの値が一致した回数は U3 1、U4 41、O3 43、O4 120。O4は常に0。旧集計との完全再現を意味しない。BMの窓別出現頻度順に近い24分類を2つずつ組み、その組内でだけ相手を変える全4,096通り（元の割当も含む）では、U4が72件以上のものは2,632通り（64.26%）、O3が133件以上は1,276通り（31.15%）。ラベルの頻度条件で結果が変わる例で、選択済みの仮説に対する有意性の宣言ではない。

## 原資料まで追った例

* [f55r](https://collections.library.yale.edu/iiif/2/1006182/full/full/0/default.jpg) 旧行11。U5唯一の例。第1語 lchor は旧変換 nura（V17では lura）、かつ別面 f77v に触れる英語注釈に由来する2分類を含み、計3分類に寄与する。第2語 chey と第8語 shdy も注釈で合う。BM窓3092そのものの画像は未照合。前半OCRは先頭見出しと中身の出自が不一致で、中身のProQuest 10672895、Beneragama、1952年12月は [SOASの1953年の記録](https://doi.org/10.25501/SOAS.00028727) に沿う。別の1996年版をその窓の直接の証明とはしない。
* [f111r](https://collections.library.yale.edu/iiif/2/1006266/full/full/0/default.jpg) 旧行16。両側とも「各語ちょうど1分類・隣接3語」にしても残るO3はこの1件。第8–10語 tey / lkeey / sheedy の中央は、語の変換結果でなく別解を示す英語の中にある gea が分類に入る。decode, v17 の各O3はこの制約で0。旧条件で先頭の該当例 f103r 旧行10 は BM窓29634の第1・7・8単位を使っており、もとの連続対訳にならない。
* [f70v2](https://collections.library.yale.edu/iiif/2/1006200/full/full/0/default.jpg) 旧「1行」は R3:45、S2:1、R2:36、S1:1、R1:22、C:1 の6単位。v17だけの唯一のU4で、R3の3分類とR2の daimdy を合わせている。IVTFFの各単位を分離すると0。旧H系統のIT・VTは環等の和集合なら4、RFは3、ZLは2で、原画でも問題の中間記号は不確か。さらに [BM II, p.264](https://archive.org/details/bhesajjamanjusajindasaliyanaratnevol2palitextsociety_983_I/page/n274/mode/1up) の窓46909は詩節95と96をまたぐ。visappe は語頭の visa- 類を拾う規則で該当するが、[p.263](https://archive.org/details/bhesajjamanjusajindasaliyanaratnevol2palitextsociety_983_I/page/n273/mode/1up) v.81 でも visappesu と visesu が別に並ぶ。テーマの可能性を否定せず、同じ語の証明には用いない。
* SENNA という集計ラベルもR30とは別規則で試した。OCR上17単位、2分類以上の窓14。最大は3分類で窓37477–37479が重なる同じ箇所。[BM II, p.129 §38.62](https://archive.org/details/bhesajjamanjusajindasaliyanaratnevol2palitextsociety_983_I/page/n139/mode/1up) の印字は OCR の senha や sananarp を直接には支持せず、seṭṭhā、sanānaṃ と目視した。これは植物種の特定ではない。[PTS正誤表](https://palitextsociety.org/wp-content/uploads/2024/01/BhesIIerrata2012.pdf) のp.129の訂正指示はこの62番でない。独立な局所読みと座標は READERS.md。

## 感度と追試

PLAN.md が先行計画、EXTENSION.md は初回値を見た後で固定した別検査。後者では、手稿側で異なる paragraph が同じ番号になるのは485群、6,175語。paragraph を復元した5,109群で archived U4は69（旧72群のうち68群が残る）、decode 7、v17 0、gloss 28。並び順の同点の扱いを逆にすると archived O3は133→130で該当群の対称差7。各注釈中の最初のBM参照か葉番号以後だけを伏せると254語が影響を受けU4は52、U5は0。1分類1語で両側の別々の語に割り当てられることを求め、順・間隔は自由とするとU4は50、U5は0。このどの条件も著者自身の翻訳成功基準とみなさない。

ここで Python 3.11以降、SQLite deserialize 対応。下記は別の空のデータディレクトリを作り、指定の公開資料だけ取得。元ZIPのコードは実行しない。実行結果JSONは同ディレクトリの同名ファイルに再出力するため、コピー上で実行。画像の追加取得は任意で sha 固定。提供元の変更は別版として停止。
```sh
export VOY_MARG_DATA="$PWD/../basra-inputs" VOY_IVTFF="$PWD/../basra-inputs"
python -B fetch.py
python -B replica.py
python -B extent.py
python -B independent.py
sha256sum -c LOCK EXTENSION.sha256
sha256sum -c SHA256SUMS
# python -B fetch.py --visual
```
