# 同じ字形が、旧稿では「咳」、改稿では「太陽」になった理由

**Aboulfotouhの2026年稿は、著者自身が選んだ40個の綴りのうち24個を、公開された変換表の一律適用で再現できた。ところが、その改訂により正解に変わった5個の図形列は、全て以前の例にも含まれる。** 表の読み取りを確かめることと、第三者が原文から意味を復元できることは別。著者がこの40例を見ずに置換を作ったという資料はない。

## 一例を原本からたどる

[原本 f115r、第36行の中央](https://collections.library.yale.edu/iiif/2/1006274/374,2408,535,202/full/0/default.jpg)に3転写とも `qoek` とする語がある。この面でこの1語を両脇の明確な境界込みで切り出せるのは1か所だけ。両稿の表はこの面を指定しているが行数までは指定していない。原図の横棒で結ばれた2字、その後の小さな弧、右側だけに輪がつく長い記号が両稿の図と対応する。

1. [2024年稿 p.32 の表2](https://zenodo.org/records/11180632/files/H-Aboulfotouh-Decoding-MS-408-11-5-2024%5B1%5D.pdf#page=32)で、印刷図は複合形 7,5 と単体1、8。数字はアルファベット系列の位置。[同稿 p.35 の f.115r₃](https://zenodo.org/records/11180632/files/H-Aboulfotouh-Decoding-MS-408-11-5-2024%5B1%5D.pdf#page=35)はこのまま二つの語に読み、「私は咳をしている」とした。
2. [2026年稿 p.22](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=22)で同じ表位置から同じ7,5,1,8。[図4](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=9)で7を2、8を13に直すと2,5,1,13になり、[p.24 の f.115r₂](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=24)の綴り（bhām、著者の訳は「太陽」）に一致する。末尾の添字は稿中の例を区別する番号で、原本の行番号ではない。
3. 両版が同じ原本の図形列に依存することは示せる。しかし、その語だけを見てどちらの分割・置換・訳を選べばよいかは、原図では決まらない。改稿自体が間違いという推論もできない。この結果は図4を適用できるという肯定的な検査と、意味を決めるには外からの制約が必要という切り分けである。

## 40例の独立再計算

[表3 pp.23–24](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=23)のペルシャ・アラビア文字欄を開く前に、左欄181図形をPDF内オブジェクトと表2で照合して、全40行の予測を固定。古い稿、改稿本文の図、置換に関する脚注などは見ていた。外部登録ではなくローカルの固定（PRIOR.sha256 のSHA256: `a3da29fb605373154d4b2097a4dcce547d536752f6267cb65abfea608d2918ef`）。この検査での正解は**右欄の最初の綴りを同じ番号列に直したもの**。語間、発音、同番号の異字、意味は比較しない。単語数にかかわらず一行全体の順序一致のみ。23.08の独立ハムザ、23.19の数字2および文字表にないx287は未判定で成功数に入らない。

| 対象 | 図のまま A | 一律置換 B（主） | さらに母音規則 C |
|---|---:|---:|---:|
| 表3の全行 |19/40|24/40|27/40|
| 置換で列が変わるもの |0/8|5/8|6/8|
| 旧表3・改稿 pp.11–15 に連続していない図形列 |1/5|1/5|1/5|
| 上記5例のうち置換で列が変わるもの |0/2|0/2|0/2|
| 同じ比較範囲にない元の番号列 |1/6|2/6|2/6|

- 著者は一部の語だけで置換すると述べ、[p.8–9](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=8)に11種から7種への変換を示す。該当語の事前識別器は確認できず、Bは必ず全てに適用するというこちらの実装。書き換えで増えた5件は 23.03、23.22、24.07、24.09、24.15。どれも旧表または改稿本文の一部と図形列が重なる。23.22（f51v）は旧稿の複合字の第1候補 9,7 が改稿で7,9となったため、番号列では新しいが旧稿34.02と図形は同じ。この「新規」は指定範囲内だけで、著者が隠しておいたデータではない。
- [p.10](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=10)は縦画を表では1としても、母音に当たるなら10とも扱える旨を説明する。Cは前の本文試験から決めた補足仮説。縦画1個または隣接2個を一つの10にし、特定の二重の弧は一つの1にする。著者がこの規則を全例に指定したわけではない。
- Bの予測長がわかる39例を、同じ予測長の中だけで行を入れ替えると一致は平均3.974。9,999回で24以上は0回（+1方式0.0001）。Bの出力を正解にした配線確認では39/39、入替期待8。後者は構成上当然の合成例。実際の綴りの並びがランダムな対応ではないことしか示さない。新しい図形列は5例しかなく、語義の検出力を推定する試験ではない。
- 新しい図形列の唯一の一致は [f8r.13](https://collections.library.yale.edu/iiif/2/1006090/1670,2018,530,272/full/0/default.jpg) に相当する表23.12。著者図では初めから13の記号が2つ。原本の同じ位置は両方とも右側に輪を持つ形で、ZL・ITは `k` と転写し、既存のEVA橋渡しでは8→13になる。しかも末字はZL・RFが g（20）、ITは m（26→21）。原本からどの転写を使っても再現する例ではない。図の意味での採否をしていない。

## 署名候補は2つの掲載箇所でなく原本1か所

[Box 1 p.11](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=11)の8個の図形は[Box 7 p.15](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=15)末尾の8個と、PDFオブジェクト単位で同じ。[原本 f1r.6](https://collections.library.yale.edu/iiif/2/1006076/1995,736,455,221/full/0/default.jpg)は ZL・IT・RF で `ydaraishy`。著者の案は `yd | ar | aishy` に分け、最後を Biḏo とし、名前・通称や村名の可能性にも言及。元の末尾は2,1,4,6。縦画1を母音とみて10にしたときだけ、掲載の2,10,4,6になる。図4の一律置換だけではない。

- ZL 5,385箇所・IT 5,215箇所で `ydaraishy`、`araishy`、`aishy` を読める単一欄の部分列として検索したが、3列ともそれぞれこの1か所のみ。ドットや読みに迷う空白をまたいでも追加なし。文字欠損、代替読みによる補完、絵や改行をまたいだ連結は除いた。**固有名が一度しかないのはおかしくないので、否定証拠ではなく、別用例で判断する機会がない。**
- Allenの文字マスク外接枠の符号付き横間隔は著者案の2か所で15、3 px。すぐ左のf1r.5にある通常4区切りは50、37、25、35 px。写真でも特に `r|a` に大きな空きは見えない。外接枠は筆の突き出しに左右される。3pxはインク全体に対する物理的な線の最短距離でも、単語境界を排除する証拠でもない。

## 再現

Python 3.12、PyMuPDF 1.26.6、numpy 2.3.5、Pillow 13。隣の `round11-abjad-transfer` と `round12-hindi-bridge` のスクリプト・固定表を使う。作業用ディレクトリに2つの原稿、3転写、任意のAllen地図。配布品に原画像なし。下記の `--fetch` は指定ディレクトリにない原稿と転写だけを公開元から取得、SHA256不一致なら中止。予測を先に確認する場合は第2行で止める。

```sh
sha256sum -c SHA256SUMS
python -B propose.py "$DATA" --fetch | cmp - prediction.json
python -B score_second.py "$DATA" | cmp - results.json
python -B native_second.py "$DATA" "$MAP" --fetch | cmp - source-loci.json
```

`MAP` は [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map/glyph-map.zip)（CC BY 4.0、2026-11-22 版、座標・隙間を抽出）。省くと元の署名出現数と転写比較のみ。`source-loci.json` に Beinecke MS 408（Yale University Library）4面の原寸URLと写真ハッシュ。[転写の来歴](https://www.voynich.nu/transcr.html)。RFは他版に依存するので独立の3票ではない。2026年資料はHossam Aboulfotouh、[DOI 10.5281/zenodo.18404417](https://doi.org/10.5281/zenodo.18404417)、2024年の初版は[10.5281/zenodo.11180632](https://doi.org/10.5281/zenodo.11180632)。ここでは換算した番号と分析結果のみを保存した。
