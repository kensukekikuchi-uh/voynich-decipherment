# 54｜3つの星名は計算で再現できる。数字から星名を選び直せるか

**著者が示した3つの和はすべて合った。** ただし、下記の外部星名表では同じ数を作る候補が順に5、3、2個ある。どれを読むかはこの規則だけでは決まらない。星名をもつ値に入ること自体と、星を特定して文を読めることは区別する。

## 原例と別標本

[END §3・§7](https://end.rito.one/solved/text.html) は、現代転写の各字の値を足し257で割った余りを使うと明記。A=1…Z=26で§3の頻出語例と§7の3星を復元できる。§7の論点はf68r1の29札中17札が星名と同じ値になるというもの。星図の縮尺・綴りの一意性や厳密な同定を著者の主張として追加しない。調べた公開範囲（sources.json）では星の母集団と17札それぞれの読みに必要な全資料を特定できなかった。以下は**同じ例を別の公開星名表に対して調べた結果**で、17を別の件数に訂正するものではない。

- [ZL 3b f68r1](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/ZL3b-n.txt#L3070-L3098) の3つの例は独立した1語として各1回。3例だけでなく、同じ葉の他の図でも所定の Ls を全件集計。f68r3だけは4版とも Ls は11、他に1件は .12 の La。著者の掲げる12に合わせて後から含めない。追試プログラムの当初の件数確認は12前提で停止し、11に訂正した。抽出規則に変更なし。行番号は図中の物理座標を表さない。IT/VT/RFは別転写であり4つの独立写本ではない。
- [IAU-CSN 星名表](https://www.pas.rochester.edu/~emamajek/WGSN/IAU-CSN.txt) 2022-04-04版のASCII表記を固定（451件、うちVバンド422件）。[緯度50.0875°N](https://end.rito.one/solved/evidence.html) でJ2000赤緯 > −39.9125°、V≤6を満たす301件が主。幾何学的に地平線より上になり得るというだけで、大気・地形・日中・15世紀の見え方・当時の綴りを再現したものではない。感度として V≤3 の117件。選び方、母集団、乱数種、三角形の基準は [PLAN.md](PLAN.md) で固定。公式名の英字の和を計算し、名称の言い換えや他の星表・別の等級閾値は後から足さない。

|札|ZL|値|V≤6の全候補|V≤3|
|---|---|---:|---|---|
|.16|okear|50|Algenib、**Capella**、Elgafar、Homam、Zibal|Algenib、Capella|
|.18|ytchody|100|**Pollux**、Rasalgethi、Veritate|Pollux|
|.24|otykchs|101|**Betelgeuse**、Piautos|Betelgeuse|

.16は[IT](https://www.voynich.nu/data/IT2a-n.txt)と[VT](https://www.voynich.nu/data/VT0e-n.txt)では `okeor`=64（候補6名）。[RF](https://www.voynich.nu/data/RF1b-e.txt)はそこが拡張字で欠測。別読者2名も[問題の低い丸](https://collections.library.yale.edu/iiif/2/1006196/1101,1397,165,114/full/0/default.jpg)を閉輪寄りとし a は保留。50自体は別図f68r2.11 `shdar` でも作れる。100/101の2札は4転写一致。ただし101の末尾は写真だけでは迷った。写真との比較、当初 .18 を別の札 .29 と取り違えた経緯と修正を [READERS.md](READERS.md) に残した。

## どれだけ星名に当たりやすいか

V≤6では301名が106通りの余りしか持たない。ZLで計算できた全28札（拡張字を含む.30は欠測）は21種類の値。**27/28** がいずれかの星名に合い、候補1つは **2/28**（.9、.15）。f68r2は22/23、f68r3は11/11。主図でIT/VT 27/29、RF 24/24。[より明るい星に限る](cross.json)と主図で21/28、うち一意9札。しかし .10 `otcheody` と .35 `otochedy` は順序だけが違うため、どの加算表でも同じ値になる。V≤3 ではどちらも95の候補は Sirius だけ、V≤6では両方とも La Superba、Rotanev、Sirius。これは候補数を減らしても図中で別々の星を一対一に区別できるとは限らないという例。

IAU星名表側の値、ZLの文字列は固定し、EVA側だけで26文字への値1–26を無作為に入れ替え、全28札に共通の置換を各回適用した。異なる文字列ごとにくじを引き直す検査ではない。99,999回の片側上裾（同点含む、分子分母に+1）：

|条件|既定の候補あり / 置換平均 / p|候補1つ / 置換平均 / p|
|---|---|---|
|V≤6|27 / 23.81 / .16971|2 / 4.39 / .89579|
|V≤3|21 / 17.64 / .21514|9 / 8.63 / .51202|

3つの著者例は既知で、そこだけの偶然率を計算したものではない。具体的に、著者3例に入らないが同じ図で使われる **f と l** の値だけを入れ替えると、3例は保たれ、他の9札が別の値になる。V≤6で28/28が合う。これは全入れ替え結果からの例示で、別の復号鍵という主張ではない。未使用の字母二つを交換して他の札の値が変わる60例は results.json の swaps。

## 時代と配置の追加確認

[1400年の年基準がある星表 f57vb](https://digi.vatlib.it/iiifimage/MSS_Pal.lat.1368.pt.1/Pal.lat.1368.pt.1_0101_fa_0057v.jp2/full/full/0/default.jpg)の Alhaioth（省略箇所あり、同定は [R53](../round53-parker/README.md) 参照）=74。[Oxford 35146・1500年頃](https://www.mhs.ox.ac.uk/astrolabe/catalogue/reteReport/Astrolabe_ID=246.html)の ALHAIOT=66、[45975・1595年](https://www.mhs.ox.ac.uk/astrolabe/catalogue/reteReport/Astrolabe_ID=121.html)の HIRCVS=79。いずれも現在の Capella=50 と一致しない。後者の HV, D, ORIO=91 も Betelgeuse=101 とは異なる。これ以外の綴り・言語や時代全体を否定しない。

[図左](https://collections.library.yale.edu/iiif/2/1006196/0,380,2680,2820/full/0/default.jpg) では別の2名が各札の左の星を直近唯一としたが、内書き・指示線はなし。**もしここが同じ縮尺の局所星図なら**、3つの星の角距離の比も近いと仮定してみた。最長辺を1とし、Capella–Pollux / Capella–Betelgeuse / Pollux–Betelgeuse は J2000で0.867 / 1 / 0.841。図では2名とも 1 / 0.960付近 / 0.233–0.236 となり、特に最後の対が大きく外れる（許容差0.10）。配置による別の星名予測には進まない。同縮尺仮説を別に置いたのであり、別投影・非写実図の可能性を否定しない。

## 再計算

Python 3.12、標準ライブラリとcurl。外部資料は同梱せず。数値再計算だけなら先に `--numeric --get` で5ファイルのみ取得。全資料も検証するには `--numeric` を外す。取得・手動配置先は空の作業用ディレクトリとして以下のように指定。改版によるSHA違いは無条件で受理しない。資料が既にあれば `--get` を省く。

```
sha256sum -c SHA256SUMS
export VOY_MARG_DATA="$(mktemp -d)"
python3 -B audit.py --numeric --get | cmp - results.json
python3 -B fixedwidth.py | cmp - cross.json
```

results.json の by_locus は各版の位置ごとに、原資料行番号、余り、分ち数、V≤6候補数、V≤3候補数の順。nullは候補あり・候補1つの順。fixedwidth.py は星表の固定桁と当該28札の行番号から別実装で確認する。
