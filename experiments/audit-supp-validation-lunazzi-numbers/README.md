# Lunazzi 「110」の追加監査（元173件とは別）
**判定：主要結果を再現。葉番号の呼び方だけ要訂正。** 2021年の著者図版が f1r 第3行第5群を指すことは支持される。そこや別葉を「110」と読む独立証拠はこの実験にはない。今回点検したのは暗号全体でも、当時の方言全体でもない。

## 原位置と字列

- 元の凍結 SHA256SUMS cb14d776fa6a752afa4a29f97725819c91f5b7b21b87973d4a0d711e8399c0df と全7ファイル、元包がSHAを付けた公開素材13点を確認。10月5日稿印刷10頁の f1r §1 第3行第5群が計算の場所。著者の図版008の上付き輪・横画・独立小輪・8形の並びが、[Yale f1r 原画](https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg) の x≈1337–1528, y≈663–742 に実際に収まる。間隔と前後群 ykaiin / cthoary は両転写でも対応する。これは同じ図像の照合、"shod" は翻字記号であって解読結果ではない。
- 元 align.py の2照合を再実行して結果がバイト一致。10月24日稿p.13の低解像度サムネイルは赤線周辺を除外すると第5群の右端近傍に整合する。ただし元の高域フィルタはマスク後に相関しており近傍への色漏れの余地はある。補助の感度として赤線周辺7/11/15/21pxを先に補間し、その幅を不参加にし、グレースケールで原図縦範囲を下側へ拡張した。陽性近傍は4幅とも x≈1505、y≈655–671。これでも赤線そのものを一画へ割り当てられない。サムネイルを使う位置確認は後付けであり、10月稿2枚は別の語義証人ではない。
- 元 test.py と別実装で、固定10面・各128行（P0）の強い区切りでは ZL 0/828、IT 0/884。ZLのコンマ分割で0/897、結合0/828。事後の全P0で両版とも学習元外の同じ10位置。別々の翻字を試したのであって、20件にならない。固定10面の0件も正解110である独立例を10件試した数字ではない。事後10箇所には、著者の解釈を使わず110と決まる箇所は示されておらず、どれも意味未判定。本文内でいつ同じ字形を同じ数字として展開するかの独立鍵も得られていない。

## 数詞・文法（原本の暗号と別）

- Institut de France / Bibliothèque Mazarineの[Inc 38-1、1471年刊、Genesis終盤画像75](https://bibnum.institutdefrance.fr/iiif/1772/canvas/75) の右段でヨセフに対する「cento diece」を2箇所、原画で確認。[Gloss-eのGenesis 50,22と50,25](https://gloss-e.irht.cnrs.fr/php/editions_chapitre.php?chapitre=03_50&id=biblia&numLivre=03&sidebarCollapseOpen=true) の校訂本文は「centum decem」。後者はRuschを参照する校訂本文の確認であり、個別の活字版の写真を読んだのではない。2言語とも同じ物語・同じ年齢で、独立した110の4標本とは数えない。
- [Dal Pozzo、Torino, 1888、印刷83頁](https://elearning.unito.it/scienzeumanistiche/pluginfile.php/34593/mod_resource/content/1/Dal_Pozzo.pdf#page=89) の収録原典公開テキストで、見出し「Des (B), dieci」を確認。1888年刊の項目内の比較は、中世の独立した用例ではない。これで「des は10になり得ない」と否定することはできないが、15世紀「centodes」や f1r の字価は確認できない。元包ではこのPDFは未ピン、今回は大学の公開抜粋で検証しファイルSHAを未記録。
- [Notre DameのGerson資料](https://gerson.crc.nd.edu/texts/T03893/) に、Darmstadt Hs. 779 ff.174r–194r、1452年、Johannes Eycholtの奥書転記「Scriptum et completum ...」がある。当該筆跡を直接読んだわけではない。completus / completum は同じ動詞系統の完了受動分詞の性・格で用い分けられ、男性単数主格と中性単数主・対格等が別になる。形容詞的用法と同じ語形を取ることは通常の文法であり、「動詞だから別の o が現れる」という通常ラテン語の必要条件ではない（compleo 自体も不定法でなく一人称現在形）。Lunazziの o が暗号内の補助印として存在するかは、暗号の独立読みによって別途検証が必要。

## 訂正：102という同じ数値の単位を統合しない

元README §3の「番号付き葉は重複を除き102」は **「IIIF画像ラベルに現れる異なる葉番号が102種類」** とする。総画像213、番号らしき表記のある画像204、番号種102、最大116、1–116の区間でラベルに現れない番号14。これは画像ラベルの文字列に対する結果。実際に [Yaleの 85r (part) 86v (part) の画像ラベル](https://collections.library.yale.edu/manifests/oid/2002046/canvas/1006229) や「85v and 86r (foldout)」は2番号を持ち、[Yaleの所蔵目録](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.HTM) §IVは85r–86vを物理的に1枚の6面幅折り畳み葉とする。また目録自体がすべての葉に番号があるわけではないと書く。目録の現存羊皮紙102葉＋紙1葉は別の記録で、ラベル集計は物理葉数の独立再計測ではない。

2面幅×5・3面幅×3・4面幅×1・6面幅×1を通常葉の片面と同じ単位に仮展開した追加19は計算例であり、折り畳みを含む実際の加算53とは同じ数え方と判っていない。著者の106/折り畳み追加53/総数159/植物110/植物と円149/浴槽10はその人の英訳の構成。75–84の連番10は目録の区分（物理1葉につき浴槽図1枚とは限らない）で既知。植物の図や種、図がある葉、折り畳み幅、デジタル画像の件数は別物。現存102＋紙1から、失われた段階の106を断定も棄却もしていない。

## 再現

SHA256SUMSを検証。verify.py に元パック、元のworkspace構造、公開キャッシュの順で渡して RESULTS.json と比較する。redmask.py はYale原画、10月24日稿p.13公開サムネイルを順に渡し REDMASK.json と比較する。後者は Pillow 13.0.0 / NumPy 2.3.5 / SciPy 1.17.0、スコアの末尾桁は実行系で変わり得る。

    sha256sum -c SHA256SUMS
    python -B verify.py /path/to/round54-lunazzi-numbers /path/to/workspace /path/to/source-cache | cmp - RESULTS.json
    python -B redmask.py /path/to/Yale-f1r.jpg /path/to/Oct24-p13.jpg | cmp - REDMASK.json

元包とGitは変更・更新していない。外部への問い合わせや新たな投稿なし。
