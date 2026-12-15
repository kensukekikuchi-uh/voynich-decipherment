# 「ガリシア語の植物名」は、元写真と独立した史料から読み直せるか

**2024年の提案が f32r として載せた2図は、実際には f32v の第1行だった。** 一方の `Lirios` の図は、転写2版が `kcheodaiin` とする文字群の前半しか写していない。右に `aiin` 相当の筆記が続く。修正された葉の写真を2人のAIに匿名で見せても、`aiin` は両者に見え、手前の空白が語の境界かは両者とも保留した。**掲載された切片だけで独立の1語と見なすことはできない。** もう一方の `Liera` でも、左の文字群からの区切りに転写の差と写真上の不確かさが残った。

別の2葉で、提案が大文字Lに割り当てた「右に輪が一つある高字」の反復は確認できた。狭い対応表で2つの綴りを候補にできるが、植物名・語義は確かめられなかった。これは Alisa Gladyševa の[2024年論文](https://doi.org/10.55248/gengpi.5.0624.1511)の具体的読みに対する検査で、ガリシア語全体や、別に示された全体版の鍵の否定ではない。

## 1. 図を元の写真と照合

[著者の公開PDF](https://www.researchgate.net/profile/Alisa-Gladyseva/publication/381743668_The_Doorway_to_Deciphering_Methodology_and_Analysis_of_Successful_Decoding_Results_in_the_Voynich_Manuscript/links/673cca4a88177c79e835fa09/The-Doorway-to-Deciphering-Methodology-and-Analysis-of-Successful-Decoding-Results-in-the-Voynich-Manuscript.pdf) 14ページから、Figure 9–18 の**全10枚**を採った。Figure 1 は図9と同じ導入例の重複対照。別資料でない。同じ大きさの基準画像と前処理で、出版社の切片を、著者が指定した面とそれ以外の5面に移し、文字と地肌の形の相関を調べた。図の最上位候補が指定面にあり、相関0.72以上、次点との差0.09以上が[先に固定した位置照合条件](PLAN.md)。この相関は写真が一致する度合いで、読みが正しい確率ではない。

|掲載図|指定面|一位の面・相関|結果|
|---|---|---|---|
|1（重複対照）|2r|2r / .634|閾値未満|
|9|2r|2r / .672|閾値未満|
|10|2r|2r / .778|通過。f2r.8 冒頭2群|
|11|2v|2v / .913|通過。f2v.5 冒頭2群|
|12|2v|2v / .710|閾値未満|
|13|4v|4v / .836|通過。f4v.1 第3群|
|14|32r|4v / .672|不通過。指定面32rでは .514|
|15|32r|30r / .631|不通過。指定面32rでは .581|
|16|30r|30r / .621|閾値未満|
|17|13v|13v / .814|通過。f13v.1 第1群|
|18|13v|13v / .920|通過。同じ行の第4群|

図1と9は [f2r原図](https://collections.library.yale.edu/iiif/2/1006078/full/full/0/default.jpg) 冒頭に手動で対応づけられる形が見える。ただし、事前の画像基準には通らなかったので、上表の採択例を増やさない。図9のラベンダー読みは、写本の葉と挿絵を前にした発見例で、連続句を外部史料で同定したものでもない。

### 書誌の修正：32葉の表ではなく裏

本試験の結果を保ったまま、[同じ葉の裏だけ](REVERSE.md)を、同一の評価規則で追加照合した。図14・15 は [Yale f32v（画像1006137）](https://collections.library.yale.edu/iiif/2/1006137/full/full/0/default.jpg) 第1行に、それぞれ .791 と .766 で一致。いずれも他候補との差は .119 以上。図16を同じ f30v 対照にかけても新たに通過しなかった。全手稿を走査して都合のよい例を探した結果ではなく、図の面記載を確かめた追加検査であり、主試験の通過数は **5/10** のまま。

- 図14：f32v.1 第1群の前半、原寸2849×3769でおよそ x=703–883, y=442–549。開いた原稿では右側に文字が続き、[ZL](https://www.voynich.nu/data/ZL3b-n.txt) と [IT](https://www.voynich.nu/data/IT2a-n.txt) は両方とも全体を `kcheodaiin` と転写。独立AI2名は図を使わず続きの `aiin` を確認した。出版図の終点付近に短い空きは見えるが、拡大画像で約20 pxと、離れた明瞭な語間の約50 pxより小さく、ここが語間かは判定保留。原稿の空きが絶対にないと言うのではない。
- 図15：同じ行の原寸 x=1145–1304, y=426–544。通常 `kechy` と転写する部分に一致するが、直前の `chol` との間はZLがコンマ（不確か）、ITが分割。匿名読者2名もその境界は不明とした。図が切り取った範囲と、確定した語の範囲は別である。

## 2. 確認できたのは字形と候補まで

[匿名読取](READERS.md)では、本試験を通った5切片の各対象に、上の右に輪があり、左上の輪が明瞭でない高字（EVA k形）が見えた。2葉表裏は訓練に使った同一物理葉。残り3切片は別の2葉にあるが、うち2切片は同じ f13v の行なので独立な3葉ではない。**図中で著者が注目した字を、同じ字形としてもう一度読めた**という観察。元の原稿で k 形が書かれることと、そのラテン音価が L であることは異なる。

実際、4v・13vのP0本文で、つづりが明瞭な群の中には k 開始がZLの曖昧区切りを結んだ場合7/119、分割で10/149、ITで9/150ある。このうち確認された図の3群以外に4、7、6群ある。同じ `kchoy` は f55r.5 にも、`kchod` は f7r.9、f24v.15 にもある。利用した選択肢は[出力集合](test.json)の通り。図だけで見た共通高字から、語義を決めることはできない。

Fig.21 は一対一対応ではない。たとえば EVA d に似た2重輪は、表の b・s・u・v の列にあり、小さいC字形も c・e・i の3列にある。右輪一つの高字は Lの列にある。（最初の略号図のアルファ面事故と、訂正版の確認は[読取記録](READERS.md)。）

そこで、表にある部分対応を固定し、不明な結合画 `ch` だけ、同一葉の図11における著者の `kchor→liror` を仮に正しいと置いて `ch→ir` と補った。新たな葉に合わせて当て直さない。これは**同じ提案の内部で正当化した一条件**であり、今まで知らなかった対応を独立な史料で習得したのではない。

|保留側の群|図に添えられた読み|固定規則で起きたこと|
|---|---|---|
|4v.1 第3群 `kchoy`|Liroa|この狭い規則では liroa の1候補。外部の同語・同じ語義の確認なし|
|13v.1 第1群 `koair`|Lũair|loair / loanr。uへの開口形の混同と鼻音の無記を許す補助条件でサイズ4の候補集合に入るだけ。両者は当該写真で独立した鼻音印を確認しなかった|
|13v.1 第4群 `kchod`|Liros|lirob / liros / lirou / lirov。sだけ選ぶ根拠は別途必要|
|32v.1第1群の前半 `kcheod`|Lirios|12通りの一つだが、これは図の切片まで。右の文字を落とさない限り全群はこの綴りにならない|
|32v.1 の `kechy` 部分|Liera|lcira / leira / liira。訓練で固定した結合画の値のままでは liera は出ない。結合画の分け方などを変えれば別試験になる|

図13・18ではベンチ `ch` が離筆して `ee` に見える可能性もあり、採用した綴りはZL/IT共通部分で点検した。選択肢に入ることと、推定された語義で独立に確認できることは別。図の切片は本文全体の母音や文法を復元する方法を与えていない。

## 3. 独立の史料で何が確認できたか

|論文が参照した史料|原文側で確認した箇所|確認できないこと|
|---|---|---|
|Damián Carbón『Libro del arte de las comadres』1541年|[1541年マヨルカ刊本の書誌](https://data.cervantesvirtual.com/manifestation/255236)。Hispanic Seminary の[校訂転写の索引 f58r](https://www.hispanicseminary.org/t%26c/med/cbn/c82.htm)に `lauandule sticados`。全文転写の配信URLはこの環境では503、所蔵刊本のページ画像を当該語まで目視できていない|この16世紀刊本の語形を、15世紀前半の同じ言語の `lavanda` または `lavanda grand` と扱うこと|
|Alfonso X の Cantiga 24（13世紀）|[Andrew Casson 版](https://cantigasdesantamaria.com/csm/24)の標題に `lílïo`、歌本文に `liro`。さらに[エスコリアルE本の写真 E094](https://www.pbm.com/~lindahl/cantigas/facsimiles/E/094.html)（画像1724×2849、原寸x=902–1310・y≈866–922）で `de liro semellança` と読める。ここは花がユリに似ているとする奇蹟譚。[Oxford の原典目録](https://csm.mml.ox.ac.uk/index.php?p=poemdata_view&rec=24)に E24・T24・To17|ユリという語の実在は確認できるが、そこから `liror`、`liroa`、`liros`、`lirios` の提案された各意味や `liror grã` の隣接は確認できない|
|BNE MSS/3338『Flor de las yervas』|[Pensado Figueiras の校訂](https://doi.org/10.3406/alma.2017.1232) p.315（[公開著者版 PDF 75ページ目](https://www.researchgate.net/profile/Jesus-Pensado-Figueiras/publication/330180398_El_glosario_Flor_de_las_Yervas_BNE-3338_Estudio_y_edicion_critica/links/5c31bbfb458515a4c710b14d/El-glosario-Flor-de-las-Yervas-BNE-3338-Estudio-y-edicion-critica.pdf#page=75)）が `Lazon` 見出しと水草の同義語、葉替わりのf143vaを転写。校訂の `nenufar` は原本では `venufar`。項目は f143rb 末尾から f143va 冒頭へ続く。記事の f143va だけでは見出しの始点を含まない。[現存写本の目録](https://philobiblon.cog.berkeley.edu/ui-fg/es/item/Q1088440)は16世紀初めの可能性を記し、中世素材の年代と筆写年代は別|切片にないと著者自身が角括弧にした z を、独立にその位置から読むこと。この史料の画像配信は開けず、根拠は校訂版|
|同写本 f187r の `olio de luna` と Penn LJS 419|[別の同写本校訂](https://recyt.fecyt.es/index.php/RLM/article/download/74044/44985/236182)は **187vbから**なので、f187rを網羅しない。[Penn所蔵目録](https://hdl.library.upenn.edu/1017/d/medren/9958047623503681)の公開先を試したが、当該4面の原画像は取得できなかった|両原稿の当該箇所は未確認。検索できないことを語形や植物が存在しない証拠にはしない。論文が照合する月光の語 `lũar` も、植物名としての綴り `Lũair` の実例ではない|

比較資料の植物名が似ている例はあるが、ヴォイニッチ写本の2箇所で**同じ語順の複数語を読めたと確認する独立した原文はない**。本試験で残ったのは位置の訂正、字形の再確認、読みの候補の境界である。

## 再実行

本フォルダは本文・画像を再配布しない。元PDFや写本画像は [match.py](match.py) が URL・SHA256 を固定して読む。[positions.json](positions.json) は写真全候補、[reverse.json](reverse.json)は別面確認、[cases.json](cases.json)は葉位置と転写、[test.json](test.json)は候補・対照・完全一致位置。周辺プロジェクトの round12-hannig-terms/study.py と round5-face-repeat/triples.py がZL/ITを取る。他のPythonコードは変更しない。

Python 3、Pillow、NumPy、SciPy、PyMuPDF、初回取得に curl、文字表の取り出しには Poppler の pdfimages を使用。キャッシュは GLAD_CACHE で指定。キャッシュにない場合は `--fetch` を付け、固定されたバイト列が返ることを確認する。一部の画像は以前取得した尺（f30rとf30v 555px幅）を使用。仮読写真は [prepare.py](prepare.py)・[extra.py](extra.py) と入力バイト・座標で復元できるが、prepare.py の KEY.png は使わず、本文PDFから `pdfimages -png g.pdf prefix` の `prefix-027.png` を使う。

```sh
set -e
sha256sum -c SHA256SUMS
for f in START LOCK READER-LOCK REVERSE-LOCK EXTRA-LOCK TEST-LOCK; do sha256sum -c "$f"; done
python -B match.py
python -B reverse.py
python -B test.py
```

`REVERSE-LOCK-before-sha-fix` は、別面資料のSHAを転記した際に、直前の終了コード 0 を一文字混ぜて採点結果の保存前にチェックが停止した版の履歴。その値を直しただけで照合条件は変えていない。第三者のタイムスタンプではない。
