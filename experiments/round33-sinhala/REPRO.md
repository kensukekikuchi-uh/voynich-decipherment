# 追試手順

CPython 3.12.16（SQLite deserialize 対応、3.11以降）／NumPy 2.3.5、画像判読はPyMuPDF 1.26.6。配布物に写本画像、原資料本文・全リスト、実行用著者コードは含めない。ここで新しい作業ディレクトリを VOY_MARG_DATA に指定し、入力を取得。fetch.py は公開URLに直接アクセスする。既存ファイルは上書きせず版が異なる場合は停止。--visual は図版を含めるときのみ（数百MB）。Tipitakaは公開書誌の当日有効な配布リンクを使用し署名URLを保存しない。鍵は公開資料から独立実装したR30/R32の key.py であり、ダウンロードしたコードを実行しない。

~~~sh
export VOY_MARG_DATA="$PWD/../sinhala-inputs"
python -B fetch.py
# 目視を再検査する場合
python -B fetch.py --visual
sha256sum -c PRE.sha SELECT.sha WITNESS.sha PARALLEL.sha SHA256SUMS
python -B audit.py | cmp - stats.json
python -B select_control.py | cmp - control.json
python -B surface.py | cmp - surface.json
python -B sensitivity.py | cmp - sensitivity.json
~~~

* distance.json は各比較の13候補×27名称間の丸めた距離と各入力列のハッシュ。control_dist.json は事後の13語、variant.json は事後の pura 1語。出力の同一性照合は距離表を出発点に可能。入力の列名は Bell＝Bell 19世紀の星名列、Sh・Skt・Dh＝Fritz/Gippert の現地語・サンスクリット語・ディベヒ語、V7・Pali＝V7表の候補とパーリ語欄。見出しにある別名・括弧内を採らない。各列のハッシュは正規化後のスペース区切り・末尾改行なし UTF-8。
* 原語表を検算するには JSON に4キー Bell, Sh, Skt, Dh を入れ、各値は宿番号1から27のローマ字の配列とする。Bell は m33as.pdf のPDF78、印刷64頁で上から下、3列。Fritz・Gippert は m33jg.pdf のPDF10、印刷147頁。行名ごとに左から右、4群の最終列末尾の追加宿を外し、3番から始まるので残る末尾2個を先頭へ。印刷で上付きの気音は h を書く。脚注・脚注番号の追加、合成名の片方の削除をしない。例：Shの第1、第3、第8、第10、第13は正規化後 asvida, kati, puse, magha, hata。大文字小文字、母音の長短、反舌などのダイアクリティカルマークを NFKD で外し、w→v とした。これは綴りの比較であり音変化規則ではない。4列の全文字リストは頒布しない。以下を追加実行すると手入力の列と計算済みの距離・ハッシュが異なる場合は例外になる。
~~~sh
python -B audit.py my-four-lists.json | cmp - stats.json
python -B select_control.py my-four-lists.json | cmp - control.json
python -B sensitivity.py my-four-lists.json | cmp - sensitivity.json
~~~
* V7の各行は audit.py の IDs 順。費用=Levenshtein 単位コスト ×1000 / 二つの語の長い方の長さを有理数で計算し最も近い整数へ（0.5は偶数側）。行ごとに最小値を引いた非負整数費用について、各行までに使用した列集合と合計費用ごとの割当数を保持。次の未使用列を一つずつ足して全件を数える。13!は符号有り64ビット範囲内。小さい表の全順列比較で手続を検算し、分布の総数も階乗と照合。rank_min が同率首位を含む順位、rank_max は同率グループの最下位、n_unique_best は rank_max=1 の件数。
* 語の選択は select_control.py の順、行ごとの単語長固定につき、パーリ語と比較する費用の分母は固定。選択先が同じならASCII順。control.json には最初の出現の旧DB番号、写本位置とEVA、使用可能だった種類数、同率数、語形全出現に対し変換を再実行した一致数を記録。DB中の position は0始まり、READMEの語数は1始まり。集計時に意味欄を参照しない。同じ星の検査に同じ音列を使う仮名の競合であり、新しい解読候補の提案ではない。
* 旧Gの .1 は異読、.35 は同読。surface.py は f114r.1/35 の該当する二記号形 pcheos/pcheor を示すだけ。他の旧転写内の別形や文字深度を統一するものではない。sensitivity.py は比較の例としての第8宿を外した12件による再集計（他は同じ番号、星名は27全て）、および別案の第8宿を pura とした13件の事後変更のみ。
