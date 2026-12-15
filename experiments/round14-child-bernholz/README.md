# Child / Bernholz 説：別の葉に同じ読み方を使えるか

**一部の繰り返し方は原文にある。ただし、そこで成り立つ字の対応を別の頁へ適用しても、公表された語は得られなかった。** [The Voynich Project](https://voynichproject.org/research/) 自体も、全訳ではなく試みの例として説明している。ここでは絵や歴史上の言語名から音を補わず、著者が字列と位置を指定した箇所を比較した。

## 最初の検査：星付き本文から鍵を作れるか

1. [著者の f106v の説明](https://voynichproject.org/research/106v/)に従い、[原写真](https://collections.library.yale.edu/iiif/2/1006261/400,124,840,579/full/0/default.jpg)の第6・7行、指定7語だけを使用した。著者の[キーページ](https://voynichproject.org/cypher/)は字表を案内するが、今回の入手範囲では完全な字変換表も、文脈で読み分ける手順も確認できなかった。よって、明示されたラテン字ベースの音転写と、ZL・IT双方のEVA転写を、行・語番号で照合した。
2. 通常のEVAを1文字ずつ対応させると、音と同じ字数になるのは0/7語。ch・shなどを一つとみなしても、厳格な語境界では双方1/7語。ZLで曖昧なコンマをすべて分けると2/7語だが、同じshにtとŕ、oにeとoが必要となり、1対1規則は固定できない。両転写は同じ写本の近代転写であり、意味の独立証拠ではない。
3. 著者の別の例・[f80v 第20行](https://voynichproject.org/research/80v/)は [原写真](https://collections.library.yale.edu/iiif/2/1006219/836,1560,1635,110/full/0/default.jpg)・転写の両方で固定。著者の3語は第1語に第3語の前へ1文字足した形で、実際の同じ行では `qokaiin ol okaiin` がその関係を満たす唯一の窓（対象ZL 6窓・IT 7窓）。同面他行に同じ型はZL1/201窓、IT1/283窓。形の再現はできたが、上の対応で一つの音転写も完全一致せず、言語名を読めたわけではない。

## 逆から検査：f76r の公表例だけで作る別鍵

[著者の f76r 第14行](https://voynichproject.org/research/76r/)は「7語目から」とする。まず縦の番号を写真で数えた結果、対象本文は [f76r.19](https://collections.library.yale.edu/iiif/2/1006210/223,1018,2156,80/full/0/default.jpg)。本文の第7語からでは、期待される繰り返しと追加字が一つ右へずれる。本文第6語からは、両転写で [qokar, shedy, shedy, lshedy, qolchedy, otedyl]。同じ行の一番左に独立した余白記号 f76r.18 があり、それを一語目と数えればずれは説明できる。著者がそう数えたかは未確認。また [写真右端](https://collections.library.yale.edu/iiif/2/1006210/2070,1003,275,90/full/0/default.jpg)の最後の l は写っているが、独立した語として読むかは写真からは決められない。両転写とも直前の字に続ける。

この余白記号を数え、最後の l だけは分けるという著者側に有利な条件で、出版された7語に12字の固定対応が一貫して合う（`q→g, sh→ŕ, l→h` など）。同一例に合わせた結果であって独立予測ではない。規則を凍結し、別の2葉にそのまま使った：

| 独立に位置を決めた箇所 | 原文転写 | f76rの規則で出る音 | 公表された音 |
|---|---|---|---|
| [f23r 本文第1行第2語](https://collections.library.yale.edu/iiif/2/1006118/310,360,670,170/full/0/default.jpg)（[著者](https://voynichproject.org/research/23r/)） | chy | ĺã | ðĺðois |
| [f65r 絵の左下にある唯一の3語](https://collections.library.yale.edu/iiif/2/1006190/390,2430,435,220/full/0/default.jpg)（[著者](https://voynichproject.org/research/65r/)） | otaim, dam, alam | oθa??, ða?, aha? | oθeis, ðes, ahes |

`?` はこの鍵にない字。f65r第1・2・3語はそれぞれ3・2・3字目で、未知字ではなく既知の a→a が期待 e と衝突。f65r はITが明示3語。ZLは間隔が曖昧なコンマで、許した場合に同じ結果となる。f23rの2転写は一致する。別の分割や発音を新たに採用すれば合う可能性は否定しないが、今回の固定鍵からその変更は導けない。

## 語の反復と読みの違い

実際のゴート語の対照では、6世紀初頭成立とされる [Codex Argenteus](https://www.uu.se/en/library/visit-and-contact/exhibitions/codex-argenteus/the-history-of-codex-argenteus) の [60r（Mark 1:41）](https://wulfila.be/gothic/browse/text/04/01/41.html) と [138r（Luke 5:13）](https://wulfila.be/gothic/browse/text/03/05/13.html) の校訂が、同じ `wiljau wairþ hrains` と、hを含む形容詞 `hrains` を別の位置に特定している。両箇所は同じ福音書写本内の並行記事で、それ自体は別の言語資料の証明ではない。ヴォイニッチ側には、これに相当する独立した意味の裏取りがない。今回言えるのは、**該当する形と位置はあるが、固定した発音が別頁へ移らない**ことまで。

## 再現

`python -B verify.py` で原画像を含まないアーカイブの整合性を検証。`ZL`・`IT` に [ZL3b-n.txt](https://www.voynich.nu/data/ZL3b-n.txt)・[IT2a-n.txt](https://www.voynich.nu/data/IT2a-n.txt) を指定して `python -B verify.py --external` で再計算。元版・原画像のSHAと座標は sources.json と image_readback.json、実行順の固定は LOCK～LOCK4 と各手順。さらに `CHILD_IMAGES` に同じ画像を所定の名前で置き、`--images` を足すと画素寸法と元画像のハッシュを点検する。f80v の使用画像はそのままでは原寸ではなく幅1350px。新たな読影は自動化されない。これらは研究中の手順を記録したもので外部事前登録ではない。
