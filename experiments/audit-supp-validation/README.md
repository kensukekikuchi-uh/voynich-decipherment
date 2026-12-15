# ヴォイニッチ手稿：追加4件の独立審査

最初の173件とは別に、確定した追加実験4件を点検した。いずれも**元報告が実際に試した範囲では、主要結論を変える漏れは見つからなかった**。固定した4一覧・収録57ファイルすべてでSHAが一致し、報告の計算も再実行できた。未入手の原著・資料は下記のとおりで、訳の正しさや暗号方式を検証できた件数には数えない。新しい鍵・解読結果は得ていない。

- **Preedy／Blackburn**：[著者のf16v表](https://voynichmanuscriptdecoded.com/folios/section1/16v/)の水星行と[f21rの時間帯表](https://voynichmanuscriptdecoded.com/folios/section1/21r/)を別々に試した。公開CSV11件を原版と同一で再取得、Google公開文書3件は表示HTMLが変化したが表を正規化すると一致、Yale原画2点も固定SHAに一致。幾何の下限は[JPLの近似軌道要素](https://ssd.jpl.nasa.gov/planets/approx_pos.html#table2)を使った比較で、本文から惑星名を得た結果ではない。
- **Skenandore**：[9月の語彙](https://api.datacite.org/dois/10.5281/zenodo.17034071)と[10月キットの登録文](https://api.datacite.org/dois/10.5281/zenodo.17497643)から得た例示面を確認。Zenodoのキット本文・改訂論文APIは403で、その版の鍵・規則・全訳までは未確認。9月の指定綴りでの試験を、10月版の否定に置き換えない。
- **Andalò**：[Pellingが魚座に提案した照合](https://ciphermysteries.com/2016/07/31/decrypting-voynich-pisces-page-f70v2)と、こちらで仮定した逐語の固定対応を区別。比較図の本物の文は基準になったが、ヴォイニッチの文と対訳になったわけではない。比較資料の蠍の上段は撮影範囲外、現物未確認。その予測は反証に加えない。
- **du Bruyn**：[公開時のコミットを固定したGit版](https://github.com/johanpdbruyn/voynich-midwifery-decoding/tree/04da9e812cd4080ba86bdbf391bb33fee78611c2)のPDF2版とTeXを照合、[文中で案内された別パイプライン](https://github.com/johanpdbruyn/voynich-v7prt)は再確認でも公開APIが404。固定Gitの一覧も再読し、鍵、解析ノート、検証用生データがないことを確認。これは公開資料の到達可否で、私有パイプラインの不存在を意味しない。

findings.tsv には版と行別判定、根拠、残った確認範囲を記録。本文・資料の詳細は各Experiment READMEにある。転写版同士、同じ原図や既に使われた位置は独立の写本・観測として足さない。監査者自身が先に行った Preedy と Andalò の局所盲読も、新しい独立票には足していない。

## 別に確認できる数値

checks.py は元の検査コードを呼ばない要点の追試。独立した計算結果を independent.json に固定した。Preedyは1401年の窓の最広範囲216日を単純な日の出・出没差で監査。Skenandoreは固定された役割の組合せから、失敗する順列を前向きに数えて全列から引いた。Andalòは物理環の長さで可能な切れ目を列挙し、未知語の自由置換と合字の取扱いを分けても、必要な連続長に届かないことを確認した。du Bruynは整数TFの上限を逆算して列挙し、二つの正規化の下限も再計算した。これらは元試験と同じ原資料に対する別計算であり、独立した新資料ではない。

この監査フォルダで実行する。最初の2コマンドに外部通信も書き込みも不要。--experiments は凍結4フォルダの親、--preedy-input は round29-preedy の urls.py にある同名CSVを用意したディレクトリ、--andalo-transcriptions は指定されたZL/ITの原版を含むディレクトリ。手元の原ファイルを参照し、原画像や全文をこの監査フォルダに配布しない。

~~~sh
sha256sum -c SHA256SUMS
python3 -B checks.py --experiments /path/to/frozen-packages \
  --preedy-input /path/to/published-preedy-tables \
  --andalo-transcriptions /path/to/ivtff | cmp - independent.json
~~~

Preedyの五つの元結果、Skenandoreの本文四つと図、Andalòの完全版、du Bruynの三つを完全に再現するための元コマンドは、凍結パッケージのREADME（PreedyではSOURCES.md）を参照。図の生成は作業コピーに限った。

別紙 ERRATUM-A023.md は、前回ValidationレーンのQ‑U‑O語数に関する判定理由の訂正。数値は維持し、波括弧の違いを「既知字の合字を含める／含めない感度」と明示した。先の成果物や元研究には変更を加えていない。
