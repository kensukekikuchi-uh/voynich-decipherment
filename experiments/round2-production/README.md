# 絵・折丁・筆跡から本文の読み順を検査する

**いちばん重要な区別は「同じ紙に属する」と「次に読む」の違い。** 水路がつながる f78v と f81r は、端の40語でも紙面全体でも似る。ただし末尾同士でも似る。紙を復元する手掛かりにはなるが、文章の順序は決められない。訂正の候補は原画像に位置を戻せるが、訂正前と後の対応はまだ読めない。

## 1　絵の水路を基準に、読む方向を予測できるか

[Layfield & Davis (2026) 図1・表5](https://journals.openedition.org/digitalmedievalist/2331) に基づき、本文の類似度を見る前に [f78v の右端](https://collections.library.yale.edu/iiif/2/1006215/full/640,/0/default.jpg) と [f81r の左端](https://collections.library.yale.edu/iiif/2/1006220/full/640,/0/default.jpg) を水路の接続候補とした。両者は同じ一枚の紙葉を折った内側だが、今の綴じ順で f78v と向かい合うのは f79r。「元は中央だった」という説の正否は仮定しない。

第13帖の左5面（75v–79v）と右5面（84r–80r）を用意。通常本文 P0 のうち明瞭な小文字列だけを数え、転写者が空白や読みに迷った部分は語ごと捨てる。図をまたいで語を合成しない。各面177語以上（ZL）。別の帖にある多くの面に出る語を軽くした頻度ベクトルで比較した。得点は0–1のコサイン類似度、意味の一致確率ではない。

| 事前に決めた比較 | ZL3b | IT2a | RF1b |
|---|---:|---:|---:|
| f78v末尾40語→f81r冒頭40語、右候補5面中 | 1位 | 1位 | 1位 |
| 同じ比較、20語 | 4位 | 4位 | 5位 |
| 同じ比較、80語 | 1位 | 1位 | 1位 |
| 第13帖全5組を一括、40語、組合せ120通り中 | 3位 | 5位 | 6位 |

**事後の方向チェック。** f78v の末尾と f81r の**末尾**を比べても、両面全体を比べても、3種類の転写すべてで1位。全5組の「末尾→冒頭」から「冒頭→末尾・冒頭同士・末尾同士」の平均を差し引くと、40語で **8 / 10 / 26位** に下がる。全体だけでの順位も **5 / 5 / 3位** と高い。「同じ内容の挿絵・制作単位なら似た語が出る」という、順序と無関係な説明が残る。

たとえば ZL の40語窓で、f81r の類似度は 0.140、現在向かい合う f79r は 0.089。それでも、共通する異なり語数は順に **6語、8語**。f81r の方では、左で2回・右で6回出る `ol` が内積の49%を占める。単純な共通語数で現状より強いわけではない。3転写は同じ写本の異なる読みで、独立した3回の実験ではない。

## 2　物理的に同じ紙なら、珍しい語の継ぎ目も似るか

[表5の物理的な対応](https://ic.unicamp.br/~stolfi/EXPORT/papers/by-tag/papers/voynich/general/projects/voynich/docs/2026-layfield-davis-2331.pdf#page=11) を固定。第1–7、13、20帖で**帖・筆者区分・図版の部・左右の向きが同じ**別の組と比較した。複数筆者、欠葉、測定可能な境界が12未満の面、同条件の相手のない組は除外。筆者ラベルは ZL 記載から取り、語彙から付け直していない。

前語の末字と次語の頭字の組を一つの「継ぎ目」とした。ZL が明確に分けた同一行・図をまたがない2語で、画像上も推定字高の0.525倍以上の隙間がある場合に限る。各帖ごとに、**その帖以外**の対象マスクで1–50回の組だけ「珍しい」とした。初出の組は数えない。0.525は前の研究で決めた値で、全資料から独立ではない。珍しさは誤記を意味しない。

各面の「珍しい継ぎ目の割合」の絶対差を計算。比較列は同じ層内で別の相手に組み替えた平均。p は各層の右面を一対一に入れ替え、**元の組合せも含め**観測値以下となる割合。全体は19,999回＋元の配置、原写真と同範囲の比較は14,400通りすべて。

| 条件 | 組数 | 実際の組の差 | 別の組の差 | 片側p |
|---|---:|---:|---:|---:|
| 主検査：Allenのマスク、6,729か所 | 31 | 5.01pt | 5.44pt | .198 |
| 同上、IT・RFも局所で切る場合 | 29 | 5.14pt | 5.74pt | .241 |
| 第13・20帖のみ、マスク | 10 | 2.56pt | 3.46pt | .140 |
| 同じ10組、原写真、4,571か所 | 10 | 2.60pt | 4.15pt | .049 |
| 同上、IT・RFも局所で切る場合 | 10 | 2.44pt | 4.17pt | .045 |

**主検査では弱い。** 原写真の部分集合には差があるが、同じ二つの帖でもマスクで測ると弱まる。補助検査の「珍しい組の種類・頻度が似るか」も全31組で 0.231 対 0.153（上側 p=.020）なのに、原写真10組で 0.317 対 0.335（p=.643）。第13帖の実際の5組では、二面間で一致する珍しい種類は一つもなかった。複数の切り口を試した中で有利な側だけを採用しない。検証範囲の外への推定や復元順の根拠にはしない。
## 3　筆者が替わるとされる行を、画像から検出できたか

[Davis (2020)](https://muse.jhu.edu/pub/56/article/754633) による判定は、[f115rの12行目までが筆者2、13行目からが筆者3](https://collections.library.yale.edu/iiif/2/1006274/160,776,2100,365/full/0/default.jpg)。ZL も行頭にこの記録を持つが、画像特徴にその情報は渡さない。12行目は短く、13行目の左には星があり段落境界も重なる。暗いしみはその前の行にもあり、筆者交替の印とは扱わない。

1–12行と13–24行を比較。第20帖の他の22面の同じ位置と比べ、差の大きい順に順位を付けた。通常本文 P0 行だけを物理的な順序で数えた。他の筆者を識別する学習器を訓練すると、筆者と図版の部が重なりやすいので、ここでは訓練していない。

| どこを比べたか | 差の大きさの順位 | 診断 |
|---|---:|---|
| 原画像の同じ記号ごとの輪郭6種（o,y,d,a,qo,ch） | 21/23 | 特に大きな変化なし。全形状をまとめても21/23 |
| 各語の頭字と末字の出現分布 | ZL 10/23、IT 9/22、RF 8/23 | 転写によっても揺れる。ITは f106r で P0 行集合が異なり対象外 |
| 追加：全高の k と n | 22/23 | 濃さの閾値3通りで同順位 |

同じ f115r の中だけなら語頭・語末の順位は2/22、7/22、1/22。それでも同じ帖の段落境界と比べるとそれぞれ48/143、46/134、27/143。互いに重なる窓を独立な標本とはしない。形状は同じ文字種だけを比較し、10×10の面積率と寸法情報について、ガウスカーネルによる分布差の不偏推定値を平均した。標本の小さい場合は不偏推定値が負になることもある。

**なぜ k と n も試したか。** [Davis (2022) §3](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=3) は k の横棒や n の払いを識別に用いる。最初の6種にこれらがなく、空白用の画像処理では長い縦画を切り得る。そこで追加で上下を切らず、文字ごとの原写真上の領域で k は28対27、n は13対15例を比較した。k 単独は12/23、n は22/23だった。

k の横棒が前半は直線的で後半は曲がるという想定も別途検査した。2本の縦画の間を7か所測り、中央と両端寄りの高さのずれを縦画間の距離で割る。**予測に反し**、測定可能な28対26例の中央値は0.090→0.028と下がった。第13帖と同20帖の他面で0.050対0.042、別の小標本でも0.096対0.031と同方向。どちらも内容・配置の偏る対照で、外部小標本の筆者3は有効2面が同じ葉の表裏。筆跡の因果効果と解釈できない。

この測定器は、横棒だけを曲げた人工図形162対でも正しい向きだったのは134対（全体 AUC 0.760）。縦画の傾きや太さ、輪などの影響を完全に除けない。**この特徴量から筆者交替を再検出できなかった。交替がなかったという判定ではない**。今後は文字ごとの横棒始終点を筆者名を隠して複数人で取り、検出器の正解率を別枠で検査する必要がある。

## 4　「訂正らしい場所」は原画像のどこか

[Zandbergenの既出候補12画像](https://voynich.nu/writing.html#nocorr)を、該当するYale原寸画像11面で探した。比較したのは局所濃淡パターン。拡大率0.50–2.25倍を粗く走査した後に候補5点の近傍を精査した。正規化相関0.65以上かつ別の候補と0.08以上差があることを要求。全12点が1.25倍、原画像の270×120画素に位置づいた（相関0.864–0.961）。同じ探索を必ず別の葉面で行う負例12点では最大0.439、採択なし。**位置が合った**のであって「訂正が12件ある」と判定したのではない。

| Yaleの原寸拡大図 | 画像と転写の対応 |
|---|---|
| [f16r](https://collections.library.yale.edu/iiif/2/1006104/651,530,270,120/full/0/default.jpg)・[f42r](https://collections.library.yale.edu/iiif/2/1006156/1294,2414,270,120/full/0/default.jpg)・[f79r](https://collections.library.yale.edu/iiif/2/1006216/1194,1511,270,120/full/0/default.jpg)・[f102v2](https://collections.library.yale.edu/iiif/2/1006252/1443,2415,270,120/full/0/default.jpg)・[f112r](https://collections.library.yale.edu/iiif/2/1006268/735,142,270,120/full/0/default.jpg) | 画像中心がAllenの語のインク外接矩形内にあり、ZLの当該行に `corr?` 注記もある5件 |
| [f80r](https://collections.library.yale.edu/iiif/2/1006218/1147,1837,270,120/full/0/default.jpg) | 中心は f80r.34 の6番目の語の推定位置。この行に同じ注記はない |
| [f20v](https://collections.library.yale.edu/iiif/2/1006113/1736,1264,270,120/full/0/default.jpg)・[f24v](https://collections.library.yale.edu/iiif/2/1006121/994,929,270,120/full/0/default.jpg)・[f39r ①](https://collections.library.yale.edu/iiif/2/1006150/683,705,270,120/full/0/default.jpg)・[f39r ②](https://collections.library.yale.edu/iiif/2/1006150/318,1112,270,120/full/0/default.jpg)・[f50v](https://collections.library.yale.edu/iiif/2/1006173/2542,819,270,120/full/0/default.jpg)・[f83r](https://collections.library.yale.edu/iiif/2/1006224/1611,3038,270,120/full/0/default.jpg) | 座標は分かるが中心がどの語の矩形にも入らない。自動で最寄りの語に割り当てると違う行も拾い得る |

ZL全体の `corr?` は20行、`erased?` は1行。候補集とZLの作成者は重なり、独立な発見数として足せない。選んだ画面から全巻の訂正頻度は推定できない。例えば [f112r 1行目を周辺込みで見る](https://collections.library.yale.edu/iiif/2/1006268/240,105,1900,240/full/0/default.jpg) と、12点のうち該当するのは3語目 `ykair` の方で、7語目 `chcphy` の消去疑いとは別。3語目の終端に濃い部分、7語目前後に薄い部分が見える。付近の通常の線にも濃淡がある。上書きや削り取り、紙面の凹凸、裏写り、撮影条件をRGB写真だけでは弁別できず、どの字からどの字に変えたかは確定しない。IT・RFに同じ語形があることも、手直しが起きた物証ではない。

## 5　次の帖の冒頭語を先に書く「送り語」は見えるか

本文の末尾と次の帖を結びつける仕組みとして、下余白の送り語（catchword）を検査した。**送り語があると目録に明記された15世紀の医書2点**から先に確認した。各面幅1,200画素、裏面は下1/4、表面は上1/4。サイズも紙・羊皮紙の構成も違うため、あくまで短い余白の語がこの解像度で見えるかどうかの対照。筆写文化の出現頻度をそろえた調査ではない。

| 本・帖 | 一つ前の裏面 | 末尾の裏面 | 現在の次の表面 | 観察 |
|---|---|---|---|---|
| [Cambridge Trinity O.1.9](https://medieval.lib.cam.ac.uk/catalogue/Trinity/MS-TRINITY-COLLEGE-O-00001-00009) | [72v](https://images.lib.cam.ac.uk/iiif/MS-TRINITY-COLLEGE-O-00001-00009-000-00156.jp2/0,3229,3089,1076/1200,/0/default.jpg) | [73v](https://images.lib.cam.ac.uk/iiif/MS-TRINITY-COLLEGE-O-00001-00009-000-00158.jp2/0,3229,3089,1076/1200,/0/default.jpg) | [74r](https://images.lib.cam.ac.uk/iiif/MS-TRINITY-COLLEGE-O-00001-00009-000-00159.jp2/0,0,3089,1076/1200,/0/default.jpg) | 右下の赤い半枠内の語は次の本文の冒頭に対応。直前の72vに同様の語なし |
| [Cambridge UL Dd.3.52](https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-DD-00003-00052) | [7v](https://images.lib.cam.ac.uk/iiif/MS-DD-00003-00052-000-00018.jp2/0,6351,5800,2117/1200,/0/default.jpg) | [8v](https://images.lib.cam.ac.uk/iiif/MS-DD-00003-00052-000-00020.jp2/0,6351,5800,2117/1200,/0/default.jpg) | [11r](https://images.lib.cam.ac.uk/iiif/MS-DD-00003-00052-000-00021.jp2/0,0,5664,2086/1200,/0/default.jpg) | 右下に短い語。現次画像は11rで別の冒頭。直前7vの点は文字ではない |
| MS408 第1帖 | [7v](https://collections.library.yale.edu/iiif/2/1006089/0,2848,2806,949/1200,/0/default.jpg) | [8v](https://collections.library.yale.edu/iiif/2/1006091/0,2848,2791,949/1200,/0/default.jpg) | [9r](https://collections.library.yale.edu/iiif/2/1006092/0,0,2691,934/1200,/0/default.jpg) | 根の右の印。現在の本文冒頭 `tydlo` に一致する反復は見えない |
| 第2帖 | [15v](https://collections.library.yale.edu/iiif/2/1006103/0,2832,2835,944/1200,/0/default.jpg) | [16v](https://collections.library.yale.edu/iiif/2/1006105/0,2845,2840,948/1200,/0/default.jpg) | [17r](https://collections.library.yale.edu/iiif/2/1006106/0,0,2649,935/1200,/0/default.jpg) | 右下に 2 と 9 に似た印。17r上端に薄い別記もあるが本文冒頭 `fshody` とは区別 |
| 第3帖 | [23v](https://collections.library.yale.edu/iiif/2/1006119/0,2835,2849,945/1200,/0/default.jpg) | [24v](https://collections.library.yale.edu/iiif/2/1006121/0,2829,2864,942/1200,/0/default.jpg) | [25r](https://collections.library.yale.edu/iiif/2/1006122/0,0,2709,935/1200,/0/default.jpg) | 右下に 3 と 9 に似た印。本文冒頭 `fcholdy` とは形が異なる |

MS408 のこの3例は **余白に何もないのではなく、次の本文を繰り返す語とは別に、帖の番号とされる印がある**。直前3面では同じ型の印は見えず、重なった紙端や見えている下の面の点状の痕は数えない。[番号の説明](https://www.voynich.nu/descr.html#sign) では、末尾の9形はラテン語の省略記号とされ、別に葉番号がある。書き手と記入時期はこの比較では確定しない。紙端の重なり、裁断、絵、綴じ直しの影響も残る。原装や全巻で送り語がなかったとは言えない。比較対象の医書でも [Add.9308](https://medieval.lib.cam.ac.uk/catalogue/University%20Library/MS-ADD-09308) には中世の送り語がないと記録され、[Caius 457/395](https://medieval.lib.cam.ac.uk/catalogue/Gonville%20and%20Caius/MS-GONVILLE-AND-CAIUS-00457-00395) は隣接する2面の印がどちらも帖末を示すか疑わしい。送り語を「時代に必須の特徴」とは扱わない。

## 検証・再実行

- `PLAN.md` は組合せ・写真点検・順位を見る前の内部計画。外部事前登録ではない。前段の字間実験で一部の面は既知。`SUPPLEMENT.md`、`DIAGNOSTIC.md`、`EDGEPLAN.md` はそれぞれ観察後の追加検査。各種の補助比較は独立な追試ではない。
- Python 3.12、NumPy、SciPy、Pillow、scikit-learn。**このディレクトリだけの確認**は `python -B verify.py`（NumPy のみ）。画像や全文を含まない。interior_raw.npz は文字境界の測定値と隣り合う2字、kernels.npz と davis.npz は行ごとのカーネル和・数と曲がりの計測値。全順位・除外理由は各JSONを参照。
- **数値の再生成**には、隣の `../round2-units` の Python コードと `ink_features.npz` を置く。そこにある prepare.py が確認する ZL3b-n.txt、IT2a-n.txt、RF1b-e.txt を `VM_INK` に置くか、下の「取得」を実行。curl と公開元への接続が必要。画像・文字座標・3転写の版はハッシュで確認し、版が違えば停止する。以下はすべて本ディレクトリで実行し、ここにある集計を上書きするため、再実行用のコピーを使う。

      export VM_INK="$(mktemp -d)"
      export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
      # 取得（原写真群と公開マップ等も必要な場合）
      python -B layout.py
      # 画像から再計測する場合。派生NPZをそのまま使うときは以下5行を省略
      python -B build.py
      python -B hand.py --build
      python -B davis.py --build
      python -B corrections.py && python -B wrong.py
      python -B edge.py
      # 保存済み文字境界・行別特徴から集計
      python -B pairs.py && python -B direction.py && python -B influence.py
      python -B hand.py && python -B davis.py && python -B synthetic.py
      python -B verify.py

- 境界測定の元データ・座標：**Ryan Allen, Voynich glyph map, ryanallen.com/voynich**（[2026-11-22版](https://ryanallen.com/voynich/glyph-map.html)、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。協力者 nablator, christopear, Shlomo1, EMZS, powder9。元語座標：Voynichese Project（Apache 2.0）。本分析で位置対応・測定・集約・統計処理を追加。機械配置が多く、手動で全件照合された資料ではない。原著者による承認を示すものではない。
- [Beinecke MS 408, Yale University Library](https://collections.library.yale.edu/catalog/2002046) ／ [転写](https://www.voynich.nu/transcr.html) ／ [Cambridge UL](https://cudl.lib.cam.ac.uk/view/MS-DD-00003-00052/20) ／ [Trinity College, Cambridge](https://cudl.lib.cam.ac.uk/view/MS-TRINITY-COLLEGE-O-00001-00009/158)。余白の目視用IIIF URL・取得時ハッシュは edge.json。Cambridge画像の権利者はそれぞれ Cambridge University Library および The Master and Fellows of Trinity College, Cambridge。元画像・転写全文の再配布はしていない。

