# 追試手順と確認した版

実測環境は Linux／Python 3.12.16。操作は固定資料・コードを読み、標準出力と既存結果を照合する。原本に書き込まず、Git 操作・ネット送信は行わない。 `PROJECT` はこの監査フォルダの親。 `LATIN` は凍結 `round44-lockerby/input-lock.json` のラテン語 CoNLL-U 6ファイル、`CONTROLS` は古イタリア語＋古フランス語 CoNLL-U 4ファイルと取得済み `locker-chart4-data.jpg` をそれぞれ置く。他の入力は `PROJECT` 内の相対位置で読む。公開出典と入手経路は `round44-lockerby/sources.tsv` と下記。入力は最新版ではなく固定ハッシュを得られた場合にだけ再計算できる。初回の実行では既存の読取専用入力で3つの `cmp` と独立再計算の `cmp` がすべて終了0。

```sh
# この監査フォルダから。LATIN / CONTROLS は各自の固定資料の絶対パス。
set -eu
AUDIT="$PWD"
PROJECT="$(cd .. && pwd)"
: "${LATIN:?LATINに固定ファイルの絶対パスを設定}"
: "${CONTROLS:?CONTROLSに固定ファイルの絶対パスを設定}"
sha256sum -c SHA256SUMS
(
  cd "$PROJECT/round44-lockerby"
  sha256sum -c SHA256SUMS
  sha256sum -c PLAN.sha256 INPUT.sha256
  python3 -B probe.py . "$PROJECT" "$LATIN" "$CONTROLS" | cmp - results.json
  python3 -B chart.py | cmp - chart-results.json
)
(
  cd "$PROJECT/round45-lockerby-m2"
  sha256sum -c SHA256SUMS
  sha256sum -c PLAN.sha256
  python3 -B probe.py . "$PROJECT/calendar/RF1b-er.txt" "$PROJECT/round44-lockerby/results.json" | cmp - results.json
)
python3 -B "$AUDIT/recheck.py" "$PROJECT" "$LATIN" "$CONTROLS" | cmp - "$AUDIT/rechecks.json"
```

- R44の入力はZL/IT転写2ファイルとUD 10ファイル。チャートJPEG `locker-chart4-data.jpg` のSHA256 `13336f53ed940fae7baa7503561176e2bb7162a0ba7a814049089ba1fa6b9c51`。作者公開URLへの現時点の閲覧経路は応答しなかったが、今回視認したキャッシュJPEGは凍結版と同バイト。掲載数値の独立転記は `recheck.py` にあり、原画像を再配布していない。
- R45の[公開RF1b-er](https://www.voynich.nu/data/RF1b-er.txt) SHA256 `eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2`。R44出力 SHA256 `8eebe6dade5c55c201f2dc71002793a36b28d45ee81ce36cc6e40968044c4f0a`。R45記載の参照 `cipher/m2.py`（`ed451b39cce77aa11666862633319530199b94e9df20c4f18fba21c56621def6`）と `cipher/cipher.py`（`5d5588fbd0ea9047ed829a683ad0b7adff57e33ea349a10141752da02f6e6092`）もバイト一致、独立実装の計算には import しない。
- `recheck.py` は原実験実装を参照実行しない。改めてCoNLL-Uヘッダから文を分類し、転写のページメタデータから折丁を特定し、過剰分は `Fraction`、M2は規則を正規表現で実装。出力JSONには丸めの上限・合併に対するTVD/JSD・対照・全頁校正・各折丁の値が入る。分割追加で `y` のみを希釈するための理論上必要群数も出すが、実際にその区切りを得られる、あるいは他の対応も成立する証拠ではない。
- 歴史上の前丸め版、著者のGutenberg試料とTakahashi全文からの数値再現、明瞭な空白を消す試験は、このコマンドの確認に含まれない。
