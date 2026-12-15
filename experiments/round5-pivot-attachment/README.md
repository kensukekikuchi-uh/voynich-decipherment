# 円形図に回転盤が付いていたか：表裏の比較

**f70r1と別の折丁のf57vに、現存する回転盤やそれを留める部品は写真で確認できません。小さな中心痕が裏面まで貫通するか、失われた部品があったかは判定できません。** 円形の輪郭や小穴だけでは回転盤の証拠にならないことを、同時代の実例で確認しました。

## 検出できるものを実物の写真で確認

- **回転盤がある対照：Bodleian Ashmole 789 f363r。[表の写真](https://f12arch531project.wordpress.com/2012/11/26/early-modern-volvelles-from-the-bodleian-part-ii/ms-ashmole-789_f363r/)** は、器具の使い方を記した文章と、縁が持ち上がった別部材、指針、下層が見える窓を示します。[同じ葉の裏](https://f12arch531project.wordpress.com/2012/11/26/early-modern-volvelles-from-the-bodleian-part-ii/ms-ashmole-789_f363v/) の反転対応位置の近くに、細長く盛り上がった留め具の候補もあります。裏の部材材料や縫い方は写真からは同定していません。[別の現存例 Ashmole 370 f25r](https://digital.bodleian.ox.ac.uk/objects/079272ec-cca8-4742-b626-aed3b0dfd5bf/) では回転部の紙・窓と青い中心部が見えます。
- **穴だけで回転盤はない対照：Chantilly MS 564 f11v/f11r。** [Margaret Bent論文・注41](https://www.cambridge.org/core/journals/plainsong-and-medieval-music/article/abs/absent-first-gathering-of-the-chantilly-manuscript/921951FE17C2F22AAB64B5683F8B68D6) が現物を検査したファクシミリ編者のコンパス穿孔を報告しています。[表裏の原画像マニフェスト](https://api.irht.cnrs.fr/ark:/63955/fs75p4jleyf4/manifest.json) で音符の裏写り11か所を対応させ、局所的な丸い窪みと反対面の丸い暗部がおよそ同じ位置と確認。暗部は画像上22×23 px。1か所ずつ照合から外した最大誤差は原画像約13 pxでした。写真に写るこの点が編者の観察した同一の穿孔かは直接確認できませんが、**表裏に揃った丸い痕があっても、可動部はありません。**

## 手稿の写真で確かめたこと

- **f57v → f57r。** [花の中心](https://collections.library.yale.edu/iiif/2/1006187/1641,1343,200,200/200,/0/default.jpg)に小さな点。別の場所にある植物の裏写り10か所で表裏を位置合わせすると、[裏では緑に塗られた葉](https://collections.library.yale.edu/iiif/2/1006186/1207,1345,200,200/200,/0/default.jpg)と重なります。1か所ずつ外した最大誤差は原画像約20 px。候補が絵具で覆われるため、穴がないとは数えません。表に別の円盤の縁や指針は見えません。
- **f70r1 → f70v1。** [星の中心](https://collections.library.yale.edu/iiif/2/1006199/3912,1572,300,300/300,/0/default.jpg) は絵具の交差で、独立の軸穴や付け足した部材は読めません。折り目と葉の端から [裏側の該当範囲](https://collections.library.yale.edu/iiif/2/1006201/1570,1550,355,285/355,/0/default.jpg) は絞れましたが、現地の裏写りを共通目印にできませんでした。対応範囲は主に動物の塗りと重なり、白っぽい小点は表のどの点と同一か不明です。
- **追加の光学観察。** 公開された f70v1 の [多波長画像2種類](https://drive.google.com/drive/folders/1eBQ_JZ41zvTLMe4azInSahcof4XUzxBA) を、同じ面の絵や線13か所で位置合わせ。白っぽい小点の周囲は両方とも濃い絵具の領域です。反射・蛍光から作った擬似色で、2種類は同じ撮像系列です。透過で穴を検出する画像ではありません。クレジット：The Lazarus Project and The Chester F. Carlson Center for Imaging Science at Rochester Institute of Technology、Beinecke Rare Book & Manuscript Library MS 408 f70v1。[撮影の技術説明](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/)。

[Yaleが公開した保存調査概要](https://news.yale.edu/2016/10/31/mysterious-voynich-manuscript-reborn-facsimile-edition)や[折り葉の裂け・補修を扱った発表報告](https://resources.culturalheritage.org/conservators-converse/2012/05/16/40th-annual-meeting-bpg-afternoon-session-may-9-3/)からも、この2箇所の軸穴や留め具の所見は確認できませんでした。記載がないことを「所見なし」には置き換えません。機構の有無をそれ以上絞るには、同じ位置の透過光・斜光画像か、保存担当者による現物の記録が必要です。

## 再現

- PLAN.md、FACE_ANCHORS.md、ALIGNMENT_METHOD.md、LOCUS_LOCK.md に、先に固定した探索位置と観察基準。Chantillyの2面では同じ葉の音符の裏写り、f57の2面では植物の顔料の裏写りを使用しました。無関係の絵や斑点を合わせていません。f70は粗い葉形状の対応だけで、同精度とはみなしません。
- 「python sources.py --fetch」で写真を取得してハッシュ照合（curl と Python 3）。配布物に元写真なし。「--essential」は表裏の幾何を再計算するのに必要なセットを取得。
- 「python bleed_match.py | cmp - bleed_results.jsonl」および「python windows.py | cmp - projected.json」で照合と固定ROIを再計算（Pillow / NumPy / SciPy）。
- 「python inspect_dimple.py | cmp - chantilly_intensity.json」は写真の暗部サイズの閾値感度。同じコードで実物の穴の直径や深さは測れません。
- 「python msi_check.py ./review | cmp - msi-geometries.json」でEXIF回転込みの撮影間照合と確認用画像を再生成。各面の部材・絵具の現物判定は condition_results.json。測定の誤差は照合点を1個外したときの写真座標誤差であり、保存上の保証や計測機器精度ではありません。
