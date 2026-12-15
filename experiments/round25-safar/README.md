# Sáfár の公開分解器で、段落冒頭の例を文字順どおり読めるか

**この版では Green は文字列を分解できたという保証にならない。** 追加の17面で、段落冒頭を Green とする ZL 22例、IT 20例の全てについて、公開した接頭辞7個と語幹6個のどの組を使っても、同じ字を二度使うか並べ替えることなしには接頭辞・語幹・残りの順に読めない。段頭以外なら成功する例も多い。ラテン語の意味を独立に確かめた結果でも、ラテン語説一般への反証でもない。

## 例にある境界を再現できるか

Ferenc Sáfár [同梱の説明・例](https://github.com/Ferenc-Safar/voynich-cappelli-solver/blob/2e911d4405e72e82cea2b398582013c5917bf76e/README.md#L47-L56) と [実装の表](https://github.com/Ferenc-Safar/voynich-cappelli-solver/blob/2e911d4405e72e82cea2b398582013c5917bf76e/cappelli_filter.py#L26-L47)・[判定と分解](https://github.com/Ferenc-Safar/voynich-cappelli-solver/blob/2e911d4405e72e82cea2b398582013c5917bf76e/cappelli_filter.py#L100-L145)。タグ v.1.7.0 の同一コミットだが Python は1.7.0、README は表題が1.6.0。過去のどの版でも不可能とは言えない。コードは実行せず表を AST リテラルから読み、フィルタと分解を独自に再実装。PLAN.md は例と表を見た後、出現数・追加面の照合前に固定した。例の不一致は盲検予測ではない。Cappelli 辞典全体でなく公開実装の表を検査した。

|説明にある分解|同梱コードに対応する3欄|判定|原文位置の例（ZL）|
|---|---|---|---|
|pch・do・iin|pch・なし・doiin|Yellow|f104v.1 語1|
|qot・che・dy|qot・chedy・なし|Green|f104v.8 語8|
|ot・che・odar|ot・cheo・dar|Green|f68r2.24 語1|

do と che は公開の語幹にない。全文の明瞭な語の中でこの3語は順に ZL 1/25/1回、IT 1/24/1回（コンマ分割）。後二語は分解例の境界は合わないが入力順は保つ。

## 原本上の2例

有効判定では語全体に対して接頭辞の有無と語幹の存在を別々に調べる。一方、分解では接頭辞を先に除き、残った部分のどこかにある最長の登録語幹（同長は宣言順）を採り、全ての出現を除いた残りを末尾欄に入れる。他に特殊例3種の優先判定があるが、次の段頭例には関係しない。

* [f105r](https://collections.library.yale.edu/iiif/2/1006258/full/full/0/default.jpg) 第24行冒頭 pcheor は pch と cheo が ch を二度使う。pch を除くと eor しか残らない。Green だが語幹欄なし。
* [f105v](https://collections.library.yale.edu/iiif/2/1006259/full/full/0/default.jpg) 第14行冒頭 pchedaiin では pch の後が edaiin。aiin を拾った残り ed を末尾に置くため、3欄をつなぐと pchaiined になる。

いずれも「<%>」の直後で直前行は「<$>」で終わる。ZL と IT とも同じ。原画像を確認した範囲は左上原点xyxyで順に (80,1972,776,2216)、(80,1006,865,1267) の中央行。隣の星は上寄り。ここでの段頭は転写の段落注記であり星と行の対応の自動判定ではない。コードは元の綴りも保存するため失われるのは3欄だけから再構成した場合の順序・反復数である。

## 追加17面

[説明の4群表](https://github.com/Ferenc-Safar/voynich-cappelli-solver/blob/2e911d4405e72e82cea2b398582013c5917bf76e/README.md#L26-L31) に挙がったQ20の3葉を裏表とも除外し、f105–108、f111、f113–115 の表裏と f116r に固定。著者や他の研究者が見ていないという意味の留保ではない。P0 の「<%>」がある行の第一位置だけを使い、不明瞭ならその次の語で代用しない。段頭を含む同面の全P0も別集計。コンマを空きとし、不明・異読記号を含む語を除く。

|母集団|読めた位置数|Green|接頭辞除去後に語幹なし|3欄で順序等が異なる|報告どおりに接頭辞・語幹を読める|42通りのどれかなら読める|
|---|---:|---:|---:|---:|---:|---:|
|ZL 段頭|195/204|22|18|4|0|0|
|IT 段頭|205/205|20|16|4|0|0|
|ZL 本文|7,956|380|58|43|279|280|
|IT 本文|7,980|374|59|36|279|280|

「語幹なし」は本文各3件の優先判定も含む。受理条件は緩く、入力が接頭辞+語幹で始まればよい。ZL本文で報告どおり読める279のうち末尾が空でないのは10のみ（IT 12）。いずれも語義の確認ではない。段頭Greenは全て pch-。ZL では段頭の pch- 37件のうち22件がGreen、段頭を含む全P0 の pch- 69件中36件がGreen。IT では順に20/39、36/75。本文に広げても pch- で42通りのどれかに合う例は両版とも0。全42組を既知順序で人工的につなげた陽性対照は42/42を正しく復元。順序変更・重複除去のテストは decoder.py の test()、別実装の正規表現による段頭再集計は checks.py と checked.json に収録。分かちの曖昧なコンマを結合しても段頭の結果は変わらない。RF とその縮約版には同じ段頭注記がない。転写版の一致は独立票とは扱わない。

### 分類率と意味は別

同じ4群の全指定面で位置番号付きの原行に公表通りのサニタイザとピリオド分割を適用。ZL で Green+Yellow の割合は表順に 35.96% (267語)、51.35% (1,330語)、52.84% (1,128語)、35.83% (187語)。IT は 35.02%、51.29%、52.92%、30.85%。コンマ分割/結合と不鮮明語除外をした別計算、RFの二版も含めて表記載の当該範囲の再現なし。ただし元の入力版や抜粋箇所は未確定で、報告率そのものが誤りという判定には使えない。中心は入力が明記された例と、追加17面の文字順である。

段落頭だから Recipe と読むという推論も置けない。[ALCorpus 0.4.0](https://doi.org/10.5281/zenodo.21065898) のラテン語印刷本文で、直前の空白以外が ¶ だった明記 Recipe は Ps.-Galen・ヴェネツィア1490年版で0/90（84件はピリオド直後）、Avicenna・同1507年版で28/72。改行継続を結合するとそれぞれ0/95、31/77。℞ は別集計。比較資料は注釈や corr を除くTEI本文の表面文字検索で、時代・版面・記号は異なる。星と ¶ を同一視せず、出現位置だけの意味検証を見送った理由にのみ使う。

## 冒頭の別読

[Yale f104v](https://collections.library.yale.edu/iiif/2/1006257/full/full/0/default.jpg) (400,124,714,290) の冒頭は ZL と IT で pchdoiin。RF では5文字目に拡張記号、RF縮約版では pchdaiin。後者なら Green に変わるが、pch・aiin・d の再結合は pchaiind となり、説明の例にはならない。追加確認は SUPPLEMENT.md と plate.py に記録。人間専門家の判定ではなく、AIによる二つの読影。全語を見た読影は pchdaiin 寄りだがベンチの読みに留保。別の読影では第5字を同面の14対照と混ぜ、対象は a 判定、対照14字中12字で比較転写と一致し、2字保留。再回答は別票にしない。字形の疑いを示すにとどまり、本文の採用転写は変えていない。

## 再現

本ディレクトリから Python 3 で実行。../round20-bhati/{locations,table}.py と ../ZL3b-n.txt、../structure/{IT2a-n,RF1b-e}.txt、../calendar/RF1b-er.txt を使う。原入力のSHAは study.json、PLAN.md と各スクリプトに記録。上記公開コミットの cappelli_filter.py と README.md を一時ディレクトリに置き環境変数 VM_SAFAR にそのパスを指定。VM_ALC は [公開ZIP](https://zenodo.org/records/21065898/files/alcorpus_0.4.0.zip?download=1) のローカルパス。

    sha256sum -c SHA256SUMS
    python3 -B checks.py | cmp - checked.json
    python3 -B study.py | cmp - study.json
    python3 -B historical.py | cmp - historical.json

先頭2コマンドは GitHub・ALCorpus の追加ダウンロード不要。画像対照のみ Pillow が必要。[Allenの字形地図](https://ryanallen.com/voynich/glyph-map/glyph-map.zip) と上記Yale f104v原寸を使い、下記を実行すると blind.png が生成される。生成PNGのハッシュはPillow版に依存しうる。座標と対照の割当は boxes.json、判読は readers.json 参照。

    python3 -B plate.py /path/to/glyph.zip /path/to/f104v.jpg > rebuilt-boxes.json

