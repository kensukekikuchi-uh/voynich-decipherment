# 独立追加点検：Petersenの「Fuchs p.398」と版の違い

**元の結論を維持し、リヨン1549年版の原綴りとGrenoble別冊の目録番号を訂正。** Basel 1542年大判の刷398は野生のハシバミ。Basel 1545年小型とLyon 1549年小型の刷398は近縁の版画だが、当該見出しは前者 **Mandragora morion**、後者の高解像度原画像では **Mandagora morion**（dの直後にrを印刷していない）。両小型版の刷323は `Oenanthe` を印刷している。ここから言えるのは、小型図譜のページ付けが伝えられた注記と整合する、というところまで。Petersenの使用本、手稿の図の植物、字の読みは未確定。

これは `round73-fuchs398-provenance` に対する別担当の追加点検。元173件・元35件には混ぜない。元の `SHA256SUMS` 自体は `3a988e5b5728a0530559de87f04379f67c2f0db8265d360a38ac55a245cf8ceb`、元11ファイルは全部一致。元 `verify_sources.py` で公開画像・目録28件の原バイト、およびIIIFの位置11件を再実行して一致。原本・Gitは変更していない。関連原図を以前見た可能性があり、今回は物理配置を確認しただけで盲検票にはしない。

## 1. 刷り頁、画像番号、見出し

|版と現物|刷263|刷323|刷398|
|---|---|---|---|
|[Basel 1542大判、UBH Lo I 4](https://doi.org/10.3931/e-rara-1717)|[Eruca sylvestris](https://www.e-rara.ch/bau_1/content/pageview/543972)|[Equisetum minus](https://www.e-rara.ch/bau_1/content/pageview/544032)|[Avellana nux sylvestris](https://www.e-rara.ch/bau_1/content/pageview/544107)。画像順430。画像順398（ID 544075）は別の刷頁。|
|[Basel 1545小型、UBH AN 3](https://doi.org/10.3931/e-rara-387)|[Oxalis](https://www.e-rara.ch/bau_1/content/pageview/113380)|[Oenanthe, siue Filipendula](https://www.e-rara.ch/bau_1/content/pageview/113440)、画像順342|[Mandragora morion / Dollkraut](https://www.e-rara.ch/bau_1/content/pageview/113515)、画像順417|
|[Lyon 1549小型、Missouri Botanical Garden](https://doi.org/10.5962/bhl.title.8050)|[Oxalis](https://www.biodiversitylibrary.org/pageimage/8103862)|[Oenanthe, siue Filipendula](https://www.biodiversitylibrary.org/pageimage/8103922)|[Mandagora morion / Morelle marine / Solatro marino / Dollkraut](https://www.biodiversitylibrary.org/pageimage/8103997)|

- 新規にBHLの3つの公開JPEG（899×1636、874×1616、909×1599）を取得し、元研究の幅150px縮小画像と別のバイトとして記録。Lyon刷398の `Mandagora` は意訳や異種名ではなく、この刷りの字面。元報告は150px画像から1545年版と同じ `Mandragora` と採録していたため、原綴りの引用だけ訂正する。両版とも欄に文字どおりの `Solanum` / `Belladonna` はなし。Lyonにある `Solatro marino` は別綴り・別欄。
- [Smithsonianの別冊を収録したBHL 63882目録](https://www.biodiversitylibrary.org/bibliography/63882)と[公開原写真](https://archive.org/download/Dehistoriastirp00Fuch/page/n431.jpg)で刷398を独立に確認。紙面に398、下に野生を含む同じ見出し。Archiveのページ番号JSONでは `leafNum=432` だが公開画像のURLは **`n431`**。`n432` は刷399・栽培型の見出し、`n433` は刷400。前頁 n430 の刷397下に章CLの見出しがあり、別の n356 も紙面に323と Equisetum minus を確認。このURL序数を輪郭からではなく、紙面上の数字と見出しで確定した。第2の現物での書誌確認であり、別の植物同定票ではない。
- [BnF/Grenoble B.420 Rés.の現在の公式目録](https://catalogue.bnf.fr/ark:/12148/cb47032625j) NUMM-9127770では **Image 426** が野生型、**427** が `Avellana domestica`。元報告のGrenoble側427はこの目録では一行隣。Gallica IIIFの当該ラスターはHTTP 403で取得していないため、Grenoble側では目録の番号のみを直し、写真を観測したとはしない。独立した紙面確認は上記Smithsonian別冊による。
- Lyon 1549の323は古書案内の画像が候補版を選ぶ手掛かり。高解像度で確認し直しても、未知ページを予言した1票には増やせない。小型1545の323は別の現物として確認。同2版の263はともにOxalisだが、f18r注記は『参照先がCalendulaの図だった』とは明記しないので所有本の排除にも使えない。対象はこの3版に限る。

## 2. 図が似る範囲と、似ない範囲

1542年刷689の `SOLANVM SOMNIFERVM / Dollkraut`、1543年版の[図番号CCCXCV](https://www.e-rara.ch/bau_1/content/pageview/530094)（ビューア順687）、1545年刷398の間に、細い根、長い直立軸、枝の反復、複数の垂れる小形状という図案の橋がある。1542年刷691の名称欄にも `Solatrum` が見える。刷689を刷398と言い替えず、別の対照である1545年刷395 `Solanum hortense` に対象を移し替えない。

補助の数値点検では、事後に固定した範囲で見出しと下部の根を外し、候補を同じ格子・両向きで比較。1542年刷689に対する相関（平滑σ 3.5、最大ずれ±12px）は1543年図395で正向き0.879／鏡像0.344、1545年刷398で正向き0.314／鏡像0.558。1542年刷398ハシバミは両向き最大0.104、1545年刷395は最大0.230。Lyonの縮小画像は両向き0.212／0.204で向きを判定できず、別の絵を同系列と目視できる対照（1542年刷686対1545年刷395）もスコアは低い。したがって一致率を同版木・系統・植物種の検定としない。Lyonの公開写真でも根元の長い根筋の伸びは左向き（Basel 1545年刷398は右向き）だが、これは紙面で見える設計上の細部であり工程を決めない。

Yaleのf1vには単独の暗い端部と幅広く平たい下部。小型図譜には細い根元と、枝に繰り返す複数の細部があり、共通する弧形の枝だけでは、引用された先端を同定できない。白黒の版から彩色の一致は測れない。f102r1 #204は折れで隠れる下部と上の本文との重なりがあり、欠けた特徴を「ない」とはしない。

## 3. 札、Petersenの本、未実行の試験

- 同じYale原画像の下段の隣り合う#203/#204について、内書き、指示線、帰属が一意の最寄り札を分けて再確認。#204の青い根の縁／折れ下に小さい字列状の痕跡は見える。物理的な所属・群の完結・指示線は確定しない。#203と右の痕跡の関係も決まらない。厳密・緩和どちらも比較に入った札は0件、f1vへの語形照合は**実行0件**。見えない札の存在を否定せず、たまたま似る語・部分文字列や過去の票は使わない。
- [Stolfiの1998年f1v注記](https://voynich.nu/q01/f001v_tr.txt)はPetersenの比較対象を主に先端（花とされた部分）と伝える。[Zandbergenの採録](https://www.voynich.nu/extra/herb_oldid.html)にはFuchs398、Fuchs323 Oenanthe、Fuchs263の他、別資料のO’Neill p395もある。二人の独立した植物鑑定ではなく、同じ人の記録の二次的な伝達。O’Neill p395をFuchs p395として混ぜない。
- Marshall LibraryのFriedman collection 1615.1–.2は[手書き転写の所在](https://www.voynich.nu/archive.html)まで。f1v自筆の当該面・書き込みの字面・実際の使用本の画像はいずれも得ていない。二つの小型版の同頁と近い図は、本人の使った1冊の実証ではない。近世版画を15世紀の手稿が写したことにもできず、字の読みは付与しない。

再確認：元の `verify_sources.py --main-cache DIR --yale-cache DIR` の出力は `REPLAY.txt`。追加原画像の版元・バイトのSHAは `ADDITIONAL-SOURCES.tsv`。`geometry.py ORIGINAL_IMAGE_CACHE ORIGINAL_SOURCES.tsv` が図案の補助計算を `geometry.json` として再現する。成果物には画像・OCR本文を含めない。Yaleの画像は Beinecke Rare Book and Manuscript Library MS 408、版画の所蔵・公開は各リンクの機関。
