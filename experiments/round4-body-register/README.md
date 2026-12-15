# 体に書いた名前と、体のそばにある文字を区別する

**人物のそばにある字を、すぐにその人の身体部位や星座の名前とは読めない。** 比較に使った人体星座図では、一人の違う部位に複数の名や図記号が対応する。ヴォイニッチ手稿の第13帖では、この特徴を一人の中に二つ確認できる図がなく、別の人物に同じ文字の対応が移るかを検査する入口に立てなかった。内容が医学ではない、あるいは身体を意味する文字がない、という結論ではない。

## 何を照合できるはずか

[Cambridge, Gonville and Caius 451a/750](https://medieval.lib.cam.ac.uk/catalogue/Gonville%20and%20Caius/MS-GONVILLE-AND-CAIUS-00451-A-00750)（イングランド、14世紀後半または15世紀前半）の [f.14v](https://images.lib.cam.ac.uk/iiif/MS-GONVILLE-AND-CAIUS-00451-A-00750-000-00034.jp2/full/1300,/0/default.jpg) で、頭の Aries、左右の脚をまたぐ Capricornus・Aquarius・Pisces を読む。これらは**部位のラテン語名ではなく、部位に割り当てられた黄道十二宮の名**。写本には他の言語の文章も入っている。ここから「体のどこに名または絵が置かれるか」を先に限定し、他の既知例を調べた。

|図|何があるか|頭頂0～足底1で、牡羊・山羊・水瓶・魚の位置|
|---|---|---|
|基準の f.14v|体内に文字|.026、.658、.852、.954|
|[Trinity O.1.57](https://medieval.lib.cam.ac.uk/catalogue/Trinity/MS-TRINITY-COLLEGE-O-00001-00057) [f.2:10v](https://images.lib.cam.ac.uk/iiif/MS-TRINITY-COLLEGE-O-00001-00057-000-00036.jp2/full/1300,/0/default.jpg)、イングランド、15世紀前半、1454年より前|体に重ねた絵と周囲のラテン文|.004、.700、.855、.973|
|[Trinity O.1.77](https://medieval.lib.cam.ac.uk/catalogue/Trinity/MS-TRINITY-COLLEGE-O-00001-00077) [f.95v](https://images.lib.cam.ac.uk/iiif/MS-TRINITY-COLLEGE-O-00001-00077-000-00200.jp2/full/1300,/0/default.jpg)、1450–65年頃、ロンドンの可能性|体の中と上の赤い文字|対象外、.670、.789、.908。Aries は頭の上。意味を知っていても無結線の体外文字は除外|
|[Wellcome M0017629](https://wellcomecollection.org/works/nffthyf7) [図](https://iiif.wellcomecollection.org/image/M0017629/full/760%2C/0/default.jpg)、アウクスブルク、1483年頃刊行の暦の挿図|局所の文字銘なし。枠内の絵から体に線が引かれる|.057、.682、.779、.923|

判読した4件あるいは3件を同じ図中の位置で総入れ替えすると、固定した帯域にすべて残る並びは各1/24または1/6。**これを統計的な発見とは扱わない。** 知名度の高い既知例を選び、同じ図像系統が共有する順序を確かめた教材である。写真上の座標は手採寸で有効数字3桁の精度はない。特に .004 は頭の上端から数画素、.908 は帯域境界から数画素で、読み方次第で外れる。

## ヴォイニッチでは何が違うか

[Yale MS 408](https://collections.library.yale.edu/catalog/2002046) の f75r–79v と f80r–84v の全20面を写真上で目視し、近接する字がある7面では一部を拡大再確認した。例えば [f75v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006209) は上段10人の上に二段の字があるが、別々の身体部位を指す線は見分けられない。[f77v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006213) の中央の人物は左右の手が管につながるが、文字と部位を結ぶ二つの指示線ではない。[f84r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006226) はアーチの下に字と人物が並び、区画と人のどちらが指示対象かも未確定。小さく欠けた線・重なり・にじみを含む全身の微細な筆跡の不存在は検査していない。各面の所見は screen.json。既に他の目的でこの折丁に目を通しており、独立の盲検ではない。

**得られた制約**：同じ名を体内に分割して書くタイプに限れば、転写の連続単語だけでなく、左右を対として組み直す物理的な根拠が必要になる。根拠のない任意の結合で「読めた」ことにはできない。絵のみの例も実在するので、局所名がないこと自体は、その主題の不在を意味しない。比較図の制作年代・場所から MS 408 の制作地・言語も決められない。

## 再現

- このフォルダで Python 3.10+ の `python3 -B audit.py` は手採寸データ sites.json から座標と全置換、固定条件のハッシュ、20面と資料IDを再計算する。文字判読・図の同定・入口の合否は自動認識ではない。
- 任意で Pillow と curl により `ZM_CACHE=/tmp/ms408-body-review python3 -B inspect_sources.py --fetch`。controls.json / yale.json の原画像URLから再取得して同じ SHA-256 の画像を検査し、比較用縮小・拡大画像を指定先に保存する。配信側の再圧縮でも一致しないことがある。手稿写真は同梱しない。before.md は今回の転写比較と検査前に固定した条件で、過去の閲覧歴を消すものではない。
