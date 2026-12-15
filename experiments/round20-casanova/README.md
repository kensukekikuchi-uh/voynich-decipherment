# ラテン語の読解表を伏せても、次の札を読めるか

**写本のどの字群を扱ったかはかなり確かめられる。しかし、例に出ていない字群から同じラテン語を選ぶ方法は得られない。** Antoine Casanova の [2018年の論考](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf) は空白のない所にも複数の略語があると考え、語形や文脈を読み手が選ぶ余地を認めている。著者の断定していない単純な換字を仮定せず、論考内で実際に示した組を先に固定した。後で語彙を加えなければどこまで読めるかを測る検査で、ラテン語説一般の否定ではない。

## 写本にあるもの

- [f66rの冒頭](https://collections.library.yale.edu/iiif/2/1006192/full/full/0/default.jpg) と [表2、印刷95頁](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf#page=7)。最初の1行と題されているが、表の最後の段は実際の第2行の冒頭2群まで含む。左端の縦列は別。論文の23区画を文字順に11群に戻すと、[Reeds集成のFSG転写](https://voynich.nu/hist/reeds/FSG.txt)で10/11、ZL3b-n の基本EVAで8/11が一致する。FSGの1行目の先行する2群と2行目の先行1群を本文から外した位置を比較。文字体系を合わせたのであって、著者がどの入力に依拠したかは推定しない。
- [f80rの頭上の字群](https://collections.library.yale.edu/iiif/2/1006218/full/full/0/default.jpg) と [表3、印刷96頁](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf#page=8)。論文の絵は人物のせりふのように読めるが、写本にはこの吹き出しと訳文はない。独立に読影したAI 2者は10箇所を数え、各札内にもう1つ明瞭な語間があるという合意は0/10。公開例の20区画を2つずつ結合するとZLで9/10が一致。第1札は頁の上端・綴じ目近くで淡く、ZLと論文の相違だけでどちらを正しいとはしない。
- [f66r下部、人物の上の原字列](https://collections.library.yale.edu/iiif/2/1006192/203,3103,757,136/full/0/default.jpg) と [表4、印刷98頁](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf#page=10)。2者の確信のある空白は2つ。ZLでも `otcheo,daiin.chty.ykees,cheg` のうち2つは曖昧な空白（コンマ）。5群と見ても論文と最初の3群が合うにとどまる。4群目には論文独自のラテン t、5群目の末尾は上書きで y とする著者の解釈が必要。最後を印刷表現に合わせて置換しない。

## 表から表へ、どれだけ同じ読みを持ち越せたか

あらかじめ印刷表の内部区切りを教え、同じ符号群全体が前の表で同じラテン語綴りに割り当て済みかを数えた（大小文字・長短記号は不問）。次に内部区切りを隠し、前表の符号群の辞書だけで左から右へ全体を覆う分割を列挙した。演算対象は公表された符号列。写本の読みに差がある箇所も著者に有利な形で試している。

|使える用例→読みたい表|既出のラテン綴り|全部を用例だけで分割可能|表と同じ分割に一意に到達|
|---|---:|---:|---:|
|表2の冒頭例→表3の頭上の札|8/20|0/10|0/10|
|表1の例→表3|17/20|8/10|7/10|
|表1＋2→表3|17/20|8/10|7/10|
|表1＋2＋3→表4の人物上|4/8|3/5|2/5|

表1は字母の説明とともに後の例を多数載せるため、7/10を未知の札での正解率とは呼べない。表3の8番目では、表1の2例をさらに分けて使うと同じ文字列の全体が埋まるが、表3のセル区分とは異なる。表4の1区画は括弧で補った末字も含めれば既出となり、4/8は5/8に増える。冒頭と同じ `8AM`（EVA daiin）も、同じ綴りのまま、著者の文法解釈は分詞から対格名詞へ変わる。同綴りの再出は文法・訳の再現を意味しない。表4末群は `TCG` の1区画でも `T|CG` の2区画でも用例がある。

[著者が区切りの目印とした6種の字](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf#page=5) に接するのは表2の追加境界の9/12、表3の8/10。逆に札内の全39位置のうちこの目印に接するのは18位置ある。どこで分けるか、両側のどちらで切るかが目印だけで分かるわけではない。

## 原資料で二つの異なる問題を見分ける

1. **別版か組版か。** [著者の原辞書（印刷102頁）](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf#page=14) は、左下の地名由来の形を `C8AE2` と記し、[f66r第1行最終群](https://collections.library.yale.edu/iiif/2/1006192/1941,262,267,147/full/0/default.jpg) の ZL・IT・VT と合う。表2は `CAE2` で8型がない。逆に [f80r第2札](https://collections.library.yale.edu/iiif/2/1006218/283,78,163,98/full/0/default.jpg) の後半は表3の `T8G` が同3転写と合い、原辞書の右下は `TG`。1字の扱いが違う原因は明らかでない。この2箇所は検査後の資料照合。元の表を都合よく修正した正答率は作らない。
2. **実在する略号の多義性。** [論考の印刷97頁](https://www.arcsi.fr/doc/BulletinARCSI2018_Le_manuscrit_de_Voynich.pdf#page=9) が別字 t を想定する所について、[Cappelli『ラテン語・イタリア語略号辞典』第6版1999年刷、印刷66頁左下](https://warwick.ac.uk/fac/arts/ren/languages/manuscripttoprint/latin/manuali_hoepli_adriano_cappelli-lexicon_abbreviaturarum._dizionario_di_abbreviature_latine_ed_italiane-ulrico_hoepli_1999.pdf#page=141)には13世紀の点を伴う c.t. に *certum tempus* と *celsitudo tua* の2通りが載る。論考の参考文献にある2011年第7版とは別。歴史的にあり得る展開というところまでは確認したが、問題の札で点付きの字形が一意に見えたり、訳が決まったりするとはいえない。前作2017年で f116v に同じ解釈を与えたという論考内の参照については、その前作本文まで確認できていない。別体系のラテン様文字は並行訳とは確認できず、翻訳の正解として使わなかった。

## 追試

`PLAN.md` と `key.json` が固定した範囲・文字群。用例は表1「Usage」欄の記載で、字母自体の発音候補を単独の語に増やしていない。第3表が1セルに2語をまとめる場合も、主指標は連続した符号群の区画を数える。符号の対応には [Landiniの対照表6頁](https://www.voynich.nu/hist/gabriel/eva2_reference.pdf#page=6) を使用。T・c・d は見た目の字形水準での比較のみ ch に集めた。後から読んだ `T4.json` は第4表の手作業の転記と先行例との綴り・文法比較。出力は results.json に各候補分割、contrasts.json に事後照合。READERS.md に先入観と異読を含む独立評定を残す。文字対応や語の一致は元資料を人が照合する工程を含む。自動翻訳の検証や新しい意味の発見ではない。

Python 3.10以降。隣に round16-sherwood をそのまま残し、ここで実行。標準では公開転写が必要。元PDF・イェール大学の原写真・辞書も再取得して照合するなら2行目に `--references` を付ける。入力ハッシュが変わると停止する。
```sh
export VOY_MARG_DATA="$PWD/inputs"
python3 -B run.py --fetch
python3 -B contrast.py --fetch
sha256sum -c conditions.lock audit.lock SHA256SUMS
```
