# f53r で「物質・これ」とされた2語は、f5v でもそう読まれたか

**いいえ。** 手稿の植物図2点で、段落最終行の冒頭が同じ `otol.chol` だった。G. Cheshire の印刷した字母表からは語の並びまで追えるが、後の論考では**どちらの語も別の意味になっていた**。これは同じ著者の訳が別の箇所に移せるかのテストで、訳語のどれかが正しいことを示すテストではない。

| 位置 | 著者の表記と語ごとの説明 | 原画像 |
| --- | --- | --- |
| 参照例 f53r 第9行 | [2019年論文の公開ファイル末尾、方法説明 //9](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=45)。**omor éor**、ラテン語の「エッセンス・物質」＋「これ」 | [Yale f53r](https://collections.library.yale.edu/iiif/2/1006178/full/full/0/default.jpg)（左下、左から約290・上から約2870ピクセル） |
| 別紙 f5v 第6行 | [2020年の植物稿第9号、10–11頁、第6行](https://www.academia.edu/43403558/Plant_Series_No_9_Manuscript_MS408_Erodium_malacoides)。**o’mor éor**、ポルトガル語の「愛の」＋ラテン語の「姉妹」。[同稿の別掲](https://www.researchgate.net/publication/342354134_Plant_Series_No_9_Manuscript_MS408_Erodium_malacoides) も同じ | [Yale f5v](https://collections.library.yale.edu/iiif/2/1006085/full/full/0/default.jpg)（上部、左から約730・上から約1070ピクセル） |

1つ目の語中のアポストロフィまで文字どおり比較すると不一致。PLAN.md の予定どおり編集上の記号を無視すると字順は2語とも一致する。第4行でも第1語は同じ「愛の」だが、後ろの語が違う。第1・2行には第2語だけが出る。第5行には字間の編集を変えれば似て見える列がある。6行中、**指定した2語の並びが正規化後に当たるのは第6行だけ**。1か所を一様なくじで配置するだけでも該当位置になる確率は 1/6。新しい2枚以上での再現を条件にしたので、字面ですら合格ではない。

## 6例中、検証できたのは1例

[掲載例の確認](../round7-omor/README.md) で同じ2語を持つ別のページが判明したため、**そのすべて**を対象とし、別稿の第9号を見る前に候補と判定を PLAN.md に記録した。既に調べた5稿にこの2語はない。候補は f5v.6、f8v.1、f10r.8、f20v.2、f21r.5、f28v.5。ZL、IT、後から照合した RF と [Yale 原稿](https://collections.library.yale.edu/catalog/2002046) はいずれもこの位置を支持する。EVA の文字は現代の転写用記号で、母音・発音も確定したわけではない。7面すべて転写の属性が植物図・Currier A・第1筆者で、f20v と f21r は同じ見開き。この分布自体は、複数の独立した書き手の裏付けとは数えられない。

残り5面は [著者の公開論考一覧](https://bristol.academia.edu/GerardCheshirePhD)・[別の著者一覧](https://www.researchgate.net/profile/Gerard-Cheshire-Phd) と題名・葉番号・JPEG 番号検索で、該当する行の対照可能な全訳を確認できず、未採点。刊行がないとは言わない。[第102稿](https://www.academia.edu/144993107/Plant_Series_No_102_Manuscript_MS408_Drosera_intermedia) は元の第53葉を再び扱うが、公開見本は全行を確認できる形でなく、購入はしていない。これは新規の別葉でもない。

## 多義や改訂と、解読の予測力は区別する

[方法説明の冒頭](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=42) で著者自身が語順の組み替えや直観を使うと述べ、[後の第1版語彙集](https://www.academia.edu/43403647/Lexicon_Version_1_Manuscript_MS408_Plant_Series_Papers_1_10) では初期の誤りを修正し、周囲から候補を選ぶ方針を説明している。同語彙集の該当見出しは「愛」「姉妹・同行者」などが候補になる。別の意味に変わったことだけで全提案を否定はできない。今回確認できなかったのは、**読んでいない行で、どの区切り・言語・意味を選ぶべきかを事前に指定する規則**。独立した対訳や言語の裏付けは得ていない。

## 検算

- [前のフォルダ](../round7-omor/README.md) の3転写と [Allen の文字座標資料](https://ryanallen.com/voynich/glyph-map.html) を使う。Ryan Allen, Voynich glyph map（2026-11-22、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)、協力 nablator、christopear、Shlomo1、EMZS、powder9、元座標 Voynichese Project / Apache 2.0）の語座標を参照して手で範囲を拡張した。images.tsv は Yale 座標の切り出し指示と7面の照合済み原本SHA。原画像や論考全文を再配布していない。
- evidence.tsv は第9号の行ごとの手作業の対照記録。下記は原文転写中の候補を全検査し、その手記録と照合するが、外部論考を自動で読み取るわけではない。判定は表記、語義、機会なしを分けた。2つのウェブ掲出、3転写は証拠の重複であり、機会を増やさない。全紙または写本全体の帰無検定ではない。

```
python -B check.py INPUT INPUT/glyph.zip
sha256sum -c SHA256SUMS
```

