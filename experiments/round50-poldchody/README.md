# R50｜第11葉裏の長い語が、末葉の欧文の間にも出るか

**本文先頭は再現できる。末葉の照合先には、同じ文字列の判別に必要な字形が並ばない。** 文字の名前は EVA（手稿の字形を記号化する方式）で、読みや意味ではない。

- [Yale 第11葉裏の第1行](https://collections.library.yale.edu/iiif/2/1006097/755,1910,870,200/full/0/default.jpg) の左端には、背高い2輪の頭から左に長く返る腕、下の小円、交差形、8形、低い横橋、小円、8形、下に尾の長い9形が見える。`p o l d ch o d y` の8単位（EVA英字では9字）が有力。先頭の3群は ZL・IT・RF・VT の全てで `poldchody.shcphy.shordy`。4版の間の依存を排除していない。異なる4資料の独立証人という意味ではない。
- [Yale 末葉裏の第1長行の右端](https://collections.library.yale.edu/iiif/2/1006277/1370,286,1180,148/full/0/default.jpg) には十字で区切られた字群がある。切り抜き中央の十字の右、x1913–2131（全図座標）の群は、冒頭の短い頭部から長く下る線と小円等に続き、**末尾近くに8形が1つ**。頭の2輪と左へ大きく返る腕、もう一つの8形、最後の下尾9形が揃わない。低い横橋も確定できない。さらに右は十字、短い弓状群、十字らしい線、薄い痕、紙端。[多波長のPSC画像](https://drive.google.com/file/d/1UBQfNp3pm8KfGjGCcAOCV1QXF_qQdjyE/view) と PCA 像でも紙端まで点検した。末尾に同型の長い列を完全に読めない。淡い残画を文字名で埋めなかった。
- その位置を [提案者の版にある ZL の注記](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/ZL3b-n.txt#L8503-L8508) は `porta<d> + n +`、[1998年 Stolfi 集成](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) の39409行の欧文注記は `porta8.+M++-` と暫定転記する。ここでどちらの末尾の字を採用するかも、欧文の訳も決めない。確かなのは、両者とも最初から長いヴォイニッチ文字列を認めたわけではないこと。

## 出典上で起きた違い

d2kx の [Attack 40 の公表記録](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack40_reduplicated_paradigm_and_bilingual_f116v_synthesis.json#L672-L676) は、末葉の第1長行の右端に同じ語を置く。[Attack 39 の実装](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack39_f116v_and_f17r_multilingual_crib_forensics.py#L151-L157) と [Attack 40 の実装](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack40_reduplicated_paradigm_and_bilingual_f116v_synthesis.py#L184-L188) では対応自体を定数で与えている。それは人が採った仮説として検証対象であり、コーパスから見つけた2件目ではない。[公表した語位置一覧](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L885-L907) には f11v.1 だけが1件ある。対応を示す [説明の行番号](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L1136-L1145) は f116v.1,@Lx だが、[同じファイルが取り込んだ ZL](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L105-L107) のこの番号はさらに下、3番目の長行で、冒頭は別の2語 `oror.sheey`。行番号の規約の違いだけで棄却せず、説明に合う物理行を直接比べた。

## 再計算

計画 PLAN.md は現物の当該部と切り出しの別読より前に固定（既視の範囲は同書）。ZL 5,385 / IT 5,215 / RF 5,385 / VT 5,207 の番号付き記録を検査した。図の位置の切れ目は分離、注記は除外、異読は第一候補、不明記号は補完しない。弱い空き（コンマ）を全て分けても全て接合しても、この連続9字の完全な単語は f11v.1 の1件、より長い語への埋め込みは0。1998年集成の同列4件も f11v の同じ位置 H/C/F/U。f116v の欧文行は通常の本文検索の対象でないため、出現数の結果だけでは棄却できない。

副次点検（事後、主判定には不使用）：同著者の前半 `pol` の説明にある85件・行頭62.4%は、[同じJSONの実測](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L694-L698) では独立語16件・行頭12件（75%）。入力ZLを著者コードと同じ方法で便宜上不明符も削って数えると16件・行頭12件、うち段頭記号を伴う行頭は7件。独立語を含む前方一致なら90件・行頭78件。別の未記載の分け方まで否定しない。いずれも末葉への転移を証明しない。

Python 3 + Pillow。空ディレクトリのパスを VOY_MARG_DATA に指定し `python -B check.py --get > local.json`（公開資料のダウンロード、curl が必要）。既に取得済なら引数なし。`cmp result.json local.json` で照合する。各資料のURLとSHAは sources.json。画像配信側の差し替えがあればダイジェスト不一致で停止する。著者のコードは構文木を読むのみで実行しない。目視の結果は READINGS.md を参照。通常像の[第11葉裏全図](https://collections.library.yale.edu/catalog/2002046?child_oid=1006097) と[末葉裏全図](https://collections.library.yale.edu/catalog/2002046?child_oid=1006277)の切り出し位置・配信JPEGとの差は result.json に記録した。明暗を数値で同一視した字種判定ではない。
