# 四隅の顔は「十二の風」の名前を割り当てる手掛かりになるか

**左上の3つから残りも3つずつと予測すると、3群とも外れた。** [Yale MS 408 f67v2（左側）](https://collections.library.yale.edu/catalog/2002046?child_oid=1006195) は、左上から時計回りに **3・4・4・4**。左下の緑に重なる2顔を保留しても13。12に合わせるため、各群のうち一つを後から除くことはしなかった。

|Yaleの拡大図|顔の概数|図中で確認できるつなぎ方|
|---|---:|---|
|[左上](https://collections.library.yale.edu/iiif/2/1006195/190,100,595,569/full/0/default.jpg)|3|三角。下側は逆向き|
|[右上](https://collections.library.yale.edu/iiif/2/1006195/2025,80,515,552/full/0/default.jpg)|4|交差する線。右上に向かう線は薄い|
|[右下](https://collections.library.yale.edu/iiif/2/1006195/1900,2285,597,695/full/0/default.jpg)|4|一列が折れ曲がる|
|[左下](https://collections.library.yale.edu/iiif/2/1006195/80,2080,595,784/full/0/default.jpg)|4（最も薄い2顔は別計算）|四角い配置で下と左右がつながる。背景の色面は3分割|

## 比較した別々の描き方

**1. 主要な1人が2つの頭を持つ『Nemroth』式。** ヴェネツィア所蔵 Marciana lat. VIII.22 の [f.2vの複製（Obrist 1994、印刷頁69）](https://ethnologie.unistra.fr/websites/ethnologie/Documents/ASH/ASCH10.pdf#page=75) には、中央の円を踏む4人と、それぞれが両手に持つ2つの頭がある。前の図では4人が逆に頭を内側に向ける。この順序から、別の写本 [Vatican Pal.lat.1417 f.1v](https://digi.vatlib.it/view/MSS_Pal.lat.1417/0004) の内向き4人に続く [f.2r 上図](https://digi.vatlib.it/view/MSS_Pal.lat.1417/0005) を先に指定。下の人物に、中央へ向かう脚、両腕を曲げて左右の頭を持つ描き方を再確認した。他の部分は色が薄く、全12個を独立に確認したとはしない。この型なら一人ごとの名札は必要ない。一方、MS 408 の四隅ではこのような主役の全身や両腕も確認できなかった。

**2. 輪上の一つずつに名称を置く式。** [Walters W.73](https://www.thedigitalwalters.org/Data/WaltersManuscripts/html/W73/description.html)（12世紀後半イングランド）の [f.1v](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000004_sap.jpg) は口から中心に緑の息が出る12の横顔と名。[f.2r](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000005_sap.jpg) は顔がなくても12の銘と説明の区画が一致。目録に従うと主風の名は左から時計回りに三つおきに Septentrio、Subsolanus、Auster、Zephirus。ところが同じ本の [f.2v 上図](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000006_sap.jpg) にも外周に12の名があり、こちらは黄道十二宮。**12の銘だけでも風の決め手にはならない。**

MS 408 の四隅には顔ごとに一つの銘の列も、口から中心へ対応する12本の線も確認できない。転写 ZL3b-n は各隅1箇所ずつ、IT2a-n は右上と右下各1箇所。左の二つを鮮明に読めたとはしない。中央の方形のそばの2箇所と8本の放射文を、数を合わせるために異なる位置から足し合わせない。V の風名の順や意味を試す根拠は得られない。

## 限界と追試

[先行する記述](https://www.voynich.nu/q09/index.html) に各隅3–4顔という幅があり、今回は配置の一次写真照合。初見のブラインド発見ではない。転写の対象箇所は f67v2.1, .2, .21, .22（中央 .19, .20 は別）。「この2つの絵と同じ対応表にできない」と「主題が風ではない」は違う。[Guidetti 2017](https://edizionicafoscari.unive.it/en/edizioni/libri/978-88-7543-440-3/texts-and-illustrations-in-venice-biblioteca-nazio/) はヴェネツィア本を12世紀末頃のアングロ＝ノルマン圏の作かとする。現在の所蔵地や、より古いラテン語諸本の主題から MS 408 の土地・言語は決められない。

1. Python 3.10+ で `python3 -B audit.py`。before.md と first.md の固定ハッシュおよび observations.json の人手採録から検算。顔の矩形は原画像の左上原点、各顔の中心は矩形内の概測座標。
2. 任意で `export WIND_CACHE=/tmp/ms408-wind-review` の後、`python3 -B audit.py --fetch` で curl により公開資料のみ取得、SHA-256 と転写箇所を検査。再検査は `--raw`。配信時の再圧縮等で同じ画像でもハッシュが変わり得る。
3. 同じ環境で `python3 -B crops.py`（Pillow）は目視用の所定範囲、`python3 -B residual.py`（さらに NumPy、SciPy）は薄い赤の濃淡検査用の数値図を一時先に出す。原画像が判別できない箇所は補助図だけで採らない。Venice 複製は同ディレクトリの unistra.pdf ファイルのPDF頁73・75。図の判定は人手であり、画像自動認識の精度評価ではない。公開資料の画像は本フォルダに同梱しない。
