# R54｜植物図の取り合わせを伏せて、共通語だけで組を戻せるか

**二つの絵の近くに同じ綴りがある例は、写本でも確認できた。しかし公表された「12組中12組」の条件は、同じ候補をどう入れ替えても満たされる。** これは薬草の名前を読めたことにも、絵が同じ種でない証明にもならない。

対象は [d2kx](https://github.com/d2kx) の [Attack 169 / Discovery 186](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/VISUAL_TWINS_MARGIN_KEYS_AND_STAR_PARITY_CODE.md#L19-L34) と [§22 の実例](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md#L398-L404)。[2026-10-14 の版](https://github.com/d2kx/voynich-research/commit/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c)を固定した。ここでいう「語」は公表手順で切り出した転写上の形、「段」は札と本文の範囲、「方向」は薬草図の面から対応先の段へ、である。写本がこの単位や方向で読めると仮定しない。

## 実物に戻ってわかったこと

* [f32v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006137) 第3行第3群と [f102r2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006251) 第6行第6群は、3転写とも `chckhy`。周囲の語も混ぜた8切片の位置を伏せ、画像だけを見た別読者も両方をそう読んだ。**両方とも段落本文**。後者の上段には少なくとも左右2図があり、ZLの札は器の `kodaiig` 一つだけ。どちらの図を指すか決める引出線は確認できない。公刊案はこの綴りを「まれ」と挙げたが、同じ手順で227面中77面、140回。著者自身の希少語点の上限45面を超え、得点は0。140回のうち、札を表す記録種別 L は一つもない。別の段にもある。
* 希少語点で指名先が9候補中の**単独1位**なのは2件。一つは f39r→[f95r2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006241)。双方ともZL区分 H（薬草図）、言語型 B で、薬材図の P ではない。もう一つは [f96v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006245)→[f99rの第4段](https://collections.library.yale.edu/catalog/2002046?child_oid=1006246)。後者には、次の**段の混入**があった。

| f99rの範囲 | 写本と別の段表での位置 | 169で加えた範囲 |
|---|---|---|
| 41–44 | 第3段の本文4行 | 4行とも入る |
| 45–46 | 第4段の器札と植物札 | 両方入る |
| 47–52 | 第4段の本文6行 | 最初の4行のみ |

[公表窓は41–50行](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack169_visual_twin_plants_herbal_to_pharma.py#L198-L205)。同じ著者による別の [Attack 115 段表](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack115_pharmaceutical_register_row_decomposition.json) は第4段を45–52行に対応させている。別読者が画像だけで数えた4行・6行とも合う。169指定の ZL では希少な共通形3種 `ckhey`・`cheom`・`checkhey` はこの窓内では第3段にしかない。45–52行にすると合計6種から **`daiin` と `sar` の2種**になり、希少語点は27.754から0、115の薬材図8候補内で8位となる。第4段の札 `tolsasy` そのものは f96v から得られない。

ただし .48 には異読がある。ZL `ockhey`、IT `o.ckheo`、RF `o,ckhey`。RFの弱い間隔を切れば `ckhey` が一つ戻る。匿名読者の原画計測でもここは20–23画素程度、両外の34–38画素より狭い。**この3種がそろって消えるのは掲載版と段の切り方を明示した条件下**で、全転写の全読みに対する断言ではない。

## 相手を取り替える検査

[著者の計算手順](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack169_visual_twin_plants_herbal_to_pharma.py) を別実装し、[12組の公開データ](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack169_visual_twin_plants_herbal_to_pharma.json) の算出欄180個、要約14項目を再現した。面全体の完全一致語・語幹型は延べ117・191種、指定段では75・133種。75は「組ごとの異なる語形」の和で、全体では44種類。75すべてに本文での出現があり、札は0。植物札が1件以上あるのは7組だけで、札との一致ゼロ自体も珍しくない。

12の左面と12の右枠を残し、正しい相手だけ伏せた。右枠のうち3組は同じ段を2回使うので、異なる段は9つ。**12×12の144セル全部に共通語と共通語幹型がある。** 例えば 1↔2、3↔4、…、11↔12 と隣同士で全交換しても同じ12/12で、元の段には一つも戻らない。語頭 `qo-` 比1.43倍は両辺それぞれの割合の平均を割った値で、全交換で変わらない。処理を表す動詞という解釈はこの比からは出てこない。

| 比較 | 割当総数 | 元の段を全て外して全件一致する割当 | 指名どおり以上の希少語点 | 同点を含む比 |
|---|---:|---:|---:|---:|
| 公表12枠 | 479,001,600 | 100,511,168 | 145,381,704 | 30.35% |
| H→Hの7番を除いた11枠 | 39,916,800 | 7,917,280 | 21,910,720 | 54.89% |
| 上の11枠で元の左面のA/B型も保持 | 725,760 | 61,792 | 159,440 | 21.97% |

希少語点を最大にすると、公表12枠で元の段が残るのは **1/12**、薬材図に限れば **0/11**。最大化で得た別の組が正しいという意味ではない。著者自身の公開データにも別の無作為比較で z=−0.14 がある。今回追加したのは**同じ面・段で全ての相手交替を数えた結果と、どの段で語が実在したか**。事後に選ばれた面の中での比較であり、自然言語・植物利用の有無についての有意差検定ではない。

## 指名12組に入らなかった2例

[ZL3bの欄外メモ](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/ZL3b-n.txt)で、12組に入らない「同じ植物？」と「同じ根」の2例を採点前に選び、115の44段を全部候補にした。両方で希少語点が単独1位となり、個別の札と別の語義上の根拠も揃うことを必要条件にした。

* [f90v1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006237) → [f100r上段3番目](https://collections.library.yale.edu/catalog/2002046?child_oid=1006248)：希少語点37位、単純な語数36–40位。近い札は `otear`。
* [f3v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006081) → [f100v上段1番目](https://collections.library.yale.edu/catalog/2002046?child_oid=1006249)：希少語点15–17位、単純な語数16–22位。近い札は `tolchd`。

どちらも指定先の植物札に一致する語はなかった。前者は既出の別パネルと同じ葉、後者の行き先は既出葉の裏。ZLのメモは比較案であって種の確定ではなく、[Stolfiの比較表](https://www.ic.unicamp.br/~stolfi/voynich/Notes/091/report/report_091.html) には f90v1 の別の相手が「確定でない」例として載る。比較案を確定した植物名に置き換えてから訳に使うことはできない。

詳しい境界・同率処理は [METHOD.md](METHOD.md)、匿名の読みと原画位置は [READINGS.md](READINGS.md)、再実行は [REPRODUCE.md](REPRODUCE.md)。検査は公開規則と実字形の比較までで、医学的な意味・操作には立ち入らない。
