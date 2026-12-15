# 91%の再現と、読みを裏付ける証拠は別だった

Kenneth Young の CMM（2025年11月5日）を、[著者の公開版](https://github.com/keninayoung/Voynich_Pipeline/tree/c7c3b66fe6c4e5ea8c172df4c607befeae823740)から独立に組み直した。**199件すべてのラテン語出力と、論文の語彙一致率を再現した。しかし、この数値からは書き手の意味を復元したかどうか判定できない。** 仕組みを変えずに入力を誤らせても同等以上の数値になった。さらに、原稿の同じ箇所を複数人が転写した記録が、続く本文として取り込まれていた。したがってこの出力を原稿の逐語訳には採用しない。

## まず紙面の1行を追う

[イェール大学のf3r写真・上部](https://collections.library.yale.edu/iiif/2/1006080/311,475,1169,473/full/0/default.jpg)の最上行と、[論文のPDF 12頁](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/output/Voynich_Decipherment.pdf#page=12)の転写欄を見比べる。別のAI読者には候補の綴りも著者の説明も与えず、同一写真の同じ範囲だけを見せた。上に約5群があり、そのすぐ下に同じ行を繰り返した形跡はないと判断した。字ごとの判別には不確実さがあり、筆跡から特定の転写者を正しいとはしていない。この読者は別件で同葉6行目を、私は今回の例の論文と転写を見ている。この箇所の選択自体は盲検ではない。

- [著者同梱の転写原本](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/input/LSI_ivtff_0d_original.txt#L2715-L2723)の2715–17行では、同じ位置識別子 `f3r.1,@P0` に H・C・F の3通りがある。記号は同ファイル142–148、184–210行で示される転写の系統（Takahashi、Currier系、Friedmanのグループ系）。同じ行の3つの異読であって、原稿の3行ではない。正規化後に残る違いはここでは末語 `daimm / daimg / daimm`。
- この3行がその順で[入力CSV](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/input/voynich_full_transcription.csv)とPDFに含まれる。次の物理行 `f3r.2` の3つの読みは、[入力を選ぶ条件](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/build_full_voynich_csv_strict.py#L85-L117)の種文字列がなく残らない。4番目に残るのは `f3r.3;H` に当たる読み。f1v冒頭にも同じ重複があり、1行目の次に残るのは5行目である。
- f3rとf1vで、保存転写と論文の転写欄、保存ラテン語と論文の273語・164語がそれぞれ一致した。同一位置で残った最初の1件だけを使い直すと、f3rは出力24語目、f1vは16語目から異なる。原写本にはない転写者の併記が出力を変えたと判定できる。
- 全199件に採用された11,992転写行は、転写者コードの前の位置識別子で数え直すと3,850箇所。うち3,648箇所に複数の転写コードがあり、3,067箇所は正規化後の綴りも同一でない。全199件で最初に残った1件に限定すると、出力はすべて変わり、98,769語から66,291語になる。これは入力依存性の検査で、最初の読みを正しいと認定したわけではない。位置には札なども含む。199は保存ID数で、手稿全体の現存葉数や本文の全行数ではない。

**版の区別。** 末尾 `_original.txt` からは、保存対象外の1rを除き199件を再現。別添の短い `LSI_ivtff_0d.txt` は最初のページ見出しがなく、1v.1;Hが見出しと解釈されるため198件まで。result.json の single 欄はこの198件のみ、本文・layers.json・外部テストの single は原本からの199件。別ファイルの translation_guide.md 8、15、22行には、原本38896行の英語コメントに由来する部分があるが、今回の199件にはその文字列がない。別の183件の出力やその指標を、今回の199件の再現結果に混ぜていない。

## なぜ語彙が「一致」するのか

[論文と説明](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/README.md#L12-L16)では『Trotula』とヒルデガルトへの対応として紹介される。[字と字群の変換](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/voynich_pipeline.py#L96-L147)は5部門の各々で18種類の語を出す。部門を合わせた全20語が、[採点に使う20語の集合](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/voynich_pipeline.py#L321-L364)に含まれる。[句の組立て](https://github.com/keninayoung/Voynich_Pipeline/blob/c7c3b66fe6c4e5ea8c172df4c607befeae823740/voynich_pipeline.py#L154-L232)は連続する同語をまとめ、特定語の重複と既出に近い句を除き、残す各句に集合外の `fac` または `usa` を必ず1語加える。この2語は原稿に命令が明記されている証拠ではない。

したがって、今回の空でない出力では **LexAl ＝ 1 − 残った句数 ÷ 生成した総語数** が厳密に成り立つ。この式は語義も外部の文章も参照しない。f3rなら29句・273語で89.38%、f1vなら11句・164語で93.29%。各値は原コードどおり小数点以下4桁で丸めてから平均した。紙面の細部は上の2面、保存された部門・転写・ラテン語順・句数・LexAlとPDF 3–8頁の表は199件すべてを照合済み。

|入力の扱い|平均LexAl|元より高い件数|同点|出力語|句数|
|---|---:|---:|---:|---:|---:|
|保存された順|91.1722%|—|—|98,769|8,839|
|各面内で語順を逆にする|91.2154%|98|7|99,651|8,827|
|対応のある単字を1つずつずらす|99.8442%|199|0|299,347|215|

比較は、入力の選別が終わった同じ場所から、同じ部門で始めた。逆順は小文字の語の位置だけを反転して点・空白などを残す。文字ずらしは `acdefhiklopqrsty` の順に循環させ、その他は変えない。後者は区切り検出や複数字のまとまりも壊して、極端に長い句が残った。そのためスコアが上がる。正規の転写として採用可能という意味ではない。英語の流暢さ、別のエントロピーや感度の基準を再現・反証した検査でもない。

## 別のラテン語本文で確かめたこと

原稿が医学書の要約であるなら、別著の語順がそのまま残っているとは限らない。ここで問うのは **公表された短いラテン語列に、外部から読みを支える連続箇所があるか** だけ。句末の自動追加語を外し、句をまたがず、活用補完・同義語置換なしで外部ラテン語に同じ順番があるか照合した。単語欄は種類数、2・3・5語欄は該当する出力位置の数（重複を含む）。

|外部本文|単語20種中|2語 81,091箇所中|3語 72,329箇所中|5語 56,343箇所中|
|---|---:|---:|---:|---:|
|『Physica』I 26,111語|12|7,043|65（3型）|0|
|『Canon』III 409,231語|13|14,195|619（13型）|0|

- [Hildegard, Physica I](https://monumenta.ch/latein/text.php?domain=&hide_apparatus=&inframe=1&lang=0&level=&links=1&rumpfid=Hildegardis+Abbatissa%2C+Physica%2C+1&tabelle=Hildegardis_Abbatissa&translation_links=) は前文を含む436欄から注釈等のspan要素を切り離し、残った本文を使用。50・202節は対象本文なし。3語列は `et aqua in`、`et caput et`、`sanguis et aqua` の3種類のみ。出典位置は I.223.4 と I.127.2 で、第1と第3は同じ文の一部。3種類全てが誤った入力語順からも出た（逆順時の一致は合計4種類・71箇所）。元順を特定できない。
- [Arabic and Latin Corpus 0.4.0](https://zenodo.org/records/21065898) 所収の Avic_Canon_la、Ibn Sīnā の『Canon』第三書。クレモナのゲラルド訳、1507年ヴェネツィア刊、Lenka Jiroušková 転写、Dag Nikolaus Hasseほか・ヴュルツブルク大学、CC BY-SA 4.0。前回と同じ校訂本文、注記・誤記指定は除き訂正を使用。章題・段落間をつながない。こちらの3語一致も逆順入力から13種類・604箇所。初出3型と位置は latin.json の audit。動詞を補って処方や翻訳を作っていない。
- 正例として各実在書の先頭約3/4を照合先に、続きの約1/4から同じ5語順を探した。『Physica』は181/5,045、照合元を逆順にすると0/5,045。『Canon』は1,173/50,107、逆順は14/50,107。実在する同一書内では原順を見分ける力があるが、別著に同じ比率を期待する検定ではない。上記2冊に対するCMM出力の異なる5語列は26,902種類、両書とも一致なし。逆順入力・単字ずらし・転写1件化も一致なし。
- 『Trotula』は[1544年刊本の標題紙](https://archive.org/download/bub_gb_rExBAAAAcAAJ/page/n2.jpg)、[序の冒頭](https://archive.org/download/bub_gb_rExBAAAAcAAJ/page/n9.jpg)、[本文の開始](https://archive.org/download/bub_gb_rExBAAAAcAAJ/page/n10.jpg)を確認。全体のOCRは見出しや語境界が乱れ、自動照合に使わず、n9の最初の3文だけを目視。欄外2語を外して55語、うち辞書に共通するのは `in` と `et` のみで隣接せず。別のAIにも最初の文の長さと指定語の位置を独立に尋ね、1文目の5語目と3文目の7・11語目を照合。私の初読では右欄外の見出しを本文に入れたため後者が2語ずれ、原寸で再確認し欄外を除いた。アンパサンドは展開せず、3文目のコロンも境界。preface.py は20語に入る位置のみを記録し、それ以外を未一致として数える。サンプルが小さく、『Trotula』全体の数値には使えない。[書誌解説](https://celt.ucc.ie/published/L600011.html)も、この初期印刷本が編者による再構成であることを明記する。

Youngが参考に挙げるGreenの2001年版やThroopの1998年英訳そのものを再現したのではない。照合は小文字化、i/j・u/v・æ/ae・œ/oe・ſ/sを統一した正書法レベルに限り、ピリオド、セミコロン、コロン、疑問・感嘆符や区画をまたがない。視覚的に確かめられる特異な5語以上が2箇所で対応するという事前条件には届かなかった。活用、圧縮表現や異本などの可能性は残る。この観察だけで医学書説、ラテン語説、他の方式の成否は決められない。

## 追試

`PLAN.md` と `LATIN.md` は検査順、`LOCK`〜`LOCK5` はその時点のファイルハッシュ。第三者の時刻認証ではない。原データの再配布はしない。Python 3.12.16 と PyMuPDF 1.26.6（import名はfitz）を使用。作業ディレクトリはこのフォルダ。公開元に接続するのは次の2行目だけ。取得した著者のPythonは実行せず、定数の文字列と数表のみを読む。取得先は `inputs/`（環境変数 `VOY_MARG_DATA` で変更可）。ファイルは既存なら改変せず照合し、版が違えば停止。

```sh
sha256sum -c SHA256SUMS
python -B fetch_inputs.py --download --plates
python -B core.py    | cmp - result.json
python -B layers.py  | cmp - layers.json
python -B latin.py   | cmp - latin.json
python -B preface.py | cmp - preface.json
```

`--plates` は補足の直接画像4枚で、集計本体には不要。外部サイトのHTMLや画像が更新されるとハッシュは変わりうる。取得のみ失敗した部分まで再現済みとはしないこと。CMM公開元20ファイルの版・Git blob・SHA-256は pinned.json、他の検査対象とSHA-256は fetch_inputs.py に記載。latin.json 中の at は保存ID:句（1始まり）、offset は自動命令を除く句の中の位置。reference は I.節.欄:文または III.ブロック:文@葉・段・行範囲と、その区画の位置。校訂本文の窓を数え、CMMの文字を原稿の位置に戻したと解釈しない。
