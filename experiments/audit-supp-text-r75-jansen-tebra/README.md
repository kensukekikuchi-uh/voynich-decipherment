# 独立追加点検：Jansen 2024 f72v1 / desa

**判定：主結論に重大な漏れなし。f2r.7に該当する字形があり、f72v1は暦の「oct[e/o]bre」寄り。ただし、公刊図の実際の切り出し元・写本語の意味・f89v2の指定位置は未検証。** 元173件・別の35件とは別枠。観察済みの投票は増やしていない。

## 一次資料と切片の来歴

- [Sofia 2024 abstracts](https://uesa.sav.sk/wp-content/uploads/2024/10/Book-of-Abstracts-GLS-2024.pdf#page=25) の p.25（紙面22）を確認。著者は f72v1 の連綴を `a tebra` と分け、植物本文に対して `desa` と84×34 RGB図を提示し、f89v2については `boz/voz` まで。p.25のもう一つの画像xRef 1012は別の音価例で24×61。紙面p.22で埋込図1011の出所は指定されず、本文の復元に使える確定した連続音価・語境界規則も未掲載。別系統のPoppler抽出で84×34全画素一致（ファイルSHAはPNG符号化差で異なる）。
- [Yale 1006078 f2r の指定矩形](https://collections.library.yale.edu/iiif/2/1006078/706,959,260,113/full/0/default.jpg) は、公開元原寸2691×3770のPIL (706,959,966,1072) と比較すると色の平均絶対誤差4.57/255。4方向に6pxずらす対照では17.43–18.65/255。95.8%の位置でRGB平均差≦12（対照52.5–55.1%）。これはYale切片の座標確認で、2024年PDF図の由来を示すものではない。Yale側は8状d、a様の低弧と脚、二短画、返り、下降する末尾9候補。PDF出力も同じ大まかな字画列。ただし末尾の下行端の切れ、太さ、字間と凝縮が異なり、同じ実物矩形の別処理かどうかは不明。
- 別の構文解析で37,608/37,759/38,437全表、植物P本文11,027/11,341/11,215語、精密綴りの植物P本文3/1/3、全4/1/4を再計数。3版とも同一群に取るのは f2r.7 第3群だけ。f47r.11とf55v.6はITの点による分割候補、f39v.13は斜画3本寄りの別綴り。fRos.22は実在するZL/RFの非植物L0だが、位置索引行のboxはnullでoff-image。本文候補または写真確認済みの数に足さない。3版は同一物理写本。弱いカンマをつなぐ追加確認でもこの精密綴り件数は同じ。カンマによる f89v2 Pの便宜的な三記号分母は平文15/19/19、合字31/38/36に変わるが、位置を特定できない判断は変わらない。
- 凍結の写真輪郭比較を再実行、18列×4位置が一致。各列の最大は f39v.13が10、f47r.11が5、f55v.6が2、f2r.7が1。f2r.7の最高0.2262、全局所最高0.2809。この順位を見るだけで出所を選ばない。陽性対照は自分自身とのIoU=1で、版をまたぐ同一写真・線描・ベクトル化等の未知の変換を保証しない。与えられた原図隣接と低解像度図の同一性は未測定・否定されていない。

## 暦、年代、語義

- [Yale f72v1](https://collections.library.yale.edu/iiif/2/1006205/full/full/0/default.jpg) のB枠は丸と浅い弧が先頭の高い字の前に続き、末端もe様。cの独立と終字のe/aは形の評価、別本文への翻訳ではない。t直後e/o、上線の展開は確定しない。[f73r](https://collections.library.yale.edu/iiif/2/1006206/full/full/0/default.jpg) は緑色の描線と重なるが、別枠Dに `no[u/v?]ēbre` 型の字列＋上画。あわせて5枠を写し直し最初の匿名票の画像SHAと一致。自分は元報告のR2の読影者で、ここでB/Dを再読しても新規独立票に数えない。A/E不鮮明、C August系は別の対照。事前に定めた他の秋の3択では1件支持、2件未確定である。
- [Bodleian公式マニフェスト](https://iiif.bodleian.ox.ac.uk/iiif/manifest/342f4ed5-d93c-4d1b-bf7e-310c24c91dcb.json) は ms Douce 144、Paris、Dated 1407。画像63c7c…はf.14v–15r見開きで、右の[f.15r原図](https://iiif.bodleian.ox.ac.uk/iiif/image/63c7c5f4-c624-426c-8a00-6aa07d12e0fc/full/1800,/0/default.jpg) は黒みのある `Octembre` と青い日数、下の蠍図をそれぞれ読める。元Round4ですでに使った対照。[Fitzwilliam MS 62 f.11r](https://fitzmuseum.cam.ac.uk/illuminated/manuscript/discover/the-hours-of-isabella-stuart/folio/folio-11r) の公式説明は11月の最初の頁と射手図、彩飾はアンジェで1431年までに完成。照合した同頁画像は `No[u/v]embre` と日数。別写本に同種の月名が実在することと、Yale筆記の言語・年代・出所・下の図が同じことは別。元のMet/Morganの別フォリオとFitzの9r/10r/12rは新しい対象として数えない。
- [Real Academia Galega](https://academia.gal/dicionario/-/termo/tebra) は現代の女性名詞 `tebra` と暗さ、複数形が通常と記載。[Escorial RBME B-I-2](https://rbme.patrimonionacional.es/s/rbme/item/11338) は13世紀末・1280年以後、Cantiga 219 f.201r写真の左欄 `tẽeuras` 寄り（上画と展開の確定は別）。[Corpus Xelmírezの実文脈](https://ilg.usc.gal/xelmirez/xelmirez_contexto.php?corpus=historico&idf=136922&idt=26&procura=teeura) は1295と関連づける『Crónica Xeral e Crónica de Castela』のLorenzo校訂(1975) p.679に単数 `teeura`。この1295は索引の作品年代値で、対象写本の15世紀筆記を日付けた観測ではない。旧形は現代語の存在を補強するが、両方とも厳密な `a tebra` 例でなく、同時代と呼ぶときは13世紀資料と15世紀の月名比較を分ける。Corpusの query `tebra` の1件は `Fontebrar` 部分一致、`tebras` 0は指定検索範囲だけ。
- [DDGM desse](https://ilg.usc.gal/ddgm/ddd_pescuda.php?pescuda=desse&tipo_busca=lema) のLorenzoグロッサリーは de＋指示詞の縮約と、実在する `desa` の位置を列挙。[現代RAG ese/esa](https://academia.gal/dicionario/-/termo/busca/esa) でも同種の縮約。元要旨の裸の this とは機能が違うが、Voynichの上下文と格件が不明なので、音価や言語全体を否定しない。

## 再現範囲

元SHAと別に入力29件を照合。元の3プログラムの出力は元バイト列と一致、独立パーサの数字も一致。補足のパーサと数値の再現には `audit_replay.py <元パック> <公開原典キャッシュ> <IVTFF収録ルート> <固定Douce写真> <Yale 1006078全画像> <pdfimages -f 25 -l 25 -png の000.png> <出力先>` を使用。古い自分のB/D票や画像比較は観測者人数を増やさない。原典PDF・写真および生の転載素材は格納しない。元パックやGitを変更せず、外部への連絡は行っていない。
