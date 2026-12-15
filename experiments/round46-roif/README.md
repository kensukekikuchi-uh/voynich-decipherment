# R46｜「冒頭に植物の根・茎・葉を表す3語」は原画上にあるか

**Avishai Roif の掲載6例は、3転写のいずれでも指定位置の18枠中0枠しか再現しない。** 語の意味以前に、表にある原語の組を手稿のどこから読むか確認できない。置換や新しい葉番号を導入していない。別の符号体系、別写本、手稿全体に対する否定ではない。

## 何を固定したか

[著者掲載の研究案](https://www.academia.edu/143738752/Deciphering_the_Voynich_Manuscript_A_Renaissance_Botanical_Shorthand_Catalogue)の Materials and Methods、Step 1 および Step 2 の例表を2026年12月15日に公開テキスト表示で確認した。原典は各面の主要記述部分の最初の3語をEVAで採ると説明し、f1r・f33rの2件は別の例にも載せる。具体的な転写版・行番号や別の符号への変換はその定義にない。表の著者判定は f1r・3v・33r が全一致、残る3件が部分一致だが、その区分は**絵と解釈**に関するもので、原語の所在検査ではない。表記6件は PLAN.md で固定し、読後の仮説変更はしていない。公開表示のすべてが通常のHTML取得で再現できるわけではなく、論文の原PDF自体に版固定のハッシュを付したものではない。

| 面（イェール原写真） | ZL3b-nの先頭3群 | 同じ面のどこかにある掲載語の枠数（ZL、順序・距離を問わず） |
|---|---|---:|
| [f1r](https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg) | fachys・ykal・ar | 0/3 |
| [f3v](https://collections.library.yale.edu/iiif/2/1006081/full/full/0/default.jpg) | koaiin・cphor・qotoy | 2/3 |
| [f16r](https://collections.library.yale.edu/iiif/2/1006104/full/full/0/default.jpg) | pocheody・qopchey・sykaiin | 0/3 |
| [f25r](https://collections.library.yale.edu/iiif/2/1006122/full/full/0/default.jpg) | fcholdy・soshy・daiin | 0/3 |
| [f33r](https://collections.library.yale.edu/iiif/2/1006138/full/full/0/default.jpg) | tshdar・shd[o:a]r・shepchdy | 1/3 |
| [f51r](https://collections.library.yale.edu/iiif/2/1006174/full/full/0/default.jpg) | tsholdchy・qotchy・opchear | 0/3 |

- f1r は文字と色の付いた記号などがあるが、他5面のように根から茎・葉までつながる植物図はない。[先頭拡大](https://collections.library.yale.edu/iiif/2/1006076/380,300,860,302/full/0/default.jpg)。他5面の本文は絵の上部またはその脇。挿絵の下と決め打ちせず、対象面全体を再検した。ITのみ f1r.5 の第1語に dair を採るため、位置不問の一致は18枠中4（ZL・RFは3）。これも冒頭第2位置にはない。
- 未見の意味・期待綴りを知らせず、同系統のAI読者2名が別々に [f3v](https://collections.library.yale.edu/iiif/2/1006081/490,328,706,212/full/0/default.jpg)、[f51r](https://collections.library.yale.edu/iiif/2/1006174/275,375,885,225/full/0/default.jpg)、[f33r](https://collections.library.yale.edu/iiif/2/1006138/300,250,1075,290/full/0/default.jpg)の切片を読んだ。冒頭の高字は共に順に k、t、t 寄り。各表の対応語頭は ch、ch、sh なので、1群末の字種や境界の揺れだけでは説明できない。読影の留保は OBSERVATIONS.md。撮影寸法・領域・ハッシュは images.json（f33rのリンクのみ読者切片よりもやや広い）。専門家・写本の独立標本ではない。
- 6組10種類の単語そのものは全部3転写の本文にある。ZLでは各40〜434回。ところが各転写とも、段の指定を外し、改行をまたぎ、同じ転写面内で**全位置**を許しても該当の連続3語は0組。例：ZLの本文に chol → chor の連続は7件あるが、表の2組にある第3語には続かない。図札を含む全行や、区切りを全て捨てた字列中の部分一致でも主分析と同じ結果。したがって、ただ主要段落や葉番号を1つ読み違えたとするだけではこの資料から再現できない。未読文字等を埋めれば別の検査になる。
- 同じプログラムでZLの実在の冒頭3語を固定すると、ITで4/6、RFで5/6をそのまま回収。残りは第2群に異読を含む f33r（両方）、第1群で ch/sh が異なる f51r（IT）。事後確認として、[Stolfi の1998年集成](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) の当該6面 P1.1/P.1 の22転写行でも同じ欄は0/66。異なる転写行同士は伝承・転記で依存し、66の独立試行ではない。

## 再計算

Python 3.12標準ライブラリ、入力は読取専用データ。[固定版ZIP](https://codeload.github.com/mruckman1/voynich/zip/59472f00905ad923258bf529ea1420b35694ffa3)中 data/corpus の3ファイルのみを閲覧（配布ソフトは起動しない）。外部データを同梱していない。以下を本フォルダで実行する。画像の確認には images.json のリンクを使用。

```sh
sha256sum -c SHA256SUMS
export VOY_MARG_DATA="$(mktemp -d)"
curl -fLsS 'https://codeload.github.com/mruckman1/voynich/zip/59472f00905ad923258bf529ea1420b35694ffa3' -o "$VOY_MARG_DATA/m43repo.zip"
python3 audit.py | cmp - results.json
python3 selftest.py
curl -fLsS 'https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz' -o "$VOY_MARG_DATA/text16e6.evt.gz"
python3 archive.py "$VOY_MARG_DATA/text16e6.evt.gz" | cmp - archival.json
```

P＝IVTFF種別 P で始まる行、ALL＝同じ転写面の全行（折込連結や別面越えはしない）。段頭候補は段頭明示、先頭または区画開始の印の合併。RFには段頭タグがなく、その代わり全ての行・語を起点にした上限検査を行う。joined はコンマを結合（曖昧箇所が含まれる正の一致は留保）、split は切る。括弧内異読を不明のままにした検査と、先頭候補のみの _primary。位置不問の連続3枠は本文で ZL 32,198、IT 34,079、RF 33,653（joined）。未知字・拡張符号は勝手に置き換えない。位置IDは転写面.行:当該切り方での語順。selftest.py は PLAN から直接、全区切りを除いた部分一致を別の実装で検算。posthoc_slot3 は事後参考（6例の各列の集合から任意の組を作っても3語の連続なし）で、著者の辞書全範囲の否定ではない。開始語の実在の条件を満たさなかったため、図の形態と語の意味の予測は行っていない。
