# 手稿の1語から、薬草名までのどこが確認できたか

**紙面上の字・並べ替え・辞書の意味が、条件付きでつながったのは f37v の1例。** ただし著者がすでに選んだ場所で、文字の区切り方を変えると消える。他の例から同じ手順で別の植物を安定して言い当てられる証拠はまだない。

検査対象は Edith Sherwood と Erica Sherwood の [The Voynich Botanical Plant Names Decoded（公開記事の保存版）](https://web.archive.org/web/20240122162559id_/http://www.edithsherwood.com/voynich-botanical-plant-anagrams/)。手稿の記号を「AVA」という文字表でラテン字に置き換え、それを並べ替えるとイタリア語名になるという説。ここで使う「EVA」は元の記号の形を電子的に転記する別の表で、音を表すわけではない。

## 1. 著者が例に挙げた2つの名

|段階|[37葉裏、上から2行目](https://collections.library.yale.edu/iiif/2/1006147/870,565,955,218/full/0/default.jpg)|[47葉裏、下の段落の3行目](https://collections.library.yale.edu/iiif/2/1006167/705,2500,1100,240/full/0/default.jpg)|
|---|---|---|
|先に固定した予測|1語 orchochor|1語 choldain|
|主転写 ZL3b|4語目に一致|4・5語目の chol と dain。**1語ではない**|
|読みを置き換える|o・r・ch・o・ch・o・r → orcocor|ch・o・l ＋ d・a・in → coi ＋ ban|
|1–3語の窓で同じ文字順を作れる面|1面|5面|
|順序を不問にすると|1面|8面|
|[Florio の1611年辞書](https://leme.library.utoronto.ca/lexicons/299/)にある、同じ字をすべて使う見出し|corcoro だけ|bacino、bianco、bocina|
|著者の英語名を辞書で引けるか|[Córcoro の項](https://www.pbm.com/~lindahl/florio/search/138r.gif)に Pimpernell とある|[Biánco の項](https://www.pbm.com/~lindahl/florio/search/075r.gif)は白・色や魚、貨幣などで、Lungwort とは書いていない。同辞書でその英語名が出るのは [Lucernále](https://www.pbm.com/~lindahl/florio/search/305l.gif) と [Polmonária](https://www.pbm.com/~lindahl/florio/search/403r.gif)|

単純な見出しの抽出条件は下記。古綴りの英名は現在の植物分類上の種を一意に指すとは限らない。また、同時代や別の地方の呼称を否定する検査ではない。**Florio の辞書は手稿の羊皮紙が作られた時期より後の資料**で、手稿がその語を使った証拠ではない。

### 転写の違いと空白

- 37葉裏は RF でも同じ。一方 IT と VT は **oscho.chor**。途中に空白を置き、さらに2字目を r でなく s とする。空白だけを消しても orcocor に戻らない。候補を教えず写真だけを渡した読者は or,cho,chor と読み、r の方を支持したが、2つ目の小さな隙間は直後の語間とほぼ同幅。1語かは未確定。別転写間の一致数を独立の票としない。
- 47葉裏は4転写とも chol.dain。写真からも隙間は約34px、前の2つの語間はおよそ39px・45px。著者は一般に複数語をまとめることを認めており、2語としてなら再現可能。d の後の短い線を1本多く読むと daiin → bam となり、文字の内訳が変わる。具体的な読みと座標は [PLATES.md](PLATES.md)。
- 2例に関する著者の本文を取得したが、その2面の個別の注釈図は保存先から取得できなかった。著者の意図した厳密な場所を確認したのではなく、**公開された文字列を実際に作れる場所**を調べた。

## 2. 第2頁の別の9例で同じ表を使うとどうなるか

[第2頁](https://web.archive.org/web/20190721033325id_/http://www.edithsherwood.com/voynich-botanical-plant-anagrams/index.php?page=2)の10例中、文字表を作るときに使われた f4r を除く9例すべてを固定。9例の正答欄を見せず、字母の画像25枚と語片から別々の読者が字形を記録した。画像を試験前から知る可能性を排除できない同系AIで、別の写本学者による検証ではない。疑問符は補わない。[事前条件](PLAN.md)・[対応の凍結](BRIDGE.md)・[読みの記録](READERS.md)。

- 印刷された置換結果と最終文字列だけを比較すると、前置詞・接続語込みで **8/9 は並べ替えで作れる**。例外は [f3v の図](https://web.archive.org/web/20190919181302id_/http://edithsherwood.com/voynich-botanical-plant-anagrams/images/folio_new3v.jpg)。choi atloan s から chonsolida にするには a と t が1つずつ余り、d が1つ足りない。印刷上の誤りか、別の読み替えかは判別できない。
- 筆跡から固定対応表を経て、著者の指定行のどこかで置換結果の綴りまで揃うのは **1/9**。全4転写で f5v.2 の otaiin → olam だけ。2人が語片から迷いなく同じ字を返し、指定文字列に達したのもこの例。だが [f5v の図](https://web.archive.org/web/20190919181651id_/http://edithsherwood.com/voynich-botanical-plant-anagrams/images/folio_new5v.jpg) が olam を並べ替えた malo とした先の引用見出しは綴りの長い Malopéno。そこまで広げる音韻上の採点規則はない。
- olam はこの9面のうち **5面**で作れる。9種の候補を同じ長さの候補同士で総入替すると、指定行だけを探しても48通り中36通り、面全体なら48通りすべてで、元の対応と同数以上当たる。これはこの9例に限る対照。記事の著者が選んだ例なので、任意の説に対する有意確率ではない。
- 資料表4の異読を加えても主転写の成功例は同じ。さらに根拠の弱い字形まで許すと IT・VT でだけ f4v の ar.am → arap が増える。これは主条件に加えなかった。

ここでの1/9は**こちらが読み取れた一部の字形から凍結した手順で、著者の文字選択まで再現できた割合**。全手稿に対する「1/9しか正しくない」という意味ではない。著者は表4を植物名に用い、全本文に適用するにはさらなる作業が要ると明記している。似た発音、装飾を除く判断、同じ字形への別読、複数語の連結に人の判断が残る。すべての選択を再現可能にする判定表や全語の位置一覧は得られていない。著者公称の約86%に対する再計算ではない。

## 3. 集計条件と再検証

- [転写データ](https://www.voynich.nu/transcr.html)の ZL3b-n、IT2a-n、RF1b-e、VT0e-n で通常本文 P0 のみ。ZLは203面、字に曖昧さのない1・2・3語の窓はそれぞれ28,710・25,987・23,524。厳格表で全部の記号を置換できたのは12,909・5,473・2,515。出現面数は**読めた範囲での下限**。曖昧な字やカンマを含む語を越えて接合しない。改行は許すが面をまたがない。EVAの iin・in・ee などは一語内の先頭から最長一致で処理。表は [bridge.json](bridge.json)。
- [トロント大学 LEME 299 の辞書転写](https://leme.library.utoronto.ca/plainText/lexicon0299.txt)を空行で区切り、先頭コンマ前がアクセント・大小の差を除き a–z のみの見出し61,796種類を使用。複合語・活用・版間異綴りを完全には含まない。補助で英語説明に hearb/herb/plant 等が明記された見出しに絞った探索を lexicon.json に分けた。名前だけの見出しを多数落とすため植物名全集とはみなさない。重要語は上の原版画像で確認。
- 元の画像・辞書・全文は同梱しない。[sources.json](sources.json) と [yale.json](yale.json) に正式な画像・保存版のURL、SHA-256。保存日時はページと各図で異なる。取得不能になっている場合は、同じハッシュの資料が必要。
- Python 3.11以降、読者用の問題画像を再生成する場合だけ Pillow と DejaVu Sans Bold。以下をこのディレクトリで実行。未取得の公開資料は inputs/ に保存。別置きするときは VOY_MARG_DATA を指定。既存の集計を再度書くので、比較にはコピーを使う。

```sh
sha256sum -c SHA256SUMS
python -B fetch.py --fetch
python -B masks.py
python -B audit.py
python -B lexicon.py
sha256sum -c SHA256SUMS
```

辞書の意味・文字列を用いた候補の解釈と、事前に決めた転写規則による機械的照合とは区別した。凍結記録はファイルの整合性確認用。第三者の時刻認証ではない。
