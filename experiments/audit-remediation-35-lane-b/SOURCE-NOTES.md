# 原資料と留保

## A024｜Hannigの語とf8r・f2vの位置
- 元論文PDFの物理頁56（印刷55）、Voynich-1.01の該当スパンをPyMuPDFで抽出し、フォント用の符号列と隣の著者の読みを分離した。最後は私用領域 U+F02A で、著者側の発音行の `?` と同じではない。Yale原図2面、[IVTFF仕様](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf) 22/24頁、GC/ZL/ITの指定版をハッシュ照合。
- [f8r](https://collections.library.yale.edu/iiif/2/1006090/full/full/0/default.jpg) の大きな葉身の下、段落中〜右の指定位置は3版で `Pt`。最後の同一群の枠 [1735,2080,2110,2235] の上と葉身側の保守的な限界 y=1600 の差は480px。二字高の上限310px超で、明瞭な指示線も見えない。[f2v](https://collections.library.yale.edu/iiif/2/1006079/full/full/0/default.jpg) では8ロケータがすべて通常本文 `P0`。葉の見た目や薬草名ではなく版・役割・位置で照合。`same_role_pairs=0 / score=null`。別葉の語を探して不一致だったわけではない。

## A129｜f1r三列表
- 2014年撮影の2帯の16bit TIFFと処理画像は `inputs.json` のSHAで一致。旧2読者の結果は、同じ行と取れる上部で中央の確定対応0。執筆時の暗号鍵である証拠は別。処理画像の視認性と音価を同一にしない。
- [Davisの2024年公開報告](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/)と、同じ撮影資料を再処理した[2026年公刊の第2読者報告](https://www.thevoynich.org/resources/readers/collection/hartlieb_deep_dig_2026-10-01/msi/F1R_24_LETTERS_SECOND_READER_2026-10-03.source.html)を区別。後者は右の23字＋第24行の点／左の1行ずれを報告するが、中央の第1行と8つの弱い行でEVAを確定せず、中央が左と対応するか右かも弱い判断。中央読影の先行情報への露出が同報告に明記されており、新しい盲票として追加しない。
- 元 `gate` の暫定表全採用でも、固定10語の60字中で左46字、全綴り2語。右29字、全綴り0語。採用条件は四語以上等。文字列の全行を左右どちらかの列へ対にする根拠が得られていないため、星座札等を読む試験は開始していない。

## A133｜f57vとf70r1の軸・部材候補
- [f57vの花中心](https://collections.library.yale.edu/iiif/2/1006187/1641,1343,200,200/200,/0/default.jpg)、[反対のf57r](https://collections.library.yale.edu/iiif/2/1006186/1207,1345,200,200/200,/0/default.jpg)、[f70r1の中心](https://collections.library.yale.edu/iiif/2/1006199/3912,1572,300,300/300,/0/default.jpg)、[f70v1の背側候補](https://collections.library.yale.edu/iiif/2/1006201/1570,1550,355,285/355,/0/default.jpg)の公刊体裁を分離した。f57裏の投影は10点、最大の一個抜き誤差19.79px、塗られた葉と重なる。f70は共通する内部目印がないので裏を粗く絞るだけ。既存R13/R14登録13点はf70v1同士の対応で、f70r1↔f70v1の精密対応ではない。
- [公開生データf70v1フォルダ](https://drive.google.com/drive/folders/1gF285YDP_XIlCmwwJxjxF0zERwKKBkyu)に [TX940IR_046_F.tif](https://drive.google.com/file/d/1J7fq_XWqxcs7-b08SoSyGvSGg9NS1c70/view)（透過）と `MB940IR_012_F.tif`（反射）が別にある。日時点のTIFFの通常ダウンロードはHTTP 200でも配布上限HTML（2,040 bytes）で、TIFFのbytes/ハッシュは未取得。フォルダのラベルと配布ページを資料の存在の根拠とし、画素を採点したとはしない。配布上限は迂回していない。
- [Voynich Atlasのf70v1透過の表示版](https://voynichatlas.com/assets/img/msi/voynich-f70v1-tx.jpg)は観測対象の背側に属する低解像度JPEG。保存した同画像はSHA `6d24fa25f3258a76cbd7b1e56e6b7ebc3f0da00766d343aa0cf0d79cccfcb52b`。月名を扱った別実験で位置合わせに足りず、本件へ判定値を流用しない。
- Ashmole 370 f25r / Ashmole 789 f363r-v に現存部材の陽性対照。Chantilly 564 f11r/vで丸い痕と可動部を区別（同一の実測穿孔との同定は別）。現存部品の見えなさと、消失した痕跡・穿孔の有無は別。両対象の穿孔は引き続き未採点。

## A141｜欄外の参照先
- [CSNTMのGA 545（Michigan MS 30）](https://manuscripts.csntm.org/Manuscript/Group/GA_545)と[館の記載](https://images.csntm.org/Manuscripts/GA_545/GA_545.pdf)で個体を照合。CSNTMの確実に閲覧できる該当部の画像は幅234px。Münster NTVMR別経路でも、Canon Table前置部分11枚（外部サロゲート20～120）を得たが全て160×240px。該当行の小字を安定に採点できず、Michigan f2vの館公開高解像度はCanon IIで、必要なI・VIではない。別館の同型索引という陽性値をMichiganの同一冊子に帰属させない。
- 固定したChicago MS 727のf7r、f8rの索引2行についてMichigan f119r/vのマルコ欄で2/2。取り違えの対照0/2、同じ指定行の別福音書欄0/4。これらの分母は指定した2行だけ。
- Yale MS 408 f66r のZL `.L0` は15語枠＋34単記号枠。f11v 再計算は本文 `.1,.2,.3,.4,.6,.7` の6件の `P0`。`dd` を含む確定した並びは第5 P0行（`f11v.6`）の `ddycthor` だけで、`dd` を独立語として見つけたわけではない。「f11vの行5」という描位置の説明と、IVTFF ID `f11v.5` は異なる。図や札への明示紐づけおよび独立した第2の索引がないため参照鎖の主試験は未成立。

## A157｜植物図の出典
- [Princeton Garrett 583H](https://digital-collections.princeton.edu/i/work-botany-arabic/item/159ba3f9-feab-49dd-bc71-ca08995006d9)（旧識別子2801pg40q）現行目録の年代1700–1767と、同館[2009年の紹介p.15](https://nes.princeton.edu/sites/g/files/toruqf1136/files/resource-links/nes-newsletter-vol-2-2_2009.pdf#page=15)の15世紀表記を区別。正式な年代訂正が行われた時点や制作年代そのものを確定しない。
- Bax図20の右は[Leiden Or.289の複製](https://commons.wikimedia.org/wiki/File:Or._289.pdf)359頁＝鉛筆の葉番号177aに画像特徴が一致。同館の[Or.289 f44a確認資料](https://www.leidenspecialcollectionsblog.nl/articles/greek-learning-in-the-arab-world-the-materia-medica-of-dioscorides)から葉番号の対応を別に確認。隣接本文の項は「Tithymalosの第2種（雌）」、黒ヘレボルスの項は175a/b。画像がどの項にあるかと植物そのものの同定は別で、手稿の語義には移せない。

残る3件のソフトウェア・原画再計算の範囲は `REPLAY.md` を参照。
