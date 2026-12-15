# 再実行手順（原本は読み取りのみ）

2026-12-16 JST。共通環境 Python 3.12.16、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0、PyMuPDF 1.26.6、zlib 1.4。`python` はアサーション有効（`-O` 不使用）、各画像処理で原ファイルのSHA-256を取り違えない。

## 0. 元台帳と入力を作業用ディレクトリへ

`stage.py ORIGINAL_ROOT SCRATCH_ROOT` は、元 `voynich-decipherment-git` を `git show` と `git ls-tree` で読み、同じ親の `voynich-decipherment` を取り込み外の入力候補として検査。`SCRATCH_ROOT` は空にし、先に `cases.tsv` をそこにコピーする。欠損は `UPSTREAM-SHA256SUMS.txt` の一致がなければ停止。ファイル数は各行の `archive_files_verified`、元実験別のSHAと追加したファイルの別を`stage-results.json`に記録。相対パスで実行する補助コードと公開配布データは、以下の説明と元実験のREADMEに従って読み取り用に指定。いずれも元実験のディレクトリでは実行しない。

## 1. 九件の実行と入力

- **A024**：`START` は exact SHA。兄弟 `parallel-text/{protocol_lily.md,yale_lily.json}` と `round12-hannig-terms/plates.py` のハッシュを別に照合。`LEAF_CACHE`に `hannig.pdf`・`ivtff.pdf`・`1006079.jpg` とGC/ZL/ITを置き、`sha256sum -c START`、`python -B audit.py`。f8r原図は1006090の同一バイト。追加の目視は元の矩形だけであり、新たな文字票ではない。
- **A085**：`measurements.json.gz`・`clearance.json.gz`・`margins.json.gz`を上流SHAから復元し `python -B verify.py`。測定前半/補助の19ファイル照合は `stage-results.json`。また、旧23面のYale入力JPEG（測定JSONの `pages`）とAllen地図ZIP（SHA `d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e`）・固定ZL/ITを用い、別コピーで `VM_INK=RAW_CACHE python -B geometry.py`、`geometry.py --clearance`、`margin.py`。色は凍結座標とP0条件を用いて `VM_INK=RAW_CACHE python -B stars.py CORPUS_DIR`、出力を別コピーと `cmp`。色対照の多数派・交替数と文字切断の判定は異なる。
- **A129**：`python -B gate.py | cmp - gate.json`、`python -B crop.py MSDATA OUT; (cd OUT; sha256sum -c ../cuts.sha256)`、`python -B contrast.py MSDATA OUT | cmp - contrast.json`。処理画像と2帯のTIFFは`inputs.json`と一致させる。追加の資料読解は対照であり、鍵データに足していない。
- **A133**：`python -B sources.py`、`python -B bleed_match.py | cmp - bleed_results.jsonl`、`python -B windows.py | cmp - projected.json`、`python -B inspect_dimple.py | cmp - chantilly_intensity.json`、`python -B msi_check.py REVIEW_DIR | cmp - msi-geometries.json`。必要な野帳のURL・画像SHAは `sources.json`。今回の公開透過追加は別経路と資料一覧の照合であり、元の画像検算と足さない。
- **A137**：`LOCK`・`LOCK-RECTO`を上流SHAで復元して `python -B verify.py`。五版の固定ファイルを実験と同じ相対参照位置に置き、`VM_INK=RAW_CACHE COLOR_CACHE=SOURCE_CACHE python -B observe.py` で原図の画素／転写／f2rの字形地図を再計算。`register.py` はf2r/f2v原画、`distance.py` は位置のずれと暗さの条件。紙の原画に見えるかと、転写に候補が含まれるかを区別。
- **A141**：`python -B fetch.py --check-only` で元16画像を照合し、`python -B verify.py PATH_TO_ZL | cmp - result.json`。別経路NTVMRの資料は画素寸法・URL・SHAのみ `supplemental-inputs.tsv`。f11vのID照合は固定ZLの `.P0` だけを本文順に列挙し、タグを除き `dd` を探した追加確認。`f11v.6` の `ddycthor` は `dd` を含むが、参照先を意味しない。
- **A145**：`BEFORE-INK`・`BASELINE`と3つの `.jsonl.gz` を復元。`python -B seams.py`、`seams.py --vms` で独語と手稿の予測を再トレーニングし、圧縮前の内容・モデル結果を固定値と比較。`score.py --recalculate` で原画から空白の確度を再計算、`verify.py` で分母・訓練との重複を検算。`diagnostic.py`、`paircheck.py` は事後の転写診断。公開資料はAllen地図・Yale・ReF・ZL/ITと原実験の依存ハッシュ。空き幅の順位は文字の意味でも真の単語境界でもない。
- **A149**：`derive-A149.sh`を参照。元の `factors.gz` を持ち込まずに再生成し、圧縮前後のSHA一致を確認。生成した証明で `python -B proof-audit.py --check` が確認するのは10対照の26件、比較側902境界証明・その内849被覆、具体例の最大3連続頻度421（元側該当476）。短さ39／LZ 88／全体頻度14／被覆頻度39、計180試行。これらは大域固定写像、展開予算8、私用不明1か所最大4字、長さceil(0.90m)以上、指定版・資料のもとだけ。`intervals.json` の生成に使うC++全探索を今回新規実行したという意味ではない。
- **A157**：`START`を復元。固定4版・95面を `python -B measure.py`／`audit.py`、`python -B compare.py`／`origin.py` で公刊PDF p.36の画像と前後画像・Leiden f.44aの出典画像を照合。Princeton f.42a対の全ページ検索は当該面と前後各1面。葉番号・写真の同定であり、試料ないし植物の確定ではない。

実行の合否とファイルハッシュは `verified-results.json`。PASS は列挙した条件・固定データの範囲内であり、読めなかった箇所や得られなかった資料を合格にしない。
