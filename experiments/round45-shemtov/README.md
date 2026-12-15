# 第45段｜現存するヘブライ語薬名表に戻ると「一致」は残るか

**2項の一方は見出し全体を取り直すと一致しない。もう一方は音写の一部分が合うが、これを根拠に訳語を決められない。** 検査対象は[Scott Schechter 第17節の公表例](https://github.com/scott-schechter/voynich-decoded/blob/71f2f3c91e9113d285ab21e024f1dd70c1f43c44/publication/17-hebrew-hypothesis.md#L292-L304)。著者の公表例を選んだ再現実験で、ここからヴォイニッチ語の言語や筆者・宗教を推定しない。

## 1. 抽出データと原写本を並べる

[校訂本 Bosほか、2011](https://www.academia.edu/4782461/Medical_Synonym_Lists_from_Medieval_Provence_Shem_Tov_Ben_Isaac_of_Tortosa_Sefer_ha_Shimmush_Book_29_Part_1_Edition_and_Commentary_of_List_1_Hebrew_Arabic_Romance_Latin_In_cooperation_with_Martina_Hussein_Guido_Mensching_and_Frank_Savelsberg_Leiden_2011) の対象は、Shem Tov ben Isaac of Tortosa の『Sefer ha-Shimmush』第29書リスト1。参照写本の一つ [Vat.ebr.550](https://digi.vatlib.it/iiif/MSS_Vat.ebr.550/manifest.json) は14世紀の写し。資料全体の目録名だけでは区別できない。校訂本 §6.1.2の記載どおり、別の番号も鉛筆で併記されるので下方に記した葉番号で132r–153rのリストをたどった。下記の写真リンクはいずれも**中央の行**。文字は右から左。訳を当てる前に原綴りと分かちを検査した。

* [141r 右列の拡大](https://digi.vatlib.it/iiifimage/MSS_Vat.ebr.550/Vat.ebr.550_0285_fa_0141r.jp2/815,547,219,144/full/0/default.jpg)・[全図](https://digi.vatlib.it/view/MSS_Vat.ebr.550/0285)・校訂本p.240 Ṭet 2。アルメニア産の土の項の見出しは「טיט ארמי」。前行と同様に最初の3字があり、次の語との空きがある。[著者のJSON](https://github.com/scott-schechter/voynich-decoded/blob/71f2f3c91e9113d285ab21e024f1dd70c1f43c44/tools/shem-tov/shimmush-entries.json#L1996-L2004) はこの最初の語の末字から始まる形。ラテン諸字の見かけが似ているのではなく、**抽出項の先頭に2字分が欠ける**。著者の変換は Y を消さず、アレフ等を表す引用符は消す。抽出項 → `TRMY` なら `otaramy` に合うが、見出し全部なら `TYTRMY`、校訂者提案（נを加えた形）なら `TYTRMNY`。この2形は未登録語だけでなく既登録を含む全候補にも0。本の検索可能なテキスト層はヘブライ字が旧符号で崩れ、転字の順も乱れる箇所がある。原因を特定の変換工程とまでは断定しない。
* [147v 右列の拡大](https://digi.vatlib.it/iiifimage/MSS_Vat.ebr.550/Vat.ebr.550_0298_fa_0147v.jp2/747,1030,147,138/full/0/default.jpg)・[全図](https://digi.vatlib.it/view/MSS_Vat.ebr.550/0298)・同p.387 ʿAyin 15。タール／ピッチの項は「עטרן」。語頭アインの表記を規則どおり落とすと `TRN` は実際に得られる。異本 O の「עיטרן」（同頁校異27）は `YTRN` で一致しない。**原写本に見える子音を全部保持した一致ではない**。[JSONの当該行](https://github.com/scott-schechter/voynich-decoded/blob/71f2f3c91e9113d285ab21e024f1dd70c1f43c44/tools/shem-tov/shimmush-entries.json#L4128-L4135)は原典の行番号そのままではなく、一つ前の行までの収録項数にずれもある。項順だけを信用せず、字面の前後・対訳欄も確認した。

独立AI2読者は出所・語義・正解欄を供さず、指定した原写真の当該矩形3行ずつだけを読んだ。141rでは両者とも上2行の冒頭に3字状の形、中央に小さい字状の画、その後に空き、147vでは中央行は連続した群と末の長脚を報告。いずれも字種の全てを確定できていない。上の綴りの典拠は校訂本文であって、視認だけで全文を読めたという主張ではない。

## 2. 実際に写本にある形か

* [f99v.1 容器の赤い帯](https://collections.library.yale.edu/iiif/2/1006247/357,676,313,153/full/0/default.jpg)：Takahashi (IT) は `otaramy`、ZLは `okaramy`、RFは `@221;karamy`。著者付属転写はIT2a-nとバイト一致するため別票にはしない。伏せた2読者とも右の輪の候補は見るが、左側の輪は斑点に重なって確定しない。たとえ IT の形を採っても見出し全体との一致にはならない。
* [f1r.12 第3語](https://collections.library.yale.edu/iiif/2/1006076/975,1532,271,108/full/0/default.jpg) と [f8r.11 末語](https://collections.library.yale.edu/iiif/2/1006090/1850,2040,252,88/full/0/default.jpg)：3転写とも順に `otairin`、`otariin`。後半の短斜画と鉤の順序が違う。この2件の切片のみを追加で拡大した2読者も、前者は鉤の前に低い短画、後者は最初の短画の上方寄りに鉤を認め、個別の字種には保留を付した。それでも著者の規則では両方 `TRN` に潰れる。
* [f86v6.35 冒頭、中央の行](https://collections.library.yale.edu/iiif/2/1006229/5500,2428,826,124/full/0/default.jpg)：ITだけが第2群と `otar` の間に `otariin` も置く。ZL、RFにこの1群はなく、原画で見ると第2群の次は短い高字入りの群一つ、その次が低い連結字と8形を含むまとまり。伏せた2読者も切片右端の部分群を含めて5群を報告し、ITなら必要なもう1群を置けなかった。原画の書き直し・欠落の年代や経緯をこれだけから推定しない。

`TRN` にはこの2綴りだけでなく `torain / otorain / otoraiin / otarain` も該当する。既登録を含めると8種類。異綴りが実在することは2つの独立の語義を読めたこととは異なる。既知の対応箇所や別の固定語句を同じ規則で再現できない限り訳語は未採用。

## 3. 数え直しと版

[照合処理 Test 3](https://github.com/scott-schechter/voynich-decoded/blob/71f2f3c91e9113d285ab21e024f1dd70c1f43c44/tools/shem-tov-match.js#L315-L363)をPythonで再実装し、主版は別にNodeでも実装した。公開先のコードは実行せず静的データだけを使用。表示上の「子音一致」は文字体系間の言語学的な転字ではなく、記号と母音の削除を伴う文字列照合である。

付属4リストは667＋49＋13＋10項。フィールド名が正確に hebrew か、英大文字のみで3字以上か、重複しないかなどの条件で627。固定主版 71f2f3c9 は辞書4,063形、未登録3,617形、うち照合対象3,575形。転字の全形一致は0、子音列一致20組（異なる列は9種）、編集距離1の近似115組。[公開文の41＋161](https://github.com/scott-schechter/voynich-decoded/blob/71f2f3c91e9113d285ab21e024f1dd70c1f43c44/publication/17-hebrew-hypothesis.md#L294)とは数が違う。[辞書の公開変更履歴](https://github.com/scott-schechter/voynich-decoded/commits/main/tools/glossary-export.js)で初版から異なる辞書を5種類取り、照合処理とリストと主張の文書が各版で同一であることを確認。順に23＋128、23＋128、22＋127、20＋115、20＋115。手元の版にない状態は検証できず、**公開当時の実験の内部状態と同一とは断言できない**。上記2項の対象候補の集合は5版で変わらない。

## 追試

Python 3.12・Pillow、Node.jsとunzip。監査フォルダで実行。公開URLから対応するファイル名で別のデータ用ディレクトリに保存する。写真は再配布しない。圧縮されたままの入力をハッシュ照合するため、新規に再圧縮された配布物は不一致になる可能性がある。

```sh
python witness.py --list
export VOY_MARG_DATA=/path/to/artifacts
python audit.py | cmp - audit.json
python compare.py | cmp - compare.json
python witness.py | cmp - witness.json
node crosscheck.mjs "$VOY_MARG_DATA/71f2f3c91e9113d285ab21e024f1dd70c1f43c44.zip"
# 3575 627 0 20 115
sha256sum -c SHA256SUMS
```

audit.py の校訂本照合は、公開本文の該当箇所の短い旧符号列を手で切り分けて復元したもの。校訂本の自動再取得器ではない。witness.py は写真本体のSHAと矩形・直リンクを検査対象として記録し、目視の結論を自動化しない。PLAN.mdで対象を固定後に原画を閲覧。5版の再計算と別の実装は、主版の件数の相違を受けた事後検算である。

