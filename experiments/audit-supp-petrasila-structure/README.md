# R61追加監査：地図上の Petrasila と手稿の読みを分ける

**同じ位置の刻字は、1570年・1579年の刷りでは f、Zürich の1595年頃の刷りでは長い ſ。** 後者の Petrasila は、2017年稿が提案した綴りの実例。ただし手稿の該当字が普通のEVA f か、同じ場所を指すかは未確定。同じ検査を当てた他の5位置から、2系統の史料が裏付ける新しいイタリアの実在都市は0件。

元 `round61-petrasila` の SHA256SUMS 自体は `54ab15e50132de0506ec2596b438e449220ee0491ee5d7dbf79fc1846549940b`。9/9ファイルに一致し、結果JSONと匿名2枚のバイトを再現した。公開35入力の固定SHA、索引・格助辞を除かない綴りの境界・同面対照・UD内の語位置を別実装で照合。元173件とは別の追加点検。

## 印刷・板・地名の三つを区別

|資料と年代の根拠|図柄の別|D3の現物|
|---|---|---|
|[1570 Rumsey側の資料番号10000.073](https://www.davidrumsey.com/luna/servlet/view/all/where/Italy/when/1570?sort=series_no)、[Project Voxの原図出典と1570書誌](https://projectvox.org/?attachment_id=3147)|初期板#117、右上SERVIAあり|Cosenzaの下、Spesanoの左に Petrafila。中間に左右に出る横画|
|[University of Washingtonの品目56](https://digitalcollections.lib.washington.edu/digital/collection/maps/id/56)、固定の[品目メタデータ](https://digitalcollections.lib.washington.edu/digital/api/singleitem/collection/maps/id/56)で刊行1579、G6710 1579 O7|同じ初期板#117の別刷り・別着色。右上SERVIAあり|同じ近傍の配置、Petrafilaの字に同じ横画|
|[Zentralbibliothek Zürich EE 6](https://www.e-rara.ch/zuz/content/titleinfo/26628917)、[p.190](https://www.e-rara.ch/zuz/content/zoom/26629096) とIIIFで[1595]、Antwerpen・Plantin も補記|後継板#118、右上SERVIAなし|同じ近傍の Petraſila。中腹の独立の横画なし、長いsの形|

見直しは既知の図と場所を照合したもので、匿名票の追加ではない。私は初期板の匿名シートを読んだ一人。匿名読影は初期板2者・後継板2者、各11の選んだ対照に一致。後継板の一人は公刊候補を事前に知っていた。一定の印刷形と比較するための校正で、写本のfに音価を付ける試験でも、すべての印刷体で判別可能という証明でもない。字の横画と綴りの関係は[初期板のD3索引](https://orteliusmaps.com/topnames/ort117.html)／[後継板のD3索引](https://orteliusmaps.com/topnames/ort118.html)とも一致。資料を区別する板の番号はCartographicaのもので、刊記の年や別の書誌参照番号と同一視しない。

[板の書誌118](https://orteliusmaps.com/book/ort118.html)では後継板の掲載は1584年ラテン語版から。[板の書誌117](https://orteliusmaps.com/book/ort117.html)にはさらに遅い旧板使用も掲げる。**1584は後継板の登場、[1595]は今回見た実刷りの所蔵館推定。** 1579は別刷りであり別史料系統ではない。同じ地名の由来、16世紀より前の有無、公刊稿の作者が見た版は推定しない。

## 分母と六位置の検査

[Museo GalileoのFra Mauro都市ページ](https://mostre.museogalileo.it/framauro/it/esplorazione-interattiva/lo-spazio-geografico/citta.html) の見出しは「1296都市」、固定の公開都市GeoJSONは1,293地物（すべて名称欄あり）、正規化した全形は1,262種、区切り要素は1,309種。差3の理由は資料から確定しない。**照合の母数は1,293地物**で、15世紀イタリアの都市網羅リストではない。Orteliusの表は初期板1,376行／後継板1,359行。題画内の文字・度数・方角・尺度等を外し、地名・地方・島・山など7分類の1,353／1,337行を採点（全形1,284／1,269種、うちPlacenames行は1,123／1,120）。行数・全形の種類・切った要素数は別で、二つのOrtelius板は独立した強い追認に数えない。

[2017年稿 §4.9](https://www.academia.edu/32318184/Possible_key_to_the_Voynich_manuscript_2_0) の2仮名と残り4位置を分けた。[Stolfi 16e6](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) を著者は挙げるが、H欄を主軸に固定したのは元実験側。字幅の不明を語義で埋めず、著者の表1–2の一部を満たす緩い必要条件だけを比較。長短とアクセントは折り畳み、見えないa/e/i/oの余地は残すが、u・yを任意に捨てたり判読不能や番号付き拡張記号を勝手に他字へ書き換えたりしない。別実装は挿図タグも境界として扱う。指定六位置の読みと対照の件数に差はなかった。

|位置|H欄に固定した検査語|全形一致|同面対照の全形一致／変換可能|
|---|---|---|---:|
|f36r.1 頭|pchafdan|後継板の Petrasilaのみ|0/1|
|f14v.1 頭|pdychoiin|地図0。著者の提示文字列 faliscorio 自体は条件を通る|0/0|
|f24v.1 末|okokom|0|1/12|
|f47r.1 頭|pchair|0|0/2|
|f47r.8（第2段落3行目）|chtchyf|0|1/4（別に g 非対応1件）|
|f113r.1 頭|pchesfchy|0|0/10|

Petrasilaが通りPetrafilaが通らないのは、提案の表でEVA f に割り当てたのがs/ssだからである。f36r.1の段状の柱と小輪を通常のfと一意には読めず、ZLとRFでは同位置が拡張記号（@151;／@146;）。このため地図の綴りが一致しても手稿の字と意味の肯定にはならない。f47r.8はHの終端にf、C/Fの次群に高字、ZLは別記号、RFはコンマを伴う。候補の割り方を変えた高字ありの群も0。高字を落とすと、例えば `char` はOrtelius側でcarara、Fra Mauro側ではotrarという**違う綴り**に各々当たるが、位置の当該語全体でも同じ都市でもない。

同面・同じEVA長・高字ありの対照は30位置のうち29変換可能。通常の全形一致2/29は `ckheod` → Torchula、`chokain` → Crovatia、いずれも両Ortelius板（後者は国・地方欄）。母音を外す感度では対照全形5/29で、同じ `okaiin` が別の2位置を占める。両史料のBadiaが同一の町であることは判定していない。主対象の6位置には、母音を外す・要素に分ける感度でも新しい一致なし。f14vには対照が0で、希少な候補を強く否定する比較としては薄い。辞書でFalisc-と地名を作れる接尾要素を機械的に組めても、faliscorio自体の見出しや使われた地名の証文、著者の辞書版やプログラムの一致ではない。

## 2017年の鍵と2024年の続語探索

[2024年 §4](https://www.academia.edu/118585077/Note_on_the_Voynich_Manuscript_2_14) は同じ位置でPetrasilāを掲げるが、**公刊転写の冒頭表記は2017年 `pchafdan`、2024年 `peeafdan`**。写本の字が変わったわけではない。直後は2024年 `qorain` → Cūrō、次に aegrōsōriam。2017年表2の `ain` は長いiで、凍結した必要条件では `qorain` がcuroを通さない。2024年表2は `ain` を長いoに変更。二つの版の成功に同じ字列や変換を足さない。

同じUD Latin 5資料の訓練／試験10ファイルは、整数IDの構文上の903,662位置（UPOS=PUNCTの101,385を引くと802,277）。大小と母音の長短を折り畳んだcuroは2位置（PROIEL訓練の文77780・78657）。petrasila、aegrosoriam、faliscorio、petrafilaは0、文内で対象各2語が連続する例は句読点を挟まない場合も無視する場合も0。時代・ジャンルに偏りのある限定標本で、語の不存在、ラテン語全体、2024年版の全変換を否定するものではない。

## 再実行

本パックは独立コードと監査結果のみ。一次画像、索引全体、作者の本文は同梱しない。元パックの `sources.json` が公開バイト・用途・座標参照を示す。Python3.12.16、lxml6.1.1。元の匿名画像作成だけPillow13.0.0を使用した。以下は本パック内から実行し、一時ファイルにのみ書く。元の再計算は記載の別出力に書き、元資料とGitは不変。

```sh
python3 -B audit_recount.py /path/to/round61-petrasila /path/to/inputs > /tmp/r61-recount.json
cmp /tmp/r61-recount.json independent.json
sha256sum -c SHA256SUMS
```
