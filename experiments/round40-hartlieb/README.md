# f1rの欄外は17字で終わるか。f57vとの位置対応

**17とは、f57vの反復する位置の数。f1rの注が17字で終わることも、17種類の文字間の対応も確認できなかった。** 結果は一対一の強い仮説の制約で、音価や語義を固定しない。

1. [Honeycutt 2026 の公開原稿](https://zenodo.org/records/23068612)の f1r 節（paper.md 59,65,67行）は欠字を補った長さが17という構造上の仮説。括弧外を数えると14。l,m,nを足しi/jを一枠とすれば17、jまで独立なら18。さらに、区間の長さと列の全長は違う。[Davis の紫外線観察](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/)と[暫定表](https://manuscriptroadtrip.wordpress.com/wp-content/uploads/2024/09/screenshot-696.png)では、左は r の先に s,t,u,x,y,z の6枠、中央は手稿風記号、右は一つずれたラテン字の案。印刷図の24行は空白1を含み、左23枠も確定読字数ではない。書き手をマルチとするのもDavisの推定。いつ作られた鍵かは不明。
2. 旧R5の読影で比較的明瞭だった左a–fの中心間隔中央値190px、o,pの間隔195pxから、pの先を195pxごとに投影し、rの後6地点で左右±75pxではなく**縦±75px**の一致を確認。別々のAI読者2系統に未整列の[UV7](https://drive.google.com/uc?export=download&id=1V8-m1nJcI2mB47F470jMZI5yHupqd_cU)の6切片だけを提示（右に欄外注の存在は既知、復元表・順番・期待値は提示せず）。独立の印を2者とも「確か」としたのは既知上部1/6、下部0/6。暫定も含むと5/6・0/6。下部に曲線は見えたが、連続した画や染みと区別できず。上方対照にも単独縦画1件の暫定一致があり、印はそれ自体で文字ではない。撮影条件が異なる別処理との食い違い、下部の劣化、切片での左右・上下欠落（予測5785は切片の上端15px）から、この0件でDavis案を棄却したり、rで終わるとの証拠にしてはならない。
3. [BSB Cgm 7958 f22v](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00144181_00048/full/1500,/0/default.jpg)の最下部赤見出し下は別のAI読者2系統がともに上12＋下11群と数えた。D・S・Vに近い形がそれぞれ重なり、23群が23種類と決まらない実例。音価判定も、同じ本の他の表との一対一対応も仮定しない。研究者4人の判定ではなく、役割を分けたモデルによる追試。
4. [Yale f57v 下絵](https://collections.library.yale.edu/iiif/2/1006187/650,165,2100,2550/1850,/0/default.jpg)の時計10時半近くから時計回り、[ZL3b-n](https://www.voynich.nu/data/ZL3b-n.txt) .3で4番目・12番目が4周すべてEVA r（ラテン音rという意味ではない）。**この転写を文字の同一性として**17個の異なるラテン字を循環的に対応させ、位置情報を使わず各記号から単独復元するなら、同じ記号に2字が当たる。起点17通り×二方向の全34通りで解消しない。Honeycutt自身の主張はもっと弱く、こうした単換字を提示したわけではない。位置依存・別字同形・異体をこの条件だけで否定しない。
5. 二つの r は別形か。R3 の既存極座標・輪郭特徴量12条件で各2周の同番号比較と位置交換の平均差を調べたところ、6組で3勝3敗、平均+0.022。周ごとの交換8通りを列挙すると同等以上2/8（第一周固定、同時反転は同結果）。隣接対の対照でも平均差が負になる箇所があり、他の字形も完全には区別できない。判定器も周数も不足しており、字の同一性は画像から確定していない。R3・R5と同じ資料への追加診断であり、新発見の周期や完全独立な未知試料での確認ではない。

## 再実行
R3の round3-repeat-transfer とR5の round5-f1r を現在のフォルダの兄弟として保持。Python 3.12 / Pillow 13 / NumPy 2.3.5 / SciPy 1.17.0。出典・SHAは inputs.json、匿名化の前提は PLAN.md、読影は marks.json。未取得なら次の --fetch は公開資料と ../ZL3b-n.txt を取得（約100MB）。ほかの既存ファイルを書き換えない。strip.py は指定した作業用ディレクトリ内の m40w1.png〜m40w6.png を上書き。同封の画像なし。
```sh
export VOY_MARG_DATA=/path/to/scratch
python -B check_inputs.py --fetch
python -B strip.py | diff - strips.sha
python -B audit.py | diff - audit.json
python -B ring.py | diff - ring.json
sha256sum -c SHA256SUMS
```
数値の丸めはライブラリ版差が出うる。肉眼の記録はスクリプトでは再生成しない。
