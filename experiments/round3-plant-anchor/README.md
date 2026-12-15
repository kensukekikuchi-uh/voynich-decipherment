# 根の図が似ることと、植物名が分かることを分ける

**結論。** f102r1 の下段左は f37v と具体的な描き方がよく一致する。ただし、これをマンドラゴラ、その隣をイヌホオズキとみなすと、あらかじめ選んだ中世写本 2 点ではどちらもその順に隣接しなかった。**図だけでこの2植物名や読める文字列を決める根拠は得られなかった**。写本一般でこの並びがない、または植物自体がその種ではあり得ない、とまでは言えない。

## どこで何を比較したか

- [Yale f102r1 下段の拡大](https://collections.library.yale.edu/iiif/2/1006251/2890,2190,2380,1280/1100,/0/default.jpg)と[全体（中央の面）](https://collections.library.yale.edu/iiif/2/1006251/full/1500,/0/default.jpg)を使用。左 #203 と [f37v](https://collections.library.yale.edu/iiif/2/1006147/full/690,/0/default.jpg) は、根の主枝が約5本で曲がること、根の上に小円の並ぶ襟があること、その上の丸い2枚の葉に柄が深く入り込むことが一致。根の彩色や枝の細部は違う。右 #204 と [f1v](https://collections.library.yale.edu/iiif/2/1006077/full/555,/0/default.jpg) は、平たく広い根・両脇に湾曲する枝は似るが、葉の付け根の切れ込みの深さや根の塗り方は異なり、#204 は下端で欠けている。左右を逆にすると、小円の襟・丸葉・根の分岐という組合せは一致しない。
- この対応は発見ではない。[Zandbergen 第19折](https://www.voynich.nu/q19/index.html)、[Stolfi f102r1](https://ic.unicamp.br/~stolfi/voynich/Notes/work/projects/voynich/Notes/100/work/Notes/040/html/f102r1.htm) が先に指摘。仮の同定は [第5折 f37v](https://www.voynich.nu/q05/index.html) と [第1折 f1v](https://www.voynich.nu/q01/index.html) に基づく。根が人の形に見えても、葉と花の不一致は既に指摘されている。植物片2点それぞれに確実に対応するラベルがある前提は置いていない。下端の筆跡やすぐ近くの文を名前扱いしていない。
- 比較先、方向、2番目の植物、雌雄のまとめ方を先に固定。判定は**次の別植物がイヌホオズキに当たる名前と図を持つか**。他のナス科ならよい、何ページか後でもよい、並びを逆にしてもよい、とはしなかった。1950年代以前にも出た複数の同定候補をこの検査で網羅したわけではない。

## 何が実際に次に来るか

1. **Morgan Library M.652、10世紀半ば、ギリシア語。** [103v](https://ica.themorgan.org/manuscript/page/186/143825) の雄、[104v](https://ica.themorgan.org/manuscript/page/187/143825) 上の雌と続き、**同じ104vの下は myagrion（館の同定は Ball Mustard）**。雌雄は手足が人に近く、頭の位置に葉が生える。f37v の背の高い茎・何段にもなる葉・最上部の3つの青い楕円という組合せはない。同館がマンドラゴラ扱いする別項でも、[107r 下の morion](https://ica.themorgan.org/manuscript/page/192/143825) の次は [107v のギョリュウ](https://ica.themorgan.org/manuscript/page/193/143825)、[314r 下](https://ica.themorgan.org/manuscript/page/507/143825)の次は [314v のケシ](https://ica.themorgan.org/manuscript/page/508/143825)。館の公開目録・図版に基づく。全ギリシア語本文の異名を網羅した調査ではない。
2. **British Library Cotton MS Vitellius C III、11世紀、古英語。** [57v のマンドラゴラ](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x00007b/full/842,1024/0/default.jpg) は犬の横に立つ人型で、茎の代わりに首から葉が放射状に出る。[58r の次の植物](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x00007c/full/807,1024/0/default.jpg) は枝の先に青い花が付き、[見出しを拡大](https://bl.digirati.io/images/ark:/81055/vdc_100059906237.0x00007c/2450,2450,2300,3600/1170,/0/default.jpg)すると古英語の læcewyrt と対応。現代英訳 [Anne Van Arsdall, 2023, §§132–133](https://www.routledge.com/Medieval-Herbal-Remedies-The-Old-English-Herbarium-and-Early-Medieval-/Van-Arsdall/p/book/9780367753795) は第133項を **lichanis stephanice（campion）** とする。イヌホオズキではない。

これは独立な2票を数える検定ではない。[Morgan の書誌](https://www.themorgan.org/manuscript/143825) はディオスコリデスのアルファベット順の版、[BL の書誌](https://searcharchives.bl.uk/catalog/041-001103006) は偽アプレイウスや偽ディオスコリデス等を併せた翻訳。個々の原図の独立性は保証できない。いずれも必要な順の陽性例ではないため、この2点の組合せを「独立した裏付け」には使わない。Yale 写本も同じ編集順に従うとは仮定していない。

## 再確認

事前条件は PLAN.md、SHA-256 154e6adfdac86b2a464a58bd5438b8bf3a82b6f1f4df6f21bfa28b7bf820ca5c。Python 3、Pillow、curl 使用。フォルダ内で `PLANT_CACHE=/tmp/plant-anchor python -B sources.py` を実行すると公開画像と目録を作業用キャッシュに取得し、sources.json と URL・SHA-256 を比較する。目録HTMLや配信JPEGは再生成で変わり得るので差があれば図版を開いて確認する。判定は上記の図とキャプションの目視で、自動同定ではない。画像ファイル、手稿の全文、第三者による転写の全体は同梱しない。
