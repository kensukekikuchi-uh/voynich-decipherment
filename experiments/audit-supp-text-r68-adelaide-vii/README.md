# Adelaide 2016「VII／VIII」の非著者追加点検

**公刊表を作った抽出規則は、独立した数字の検索ではなく語群の先頭一致として再現できた。** 既報のVII型両端・VIII型44箇所に加え、Appendix A.7の他10列84件も同じ規則で過不足なし。写本の数字の値を再現したわけではない。元173件外の追加監査1件。原資料・Git変更、外部連絡、新規独立画像票なし。

## 版、分母、位置

凍結元 `round68-adelaide-vii` のマニフェスト `2aa30f9aab07aa513642c63963791e9c3fa757727ac42d07a04a6f92aa23351b` 全11点と資料26点を照合。公開された[チーム最終報告の固定リビジョン](https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/index.php?title=Cracking_the_Voynich_Code_2016_-_Final_Report&oldid=19661)、[Hu第2稿のPDF頁18–20](https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/images/5/58/Thesis%28The_second_draft%29_Yaxin_Hu.pdf#page=18)、[Takahashi本人のリスト](https://www.voynich.com/pages/)の[All Pages](https://www.voynich.com/pages/PagesH.txt)。凍結コードを再実行し、単体テスト5件と901,705バイトのJSONが一致。

TTは行IDを切り離しピリオドで数えると37,042非空語群。不読記号＊を含む137群も序数枠に保持。非空でこれ以外の文字を含む、黙って落ちた語はなく、空項22を数えない。第2稿p.20の著者集計37,104との差62は説明できていない。第2稿p.18のaii 562例と最終報告563例は別に置く。第2稿p.19のVIII列挙に3字の `tee`（72と記載）が混じるが、直ぐ同じ列挙に4字の `teee` は5、最終版A.7も後者の5位置。3字の値は4字表の件数に採用していない。

| 位置・型 | 独立再集計 |
|---|---|
| TTの `aii` 先頭 | 563、完全同形0、語中どこでも4,173。先頭例 534（f3r.P.20;H）、最終例36,821（f116r.P.29;H）はともに `aiin` |
| TTの `aiii` 先頭 | 44、完全同形0、語中どこでも121。先頭44はすべて上の563に含まれる |
| TTの先頭型の構造 | 七型563のうち456が完全形 `aiin`、八型44のうち41が完全形 `aiiin`。第三のi以降を七型から除くと519、なお完全語0 |
| 4版の全範囲における完全形 | IT2aの `aii` が唯一1件、それ以外0。TT・IT2a/LSI・ZL3b・RF1b-eは同じ手稿に由来し、一部は転写の系譜も共有 |

A.7の[上段表](https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/images/a/a7/Appen71.png)・[続表](https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/images/9/9a/Appen72.png)を画像から再採録し、`A7_POSITIONS.tsv` に11列の順序を固定してから別コードで照合。頭4字が各見出しと同じ128件は順序も完全一致。元再現の主要44件を含む合計であって、44+128ではない。なお同じ形の未掲載先頭は `diii` 2、`feee` 1、`siii` 1。TTで初字も同字とする反復（3字のeee 30/iii 2、4字のeeee 1）を含めても、第1位は変わらない。「最頻」は候補抽出の再現であり値の証拠ではない。

[原画f99v.41](https://collections.library.yale.edu/iiif/2/1006247/full/full/0/default.jpg) の x1740–2050/y2824–2925。旧票のTextは私。小輪と短斜画2本の後、8状の高字まで約17–20px、連続墨は追えなかった。IT2aはそこで分けるがZL/RFは同群。原画上の間隔と書記が意図した語界は別で、新しい独立票や確定語と数えない。f58番号以降のP0に3版共通の独立形はない。留保の場所は原典の著者が別用途で触れた面・行を含み、別葉の文字の見え方の確認まで。数字の意味の未見検証を行っていない。

## 図の総数と数の欄を混ぜない

最終報告Phase 1で候補は `aii/aiii`、A.10の色別・総星数を使ったPhase 3は別チーム手順で一字候補などを挙げる。今回のA.10との組み合わせは**監査前の別研究者による橋渡し検査であって、著者が A.10 で `aii`/`aiii` を検証したとは言わない**。R3独立の総数23面は10〜19、ちょうど7・8は0面。値に一致する独立試料が無いため、これは仮説が0/23件で失敗した結果ではない。A.10とは22/23面で総数一致（f106rはR3 16／A.10 15）。f58r/f58vの3対1と両面TT先頭5対5は別の局所対照。

A.10の25面で白/有色/総数のいずれかが値になる面を対象にする緩い探索では、TTの `aii` 先頭は13/13対12/12。ZLでは12/13対12/12。TTの `aiii` は5/7対9/18、ZLは5/7対8/18。すべて完全語では対象0。8側の元の差は残るが、星の近くに割り当てた語を数えたものではない。同一書写の両面で8対象フラグだけが違うf106・108・111の3組に限る事後確認では、各組の先頭形の有無は全4版で表裏同じ（両方あり1、両方なし2）。この3組では見分けられないが、検出力が弱く関係不在の証明でもない。欠葉や適格本文0のf116vを分母に足さない。

[Walters W.170目録](https://www.thedigitalwalters.org/Data/WaltersManuscripts/html/W170/description.html) と[f2r](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W170/data/W.170/sap/W170_000005_sap.jpg)・[f2v](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W170/data/W.170/sap/W170_000006_sap.jpg)を直接確認。計画文のAmiensは目録によるGhent（1430–40年頃）に訂正。1413年と刻むf1vの図は別。左の短い赤色ローマ数字欄だけを数える（隣の曜日や基準日名の欄と併合せず、計画で触れた別欄を独立した数列とみなさない）。罫の31/28行のうち値のある欄は20/18。各月で完全形vii/viiiは各1。1月のVIIは17日行、VIIIは6日行、2月のVIIは15日行、VIIIは4日行。数字自体を日付の整数に読み替えてはいない。

既知のローマ数字でも、独立したセルでなく文字列包含にすると、viiの検索にviii/xvii/xviii、viiiの検索にxviiiが加わり4/2件になる。境界と値を独立に知る対照であって、違う文書の文字が同じ記号・表記法だと決める証拠ではない。MS408の固定候補にはそのような値の独立基準がなく、長い群に数字を含める別の具体的規則も今回は未検証。

## 再検算

元パックの `SOURCES.tsv` で入力版を照合後、監査フォルダーから `python3 -B independent.py /path/to/PagesH.txt /path/to/voynich-decipherment > /tmp/adelaide-independent.json`、`cmp INDEPENDENT.json /tmp/adelaide-independent.json`。Python標準ライブラリ。パックには原文・原画を含めず、位置、結果、SHAのみを残した。
