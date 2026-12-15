# 「名前が見つからなかった」2面に、先に古いイタリア名を決めて当てた

**該当する文字列は、指定された2面でどちらも0件だった。** ただし、前回の字表で確信をもって対応させた部分だけでは、史料の5つの綴りをそもそも作れない。**読めないことと、別の名前で書かれていることは違う**。原本の図の同定、時代・方言による別名、字の対応、語の区切り、並べ替えのどこを替えるべきかは未確定。

## どの名前を検査したか

[Sherwood & Sherwoodの説明](https://web.archive.org/web/20240122162559id_/http://www.edithsherwood.com/voynich-botanical-plant-anagrams/)では、一例として扱われた f37v と違い、f53v は Hawkweed、f56r は Sundew と見立てたものの、イタリア語名を見つけられず省いたという。この2件の同定を仮置きし、転写との対応を見る前に、当時の刊本から候補を固定した。手稿の成立に想定される15世紀前半より1世紀以上後の語彙である。図が実際にその植物であるとは仮定しない。

- f53v：[Florio 1611年版の全転写](https://leme.library.utoronto.ca/plainText/lexicon0299.txt)で英語義から拾えた **[Hierácio](https://www.pbm.com/~lindahl/florio/search/243c.gif)・[Sonchíte](https://www.pbm.com/~lindahl/florio/search/525c.gif)・[Thridáce](https://www.pbm.com/~lindahl/florio/search/578l.gif)** の3件。英語の別の植物名を併記する項もある。3語とも h が必要。
- f56r：この辞書の指定綴りでは直接の植物名を特定できなかった。補助に Castore Durante『Herbario nuouo』1585年版。[394頁](https://iiif.wellcomecollection.org/image/b33552642_0414.jp2/full/1338,1770/0/default.jpg)の **Rorida** の参照先を、[401頁](https://iiif.wellcomecollection.org/image/b33552642_0421.jp2/full/1338,1868/0/default.jpg)のラテン名・伊語名 **Rugiada del Sole** と照合。伊語2語形を使用、両方とも d が必要。Florioに Sundew と併記されたという意味ではない。
- 既知例 f47v の比較に、同じ辞書で Lungwort の名が出る [Lucernále](https://www.pbm.com/~lindahl/florio/search/305l.gif) と [Polmonária](https://www.pbm.com/~lindahl/florio/search/403r.gif) を使用。これらは厳しい表からも作れるが、この面では出なかった。

## 観察

前回の字表を変えず、薬草面の通常本文で、読みが確定した隣接1〜3語の全範囲を比較した。長い記号を優先して転字し、語内の全記号を読めた範囲だけで文字の種類・個数が一致するかを検査。並べる順序は問わない。同じ字の選択肢をその都度選んで構わない広めの検査も別に行った。

|ZL3b-n の範囲|候補の範囲数|厳しい表で全記号が読めた範囲|参考：曖昧な字の候補も許した範囲|
|---|---:|---:|---:|
|f53v|180|19|175|
|f56r|196|35|190|
|既知例 f47v|216|51|207|
|通常本文のある薬草面128面計|25,824|6,917|24,702|

厳しい表に h と d は出力されない。注記の異読を入れると Hierácio は作れ、ほかの不確かな対応まで許すと5語形とも作り得る。**後者で各面の候補範囲の95%以上を検査できても一致なし**。短語1つの追加を許す検査でも同じ。IT、RF、VTの転写でも指定面ではどれも0件だった。これらは同一原本についての読みにすぎず、独立な4回の失敗とは数えない。

他の面での唯一の例外は RF のみ、[f45v 原画像](https://collections.library.yale.edu/iiif/2/1006163/full/full/0/default.jpg) 第3行2〜4語（左上原点、x=945–1250、y=656–767付近）。`l.or.cheal` を注記の異読で `iorcheai` とすれば `hieracio` の文字がそろう。しかし **これは f53v ではない**。また IT/VT では `l.or.cheol`、ZL では `l,or.cheol` と母音と区切りが揺れ、写真だけでこの異読を正解には採用しなかった。画像 SHA-256 は f49fcf1b8abb327483cdf272104a0dc628f31394a413908c866eb0094bd2d224。

著者が省いた例を使った追加条件の検査であり、著者の全採用例を評価したものでも、すべてのイタリア語表記を調べたものでもない。この結果から f37v の一語を別面に移せたとは言えない。

## 再計算

Python 3 標準ライブラリ。隣の `round16-sherwood` も必要。`PLAN.md` は候補探索前、`LOCK.md`・`choices.json` は写本との照合前の条件。これまでに別の全体集計で写本を処理しており、全く未見の写本ではない。ハッシュは手順を記録するためのもので、第三者のタイムスタンプではない。辞書は `sources.json`、写本は前回の `transcriptions.json` のハッシュに固定し、ここでは転載しない。原版と綴りの人手照合は再計算に含まれない。作業用コピーでこのディレクトリに移動して実行（--fetch は未取得の公開資料のみダウンロード。取得後は省略可能）。

```sh
export VOY_MARG_DATA="$PWD/inputs"
sha256sum -c plan.lock
python3 -B dictionary.py --fetch
sha256sum -c choices.lock
python3 -B compare.py --fetch
sha256sum -c SHA256SUMS
```
