# 別の薬草写本の名前は、図の似た根をどこまで特定できるか

**比較を始めるのに必要な、すでに見たマンドラゴラ以外の共通名2組が確保できなかった。** 1組で対応法を決め、もう1組を伏せて当てる手続きには入っていない。何の植物か、反復する名札がその植物名なのかは不明。

## 事前に決めた区別

Yale MS 408 の別面にある同じ綴りの札を「1本の太い根だけ」という図の特徴で照合したとき、一方の札の取り付け先は左右に割れ得た。左の場合だけ合うという条件を残し、別の写本でこの形の特異性を確かめることにした。まず薬草名を古い表題で対応させ、あとから絵を見る。現代の植物種の推定から都合のよい同義語を導入しない。比較名・範囲は PLAN.md、目次で確保できた位置は LOCATIONS.md に固定。マンドラゴラ付近は以前の閲覧で既知なので新たな正答には数えない。

## 原本と見出し

モーガン図書館 [M.652](https://ica.themorgan.org/manuscript/page/261/143825)、10世紀ギリシア語ディオスコリデス。 [位置索引](https://tulip.hort.purdue.edu/herbalimages/results.php?manuscript=M.652) と赤い題を照合した。大英図書館 [Cotton Vitellius C III](https://bl.digirati.io/iiif/ark:/81055/vdc_100059906235.0x000001)、11世紀古英語薬草書では [Cockayne 編第1巻（1864年）](https://archive.org/details/leechdomswortcun01cock) の章番号、ラテン名、画像を併用した。いずれも原ページの全収載種を欠落なく復元した目録ではない。

|事前に定めた名の群|M.652|Cotton|判定|
|---|---|---|---|
|Rhaphanos / Raphanus|[144r](https://ica.themorgan.org/manuscript/page/261/143825) の題形は rhaphanos 系、目録は Rhaphanis|選定した目次に同名なし|不可|
|Gongyle / Rapa・Napus|[34v](https://ica.themorgan.org/manuscript/page/56/143825) に gongyle 系|[56v 右](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x000079/3380,2140,2250,2200/980,/0/default.jpg) 第130章の図に Brassica。B. napus は近代の同定|不可|
|Seutlon / Beta|[153r](https://ica.themorgan.org/manuscript/page/279/143825) に seutlon|[33r](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x00004a/2250,2340,2480,1750/980,/0/default.jpg) 第37章のラテン名は Personacia。ただし図の札・本文に古英語の bete もある|要保留。下記の訂正を参照|
|Staphylinos / Pastinaca|索引で適格な題を確認できず|[44r 左](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x000060/full/804,1024/0/default.jpg) に第82章 Pastinaca silvatica、古英語の feld moru|不可|
|Daukos / Daucus|[35v](https://ica.themorgan.org/manuscript/page/58/143825) に daukos|目次に図の表題として確認できず。第82章の近代の同定注記と区別|不可|
|Mandragoras / Mandragora|[104v](https://ica.themorgan.org/manuscript/page/187/143825)|[57v](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x00007b/full/842,1024/0/default.jpg)|既知の位置確認のみ|

**原本確認後の訂正**：LOCATIONS.md の「Beta は近代の同定にすぎない」とも読める表現は狭すぎた。第37章のラテン語表題とは別に、図に bete と読める古英語がある。ラテン名 Beta と同一視する判定は登録していないが、仮にこれを同じ名の候補1組と認めても、別の名を伏せて検証するには足りない。ほかに M.652 [144v](https://ica.themorgan.org/manuscript/page/262/143825)、[35r](https://ica.themorgan.org/manuscript/page/57/143825) の野生型の名と現代の目録同定とのずれは、名前の照合と植物の同定を分ける理由でもある。

旧版の参照葉と現行の写真の葉番号は一致しない。第37章の旧版 V.29b を今の29vとして扱わない。第82章付近の旧40bの注は隣章のもの。現行40vの画像は別の植物で、第82章は44rにあたる。第130章付近の52a、52bの注に対しても現行の写真の語を優先する。保存した1864年版の OCR では目次7941・8742・9725行付近と本文14822・17625・20694行付近を照合した。OCR の字面だけでは原文認定をしない。

## 図の比較の限界

observations.json には実見した比較用の植物と隣の図を収録。根から上もある図が大半で、「根のみ」かつ「太い一本」に割り当てた図はない。古英語の bete では球状部分を単根と読む余地すらあるが、葉が明瞭にある。**部分だけの図の誤一致率が低いことを示す結果ではない**。根のある全草図を、根だけ切り取られた断片図とそのまま同列には置けない。MS 408 の同じ字列 otoky は f67r1.9 の放射状の文にもあるので、根の名前だと読むならこの使われ方も説明する必要がある。

## 再確認

Python 3・Pillow・curl。PLANT_CACHE で画像・ページの作業用保存場所を指定できる。originals.py は指定された公開資料46件を取得するか同一キャッシュを読む。配布するのは原本の URL、ハッシュ、観察値、コードのみ。サイトが変更された際は照合結果に注意すること。各図の判定は画像を見た記録で、画像の再分類を自動化したものではない。

```sh
python -B originals.py
python -B verify.py
sha256sum -c SHA256SUMS
```
