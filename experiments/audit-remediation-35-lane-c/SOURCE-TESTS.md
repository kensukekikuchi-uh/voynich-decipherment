# 再実行の範囲と手順

各元パックは BASELINE.tsv のGitコミットから `git archive <commit> experiments/<experiment>` で作業用ディレクトリに展開する。ローカル旧資料の原SHAが一致することを確認し、元のGitディレクトリ・元パックを上書きしない。画像・エディションはそれぞれの出典URLから取得し、SOURCES.tsv と元パックのチェックサムと照合する。キャッシュの絶対パスが固定されているスクリプトを他の環境で動かす場合は隔離環境内にそのパスを用意する。供給元で画像の再エンコードがあれば、バイト一致と同紙面の目視を別にし、エラーを「成功」に変えない。

|ID|旧コードの再実行|
|---|---|
|A050|`python -B score.py`。兄弟 `round11-italian-key/images.json`、元の `plan.lock`・`readers.lock` を補うと旧SHA全14点一致。以前の監査にある `spotcheck.py <展開したround18>` の結果と A050-sensitivity.json を比較。新診断はこのパック内の `python -B A050-cross.py` と A050-cross.json を比較。新画像は `python a050-plates.py <workspace_root> <staging>/anonymous` の出力とキーで照合。|
|A060|旧監査のDavis・kernels・interior_raw NPZの3つを SHA一致で補い `python -B verify.py`。TEIは `//t:collation` 内のcatchwords記述を、直近の親 `ancestor::t:msPart[1]` の識別欄・葉範囲と対照。|
|A100|`python -B geometry.py; python -B second_check.py`。f88v元の3方法とf99r辺の8 Lf/7物を再計算し、`first.json` と `second.json` 一致。図・銘位置は元の手動記録、プログラムで図を新検出した結果ではない。|
|A104|正しい画像・Purdue HTMLを `PLANT_CACHE` に用意し `python -B assess.py`（凍結59件を総確認）。別 `python -B A104-compare.py <展開したround4-caption-geometry> <napdb.html>`。出力は replay/A104-enrichment.txt。強めの読みに補助スクリプトで仮想的に補完する枝と、元のkeyの枝を別で記録。|
|A112|`round4-label-first` 兄弟依存がある。コピー内 `python -B assess.py; python -B diagnosis.py`、画像の再生成は同じキャッシュ・フォントで `python -B prepare_second.py <temp_png>`。PNGは成果に含めない。|
|A128|`python -B audit_scale.py | cmp - results.json`。図の公開ソースを見る場合、必要条件は `PLAN_SCALE_TRANSFER.md`、座標は `measurements.json` と `native_bay_boundaries.json`。結果の再計算は58境界を再トレースした結果ではない。|
|A144|`python -B predict.py | cmp - predictions.json; python -B verify.py | cmp - result.json`。Nothaft校訂PDFの画像表 `pdfimages -list` と17 IRHT canvas labelsの確認。旧写真だけから物質断層や筆順を推論しない。|
|A148|兄弟 `round7-omor`、SHA一致の ZL3b-n.txt / IT2a-n.txt / RF1b-er.txt とglyph.zip。 `python -B check.py <edition-dir> <glyph.zip> f5v=<1006085 JPEG> ... f53r=<1006178 JPEG>`。images.tsvの全7指定写真で実行し、固定3版の結果・画像7点を検証、元のhuman_readingは手動記録。|
|A156|`python -B verify.py --zl <ZL3b-n.txt> --it <IT2a-n.txt> --out <tmp_json>` を元のresult.jsonと `cmp`。資料の観察範囲は ROLES.md。論理は保存済み局所を照合するもので、太陽・月を自動認識した結果ではない。|

新しい匿名画像のSHA: A050のC-panel-1 `9119f14a8c09c60728e6187588941014b704f2c77b566769ccc09890c6bd0f43`、2 `c8143424ef7305c2d0692e77b2fa6c4bcaebcdea8722e618af063aabaf473acb`、3 `ecacd2705b58ba786d5948fbd7b7a5d949f7b3956c0c72613a244cdbda9c0ff4`。A104の2切片は EVIDENCE.md に座標とSHA。手動記録は範囲を示すが、人間による独立再読を代替しない。
