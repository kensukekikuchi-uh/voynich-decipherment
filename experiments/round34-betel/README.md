# キンマを表すとされた6箇所で、どこまで同じことが確かめられるか

**再現したのは6面にある同じ綴りと、公開規則が出す音列。キンマという意味は確定しない。** f23r と f23v は同じ葉の表裏なので6面は物理的には5葉。6つの語はいずれも絵の中の札ではない。葉の形で植物名を確定する試験は、標本名の分かる対照で先に行った段階で区別できなかった。

出典は [K.S. Basra の公開稿 V7](https://zenodo.org/api/records/20198001/files/paper_v7.md/content) §7.4、§8.0–8.6。[配布目録](https://zenodo.org/api/records/20198001/files/MANIFEST.md/content) の現行DBはハッシュ冒頭 9de4c703 だが、同じ [Zenodo の配布物](https://zenodo.org/records/20198001) に入っている V4 アーカイブのDBは 947e429d。著者が §8.6 で案内する CANONICAL_PLANT_IDENTIFICATIONS.md は、そのアーカイブ（内部の別ZIPも含めて）とV6補遺のファイル名にない。今回は [V2の旧規則](https://zenodo.org/records/20023733) から別途実装した V17 と、配布された旧DBでの検算。別版のデータベースに関する断定はしない。

## どの記録を読み直せるか

* §8.6 の列挙通り、ZL の [f11r.1](https://collections.library.yale.edu/iiif/2/1006096/full/full/0/default.jpg)、f20v.5、f23r.6、f23v.6、f50r.3 と [f99r.15](https://collections.library.yale.edu/iiif/2/1006246/full/full/0/default.jpg) に単独の `tshol` がある。H と ZL・IT・VT・RF の公開転写でも同じ6面に出現し、曖昧なコンマを保留・分離・連結のいずれにしても変わらない。これらは同じ本の転写で、独立の並行本文ではない。著者が候補発見に使った語を再現したもので、未知の面での予測でもない。
* 旧DBでは6件とも V17、V20 ともに `tamula`、訳欄にもキンマが付く。5件は HERBAL で全て行頭（ZLの段落境界記号にも接するのが4件）。残る PHARMA f99r は本文行の転写上5語目、手前に欠け注があり物理的な語数は不明。複数の植物画のうちどの絵を指すか、この語からは指定できない。著者本人も §8.0 では全ての図に見出しが直接対応するとはしていない。
* 旧DBの区分は上記の一致を数えると**2区分**。§8.6 の4区分は未再現。ほかの形を加えるとどうなるかも下表に示す。特に f7v.1 と f18r.2 にある `otshol` は変換すると同じ `tamula` だが、訳欄は根を含む複合でキンマとしない。この音列だけで語義は一意にならない。
* 別の主張である §8.1 [f8r冒頭](https://collections.library.yale.edu/iiif/2/1006090/full/full/0/default.jpg) は、公表5転写で `pshol`。同じ規則では `pamula` となり、旧DB上この面の V17 完全一致もキンマの英語訳も0件。別の読みへ合わせて文字を直してはいない。
* §7.4 で挙げる別形は f99r.32、上から第3段の容器の帯に対応する。転写上の `tsholdy` は V17 で `tamulada`、旧 V20 欄には変換前の `tsholdy` がある。赤い器の中に一群の文字がある点は別の2読者が画像のみで一致したが、中央の丸以外の画は淡く、全綴りまでは独立に再現できなかった。容器に文字があることは、中身を特定したことではない。

|旧DBを検索する単位|出現|面|HERBAL / PHARMA / ASTRO|
|---|---:|---:|---:|
|EVA全形 tshol → V17全形 tamula|6|6|5 / 1 / 0|
|V17全形 tamula のみ|8|8|7 / 1 / 0|
|EVA の一部に tshol|15|14|11 / 2 / 2|
|V17 の一部に tamula|15|14|11 / 3 / 1|
|V20 の一部に tamula|14|14|11 / 2 / 1|
|意味欄に英単語 betel または Piper betle|8|7|5 / 2 / 1|

他区分はいずれの数え方でも0。V20欄にない項目は V17 値で補完しない。下3行は紛らわしい集計方法の比較であり、それぞれの語が同じ物を指すと仮定しない。

## 語の読みと意味を分ける

[V7 §8.4](https://zenodo.org/api/records/20198001/files/paper_v7.md/content) では著者自身が **b** 入りの `tambula` も挙げている。[Digital Pāḷi Dictionary の配布データ](https://github.com/digitalpalidictionary/dpd-db/releases/tag/v0.4.20261124) では長短だけを畳むと tambula・tambūla の2つの見出しがあり、tamula は0。この辞書の見出しに限る。現地で別の綴りがなかったという意味ではない。

[1900年版 Abhidhānappadīpikā](https://tipitaka.lk/library/1757) 刊頁81 §589（PDF94）の英語 Betel の行では、左にシンハラ語 bulat-væla 型、中欄に nāgalatā と tāmbulī 型が並ぶ。英語を見せないで読んだ2人は **mb** の両子音で一致。長短・語尾を確定する必要はない。別の [Ruvanmal 版](https://tipitaka.lk/library/1758) 刊頁39 §219（PDF53）の同じ英語の行も、現地の見出しは bulat-væla 型。表記比較に使える刊本であり、15世紀の発音を直接観察したものではない。

そこで著者の §4.19に記された規則 W4 の根拠を戻って調べた。[Wickremasinghe, Epigraphia Zeylanica I](https://zenodo.org/records/1327580) 刊頁15–16（[PDF40–41](https://zenodo.org/api/records/1327580/files/EZ%201904-12.pdf/content#page=40)）第4則は、子音連続の先頭にある**鼻音**の脱落。例は Ānanda → Ānada。mb から m を**残して** b を落とす変化とは逆である。これは別の音変化や方言を排除する根拠にはならない。ただし当該引用だけでは文字の差を説明できない。さらに旧DB全36,633件で V17 の非空36,609件、V20 の非空36,632件のいずれにも b 自体が出ない。たまたまこの1語で b が出なかった事実を独立な語源の裏付けとはできない。

## 植物の既知標本で先に照合した結果

[Kew の記載](https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A680605-1/general-information) をもとに葉縁、長幅、付け根の切れ込み、先端、左右差、葉の付き方の6点を固定。Hermann がスリランカで採ったロンドン自然史博物館の4標本を使用した。キンマ2点のタイプ指定は [Turner 2026、Piper betle 項](https://onlinelibrary.wiley.com/doi/full/10.1002/tax.70157)。名前を伏せて別の2読者が、歴史資料の挿絵・手稿の未特定図も加えた計18図を採点した。

|標本|匿名番号|Aの該当形質数|Bの該当形質数|
|---|---:|---:|---:|
|[キンマ 標準とされた標本 BM000621919](https://www.gbif.org/occurrence/1056014309)|18|4|4–5|
|[キンマ 同じ採集の別標本 BM000628049](https://www.gbif.org/occurrence/1056814381)|02|3–5|5|
|[同属の別種 Piper longum BM000628063](https://www.gbif.org/occurrence/1055658287)|17|3–6|1–6|
|[ダイジョ Dioscorea alata BM000621588](https://www.gbif.org/occurrence/1057269720)|12|4–5|4–6|

範囲は、見えた形質数と、不明を全て該当としたときの上限。**キンマ以外のダイジョでも両読者で4形質が見える。** 名前を知っている標本の段階で区別できないので、当初の取り決め通り手稿の植物種を決める採点には進めなかった。これは図が別種であるという判定でもない。標本と彩色画・印刷画は別媒体で、保存による欠損や図式化を含む。標本画像の権利者は The Trustees of the Natural History Museum, London、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。複数標本のある台紙から指定範囲を切り出し、縮小・モノクロ化し注記を覆ったローカル観察で、配布物には画像自体を同梱しない。

## 追試

冒頭の PLAN.md、写真の方法を決めた PROCEDURE.md、読者記録 READERS.md の順に参照。外部タイムスタンプやデジタル署名ではなく、ローカルで変更を検出するハッシュ。比較用の実在形は §589 と W4 の確認時に追加した説明で、事前の2見出しの一致基準を変えていない。

本フォルダから Python 3.11+ で実行。初回は公開資料を入力用フォルダに保存。SQL は同梱の外部コードを実行せずデータベースだけを読み出す。計算は audit.json と judged.json を上書きする。写真を見ない再集計では目視時に凍結した raw.txt を使う。

```sh
export VOY_MARG_DATA="$(pwd)/inputs"
python -B fetch.py
python -B audit.py
python -B judge.py
sha256sum -c SHA256SUMS
```

原画も確認するには以下を追加（Pillow 13.0.0、PyMuPDF 1.26.6、Linux 上の DejaVu Sans を使用）。公開サイトの差し替え、フォント・画像ライブラリの違いではハッシュが変わり得る。prepare.py は全点の画像ハッシュと匿名番号が一致しなければ失敗する。Rheede VII 図15・16（PDF39・41）は媒体の違う参考であり、現代の同種・別種を決める正答群には含めていない。

```sh
python -B fetch.py --visual
python -B prepare.py
(cd "$VOY_MARG_DATA/m34anonymous" && sha256sum Q*.png) | diff - anonymous.sha
```
