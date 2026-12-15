# 黄道十二宮・天文図からの照合と、行頭 y の追試

**読み方が確立したわけではない。** 黄道の図像、ラテン文字で後から書き込まれたとみられる月名と、本文の未知文字を別々に扱った。以下の「一致」は翻字上の一致で、同じ発音・同じ意味という主張ではない。複数の翻字は同じ写本に基づくため独立標本ではない。

## 再計算

このフォルダで実行。確認環境は Python 3.12.16、NumPy 2.3.5、公開入力の自動取得のみ curl が必要。写本画像・全翻字は同梱しない。既存の結果ファイルは再計算時に上書きするため、比較する場合は複製したフォルダで実行する。

```sh
python verify.py                          # 同梱の計算結果を点検。外部接続不要
python -m pip install numpy==2.3.5        # 未導入なら、作業用仮想環境で
python fetch.py                           # 下記7ファイルを未取得分だけダウンロード・SHA256照合
# 手で保存済みの場合は、代わりに python fetch.py --local
for s in anchors stringkeys degree rings mansions lapidary ycheck variants windrose split_wheels; do
  python "$s.py" || exit 1
done
python verify.py                          # 再計算した結果の主要値を検査
```

ZL3b-n.txt は同じフォルダを優先し、なければ一つ上の同名ファイルも参照する。出力は各プログラムと同名の JSON（degree のみ degrees.json）。解釈・スコア・回転対照・多重比較については [PROTOCOL.md](PROTOCOL.md) と [Y_PROTOCOL.md](Y_PROTOCOL.md) を参照。乱数の種は各スクリプト内で固定。浮動小数点の下位桁は環境で変わり得る。

## 何を試したか

| 計算 | 判定 |
|---|---|
| anchors、stringkeys | [Bax pp.19–20,56](https://stephenbax.net/wp-content/uploads/2014/01/Voynich-a-provisional-partial-decoding-BAX.pdf#page=19) が牡牛とした f68r3.11 は ZL・IT では doaro、RF では doary。牡牛座二図で doar- は 0/205、0/206、0/200 語。裏付けなし。f67 の12項目4組に、ラテン語月名など7列を直接当てる固定置換も、空文字を許す可変長置換も全件一致せず。 |
| split_wheels | [牡牛座2図の外周だけに出る綴り](SPLIT_WHEELS.md) は調べる価値があるが、位置・対照・字形の違いから一語の意味を決めるには足りない。 |
| windrose | [別の候補：12風の図](WIND.md)。ラテン語・ゲルマン語系の史料の語形、東南・南東のように語根の順を入れ替える方式を検査した。これらの固定方式とは不整合。 |
| degree、rings | 12図10宮の人物・星に沿う Lz が計299件。双子座は29件で30分割テストから外した。射手座 f73v の別々の位置に同形 ykey があり、単独の綴りから必ず一意の度数に戻る表は成立しない。6宮で合わせて天秤・蠍・射手の3宮で評価した11方式に回転対照を超える確証なし。 |
| mansions | f69v の28放射区画と黄道宮の対応を、[後世のアグリッパ II.33](https://esotericarchives.com/agrippa/agripp2c.htm) に記された均等分割から検査。留保90件で完全一致1件、7区画組替えの期待0.71件。 |
| lapidary | [アルフォンソ10世の石の書、1270–75年頃](https://rbme.patrimonionacional.es/s/rbme-expo/page/cod16) と7宮計210位置を照合。外周左から反時計回りの固定配列で、星が効くとされる時（昇る／南中）を留保89件中52件予測。無関係な回転の期待44.4件。類似度の片側 p は宮単位 .233、帯単位 .118。4宮で480通りから選び直すと47件。対照実験の人工接頭辞では89件正解。宮図の似た構造は、共通の意味や出自の証明ではない。 |
| ycheck、variants | 先頭 y を外した時の他ページの語への一致率改善は行頭で行中より22.69ポイント大きいが、次の字形も揃えると −0.40 ポイント。一方、同じ X を持つ yX 対 X の位置差は大きい。位置偏りと「意味の無い字」は別。 |

宮の留保はパラメータ選択から外すという意味。互いに独立した葉・未観察の写本ではなく、探索で同じ3宮を再利用している。回転検定の p は **正答数ではなく事前に定めた類似度スコア** に対する値。判読されない別表記や複合符号まで否定するものではない。

## 入力・出典

[IVTFF 配布元](https://www.voynich.nu/transcr.html) 。以下は SHA256 と取得 URL（python fetch.py --manifest でも出力）。

```
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  https://www.voynich.nu/data/ZL3b-n.txt
7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  https://www.voynich.nu/data/IT2a-n.txt
e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782  https://www.voynich.nu/data/RF1b-e.txt
eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2  https://www.voynich.nu/data/RF1b-er.txt
edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5  https://www.voynich.nu/data/CD2a-n.txt
a1460a05ff610a406e62b4095a8f8e88c04653c1ef4aa5ad6428ddb1ac01fe06  https://www.voynich.nu/data/FG2a-n.txt
b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f  https://www.voynich.nu/data/GC2a-n.txt
```

- [原写本画像：Yale Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)・[IIIF](https://collections.library.yale.edu/manifests/2002046)。照合箇所 [f68r3.11](https://collections.library.yale.edu/iiif/2/1006196/4850,1160,900,510/full/0/default.jpg)、[f72r2](https://collections.library.yale.edu/iiif/2/1006203/4960,530,1080,500/full/0/default.jpg)、[f73v](https://collections.library.yale.edu/iiif/2/1006207/1140,1510,1020,650/full/0/default.jpg)、[f104v.26](https://collections.library.yale.edu/iiif/2/1006257/380,1750,620,220/full/0/default.jpg)、[f104v.33](https://collections.library.yale.edu/iiif/2/1006257/390,2170,640,240/full/0/default.jpg)、[f112r.43](https://collections.library.yale.edu/iiif/2/1006268/1090,2700,1130,300/full/0/default.jpg)。画像は目視用で数値再計算には不要。
- [別筆とみられる月名](https://www.voynich.nu/writing.html)、[プトレマイオス『テトラビブロス』I.20–22](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Ptolemy/Tetrabiblos/1b%2A.html)。度数・術式の入力表は degree.py 中に明示。天秤座の重複表記は原表と仮修正の両方を試した。
- [エスコリアル h-I-15](https://rbme.patrimonionacional.es/s/rbme/item/13127)、[f.11r 牡羊座](https://imagenes.patrimonionacional.es/iiif/2/h-I-15%2FFOL-0011R.jpg/full/899,/0/default.jpg)、[本文現代化版、第1部](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/001a37de-82b2-11df-acc7-002185ce6064_2.html)（末尾 _2.html から _6.html）。星の説明は図中の文字ではなく度ごとの章にある。現代化版は1981年校訂版を元にした修訂本文。古写本の字句をそのまま記録したものではない。独自に採録した数値・分類表 [lapidary_data.json](lapidary_data.json) の SHA256 は 948dde9b709d7a8a7a903bc69e91f778b0fdca80f461c45b4f278d718f0c21a2。[採録規則](LAPIDARY.md) 参照。
