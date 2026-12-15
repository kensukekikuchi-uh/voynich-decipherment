# 図札の位置と、文字を指定しない読影

対象：Beinecke MS 408, Yale University Library。下のSHA256は写真（リンク先と同じ原寸）と画像切り出しの取得時点を固定するためのもの。写真や記事は同梱しない。AIの別作業者に元論文・期待語を伏せ、写真の範囲だけを示した。初期の全巻処理や他の課題で同じ面を見た可能性があり、独立の人間による校訂ではない。疑義は ?。位置は元写真の左上から、ただし f89r2 の詳細だけは指定した矩形の左上から数える。候補は見えた形の記録であり、転写を校訂する材料には採用していない。

### [f99r](https://collections.library.yale.edu/iiif/2/1006246/full/full/0/default.jpg)

原寸 2702×3765、SHA256 f17eba5496a1b1d92f589c33ee9be256a379ec8d2bba3da1ebe2ff5a2e3e2901。指定「上から2段目・左から2枚目」。4つの容器、5段の植物図。

- 読影Aは、本文で区切るなら第2容器の脇 x796–921 y1114–1162、最初の容器の下段も含めるなら x1483–1698 y634–712 を読む前に区別。仮読は前者 `odody`、後者 `otadal`。読影Bは第2容器の脇なら x795–925 `aroly`、容器を含めるなら x649–729 `oaro`。第1容器下段の追加指定 x1460–1730 y600–745 に対し `otala?`（末尾 d/m など）。
- [Stolfi旧対照表](https://www.voynich.nu/q19/f099r_tr.txt) L1.11 は 1a,2 の上、同時に 1,6 の下。H,V,U はいずれも `otalam`。一方、L2.2 は H,V `aloly`、U `alolo`。前者は新転写 f99r.13、後者は .21。本文を挟んだ別箇所。どの絵の名かは文字の位置だけでは保証されない。
- [図の番号](https://www.voynich.nu/q19/index.html#f99r)では第1容器の下段に図77–79。IVTFFの図コード78が問題の I+IV+V の札。第2容器に移動して核の名を探さない。

### [f89r2](https://collections.library.yale.edu/iiif/2/1006233/full/full/0/default.jpg)

原寸9078×3777 の右側、SHA256 3b553c70d0c068cb39a276d391127165c5d9d868ec08e7f5eb2e73b32bb95d1e。[第4段の詳細（x5100 y2610 幅3870 高さ1080）](https://collections.library.yale.edu/iiif/2/1006233/5100,2610,3870,1080/full/0/default.jpg)は SHA256 0d3528bff35575cc0ebb822121a74b7f7ce35fc198eab8acc2182f1c7198790a。段のみ指定。両読影とも先に配置を仮決め。周辺に容器と濃い折り目があり、細い線が札か図か決まらない。

|先頭 x |読影A|読影B|[Stolfi対照表](https://www.voynich.nu/q15/f089r2_tr.txt)の位置|
|---|---|---|---|
|約470、下に淡い第2行|okas? / ?e?ii?|okan? / yo?ai(n?)|L4.0a / b、容器2行|
|約1110|f?akod|qokal?|L4.1|
|約1780|okads?y（k/t留保）|okal?y?|L4.2、[4,2]、H,K,V,Uの転写は otalsy、Lは atalsy|
|約2230|ak?as?l?|otal?d?|L4.3、折れ目|
|約2530|okodasod|otoraiol|L4.4|

主要3転写が一致しても未誘導の目視確認で完全に読めたわけではない。特に対象のL4.2を古いL版の異読に替えると、この抽出器の優先成分は `a` になる。

### [f3r](https://collections.library.yale.edu/iiif/2/1006080/full/full/0/default.jpg)

原寸2691×3770、SHA256 6ea4d4023a3b199463eee9e30508726a9314391f05a613bce3f87ae8d23fd151。追試の指定範囲 x359–1378 y900–1057。
- 読影Bは `s?chtaiin.chor.cthom.otaldam`。各群のxは 約410–660 / 702–838 / 864–1048 / 1084–1322。読影Cは `yct?aiin.eeol.oteoy.otoyday`。切れ目の数はともに4群、最後の中の切れ目なし。読影Cは下記f101vの面は別件ですでに直接見たため再計上しなかった。
- 文字の幅は[Ryan Allen の対応表](https://ryanallen.com/voynich/glyph-map.html)の letters.tsv に記録された矩形を利用。前字の右端から次字の左端までの水平方向の差、負なら投影が重なる。空白の有無を見分ける絶対閾値ではなく、他の行の同じ方法での値との比較。文字分割自体が既存転写に依存し、完全に独立ではない。

### [f101v 左側](https://collections.library.yale.edu/iiif/2/1006250/full/full/0/default.jpg)

原寸2698×3779、SHA256 1122f1b13afdf1509402334816f95e5e9baa2b6c94aa9e347b04aa2e4e54f36b。[右側とf102r](https://collections.library.yale.edu/iiif/2/1006251/full/full/0/default.jpg)は8176×3864、SHA256 30fd529fc6bf8999d5be48024ee6a1676af55e8d66dc0a4f77993fe2565e9d94。この折葉は左右の写真に分かれているが[図の配列](https://www.voynich.nu/q19/index.html#f101v)は連続。
- 読影Bは左側上部 x0–2698 y0–980 のみ。左から容器、鋸歯葉、小花をもつ対生葉、巻いた円錐状の葉、深い切れ込みの葉。明瞭な札3枚が x845、1210、1780 付近、さらに右端に不確実な小片。仮読は `saii?aly`、`???ldy`、`otal`（末尾l/s?）、右端は上 `e?` / 下 `yi?`。右肩に札1枚とすると第1–3株。左肩なら第1株は無札で、線で結ばれないため純粋な視覚からだけでは左右どちらにつくか一意でない。
- [Stolfi 旧対照表](https://www.voynich.nu/q19/f101v2_tr.txt) R1.2 は植物[1,2]と[1,3]の間。右肩起算で [1,2] 側。R1.3 は [1,3] と[1,4]の間、右肩起算で円錐状の葉の [1,3] 側。「3番目の札」と葉姿を共に重視すると、後者が稿の記述に合う。容器上の位置不明のR1.0は既存の Lf 札として数えていない。

