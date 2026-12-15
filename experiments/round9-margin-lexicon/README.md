# 一語だけの余白にも対訳はあるのか：別の言語を隠して確かめる

**Cambridge Jesus College Q.D.1 では、余白の1件と本文の3件すべてに、名称と対応語を結ぶ印がある。** 片側しか見ない読者の英語予測は、辞書も確かめた語義なら4件中2件、写本の綴りとは0件一致した。既知の言語でも、訳語が分かることと原綴りの復元は違う。

## 見たもの、隠したもの

15世紀の英語・ラテン語などの医療関係の合冊写本。[Cambridgeの記述](https://medieval.lib.cam.ac.uk/catalogue/Jesus/MS-JESUS-COLLEGE-Q-D-00001)で単独の植物名の欄外注と、複数の草名の訳を含む本文を先に選んだ。画像を見て、写本の一方の語だけを切り出し、対訳欄、葉・行番号と指示の印を除いた。別の読者にもう片方を見せた。切り分け担当は全文を知り得るため予測者にしなかった。独立したAIセッションを用いた。新発見の資料でも古文書学者の目視校訂でもない。

1. [f159r、画像319](https://cudl.lib.cam.ac.uk/view/MS-JESUS-COLLEGE-Q-D-00001/319) の[下余白](https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00319.jp2/840,7100,1460,660/full/0/default.jpg)。二語の間に、小さい1字の両側に点がある **.i.** が見える。校訂は *id est*（すなわち）。1件だけの書き込み。
2. [f139r、画像279](https://cudl.lib.cam.ac.uk/view/MS-JESUS-COLLEGE-Q-D-00001/279) の[赤字直前](https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00279.jp2/640,2850,3560,704/2000,/0/default.jpg) の下2行。地の文字と上付きの付いた同形が3回。校訂は *anglice*（英語では）。2組目は次の行の頭にその印がくるため、1行1項ではない。これを別の指示に取り替えない。

[図書館のTEI校訂](https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/MS-JESUS-COLLEGE-Q-D-00001/)を手がかりに、独立回答を固定した後に該当部分の綴り・語順を照合した。撮影面の割り出し・項目の探索にはこのXMLの別部分を先に使っている。左だけ見た予測者には現代英語の候補1つを頼んだので、原綴り自体を当てるよう教えた実験ではない。判読できない語も母数に残す。全回答は READERS.md。

|資料・順|左の校訂|左だけで予測した英語|右の校訂|評価|
|---|---|---|---|---|
|159r 1|Anetum|dill|dylle|語義のみ|
|139r 1|amaruste|？|maythe|不明。右読者の mynthe? からミントとはしない|
|139r 2|endyiue agrestis|wild endive|sawthistill|左の直訳でも対応語を言えなかった。別名補完なし|
|139r 3|acedule|sorrel|sorrell|語義のみ。末尾の l の数が違う|

- ディル：[Promptorium parvulorum、刊本 p.121](https://upload.wikimedia.org/wikipedia/commons/7/7c/Promptorium_parvulorum_sive_clericorum%2C_lexicon_Anglo-Latinum_princeps_%28IA_b29331067_0001%29.pdf#page=139) にも Dylle と Anetum の対応がある。[近代の歴史辞書の dill 項目](https://historicdictionary.com/word/dill)でも確認。スイバ類：[歴史辞書の sorrel 項](https://wehd.com/86/Sorrel_sb1.html)には異綴り sorrell と Acedula の用例がある。[ウェールズの中世医書の校訂](https://www.ncbi.nlm.nih.gov/books/NBK558255/?report=printable)にも類例があり、複数種を指し得る。判定は英語の一般名で、図の植物種の同定ではない。
- 大小・長い s・i/j・u/v・空白だけを共通にしても英語原綴り一致0/4。逆方向もRの予測は校訂ラテン語4件のどれも厳密に復元できない。ハッシュ化した位置と4件の並びを固定し、語義を確かめた2件だけを得点対象、他2件は失敗のままで右側4件を入れ替えると、2件そろうのは全24並びの2通り。循環ずらし3通りは0件。小標本で、一方向だけの参考比較。写本に一般化する有意差や翻訳精度ではない。

## MS408に移せる範囲

Q.D.1 には、片側を隠しても読める言語、繰り返す合図か周知の略記、図書館校訂、別の資料で確かめられる対応がある。第7巡のMS408 f17r／f116vではこの組み合わせを確かめられない。**余白に違う文字が続くことだけでは対訳と決めない。** ここで当たった植物名をMS408に当てはめない。

## 再確認

同じフォルダで Python 3.12 と Pillow 13.0.0 を使用。
```sh
sha256sum -c SHA256SUMS
python3 -B crop.py --fetch --reader
python3 -B score.py
sha256sum -c SHA256SUMS
```
初回は Cambridge University Library の画像・目録を inputs/ に取得し、8断片を mje-reader/ に書き出す。画像を配布物に含めず、URLとハッシュ・座標を registered.json に残した。文字起こし・現代名辞書の判断は人手に相当する作業で、コードは原データの同一性、公式校訂、表記と入れ替えを検査する。目録やJPEGが更新されたら元入力の版を別途確認する。
