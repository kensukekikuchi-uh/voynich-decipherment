# Feely 1943：D'Imperio転載表の別葉試験を独立点検

**固定モデルの結果は再現。Feely原著の判定は資料不足のまま。** f76v・f84rの通常本文では、凍結した対応と実在ラテン語の3語窓13件に対して一致0。字母をずらした23表も各0なので、実在する未訳本文で元の表だけを選べる試験にはなっていない。今回、別の写本・題材・訳を認定していない。

元173件とは別枠。対象は `round42-feely-table`、マニフェストSHA256 `6845f6f877fe73d9bbe9dd957a10bc8f331783c045012b79c5686b246abae01c`。内包8件と元の入力7点のSHAを確認し、元の `results.json` をバイト一致で再作成した。さらに独立した後ろ向き文字照合（自前の総当たり486例でも確認）で、同じ版・面・枝の分母、全24表の件数、校正例を再現。元パックとGitを変更していない。

## 資料の階層と訂正

1. **1943年の実物は未読。** [Google Booksの書誌](https://books.google.com/books/about/Roger_Bacon_s_Cypher.html?id=LslwFMU91cEC)と[米国立暗号博物館の所蔵目録](https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/museum/national-cryptologic-museum-library-catalog.pdf#page=151)は刊本の存在・所在の根拠で、pp.11, 34–35の原本を見た根拠ではない。一次資料「Feelyがどの図・文字から、規則をどう選んだか」と、1978年のD'Imperioが組み直した図表を分ける。
2. **35%の出典は §5.2 Feely（印刷35/PDF40）。** 元READMEの「§5.3」はStrong節を指すため参照番号だけ訂正する。記述はBaconの資料について略記で全体が縮んだというFeelyの推量であり、一語ごとに最大35%を好きな位置から削る規則ではない。凍結コードの規則は意図的な感度分析であり、平均の見積りは各語の上限を保証しない。[D'Imperio §5.2](https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/pre-modern/voynich_manuscript.pdf?ver=2019-08-09-093405-303#page=40)
3. **Fig.25（印刷103/PDF105）は原本の影印でなく整理版。** たとえば、形の近い開いた小筆画のC/M、丸い字のF/O系をまとめ、複合字をEVAの共通集合へ落とした。その範囲で候補を増やす一方、表に見えるNE・EX・ST・UMと例のUNDUを同じ一字群の出力には持たない（複数群をまたぐ文字列として生成できるかとは別）。Hも特定の複合出力に限る。コード冒頭の「over-approximation」は選んだ分類へ候補を付け足した意味に限り、原本全体に対する数学的な上位近似ではない。語末のNTRは通常表の既定値ではなく転載例に合わせた枝。`relaxed-width`は未知字ごとに任意のローマ字1個を許し、一語につき未知字1個までに制限する仕様ではない。古版の変種・合字・他の略記をこの結果で除外しない。[Fig.25原図](https://www.nsa.gov/portals/75/documents/about/cryptologic-heritage/historical-figures-publications/publications/pre-modern/voynich_manuscript.pdf?ver=2019-08-09-093405-303#page=105)

## 画像と「別葉」の意味

- Yale **f78r.46** の指定矩形 (1730,1895,2350,2080)（原寸左上を原点、px）では、左の字群と右の字群の間に青い管状線が走る。二つを繋ぐ文字筆画は見えず、ZL・ITともに `<->` で分ける。Feelyの出発点だとD'Imperioが説明する **Newbold/Kent 1928, Plate V** の同じ箇所も、モノクロながら縦曲線を挟んだ二群を確認した。手稿で物理的に離れるという所見であり、同じ命題に属するか・何を指すか、Feelyがどちらをどう結んだか、文字列が誤りかは未確定。現行の「一つの図中群」を比較する分母に入らない。[Yale f78r原写真](https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg)・[Newbold/Kent Plate V](https://oncle-dom.fr/biblio/1928-Newbold-The%20Cipher%20of%20Roger%20Bacon.pdf#page=87)。
- **校正内**で f78r.1/.2/.47 は字面一致、.45 は語末の例外で一致（厳格では比較展開から2文字短い）、.44はZLで判定対象外、ITでこの固定モデルと一致しない。比較位置と読みに合わせたデータなので新しい正例でない。.46で二群を後から連結して成功としない。
- **f84r は1928年版の Plate VI（49頁対向/PDF88）に本文ごと掲載されていた。** D'Imperioはこの本の図版に基づく調査と報告している。そのためf84rは「今回の固定対応を作った f78r と別面」だが、**Feely本人の未見資料とは扱えない**。本人がどこまで使用したかは未確認。1928年版の図版目次に f76v の図版は確認していないが、本人が絶対に見なかったという主張はしない。写真二面は本文と図が近接し、一字ごとに盲読したわけでない。P0は固定版の分類で、異版を別の証拠件数に足さない。[Newbold/Kent Plate VI](https://oncle-dom.fr/biblio/1928-Newbold-The%20Cipher%20of%20Roger%20Bacon.pdf#page=88)・[1928年版書誌](https://www.pennpress.org/9781512813340/the-cipher-of-roger-bacon/)・[Yale f76v](https://collections.library.yale.edu/iiif/2/1006211/full/full/0/default.jpg)・[Yale f84r](https://collections.library.yale.edu/iiif/2/1006226/full/full/0/default.jpg)

## 13窓、6合成陽性、23対照

|ZL / IT|通常本文行|元の窓|読める窓|厳格表で処理できる窓|
|---|---:|---:|---:|---:|
|ZL f76v|41|285|243|217|
|ZL f84r|24|204|143|131|
|IT f76v|41|318|318|274|
|IT f84r|24|232|232|205|

1494年Mondinoの刊本PDF11で、見出しを `De Anothomia matricis` と確認。見出し1窓と冒頭の段落断片11＋1窓（`va|sa` の綴りを行またぎで復し、句読・未確定読みはまたがない）が登録13窓。19の印刷語出現位置を重複して窓に含み、別の13資料・13独立試行ではない。SHA256に加えアーカイブ掲載のSHA-1（base32）も一致。医学的な題材が近いことは照合を試す理由で、同じ文の転記・対訳や大域の自然さを測る根拠ではない。[1494年刊本 p.11](https://web.archive.org/web/20240607140405id_/http://www.misinta.it/wp-content/uploads/2011/10/1494-MONDINO-DE-LIUCCI-ANOTHOMIA-B.II_.14m2.pdf#page=11)

6合成陽性は、**同一表で平文に戻る例を逆生成したもの**。5窓が同じ連続区間、1窓は別の短い区間で、重複を除く印刷語位置は10。独立実装で別の逆像を許しても、できた6窓は元表で検出され、固定23回転では検出されなかった。既知のラテン語の7窓は厳格な表の選択肢では逆像がなく、例えば見出しに必要な単独Hを処理できない。ここでの校正は入出力の作動検査で、無関係な写本に本物の3語句が何回出るかの較正ではない。回転表は候補の幅と結合を保存するが、各表でラテン語の基準頻度・同じ出力可能性を揃えたわけでない。対照は23独立資料でなく、全0を有意確率にしない。

**後から加えた診断**（合否は変えない）：1語でも対応する3語窓数は元表と対照で変化する。例えば最も緩い枝のIT f84rで元表16、23表の範囲0〜10、ZL f84rで12対0〜5。ただし同じ単語位置が複数の窓を満たし、元表の一致は `in`、`post`、`uasa`、`eius` の短い単語のみ（ローマ字V/Uは正規化）。いずれの枝・面・転写・表でも、同じ目的窓内での**2語以上**は0。これを3語予測の成功にも、これら個別語を読めた証拠にもしない。

今回の正確な結論は「この字形再対応と比較方法から、新しい語の割当を支持する証拠は得られなかった」。Feelyの原表・略記を復元し、原著での使用の有無を分けた連続資料で固定予測をするのが別の課題。

## 再実行

Linux / Python 3.12.16、標準ライブラリ。監査パックをカレントディレクトリにして、元凍結フォルダと転写のある研究フォルダを指定。標準出力へ書くだけで、原本・転写・ネットワークを変更しない。

```sh
sha256sum -c SHA256SUMS
# RESEARCH に ZL3b-n.txt と structure/IT2a-n.txt があること。
python -B feely-recheck.py "$RESEARCH/round42-feely-table" "$RESEARCH" | cmp - metrics.json
# 元のコードの再現も行う場合:
(
  cd "$RESEARCH/round42-feely-table"
  set -o pipefail
  python -B probe.py . .. "$(cut -d ' ' -f1 LATIN.sha256)" | cmp - results.json
)
```

画像照合の入力SHAと図版位置は `SOURCES.tsv`。監査パックに原画像・原典PDF・全文転写は収録しない。
