# 再実行時の入力と操作

`stage.py` はGit収録版で及ばない小さな前提記録を指定SHAで補うだけで、外部原典を同梱・取得しない。原典キャッシュに読み取りだけ許す。出力する実験については `overlay` と新しい作業用キャッシュに出力する。元のGit作業ツリー、元のパック、元の入力キャッシュでは実行しない。各作業はローカルで完結した。公刊元URLと検算用ハッシュは [sources.tsv](sources.tsv) と各凍結パックの `corpus.json / sources.json / checked.json` 等。

| ID | 実行内容（指定 `overlay/<case>` 内） | 入力配置と検算 |
|---|---|---|
| A025 | `python3 -B verify.py --external` | `END_DIR` に公開原表・変換表の固定キャッシュ、`ZL` にZL3b-n.txt、`NEREUS_TRANS` にIT2a-n/RF1b-er、`DAY_IMAGES` に `image_key.json` 指定のYale原画、`DAY_FONT` に `image_key.json` のハッシュと一致するDejaVu Sans。検証中に出来る画像は自動生成された別の一時フォルダへ。 |
| A037 | `python3 -B audit.py` | `LEAF_CACHE` の `king-page.html`、ZL3b-n/IT2a-n。版は `PRE.json`／結果に固定。原画には保存済みのYale番号があるがDT対応の不在は未解消。 |
| A041 | `python3 -B audit.py` | `LEAF_CACHE` の `richter.html`・`TT-f84v.htm`・ZL3b-n・IT2a-n、`BALNEA_CACHE` に一次資料ページ。参照名とURLは `audit.py` と `../round2-balnea/` を参照。図4は取得していないのでコードの成功と別。 |
| A049 | `python3 -B keys.py; python3 -B anchor.py; python3 -B evaluate.py; python3 -B blindcheck.py` | 先に `a049_overlay.py` を実行。 `LEAF_CACHE` に `../round17-chornyi/sources.json` で指示されたPDFと画像、ZL3b-n/IT2a-n。 `--record` と `--fetch` を付けない。 |
| A069 | `python3 -B verify.py` と `for m in alphabet position runs parallel; do python3 -B "$m.py" \| cmp - "$m.json" \|\| exit 1; done` | `VM_ROOT` を各件の一時 `overlay` にし、そこにZL3b-nと `structure/IT2a-n.txt`・`structure/RF1b-e.txt` を元のSHAで置く。 `VM_FLORIO` と `VM_ALC` に固定辞書テキストとALC 0.4.0のZIP。DataCite説明文3件は別照合。 `verify.py` の外部画像オプション無し。 |
| A073 | `python3 -B exact.py; python3 -B lexicon.py; python3 -B review.py; python3 -B actual.py; python3 -B review.py --check-png` | `VOY_MARG_DATA` は**書込可能な新規の一時入力フォルダ**。 `corpus.json`・`images.json` の必要ファイルへの読み取り参照だけを置き、 `actual.py` 自身はそこに新規PNGを作る。元データへのシンボリックリンクをPNG名に置かない。PyMuPDFで原PDFを検査、NumPyとPillowは冒頭の版。 |
| A101 | `python3 -B context.py` | `CONTEXT_CACHE` の4転写。 `--make` と `--fetch` 不使用。スクリプトが凍結JSONと比較。 |
| A113 | `python3 -B sources.py --images; python3 -B audit.py` | `inputs/` に `sources.json` で指定の9ファイル。 `audit.py` は作業用コピー内のresults.jsonを書くので実行後と前を比較。今回、元の確認済み `inputs/` へ読み取りリンクし、この2コマンドには書かせていない。 |
| A121 | `python3 -B verify.py` | `PLANT_CACHE` に `checked.json` の46ファイル。画像の数・未登録の代用品・生薬情報を加えない。 |

必要なキャッシュが見つからなければ欠けた名前を記録し、そのケースの該当チェックを「未実施」にする。入力の一致を飛ばしたり、近い版（似た転写、図1で図4、同図の異解像度）を同一版として扱わない。

`python3 -B metrics.py "$base/stage"` を使うと各件の集計表・閾値の重要な箇所を、元研究コードを再実行せず凍結JSONから照合する。これを生資料の検証や別の新規データでの追試とは数えない。

