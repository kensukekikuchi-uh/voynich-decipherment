# 画像の位置と判定記録

## 公刊表だけを見た場合

[改訂版 p.41](https://osf.io/download/68c636d4c8601905619e1cb7/#page=41) は記号の実例写真と出力値であり、EVAを左辺にした表ではない。図形からEVA表記への橋渡しはここでの判断。出力の欄を除き `plate.py` で順序を固定して仮読を2人の別AI読者に依頼した。読者に値や個数を示す前に、この検査の筆者は全22対応を固定。読者同士を統計的に独立とはしない。作成画像のSHA256は `54154ea6f6a3b8351e8eb9db731c46980223f0ea018e5a852504ac9c2ab1fea5`。

|順序|表の値（検査後開示）|事前のEVA案|読者A|読者B|
|---|---|---|---|---|
|1–6|O K J U GS N|a d s r cfh in|a d z? s cfh n?|a(o?) d s?(r?) s(r?) cfh in?(n?)|
|7–12|LH R T S D L|cph e t f q ckh|cph e t f q ckh|cph e t f(p?) q ckh|
|13–18|Ã E I A M G|sh o y ch iin cth|sh o y? ch iin cth|sh o(y?) y? ch iin(iiin?) cth|
|19–22|H Z B TS|p l k m|p l k y|p l k r?(i+s?)|

読者Aは03に長いs、左側の欠けたch、06にin、20にrも留保。Bは他の目的で58rの転写を見たことがあるが、該当の図形に既知対応なし。とくに22は双方が事前案と異なり、m は確定ではない。J / U の s / r も区別しづらい。なお U の2人の第一候補 s をそのまま採ると事前の J の読みと衝突する。rとsを入れ替えた場合は別計算。変更せずに行番号で検証した後、03/04/06/22（s, r, in, m。長い複合単位は先）を含む出力を全て不明扱いにした数を `checks.json` にも残した。厳しく残る照合可能範囲はf58rでITとVTそれぞれ203語、うち120語一致（全388語を分母にすると120/388）。ZLで182語、うち116語。全ての異読を解決した主張ではない。

## 同形4語の確認

訓練行f78r.7の4語の第2字に、同面・同じ行と隣接行の文字8例を足して `photo.py` で匿名化。SHA256 `fbc08df3f80367334254c62f5be6ec500e03d940627b78332f480528abe01e55`。赤い印の中央だけを o / a / ? で判定。両読者に対象数・位置・期待する値は伝えなかった。Aは当該面の機械集計歴あり、Bも含め特定位置の記憶は申告されなかった。上の字母の切片は既見、値は未開示。同じ画像を読んだ判断であり別の原本ではない。

|写真番号|01|02|03|04|05|06|07|08|09|10|11|12|
|---|---|---|---|---|---|---|---|---|---|---|---|---|
|役割|対照|対照|対象4語目|対象3語目|対照|対照|対照|対象6語目|対照|対照|対照|対象7語目|
|参照転写|o|a|o|o|o|o|a|o|a|a|o|o|
|読者A|o|a|o|o|o|o|a|o|?|a|o|o|
|読者B|o|a|o|o|o|o|a|o|?|a|o|o|

02、07、10のaには小輪の右下に脚が分岐し、対象4点にはその脚が見えない。09は下辺の僅かな角がにじみ、不明のままとした。比較対象8点中一致7、判定不能1。表が意図する音価の正否ではなく、a/o選択で2種類の違いが写真自体にあるかの検査。写真の座標が一次資料、`photo.py` の単語番号は探索時の画像索引を含む便宜的メモで、例として06行の第4番と記した座標は IT の第5語 qokedar の a に相当。対象4点は IT の語順位3,4,6,7と対応する。

## 画像で直接見た場所（原寸、左上を0、xywh）

- [f78r.3 文章冒頭](https://collections.library.yale.edu/iiif/2/1006214/300,434,1290,145/full/0/default.jpg) では高い柱と各字群がある。dy と qokol の境目は ZL で確定せず、ITとVTの空白に従う場合のみ7語として完全一致する。
- [f78r.7](https://collections.library.yale.edu/iiif/2/1006214/300,683,1524,124/full/0/default.jpg) は上記匿名切片の元。
- [f78r.30](https://collections.library.yale.edu/iiif/2/1006214/750,2188,1169,129/full/0/default.jpg) の下側、原画x1382付近で丸と細い斜めの輪の2反復、8形、小輪と脚、最後の斜め輪。著者p.10赤枠と同じ位置。
- [f58r.1](https://collections.library.yale.edu/iiif/2/1006188/680,268,1530,202/full/0/default.jpg) で冒頭の高い柱、末尾の上輪と下がる画を含む。IT/VT で dal.m、ZLで dal,m。末字をmと置いて出力を c(ts) にしても、直前の l に対応する z が残るため、単に空白をつなぐだけでは論文の koc(ts) にならない。第3群は左輪の有無で p/f の読みが変わり、ZL側が論文と合う。この行の著者の全読みが節約的に再現できたとはしない。
- [f58r.18](https://collections.library.yale.edu/iiif/2/1006188/540,1370,1715,178/full/0/default.jpg) 中段、[4語目拡大](https://collections.library.yale.edu/iiif/2/1006188/1083,1410,417,100/full/0/default.jpg)。chol と aiin の間には隣の odaiin の手前ほどの大きな空白はない。3版ともここを単一語とするが、著者の分割であっても記号を1つも増減する必要はない。「1行一致」は空白を無視したときのみに限る。

画像原本は Yale University, Beinecke Rare Book and Manuscript Library, MS 408。図版を再配布しない。位置の手掛かり：[Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html)、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)、元の位置データ Voynichese Project (nablator, christopear, Shlomo1, EMZS, powder9; Apache 2.0)。座標を広げ、文字周辺を抜き出し、並べ替え、目印を加えた。掲載図の機械的な再切り出しに元の地図ファイルは不要。
