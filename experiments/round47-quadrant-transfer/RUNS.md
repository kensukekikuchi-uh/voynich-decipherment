# 再計算

使用環境はLinux／Python 3.12.16。指定した共有研究フォルダに作った別実験で、元の凍結実験やGitは変更しない。以下をこの実験フォルダで実行すると、ローカルにある固定版資料を読むだけ。Python 3.10+標準ライブラリのみ。本文は公開転写を参照し、データパックには原図、転写全文、画像アトラスは同梱しない。

```sh
set -eu
: "${ATLAS_ZIP:?既存の voynich-explorer-data-v1.zip の絶対パス}"
P="$(cd .. && pwd)"
sha256sum -c SHA256SUMS
sha256sum -c PLAN.sha256 GEOMETRY.sha256 TWO-WORD-PLAN.sha256
python3 -B probe.py "$P" "$ATLAS_ZIP" | cmp - results.json
python3 -B two_word.py "$P" "$ATLAS_ZIP" | cmp - two-word.json
```

- ZL3b-n は親の `ZL3b-n.txt`、IT2a-n は親の `structure/IT2a-n.txt`、版は `probe.py` 冒頭で検査（[転写配布案内](https://www.voynich.nu/transcr.html)）。[Simone Systems Research の現行配布場所](https://simoneresearch.com/research/voynich/explorer/voynich-explorer-data-v1.zip)とは、ファイル名でなく実行時のハッシュで比較。Atlasの位置は部分自動で、成功候補にした2語だけ最後にオリジナル画像を拡大して位置を戻した。密な輪における全字群の箱を人手で校訂したわけではない。
- `PLAN.md` と `GEOMETRY.md` は語形計算の前にハッシュ固定。図の配置・座標は目視。 `TWO-WORD-PLAN.md` はA/Bの得点を読んだ後、Hの対象語を探す前に別固定。すでに他の研究で見た図や一部字列を含み、完全な初見の試験とはしていない。
- 全24配列に対し、各役割に同じ語を二重に割り当てない二部マッチング。通常は円周順を保つ8配列だけ。場所が未確定の読みは位置比較の主点に使わず、全方位に入れる上限を別に出す。前後の無関係な文字が加わるような連結は不採用。ここでの「上限」は観測できる文字列と転写からのもので、写真に隠れた未知語の意味を上から評価したものではない。
- 既知陽性の機関画像URLと位置、両手稿画像のSHA・画素幅は `GEOMETRY.md` と `geometry.json`。元画像はそのハッシュの保存済み版を使った。Waltersの写本目録p.27で上 `hiemps`／下 `hyemps` の別形を確認し、本文で追記した。比較用のgeometryの役割配列を読み合わせの後に変えていない。
- 2語呼出は同じ測定コードの区画・語の選別を使う。 `two-word.json` の版ごとの対象行・句位置、Bカタログの矩形、対象3パネルを除く通常行の分母、Hで全8配置0を再確認できる。数字を人為的に増やす陽性対照で4区画を回収し、全方位に同じ1語を繰り返す対照から固有4語は回収しないことも、毎回 `self_test` で確認する。
