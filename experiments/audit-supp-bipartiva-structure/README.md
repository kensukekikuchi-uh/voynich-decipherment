# 独立点検：Hamidullin 2017 §4.10 の「二分する」説

**判定：重大な再現漏れなし。原画から否定語を確定したわけではなく、図の型からの読解も未成立。** 元パック `round58-bipartiva` の固定マニフェスト `2326a7276a2beadd1ee30fc39889e67078baac8107e54d8bc22984bc339eb233` と6/6のSHA一致。元の `audit.py` は固定出力にバイト一致した。別実装で、旧Stolfiの分かち、4つの版での同位置と全域出現、語形対照を照合。参照原本と元パック・Gitは変更していない。

## 1. 刊行案と手稿の転写は同じものではない
[原著2017-04-07, §§3.1–3.3、4.1、4.10](https://www.academia.edu/32318184/Possible_key_to_the_Voynich_manuscript_2_0) の刊行語は `osheo`、`tosheo`、f71vの次の語 `pasar`。最初の2語に *bipartīva* と *nōn bipartīva* を当て、最初の図に同じ星座の別面があることに触れた試案。第2語には *pāgār* を提案した。作者が引用する [Stolfi 16e6](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) は、f71v.R1.1 の H が `osheo.parar`、C は `oshe*.parar`。Cの不明字をoに直さない。新4転写 f71v.1 は第1語 `osheo`、次はすべて `parar`。Stolfiは転写層の集合であり、著者が何を見てsとしたかを推測しない。印刷どおりの表で語中の s は C なので g を候補に持つが、r=R にはr/rrだけ。次語を `parar` に据えたまま *pāgār* の子音条件は通らない。

f89v1では旧H/F/Lが `.P1.7a` を段落末記号で終え、その直後の `.P1.9` が `tosheo`。旧 `.P1.7` はFが `osheo.kaiin`、H/Lが `osheo!kaiin`。Stolfi同梱説明の !/% は版対照用の埋め文字で、Hamidullin自身の ! の用法や物理的な空きと同一でない。埋め文字を除けば H/L は一続き。新4版は f89v1.11 を長い一語 `osheokaiin` とし、f89v1.13 の `tosheo` は2版で段落印付き、2版は同位置・同語だが印を編集上付けない。旧Fだけから無条件に肯定／否定の並列を立てない。新4版で完全一致を拾うと、`osheo` は f71v.1 だけ、`tosheo` は f89v1.13 と f66r.69 の2件（どちらも行頭、後者の語義は未検査）。

## 2. 判読と見出し反復を別にする
[Yale f71v/f72r1](https://collections.library.yale.edu/iiif/2/1006203/full/full/0/default.jpg) の核画は同じ牛の意匠の別々の円図。[f70v1](https://collections.library.yale.edu/iiif/2/1006201/full/full/0/default.jpg) と [f71r](https://collections.library.yale.edu/iiif/2/1006202/full/full/0/default.jpg) にも、それとは別の山羊・羊形の一対がある。「同一の円の物理的な左右片」ではない。R4で決めた12区画中、既知値を見たf71v以外の3半面は、最初の `@Cc` で `oteeo`（同じ星座）、`dalalody` と `olkeeody`（別の一対）。0/3**面**は独立の3星座ではない。未知の別星座への移植は、この一対1組で未再現。単独8区画も0件。編集上の最初のローカスは写字時の最初の位置と同義ではない。弱い空きの扱いを2通りに変えても結論は同じ。別の感度検査で、4転写とも円周タグ全36記録（一次12を含む）の同じ2語を完全一致検索しても、校正位置 f71v.1 以外に新しい出現なし。ZL/RFの連結だけに現れる f72r3.1 は既存の語境界をまたぐ部分文字列で、完全一致の陽性ではない。逆読み・別綴りを別の語として探索していない。著者は定型見出しの反復を必要条件にしていないため、ここでは**追加予測が再現しない**と言えるだけ。

f71vの回転矩形は今回も得られた。点の付近から見える2つの群と、次語に二つの似た返しがあることを確認。高字はp/fの判断を留保、低字も似るという観察に留める。私は当該f71v矩形の先行票に参加していたので、新規の独立票として加えない。[f89v1](https://collections.library.yale.edu/iiif/2/1006235/full/full/0/default.jpg) の (1025,1590,1645,1960) で長い高字、次の小円、薄い低画が見える。続く字群との空きは見えるが、色の弱い画と末字の判定が残る。2段上の `osheo` 部分には先頭oと後続の細い画の間、またはkとの境に強い独立語の印を認めない。同座標を既知の候補と照合した非盲検の再確認であり、「写真で `tosheo` を新たに確定」としない。

## 3. Danteは実在の近縁語形の対照で、訳語の発見ではない
[Reg.lat.1370 f26v画像0062](https://digi.vatlib.it/iiifimage/MSS_Reg.lat.1370/Reg.lat.1370_0062_fa_0026v.jp2/full/full/0/default.jpg) は [BAVのマニフェスト](https://digi.vatlib.it/iiif/MSS_Reg.lat.1370/manifest.json) で15～16世紀写本、Danteの本文区間17r–54v。指定の (345,869,1392,1017)、中央の行の第5群は `bipartitum` と読める。直前は `Latium` 寄り、第3群は `primum` と読める。 [Princeton版 I.x.6](https://dante.princeton.edu/cgi-bin/dante/DispMinorWork.pl?REF=I.x.6-7&TITLE=V.E.) と [UDante DVE-109](https://github.com/UniversalDependencies/UD_Latin-UDante/blob/master/la_udante-ud-test.conllu) で第3語は `primo`。Danteの同一作品中の同じ二分文脈、同じ *bipartitum* の語形（中性単数・対格）の例であり、三つの独立用例ではない。Danteの執筆年とこの物理写本の年代も別。

使用したWhitaker公開版では `bipartiv-` は動詞の第3語幹。該当する3/4または汎用の32行で語尾-aは0。形容詞にあるのは `bipartit-`（-aを取れる）。現に見えた `bipartitum` は著者の `bipartīva` と同綴りでなく、`bipartīta` も著者表の末尾Vが最後のtに対応しない。5種10ファイルの903,662整数IDに `bipartiva/bipartiua/bipartita/bipertita` は0。近縁はPROIELの `bipertito`（副詞、1件）とUDanteの `bipartitum`（1件）。辞書の使用版は著者当時と同一とは不明で、時代別・つづり別の不存在証明ではない。子音列だけでは `osheo`→bprtv と `tosheo`→nnbprtv を排除できないが、表のM+Mの中の + は開母音。著者がマークした *nōn* の閉じた旧長母音を明記する原則6とは文字通りには合わない。異音・慣習的略字まで否定するものではない。

## 再計算
`sha256sum -c SHA256SUMS`。独立コード `python -I verify.py --data /path/to/verified-data --yale-atlas /path/to/127-129 --frozen ../round58-bipartiva | cmp - RECHECK.json`。固定入力名とSHAは元パックの `sources.json` とここで追加した `ADDED_SOURCES.tsv`。図像と発音判断は人手確認、コードは既定データの条件・件数・ハッシュのみ照合する。今回の記録は2026-12-16 JST、元173件集計と別の監査単位。画像・原著本文・転写全体は収録しない。
