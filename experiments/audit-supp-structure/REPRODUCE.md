# 再現方法・資料

Linux、Python 3.12.16、画像確認時は Pillow 13.0.0 / PyMuPDF 1.26.6。元の文書はネットで再ダウンロードせず、凍結パックに指定された公開入力のハッシュと一致するローカルコピーを使った。当該公開版・実行前ロックと出力を照合したが、ハッシュは第三者の時刻証明ではない。独立確認コードは原実験や著者のPythonをimport・実行しない。

```sh
sha256sum -c SHA256SUMS
python -B recheck.py RESEARCH SAFAR_SOURCE BASRA_SOURCE SLOVENE_SOURCE | cmp - RECHECKS.json
SAFAR_GLYPH=GLYPH_ZIP SAFAR_IMAGE=YALE_F104V_JPG VERIFY_PLATES=1 \
  bash reproduce.sh RESEARCH SAFAR_SOURCE ALCORPUS_ZIP BASRA_SOURCE SLOVENE_SOURCE
```

- `RESEARCH` は3件の個別凍結フォルダ、ZL3b-n、structure、calendar、round20-bhatiを含む研究フォルダ。`SAFAR_SOURCE` は公開コミット固定の `cappelli_filter.py` と `README.md`（ローカルコピーの `.txt` サフィックス可）、`ALCORPUS_ZIP` は [ALCorpus 0.4.0](https://doi.org/10.5281/zenodo.21065898)。
- `BASRA_SOURCE` は原実験 `sources.txt` の `core` 入力の置き場。`SLOVENE_SOURCE` は固定の3転写と [CLARIN.SI の goo300k-tei.zip](https://hdl.handle.net/11356/1025) を `goo.zip` とした入力置き場。任意の `VERIFY_PLATES=1` は原 Slovene の PDF、字母表、Yale写真の全ハッシュ確認も行う。
- `SAFAR_GLYPH`・`SAFAR_IMAGE` を両方渡せば、[Allenの字形地図](https://ryanallen.com/voynich/glyph-map/glyph-map.zip) と [Yale f104v](https://collections.library.yale.edu/iiif/2/1006257/full/full/0/default.jpg) から補助図を一時フォルダで作る。`boxes.json` を比較、Pillow版によって圧縮PNGのハッシュは変わりうる。元の環境では PNG SHA `c2b6c1bbf462bf717d4f632d2d18cefff0b21b6a640f4071e0de484cff6c1138` にも一致。
- `reproduce.sh` は固定原本を読んで、計算結果を作業用の一時フォルダにだけ書いて比較し、出るときにその一時フォルダを削除する。公開入力の取得・Git更新・公開などは行わない。

照合した結果は、Sáfár `checked.json`, `study.json`, `historical.json`, `boxes.json`、Basra `audit.json`, `comparison.json`, `order.json`、Slovene `control.json`, `control-loci.json`, `transfer.json`, `transfer-loci.json`, `sample.json`, `sensitivity.json`。全13件 byte-for-byte 一致。Basraの本文証拠は印刷177頁の該当2行を切り出して読み直した。図版確認は独立な目視再確認であって、条件を知らない新規の鑑定ではない。一時の図版はパッケージ外。

Git取り込みの別検証：固定コミット `9b6d1f22eac405868f75d55fec4f3325b190d1ed` の `experiments/round25-safar/UPSTREAM-SHA256SUMS.txt` が凍結元の `SHA256SUMS` と同バイト。`git ls-tree` と同コミットの `IMPORT.md` で `LOCK` / `LOCK2` が収録外であることを確認。Archives は更新せず、根拠は `ARCHIVE.tsv` のみ。Basra と Slovene はこの監査開始時の既存Gitスナップショットを根拠にせず、指定の凍結ローカルパックを読んだ。
