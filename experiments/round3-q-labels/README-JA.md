# 図のラベルと本文で q は機械的に出し分けられるか

**いいえ。図につく短い文字列にない q が本文の行頭にはある例がある。しかし同じ面の、しかも同じ本文行の途中に、q のある形とない形が並ぶ。** したがって「図の説明なら省き、本文なら付ける」という一本の規則では元の綴りを復元できない。q は EVA という転写法での記号で、音や語義、そもそも独立した一文字かどうかは未決。以下は文字列と写真の照合で、訳や同じ言葉の認定ではない。

## 一つの面で確かめる

イェール大学図書館所蔵 [Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046) の f83v（83葉裏）。リンクは同館が返す原画像の部分。複数行が入る場合は中央の行を見る。

- [図のラベル 35](https://collections.library.yale.edu/iiif/2/1006225/2190,2536,297,167/full/0/default.jpg) は小さな輪で始まる `okaiin`。
- [本文 30 の最初](https://collections.library.yale.edu/iiif/2/1006225/710,2564,388,178/full/0/default.jpg) は輪の前に下に延びる 4 に似た筆画がある `qokaiin`。
- [同じ面の本文 8 の途中](https://collections.library.yale.edu/iiif/2/1006225/959,664,554,186/full/0/default.jpg) は第2語と第3語でこの2つが隣接する。左にその筆画があり、次は輪から始まる。4転写でこの2語と位置が一致する。

f82v でも [本文 34 の途中](https://collections.library.yale.edu/iiif/2/1006223/964,2287,1026,161/full/0/default.jpg) の第2語に q があり、第6語にない。この面で比較したのは上の面より i が一つ少ない形。

## 最初の位置を揃えた全候補

検査範囲は [ZL 3b](https://www.voynich.nu/data/ZL3b-n.txt) 全体。転写で L に分類された1,029箇所のうち、ピリオドと図をまたぐ区切りを含まないのは929箇所。注記を除いた文字列全体が `q?o[a-z]+` に一致する469箇所を、同じ条件に合う P0（本文）各行の先頭865箇所と照合した。比較のためだけに先頭の q を一つまで除き、それ以外のすべての記号、面・パネル番号、ZL の筆者区分が同一のものを抽出した。同じ形で q の差がない組も含めた。元の綴りは消していない。転写の [分類・番号](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=21) は注記の単位で、面上の物理的な行番号ではない。

|面|ラベル|本文の先頭|観察|
|---|---|---|---|
|f77r|[3](https://collections.library.yale.edu/iiif/2/1006212/755,323,272,193/full/0/default.jpg) otedy|[25](https://collections.library.yale.edu/iiif/2/1006212/904,1507,293,184/full/0/default.jpg) otedy|いずれもなし。本文は段落開始|
|f82v|[41](https://collections.library.yale.edu/iiif/2/1006223/964,2584,292,165/full/0/default.jpg) okain|[8](https://collections.library.yale.edu/iiif/2/1006223/832,763,330,165/full/0/default.jpg)・[22](https://collections.library.yale.edu/iiif/2/1006223/868,1572,330,165/full/0/default.jpg)・[27](https://collections.library.yale.edu/iiif/2/1006223/861,1861,340,185/full/0/default.jpg) qokain|3箇所とも本文だけにあり|
|f82v|[44](https://collections.library.yale.edu/iiif/2/1006223/1860,2658,253,194/full/0/default.jpg) okol|[19](https://collections.library.yale.edu/iiif/2/1006223/886,1380,281,165/full/0/default.jpg) qokol|本文だけにあり|
|f83v|[35](https://collections.library.yale.edu/iiif/2/1006225/2190,2536,297,167/full/0/default.jpg) okaiin|[30](https://collections.library.yale.edu/iiif/2/1006225/710,2564,388,178/full/0/default.jpg) qokaiin|本文だけにあり|
|f88r|[15](https://collections.library.yale.edu/iiif/2/1037112/1262,1191,272,194/full/0/default.jpg) okol|[27](https://collections.library.yale.edu/iiif/2/1037112/503,2617,304,184/full/0/default.jpg) qokol|本文だけにあり|

ZL では5ラベル・4面・8組。[f83v.15](https://collections.library.yale.edu/iiif/2/1006225/592,1575,347,168/full/0/default.jpg) は ZL・RF が k、IT・VT が t と読んだため除外した。残る7組で両側の対象語が4転写すべてで一致。原画像で上記13箇所（5＋8）と行内の2例を見比べた。先頭の長い筆画の有無は転写と整合する。ただし f82v のラベル41・44は淡く、かすれや消失を否定できない。

**限界。** 本文だけに q がある6組は3面に集中し、1ラベルを3回使う。唯一の不変例だけが段落開始で、ほかの6組はすべて段落途中。先頭という語順を揃えても、画像での左端の差は幅の3.4～51.8%あり、版面位置や筆記条件の効果は切り離せない。比較的近い f77r.3 と f82v.41 では差が3.4～5.3%、それ以外では28～52%。段落の状態を条件にすれば表内だけは説明できるが、これは結果を見た後の説明であり、別データでの予測ではない。4転写は独立した4写本ではない。先の行内2例も含め、長い文脈に依存する規則は否定していない。この検査は同じ行の前語を使う別試験とは対象が異なる。

## 照合と追試

- `identify.py` → `candidates.json`：ZL を起点に [ZL3b-n・IT2a-n・RF1b-e・VT0e-n](https://www.voynich.nu/transcr.html) の先頭同士を突合。4転写一致の有無と段落開始タグも保存。筆者区分は ZL の分類を使用し、独自の筆跡鑑定ではない。
- `map.py` → `boxes.json`：[Voynich-Units 保存の座標](https://github.com/lrozanova/voynich-units/tree/956a7c4fc39981f4d116fa3f4edfccce6d065571/data/voynich-units/morphometry_voynichese/voynichese_boxes) と VT 文字列の一致部分を対応づけ、面ごとに元の写真座標に変換。今回の候補を含む行は変換の推定から外した。その他の本文で語の文字列と索引が一致したものの中心を対応点とし、2次元アフィン変換を最小二乗推定。誤差が18画素と中央値の3倍の大きい方を超えた対応点を外して再推定（最大8回）。近似位置を左右72画素・上下48画素広げて写真と照合。領域のハッシュは写真全体をグレー変換してから得た画素列の SHA-256。配信 JPEG のハッシュではない。
- `context.py` → `context.json`：写真上の相対位置、比較に使える6箇所の本文語における既存インク中心座標との距離（5.70～12.35画素、中央値9.02、f83v.30 は対応座標なし）。座標データどうしは出自が共通するので、独立した精度の証明にはしない。ラベルには対応するインク中心座標がない。行内対照は上の5件に対象を固定し、同一行の第2語以降で、4転写の語位置と表記が一致し、両形が共存した全行。行全体の全語一致は要件としない。
- 座標出典：[Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html)、2026-11-22版、[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。協力者 nablator、christopear、Shlomo1、EMZS、powder9。元の語座標は Voynichese Project（Apache 2.0）。座標を照合・再推定し、切り出し位置を算出。人手で全語を確定したものではなく原著者の承認を意味しない。写真・座標データの原本は同梱しない。

保存版を複製した作業フォルダで実行（JSON を再生成）。Python 3.12.16、NumPy 2.3.5、Pillow 13.0.0、curl。データ用に空のフォルダを指定。最初の照合だけなら NumPy・Pillow は不要で `fetch.py --text-only`、続けて `identify.py` を実行すればよい。入力は版を固定しており、公開元が差し替わるとハッシュ確認で停止する。

```sh
export VM_ROOT="$(mktemp -d)"
export VM_CONTROLS="$VM_ROOT/vt" VM_PHOTOS="$VM_ROOT/photos" GLYPH_MAP="$VM_ROOT/glyph.zip"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -B fetch.py
python -B identify.py
python -B map.py
python -B context.py
sha256sum -c SHA256SUMS
```

