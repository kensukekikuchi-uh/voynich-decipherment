# 再実行手順

前提：Python 3.12.16（PyMuPDF 1.26.6、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0、指定DejaVu Sansを各該当実験で使用）。初回監査のGitと、SHAが一致する元検証パックを**読む**。検証でファイルを作るときは新規一時領域のみ。写真や転写・論文は各公開URLの指定版か、各元パックが指す一致SHAのキャッシュ。同一版でないなら分離する。

```sh
sha256sum -c SHA256SUMS
b=$(mktemp -d -t voy-remed-d.XXXXXXXX)
python3 -B stage.py /path/to/archive-git /path/to/upstream-experiments "$b/stage"
cmp stage-evidence.json "$b/stage/stage-evidence.json"
```

各 `$b/stage/Axxx/overlay/<case>` から、外部入力を以下のように指定する。別マニフェストで不足を埋めず、元の `experiments` サブフォルダは無変更にする。

- **A015**: `VATNE_INPUT` に `gate.json` に記載した key.pdf/list.pdf/syon.pdf。 `python3 -B gate.py` を実行。次に当パック上から `python3 -B a015_boundaries.py "$b/stage/A015/overlay/round11-vatne" "$VATNE_INPUT" | cmp - a015-boundaries.json`。既報の検証とは別の数え方を説明する処理で、薬草名の翻訳比較はしない。
- **A035**: `python3 -B verify.py --archive /path/to/exact/voynich_replication_v1.zip --experiments --toys`。元ZIPのSHAは回収ログにも記録。元の圧縮台帳だけが得られない場合の別経路：Gitから抽出した `round15-averyanov` のPythonファイルを別の空フォルダにコピーし、`AVZIP` に該当ZIPの**絶対パス**を指定して `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B recover.py`。できた `counterfactuals.jsonl.gz` のSHAを `c976180a1a1a7a11a8b659c6b01fa0762e8ff42fbc70729fff983e57a1ff4294` と照合し、一時作業用Gitコピーだけに追加してverify。元研究にファイルを新たに足さない。ZIP内にある第三者のコードは検査では実行しない。
- **A055**: `LEAF_CACHE` に元パックが指定したZL/IT転写・前段の `sources.json` で固定した写真等・2刊本文を用意。 `python3 -B verify.py` と `YALE_F13R=/path/to/f13r.jpg python3 -B photos.py`。前段成果物の版は元 `START` の全参照と一致させる。 `stage.py` が作る `direct-only` は元Gitの直接不足だけを戻して前段SHAで失敗する対照。フル復元は `overlay`。 
- **A058**: `VOY_MARG_DATA` に6つの出力に列挙された外部入力、 `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`。該当コピーで `for j in anchor controls order register layout glyph; do python3 -B "$j.py" || exit 1; done`。それぞれが**コピー内の**JSONを書き換えるため、後で「そのままの」Git展開のファイルとSHA比較。f93rの交差検証はA086のGitコミット `ddc9abe24cfdd2660b4afe2e47d2efdc167152e2` の `round3-ink-order`・`round2-units` を別コピーに置き、元の `measure.py` を `VM_INK` の一時入力（`glyph.zip`・ZL3b-n/IT2a-n/RF1b-e・`raw/f93r.jpg`・`inkorder/093r-laz.jpg`）で実行。Yale画像SHA `e8ab4d7dcf7d758e2f0e05f9579ef5366a846c273f309ae603616a5e74bbec3a`・Lazarus処理像SHA `025f78184b7ca45aad0de286134daecee901bb103b5c4f27e69aa698b9f22057`。公開RAW目録の追加視認はこの再実行に含めない。 
- **A139**: `VM_ROOT` に同一バイトのコード依存と転写を置いた元検証ルートを指定（読み取りのみ）。 `VM_VIENNA` は史料の同版 `htr.zip`（元コード内の固定リビジョン）。 `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0` とし `for j in assess localized imageAudit sensitivity; do python3 -B "$j.py" --check || exit 1; done`。seedを1にして `sensitivity.py --check` をもう一度。8スレッド比較は**別のコピー**で `--check` を付けずに出力し、凍結値とJSON値ごとの誤差を比較。 `VM_INK` に座標の固定glyph.zipとraw写真、 `VM_KT_INSPECT` に空の出力フォルダを指定し `chart.py` を実行、生成された `registered.json` の比較で座標・元写真SHA・PNG SHAの一致を記録する。
- **A146**: `VOY_MARG_DATA` に元 `observations.json` の11入力を同ハッシュで供給し、`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B observe.py`。入力リンクは参照のみ、新規の `--fetch` や `--reader` は行っていない。元 `observations.json` とバイト比較。
- **A166**: `MAR_E6`（text16e6.evt.gz）・`MAR_ZL`・`MAR_IT`・`MAR_IMG`（Yale 1006272の原寸JPEG）を用意し `python3 -B verify.py --external --image`。元のローカル凍結SHAは `de998556…`、後日のGit `4549390f…` の一覧SHA `5714c949…` を代用しない。 
- **A171**: `VM_ROOT` に元の同ハッシュ転写・`round20-bhati` の補助、 `VM_MULLER` の初版DataCite JSON、 `VM_DANTE` に元の標本を用意。`python3 -B verify.py`。 `set -o pipefail; for j in control study shifts projection reduction; do python3 -B "$j.py" | cmp - "$j.json" || exit 1; done`。初版PDFの入手はこの追試とは別の未達条件。 

出典のURL・取得状態・SHAは [public-probes.json](public-probes.json) 参照。未取得の原著に似た別版を当てて判定を通さない。追試IVTFFは変更せず、各著者の報告、追試が試せる条件、再現の正誤、意味・読みを分離する。

