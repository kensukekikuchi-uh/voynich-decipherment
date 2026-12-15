# 2面分割の見出しなのか：Hamidullin 2017 §4.10

**再現したのは字列と図の性質で、ラテン語の意味までは確定しない。** f71v の黄道図に著者の第1語 `osheo` があり、その図の主題は隣の f72r1 へまたがる。f89v1 第2段落頭に `tosheo` もある。しかし公刊案の次の語は著者が使った転写と1字異なり、図の特徴からの他例予測も、当時のラテン語形からの照合も通らなかった。

## 三つの照合

1. [2017年版の原文](https://www.academia.edu/32318184/Possible_key_to_the_Voynich_manuscript_2_0) §4.10 は `osheo` を *bipartīva*、`tosheo` を *nōn bipartīva*、f71v の第2語 `pasar` を *pāgār* とする試案。§3.3 で使用したとする [Stolfi 16e6](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) に戻ると f71v.R1.1;H は `osheo.parar`、;C は `oshe*.parar`。該当2行の第2語はともに **r**。ZL・IT・VT・RF の f71v.1 は全て `osheo.parar`。表2で語中 s は C（g 候補）、r は R（r/rr）なので、pāgār に必要な g は `parar` から得られない。実物の2個の反り返る低字も似るが、筆跡だけで同字とは断定しない。著者未記載の異体許容を加えない。
2. 同じく Stolfi f89v1.P1.7a の段落終止記号直後は .P1.9;H/F/L 全て `tosheo`。ZL・IT の f89v1.13 は P0 の2番目の段落印付き。VT・RF は同座標・同じ語で、段落印なし。2行手前 .P1.7 は F のみが `osheo.kaiin` と分かち、H/L は位置合わせの ! を抜くと `osheokaiin`。後代4転写は後者。したがって、同面に肯定と否定の語が並んでいる、とまでは読まない。全域検索で独立語 `osheo` は4転写とも f71v.1 だけ、`tosheo` は f89v1.13 と f66r.69 のいずれも行頭の計2件。後者が同じ意味かは別証拠がない。
3. [R4の位置固定](../round4-zodiac-layers/geometry.json)による12図を対象に、最初の @Cc の先頭を固定。分割された図を示す定型見出しと仮定した場合、同じ雄牛図の後半 f72r1 は `oteeo`、別の一対 f70v1 と f71r は `dalalody`, `olkeeody` で **3面とも非一致**。最外円の中のどの独立語にもない。比較の単独8面にもなし。点だけ／コンマでも切るの両方、4版で同じ。単語境界をなくすと ZL・RF では単独図 f72r3.1 の `…teo.sheol` をまたいで `osheo` が生じる。これは1語としての陽性ではない。著者は再使用を必須とは言っておらず、この結果は「見出し再使用」という追加予測についてのみ有効。同じ対の残りは独立の星座ではなく、4転写も同じ手稿。

## 読みの必要条件と現物対照

- 変換表1–2で `o-sh-e-o` は V–P(開母音を最低1つ挟む)R–T–V。母音条件を緩めると *bipartīva* の子音 bprtv は可能。`t` を M+M に当てた `tosheo` も nnbprtv だけなら可能。ただし + の定義を開母音列に限定し、§4.1 と原則6を文字通り使うと、*nōn* で n 直前の長い ō を示す文字がない。短音化・縮約の例外を仮定するかは別。子音条件が通っても読みは一意でない。
- 著者が利用したという Whitaker 辞書の公開ファイル（当時と同版の保証なし）を検算。*bipartiv-* は動詞の第3語幹で、当該活用と汎用の第3語幹語尾32行のうち -a は0。形容詞は *bipartit-* で -a も取れる。後者の *bipartīta* は bprtt の最後の t と、表の最後の V が合わない。辞書を全活用・綴り交替・造語まで網羅した否定ではない。
- UDラテン語5資料 train/test で整数ID 903,662件。*bipartiva, bipartiua, bipartita, bipertita* そのものは全て0。関連語形 *bipertito*（PROIEL）、*bipartitum*（UDante）が1例ずつ。**この頻度から前者だけを棄却しない。** 後者について [Vat. Reg.lat.1370 f.26v 第10行、15～16世紀写本](https://digi.vatlib.it/iiifimage/MSS_Reg.lat.1370/Reg.lat.1370_0062_fa_0026v.jp2/full/full/0/default.jpg) の第5群を原図で確認できる。Dante『俗語論』第1巻第10章、[Princeton版 I.x.6](https://dante.princeton.edu/cgi-bin/dante/DispMinorWork.pl?REF=I.x.6-7&TITLE=V.E.) と UDante DVE-109（注釈 I.x.§4）は節番号・周辺語に異同があるが、*Latium bipartitum esse* の語形と、左右に二分する文脈は共通。UDと写本は同じ作品の1例であって、独立2例ではない。Voynich 本文の訳例でなく語幹対照。

## 再現

[PLAN.md](PLAN.md) が先行条件。後から追加したのは、著者指定の Stolfi の該当箇所（R1という番号は他の図で同一の物理的円を保証しない）、Whitaker の活用表行数、Dante 作品内の同定と写本確認。[OBSERVATIONS.md](OBSERVATIONS.md) は観察箇所・不確かさ。外部本文・画像は同梱しない。Python 3.12標準ライブラリで、このディレクトリから次を実行。

1. [sources.json](sources.json) の kind が ivtff / Stolfi / UD / WW のファイルを指定名で inputs/ に保存。既定の geometry.json は隣の R4 を使うか inputs/ に保存。
2. `python audit.py | cmp - results.json`。別の入力ディレクトリは VOY_MARG_DATA で指定。ハッシュ不一致なら停止。参照画像・文章は人手検査でありスクリプトは自動採点しない。
3. IVTFF は物理的中断や編者注を越えて接合しない。拡張字、異読候補、未知字は値を推定しない。全域は1レコード内のみ。f89v2.26,!Lf は [当該裏写りの注](https://voynich.nu/q15/index.html)に従って除く（IT/VTで各1行、対象語の出現なし）。`all_unspaced_loci` は頻度でなく該当行のリスト。UDは大文字小文字のみ区別しない。VMSの画像は原位置を確かめるもので、文字読解の独立した正解表ではない。
