# 欠葉12・74の切り残し：折れと隣の図を分ける

**結論。d2kxが「欠葉f12の切り残しに残った絵の色」とした緑・赤褐色は、向かいの現存葉f11vの絵がf13r写真の左端に写り込んだもの。** f12の切り残しの存在は別の書誌記録と整合するものの、指定箇所の色を根拠に元の絵や文字を復元することはできない。f74側では、二方向から三つの特徴が一致する長い細片と、その隣の切れ目候補を観察できた。何枚の断片か、どの時点で切れたか、どんな内容が残るかまでは決まらない。

## f12：色は見えたが、載っている面が違う
- [d2kxの公開した主張と参照図](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/WAVE54_MASTER_COMPENDIUM.md#1-executive-summary-of-wave-54-attacks-225228) (Attack 225) に従い、最初に [Yale f13r](https://collections.library.yale.edu/catalog/1006098) 原画 x=0–78, y=894–1414 を固定。濃い色は主たる折れ線の**左側**。折れの右にある、切り残しもあり得る淡い細帯は別領域。匿名白黒で先にこの位置関係を確認した。右への二つ目の境界が独立した紙端か丸み・陰かは写真から決めない。
- [著者がリンクした画像そのもの](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/pages/f13r_quire2_inner_bifolium_recto_enh.png) (1397×2000) を取得。新しい撮影ではなく、Yale写真のほぼ等方0.537倍リサイズに色とコントラストを強めた配置と整合する。指定域11,760画素で、素直なサイズ合わせ後にR−Gの相関0.981653（輝度0.974894）。欠葉の色とされた輪郭はこの図でも折れ線の左。
- [Yale f11v写真](https://collections.library.yale.edu/catalog/1006097) 左側の草木画は、上の赤褐色の丸い縁、大きな緑の輪郭、次の赤褐色と下の緑への不整な境を同じ順で含む。その先はf11vの本紙上の一枚の図に続く。f13rの2つの遷移で位置を合わせ、**合わせ方を決めるのに使わなかった下の遷移**でも一致した (R−Gを平滑化した画素相関、0.992455 → 0.991733)。こちらが与えた負対照4面は訓練最高0.834、下部は −0.101〜0.111。標的が別面で同じ生物を指す予測ではなく、**同じ現物の絵が同じ開きから二度写った**ことを確かめる検査。画素を独立票とみなさない。
- 色の数値補助：通常の緑判定に該当し、6px以上つながる画素は公開指定域で10,096/41,159。一方、境界を確実に避けた淡い帯の中心は0/35,949、境界に近づけた広い感度域でも0/45,848。画像左からでなく、本紙の始まり近くから3%とした別の解釈も0/35,551（±12px同様）。代表緑の11px四方中央値 (126,138,106) と、対応するf11v (134,145,113)、代表赤褐色 (126,84,58) と (134,89,60)。淡帯の2つの黒点も同じ順に近い位置で見え、図の輪郭とは混ざらない。色の画像上の帰属を示し、顔料の化学や全端の顔料の不在を証明しない。

## f74：部材を目で追えるが、枚数や履歴を数えない
- [Yale f73v](https://collections.library.yale.edu/catalog/1006207) と [f75r](https://collections.library.yale.edu/catalog/1006208) の同じ開き。細い淡色帯は上のぎざぎざの突起、中程の折れ、下の大小二つの返りが両写真で対応する。細帯の形が再現するので単なる暗い線や一瞬の影とは区別できる。f75rのほぼx140–175, y125–385には太い帯・隙間の右側に細い線も見えるが、 切断・表面の折れ・暗い境を断面/斜光なしに分け切れない。
- 匿名観察者は約y3–97%で両側の輪郭を検出し、二辺を「二枚分の切断端」とは数えなかった。現在の開きに構造が残るという結論に限定する。Yale書誌はQ12の欠失・共役葉の切り残しを、Zandbergenはf73だけが残るQ12とf75側での切れ目を記述。どの明線がどの部材かの現物判定や、物理的に何枚を切ったかは別。
- 次の正常開き f13v/f14r、f75v/f76r でも暗い折れや写り込む文字・図は出る。3枚の二つ折り葉（計6葉）が欠けたQ8 f58v/f65rでは、隣葉の図の端や傷が写るが、ここではf74のように長く遊離した同じ細片を記録しなかった。既知のf68rの保護細片は独立した明るい両縁を持つ。したがって「帯に見える→欠葉」「濃い線→切り取った」という一段の判断はできない。

## 履歴・解読の限界
- [Yaleの書誌](https://pre1600ms.beinecke.library.yale.edu/docs/pre1600.ms408.htm) と [Zandbergen Q2](https://voynich.nu/q02/index.html#f12)、[Q12](https://voynich.nu/q12/index.html#f74) は欠葉と残りを説明する。 [NSA公開文書 Doc ID 6588667](https://www.nsa.gov/portals/75/documents/news-features/declassified-documents/voynich/the-voynich-manuscript.pdf)（PDF 23、146頁）の後世の整理カードは、両葉とも1912年の取得時には既に無く、隣現存葉に切除痕を見よと記す。付随する24、147頁は黒白複写。1912年に直接撮られた写真を特定したわけではなく、カードの記述から正確な切除日・動機・葉の図柄は言えない。
- Jason Davies版の公開タイルはf74側のいくつかの特徴を表示するが、今回取得したf13rタイルには指定域全体がない。現行配信タイルの撮影年・別露光性を検証できず、独立した古い色証拠や別票には数えない。Zandbergenの480px縮小版には同じ原寸寸法と2014年の処理EXIFがある。変形・トリミングが残るため単純なリサイズの一致を主張せず、新しい独立撮影扱いもしない。
- 欠葉上の読める文字0件、語列試行0件、翻訳0件。反証したのは固定された場所の**色の載る面**についてであり、f12にも元々絵があった可能性、別の微小残存、f74の内容、その他の著者の主張は未判定。

## 再現
- 画像ファイルの代わりに公開URL・版・SHA256を収録。取得先と座標は `sources.tsv` と `landmarks.tsv`。途中の目視と先行設定は `PLAN.md`, `GEOM.md`, `MATCH-PLAN.md`, `independent-observations.md`。
- 画像を `/tmp/r79-inputs` に `sources.tsv` のローカル名で取得。Python 3、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0。パックのディレクトリで:
  ```sh
  sha256sum -c SHA256SUMS
  OPENBLAS_NUM_THREADS=1 python measure.py /tmp/r79-inputs > /tmp/r79-measure.tsv
  diff -u measure.tsv /tmp/r79-measure.tsv
  python supplement.py /tmp/r79-inputs > /tmp/r79-supplement.tsv
  diff -u supplement.tsv /tmp/r79-supplement.tsv
  python author-check.py /tmp/r79-inputs > /tmp/r79-author-check.tsv
  diff -u author-check.tsv /tmp/r79-author-check.tsv
  python strip.py /tmp/r79-inputs /tmp/r79-plates
  ```
  `supplement.py` は縮小写真がなければ対応する行を飛ばす。ASCII/TXTのみを凍結し、公開図の複製は付けない。照合の相関はこの組の診断値であり、p値や「11面独立」の結論に使わない。
