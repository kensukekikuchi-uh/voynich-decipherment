# R49 oror｜3位置による語義の橋渡しの独立追加点検

**判定：固定版の主要結果を再現。指定の3位置を同じ綴り・同じ物に結ぶ条件は成立せず、別葉への予告検査も0件。** これは公表された具体例の点検であって、似た綴りが同じ意味を持ち得ないことや、植物種・色材・文章の意味の判定ではない。

対象は `round49-oror` の SHA256SUMS `5e83afbd56b13f9b97a8bea2fea44acdc6c860d1e82a430a07aa8bbe04683859`。元173件とは別枠。元資料・実験コード・Gitは変更していない。

## 公開説明と作者自身の計算表

- [固定版の公表解説 §8](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md#L197-L214) と [§18](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md#L342-L351) は、f102v2の赤い根、f100rの植物の札、f116vの欧文様の行の末尾を結ぶ主張。[作者README](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/README.md#L35) はf100rを上の容器の下と説明する。これらの位置指定は後から統一していない。
- [Attack 39集計](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L423-L519) は実際にはf100rを含まない8箇所で、f116v.1では記録したヴォイニッチ字2群の1群目。[Attack 40](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack40_reduplicated_paradigm_and_bilingual_f116v_synthesis.json#L677-L680) も `oror . sheey` を混在行の冒頭としていて、同じ作者の公表解説と違う。[図像目録](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/visual_botanical_astro_identifications.json) はむしろ解説と同じ主張を繰り返す。目録や生成スクリプトの記述は、独立した転記や再観測ではない。
- Attack 39とZLのカンマ結合で**同じ8位置**。カンマをすべて区切りにすると同じ8件でもf76r.5が消えf112v.10が入る。追加点検：fRos.133には `???` だけの不読区画が前にあり、区切り通りに不読を別の区画として数えると末尾27/27、作者表は26/26。そこだけ不読区画を数えないと8件の行内順番・長さもすべて表と一致する。異なる出現やふたつの札ではない。これが作者の実装上の理由かはコードの実行では確認していない。

## 写真で実際にどこを指しているか

| 位置 | 固定写真・転記で確認した内容 | なお未確認 |
|---|---|---|
| f102v2 | [Yale原画](https://collections.library.yale.edu/iiif/2/1006252/full/full/0/default.jpg)では、`oror` と転記される .3 は上段の青い容器とその右の暗い葉の間。容器内の .1/.2 と物理位置は別で、.3への指示線は見えない。[著者の赤根切片](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/pages/f102v2_oror_alkanet_root_enh.png) は下段中央寄りの赤系の根が2つ見え、右の淡い球状の根は切片外。下段 .25–29 のどれにも `oror` はない。 | 上段の淡い札が容器・葉・別の物のどれに付くか、末字の写真での確定、根の植物種・顔料。旧集成の同じ上段札には `orar` とする1行もある。 |
| f100r | [Yaleの第3段](https://collections.library.yale.edu/iiif/2/1006248/530,1620,820,680/full/0/default.jpg)で、容器を除く2番目の根の左は .18。4現行転記と [旧集成](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/) の5読みに `orol`、末字は原画でも交差した小画が左下へ払う形。上の別箇所 .17 は `shockhey`。READMEの別位置解釈を採ってもf100rから独立 `oror` は出ない。 | ZLは .18 を植物126の札の後半と注記し、旧集成は第2植物の根の近くとする。物への帰属は一意でなく、全員が末字以外まで写真で一致したわけでもない。 |
| f116v | [Yale原画の混在行](https://collections.library.yale.edu/iiif/2/1006277/555,455,1150,175/full/0/default.jpg)でも[著者自身の切片](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/pages/f116v_incantation_crop_enh.png)でも、第一群 `oror`、第二群 `sheey` は最下部の混在行の**左端**。右には別の字列と小さい丸形がある。編集ID .1は物理的な最上行を意味しない。 | 左側の赤系斑は語義と線で結ばれていない。右端の丸形は旧集成も汚れ・欠損の可能性を留保しており、字に決めない。 |

目視の位置確認には今回の監査者も先行A票として参加済みなので、新規の独立票には数えない。字形だけを見た別の先行2人は、f100r.18の末字を両方 l、f116v第1群の末字を両方 r、f102v2.3の末字を両方保留。対照は各7/8合致、1/8保留。画像台紙のバイト再生成・選出規則は確認したが、盲検成績はこの試料とAI読影者に限る。

## Lfは1箇所、別葉のテストは対象なし

同じ短い綴りが一群で出るのは ZL 8、IT 5、RF 3、VT 5箇所。植物札に用いる Lf の**局所ID数**で、ZL/RFは各194、IT/VTは各195。そのうち独立 `oror` は各版ともf102v2.3だけ。弱いカンマを場所ごとに連結／分離し、明示された異読だけを許しても追加のLfはなかった（不明字は補わない）。この4つは同じ写本を伝える版で、IT/VTの5箇所も同じ。4つの独立な証拠や、194/195種の別の植物ではない。ITとVTにはf116vの当該Lxが収録されておらず、異読票・否定票にしていない。

f102v2では、これら4版で区切りや掲載異読の選択を広げても `orar`・`okor` は独立群にならない。上段.12にはZL/RFの長い `okoroeey` があり、旧版の `orar` は下段でなく上段.3相当の異読。綴り違い一般・語幹一致・手稿の別機能を、この狭い判定から退けてはいない。別葉で先に適用できる同綴り別札が0なので、色や意味の予測は**0件実施**であって、0件成功の有効な追試ではない。

## 再現

`recount.py` は保存済み原典19ファイルのSHAを照合し、作者配布コードを実行せずに別のパーサーで集計（全位置・行役割・ファイル行番号一致）し、当監査の追加感度を出す。`recount.json` はその標準出力。写真は元のSHA付きYale原画のみを監査作業領域で開いた。一次資料、転写全文、画像は再配布しない。

```sh
# SNAPSHOT: 固定のround49-oror、CACHE: sources.jsonどおりに取得した、新しい入力／画像再生成用フォルダ
(cd "$SNAPSHOT" && sha256sum -c SHA256SUMS)
(cd "$SNAPSHOT" && VOY_MARG_DATA="$CACHE" python3 -B check.py | cmp - result.json)
(cd "$SNAPSHOT" && VOY_MARG_DATA="$CACHE" python3 -B audit_tiles.py)
sha256sum "$CACHE/m49cells.png" # dad2f2f2ce104aab814959ee2ba891f5766d02807f455f9d265f822948235778
python3 -B recount.py "$CACHE" "$SNAPSHOT" | cmp - recount.json
sha256sum -c SHA256SUMS
```
