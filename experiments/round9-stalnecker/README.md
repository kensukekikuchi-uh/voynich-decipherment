# 17符の輪から同じ方法で薬名が読めるか

**公開された表の数値は再現できるが、語の読みは別問題だった。** Stalnecker がザクロとした [f2v](https://collections.library.yale.edu/iiif/2/1006079/580,495,865,340/full/0/default.jpg) と [f29v](https://collections.library.yale.edu/iiif/2/1006131/740,365,445,285/full/0/default.jpg) の冒頭が同綴りなのは、[別調査の4転写と写真](../round9-bax-second/README.md)で確認済み。ここでは **その綴りから先に植物名を言い当てられるか** を調べた。公開部品だけで下記のとおり手順を固定すると、`kooiin` からザクロ名は出ない。既出のヨモギ属候補には高得点を再現できる一方、別の12か所で新たな高得点はない。これだけでモンゴル語説一般を排除することもできない。

## 先に固定した対象と順序

原典は Frederick Davis Stalnecker, [2026年プレプリント §§4–6](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/paper/paper3_submission_draft.md#L101-L209)、[公開資料一式](https://github.com/Frederick-Stalnecker/VoynichPapers/tree/4b5a0aca3d010a3c325829d92f5c01eae2105216)。版はコミット `4b5a0aca3d010a3c325829d92f5c01eae2105216` に固定。[調査計画](PLAN.md)は外部タイムスタンプなし。公表例、S5の結果、S3冒頭2行は既見。新規診断の12か所は今回の採点から既出の葉を除外したもので、著者や本チームが手稿全体を一度も見ていないという意味ではない。

1. [公開コード](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/scripts/1_cipher.py#L32-L102)の内輪の0〜16番は順に `o l d r v x k m f s t c a p y I g`。大文字 I と小文字 i は別。外輪は順に `ch, daiin, dal, cth, m, f, dar, t, ng, a, p, od, ∅, g, sh, ug, ∅`。∅は何も出力しない位置。内輪の位置に R を足して17で割った余りを外輪の添字とする。9組の指定先は [alignment.tsv](alignment.tsv) に収録。
2. **鍵A**：本文 §5 が挙げる文法標識を左から1度だけ、同一位置では長い順に取り除く（`daiin|cth|ch|sh|ee|q`）。削除後に生じた境界は再走査しない。残りに R=14 を適用し、Table 2 の e/i/n のみそのまま通す。未定義は ? とし補わない。Table 2 の音素ラベル（/ts/ 等）への再置換や語幹推定はしない。これは公開部品から**こちらが一意に固定した検査仕様**で、標識をどう発音するか、他の複合字、異綴り等を含む非収録処理まで再現したとはしない。[文字別の出力](maps.tsv)
3. **鍵B**：[著者自身の7月の簡略版](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/scripts/verify_f2v_kooiin_prereg.py#L29-L114)。小文字化し、4字以上で末尾 iin なら先に切る。3→2→1字の順で[別の対応表](july_units.tsv)を使い、切った語尾を -in として戻し、照合時は -in を除く。AとBを一語の途中で使い分けない。Bの不成立は[著者も既に報告](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/pre_registrations/pre_reg_f2v_kooiin_pomegranate_2026-07-25.md#L96-L163)。
4. 採点は[著者の基準](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/experiments/pre_reg_held_out_decode_2026-06-05.md#L61-L75)どおり `1 - 編集距離 / 長い方の長さ`。Unicode符号点の挿入・削除・置換の費用は各1。S3 [植物名表](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/experiments/results/batch620_plant_database_expanded.tsv)の非空523行、522綴り、298種類の学名文字列を使用。最高点の同率候補は捨てず、丸める前の分数で比較。綴り一致は薬理学的同定でも、絵や歴史文献の裏付けでもない。

### 表の整合性と図の実体

- [17通りの結果](wheel.tsv)で指定された9組の数値がすべて揃うのは R=14 のみ。ただし、出力文字列を一斉に1つずらすと、同じ照合で数値だけは9/9のまま、出力文字列は0/9になる。音価・意味を先に別資料から確定する必要がある。9組の差が独立一様なら特定のRに揃う確率は 17⁻⁹、どれか1つのRに揃う確率は 17⁻⁸。実際の9組の独立性や、言語の事後確率を示すものではない。著者も §4 で数値の整合と、言語の独立検証を区別する。
- [f57v の実物](https://collections.library.yale.edu/iiif/2/1006187/650,165,2100,2550/1200,/0/default.jpg)には[17位置の繰り返し](../round3-repeat-transfer/README.md)がある。公表順を4回繰り返し、起点17×向き2を同じ輪全体で共通に動かしても、ZLの単独字に限ると一致は42/51。12番は4周とも公表順 c に対し転写 r。残る17位置は複合字・異読等で判定外。RFは41/51、RF簡略版は41/56、ITとGCは分割数が69・67でずれを都合よく編集せず不採点。[f57v.tsv](f57v.tsv)。これは厳密転写間の比較で、字形の異体や私的記号体系を否定しない。

## 同じ綴りでも同じ意味か

- Aで `kooiin` は `cth|sh|sh|i|i|n`。著者が挙げる `anar` と `aanar` のどちらに対しても0。Bでは `kaa-in`、語幹 `kaa` は `anar` に0.25、`kodar` に0.40。著者の提案する `aanar` を先に与えれば `anar` に0.80、S3には `aanar` 自体もある。公表0.75を再現するにはどの中間形とどの候補を照合したかが要る。[語別得点](names.tsv)・[Bの対照](july.tsv)
- Aの出力部品で r を含むものは `dar` だけ。任意の入力・回転を許しても `anar` と `aanar` は完全一致し得ない。さらに先頭 k を R14 で `cth` として保持する限り、長さ L の候補と `anar` の編集距離は少なくとも max(3,L−4)。最高点は 4/7 以下。/ts/ とすれば上限は4/6。接頭を丸ごと別扱いするならこの制約は適用外。探索後の追加確認では、そもそもAの出力部品をどう連ねても、S3の522綴りのうち完全に作り得るのは[高々12種](possible.tsv)。これは近似一致の上限ではない。
- [著者による再確認](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/pre_registrations/pre_reg_f2v_kooiin_pomegranate_2026-07-25.md#L114-L159)では完全版の結果として k 系の先頭と属格語尾 -iin が記され、植物名は既存の同定節を参照する。そこに `aanar` までの逐字変換は表示されていない。この条件だけなら、ZLで[24綴り・120出現](class.tsv)、ドットまたは図境界で区切ったP0欄に限っても23綴り・74出現が該当する。
- [2026年5月のS4](https://raw.githubusercontent.com/Frederick-Stalnecker/VoynichPapers/4b5a0aca3d010a3c325829d92f5c01eae2105216/experiments/results/t4_final_integrated_transcript.md)では見出しがザクロであることと、語の注記は別。f2v・f29v の見出し（224・2460行）と違い、両ページの `kooiin` 自体（229・2465行）はいずれも後置詞。f2v末の `dolody` はこの版の250行でザクロの注記、本文§5では七重の完了。日付・分析層が異なり、先行する注釈は新説の独立裏付けにはならない。[層別一覧](layers.tsv)・[著者の層別注意](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/REPRODUCTION_REPORT.md#L79-L87)。[付録E](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/experiments/results/appendix_e_plant_database.tsv)の phonemic 欄も本文が想定する照合直前の形と決めつけず、[別照合](appendix.tsv)に限定した。ここでは f24v は `tkodar`→`kodar` の5/6が再現できるが、Aからはその中間形は出ない。

## 再現できたものと、未使用箇所での試験

**公表済みの例。** Aでは f17v 3行目の先頭 `oldaig` が `sh|ug|∅|a|i|g`。S3の `shugai` に6/7、同表に「屈折形」として収録された `shugaig` に完全一致する。ページの冒頭は `pchodol` で、ITは3行目を `oldaim` と転写。f30r の著者例 `soiin` は `darshiin` として `danshen` に5/8、ただし `nariin` と同点。指定ZLの同面にこの完全な入力はなく、IT 11行目にのみ見つかる。S5の f56v `kchet` はZL・IT・RFとも完全な入力なし。[版別位置](loci.tsv)

[著者の別試験S5](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/SUPPLEMENTARY_MATERIALS.md#L77-L102)の5語×2回転は、**公表された出力文字列を与えると** 10/10でS3の最高得点を小数第3位まで再現。しかし **公表の入力表記からAで作る** と R14 の完全一致は f18v `told`→`tshug` の1/5。著者の報告する同点数とは違う場合もある。[照合結果](S5.tsv)。採点器は単純な動的計画法との2,610比較と、辞書内33語の完全一致・1編集を各33件で確認。[検算](dictionary.json)

**追加の12か所。** f1〜f57rの最初のP0の第1欄がある111面から公表例のある全12葉24面を除外。読みに幅がある・右境界が不確かな20面、上記の文法標識か ok/ot 始まり・edy/eol 終わりのある54面、未定義字あり1面を順に除外。残った[12面](unseen.tsv)ではAに文法標識の処理差は生じない。この12面に限る。

- 最高点0.75以上は **0/12**、0.50以上は4/12。最高点平均0.45649。外輪17値を置換し、各回は全語に同じ鍵を適用した999例の平均0.45093。上側の補正前比率（+1法）は0.405、0.75到達数に対する同率以上は1。乱数は Python random、種149073。[全試行](permutations.tsv)・[集計](forward.json)
- 置換999回中969回でも0.75以上はゼロ。仮に母集団で3%が当たり、かつ12回が独立でも、0件になる確率は 0.97¹² ≈ 69%。独立同分布の二項分布として0/12の片側95%上限は約22%。同じ葉の表裏などは実際には独立とは限らない。**この小標本では弱い信号を排除できない**。また、植物名に文法標識が付くという別仕様はこの試験で検査しない。

## 語尾を先に選んだときに測っているもの

[著者§4](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/paper/paper3_submission_draft.md#L111-L115)では草本部の末尾 `-chy` 496件でR9が99.4%、R14が26.0%の `cth` を含むとする。[対応試験](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/experiments/pre_reg_GL_SH_R9_1_herbal_section_cipher_rotation_2026-06-03.md)と[公開の別集計器 batch629](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/experiments/results/batch629_permutation_test.py#L20-L74)に沿って**処理条件を二つに分離**した。ZLは <…> を空白化し、ドット、コンマ、空白で分割。全体が小文字英字の欄だけを、直前の面見出しが指す章に数えた。標本数自体が公表値と異なり、原試験の再走とはしない。

以下の全行で、**対象は生の末尾が必ず chy のものだけ、測定は出力のどこかに小文字の連続3字 cth があるかだけ**。人工列は内輪17符の順序付き2符全組合せに同じ `chy` を接続。重複を許す。生成字の大文字 I は内輪独自の区別を保持する。末尾の一致を事前に条件とする点と、全出力への包含判定は同一。実資料の語長や符号分布に合わせた無作為母集団ではない。

|対象|対象数|文法標識を消さずにR9|同R14|先に文法標識を除いてR9|
|--|--:|--:|--:|--:|
|ZL 草本 f1–57|515|515|163|2|
|ZL それ以外|390|390|151|4|
|人工の2符＋chy|289|289|33|33|

これは**期待どおりの恒等的な一致**であり、低い偶然確率ではない。文法標識を先に除かずに回すなら、c は位置11、(11+9) mod 17 = 3。そこに `cth` があるので、末尾だけで `cth?dar` を出力し、後の h を読めなくても一致する。文法標識を先に除くと `ch` が消え、末尾自体は `dar` だけになる。公表された別の回転値や完全な処理順にこの結果をそのまま適用はできない。[全語尾](terminals.tsv)。[追加の -lk 診断](lk.tsv)でも、f103–116 の10,630欄中 lk を含むのは560欄、文字どおり末尾 lk はゼロ。語中と語末の操作を区別しないと、比較の母数を再現できない。

## 再計算

[入力URL・SHA・該当ファイル名の有無](route.json)と[著者資料各ファイルのハッシュ](pinned.tsv)を付した。完全版として言及される `decode_paper_v1.py`、`r_sweep_corrected.py` などは**この固定版の公開アーカイブに同名ファイルがない**。非公開の処理の有無や内容、著者の意図は断定しない。次に必要なのは、同じ実行で `kooiin`、`oldaig`、`tchodar` を与え、各段の中間列・語幹・照合先・同率候補まで追える版と、その版を作るのに使っていない原資料上の正解である。

このディレクトリで Python 3.12 にて、空の一時ディレクトリを使う。`--fetch` は公開入力を curl で取得しハッシュ照合する。第三者のプログラムは実行せず、定数と表のみをデータとして読む。入力を用意済みなら `--fetch` を除くこと。データの配布版変更時はハッシュ不一致で停止する。

```bash
set -e
tmp=$(mktemp -d)
python -B audit.py "$tmp/input" "$tmp/out" --fetch
for f in "$tmp/out"/*; do cmp "$f" "$(basename "$f")"; done
sha256sum -c SHA256SUMS
```

Python 3.12.16で固定入力から空の出力先に再走し、全出力をバイト比較済み。写真の別試験は [BLIND.md](BLIND.md)。原資料は [Yale University Library, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)、[各転写版の解説](https://www.voynich.nu/transcr.html)。RFは他の転写を利用し、複数版の一致を独立票とみなさない。原論文・資料・出力例の著者は Frederick Davis Stalnecker（[ライセンス範囲](https://github.com/Frederick-Stalnecker/VoynichPapers/blob/4b5a0aca3d010a3c325829d92f5c01eae2105216/LICENSE)）。表、実装A、比較・対照実験は本調査で作成した。写本写真・著者ソフト・原辞書の再配布なし。

