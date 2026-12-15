# 追試

Linux・Python 3.12。固定されている元パックを読み、元の目視票集計の完全一致と、監査の補助的な条件の全補完を再計算する。原画を取得済みであれば、元 `SOURCES.tsv` の7識別子を `VMS-CAN.jpg` 等として用意。 `--images` はそのSHAを検証する。取得元そのものの画像は同梱していないし、TLSや画像配信が変わっている場合の同バイト再取得は保証しない。Baselの追加読取りは公式プレビューの目視で、7点とは別。外部への通信・Git・資料の更新は以下の操作に含まれない。

```sh
set -eu
: "${RAW:?元資料と同じ7画像を識別子名で保存した絶対パス}"
sha256sum -c SHA256SUMS
python3 -B recheck.py ../round44-edelstein --images "$RAW" | cmp - results.json
# 任意: Pillowで座標・原図サイズ・SHAを確かめる。--outなしなら画像は書かない。
python3 -B visual.py ../round44-edelstein "$RAW"
```

`recheck.py` は画像分類器ではない。原図の形状の一致・不一致はREADMEの目視、位置・公開リンクは元の `SOURCES.tsv` を参照。 `results.json` の全補完は物理的に既知の特徴を固定した集合の大小で、仮説の尤度ではない。描写差を無制限に許す比較には外挿しない。
