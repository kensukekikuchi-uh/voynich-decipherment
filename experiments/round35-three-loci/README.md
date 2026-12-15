# f73r で揃う五語の数は、どこまで同じ文の証拠か

**原図は3本の別の円。公開説どおりの個数は3本を足すと揃うが、1本ごとには揃わない。** 別の面 f116r の得点 3/3 は再現した。ただし識別の根拠にされた語を削っても得点は3/3のまま。この組み合わせから未読の文を訳すには至らない。

調べたのは [K.S. Basra V7 §9.7](https://zenodo.org/api/records/20198001/files/paper_v7.md/content) の3面をまたぐ対応。対象は文字とその位置で、医学的な解釈は行わない。[同じ公開先の目録](https://zenodo.org/api/records/20198001/files/MANIFEST.md/content) に記載されるDBのSHA256は冒頭9de4c703だが、[配布ZIP](https://zenodo.org/records/20198001) 内の旧DBは947e429d。[先行公開](https://zenodo.org/records/20023733)のV2規則を移植したものと旧DBのV17/V20欄、および別の転写を調べた。後述のように、満点の事例では入力語列そのものまで再現した。**V7の最新版DBや著者の集計操作を復元したという意味ではない。**

## 3本を1行とまとめたときだけ得られる個数

[Yale f73r](https://collections.library.yale.edu/iiif/2/1006206/full/full/0/default.jpg) の外から内へ示す。読み順は仮定しない。横に掲げた5つは公開鍵の出力であり、判明した意味ではない。主張は同一行中の順不同で、最初の3列は表記どおりの数、後ろ2列は1以上・2以上。

|位置（旧DB、IT転写の行番号）|語数|tusa|ch-esa|era|sena|ch-ea|
|---|---:|---:|---:|---:|---:|---:|
|外 R1.1、.5|34|2|2|2|0|0|
|中 R2.1、.22|24|0|1|0|0|2|
|内 R3.1、.33|8|0|0|0|1|0|
|3本の合計|66|2|3|2|1|2|
|図中の独立札まで含めた全体|別集計|3|3|2|1|2|

- 3本とも `line_no = 1` で、`paragraph` が異なる。番号だけでまとめると、3個の別の単語札 S0.1、S1.1、S2.1 も入り69語になるが、5列の数は変わらない。全頁では別札 S1.9 が第1列に加わる。行番号の重複で起こる効果を実証したのであり、著者が実際にそう集計したかは不明。
- 旧DBとH、IT、VTでは合計が上表と一致。別転写ZLで曖昧語間を未確定として扱うと 1/1/0/1/0、分離でも 2/2/2/1/2。RFは 1/3/1/1/1。いずれも**各円別では最初の3項も下限に緩めてなお該当なし**。転写の系譜・共有箇所があり、独立な多数決ではない。
- 旧DBの `ch-esa` のうち #13486 は `ches`、#13488 は `chees`、#13548 は `cheesy`。旧DB欄 `meaning_fixed` で eye が出るのは先頭1例のみで、残る2例は head を含む。同一出力の数と同一語義の例数は一致しない。
- 各円に限ると公称の出現数を再現できないことと、違う円を合わせて読めないことは別問題。ある円から次の円への明示の接続は今回見えなかったが、**3本に共通の主題がある可能性までは否定しない**。

## f116r 第18行の満点が確かめていないもの

[Yale f116r](https://collections.library.yale.edu/iiif/2/1006276/full/full/0/default.jpg)。H/旧DBで11語目、ZLで12語目の `ches`（公開鍵の出力 `ch-esa`）は実在し、旧DB #36294 に眼の訳がある。語順のずれはそれ以前の分かちにも起因する。

V2 ZIPの `scripts/scan_recipe_templates.py` の159–178、287–303、330–355行を静的に確認し、古いDBで同条件を独立計算。保存済み上位8件の **位置・点・入力の全語列** が `scripts/recipe_template_matches.json` と一致した。原実装の対象3区分を面・行番号・区分でまとめた2,354組のうち、満点4組、2点20組、1点22組、0点2,308組。この単位は物理的な独立行とは限らない。

|第18行の入力|3種類の条件に該当する最初の位置（先頭を1とする）|点|
|---|---|---|
|収録12語|5、4、6|3/3|
|11語目を抜いた11語|5、4、6|3/3|
|収録12語を逆順|8、9、7|3/3|

この採点は順番や訳語を見ず、3つの固定集合それぞれに該当語があるかを見ている（第1集合がなければ0点）。`ch-esa` は3集合のどれにも入らない。満点4組で同語を含むのは当該の1組のみ。2,354組すべてから同語を除いても点の変化は0組。**同語を含む行が満点だったという記述と、満点がその語を眼だと裏付けるという推論を分ける。**

## f55r の実在する反復と、一行での不一致

[Yale f55r](https://collections.library.yale.edu/iiif/2/1006182/full/full/0/default.jpg) 第1行第3語と [f67r2](https://collections.library.yale.edu/iiif/2/1006194/full/full/0/default.jpg) の本文第1行第6語（ZL .72）に同じ `qofair`。H、IT、VT、RF、ZLに公開規則を当てた `q-cera` は原稿全体でこの2件。旧DBのV17/V20でも同じ。**公表説の希少な反復は転写上再現した**が、追加の短い画像判読のみでは細部まで確定せず（READERS.md）。

一方、f55rの主張の3語を旧DBで探すと `q-cera` は1行目、`kena` は3、4、9、12行目、`ch-asa` は4行目のみ。4行目は後二者の順が逆。ZL/RFでは同所が `char`、H/IT/VTは `chas`。順不問、間の語の条件も除いてなお同一行の3語はない。3行以上をまたいで、他の語を飛ばしての解釈までは検証していない。

既知言語の対照：[Digital Pāḷi Dictionary](https://github.com/digitalpalidictionary/dpd-db/releases/tag/v0.4.20261124) 見出し22832・22833の `kena` は疑問代名詞の単数具格。[パーリ語律蔵 4.1.1.4](https://suttacentral.net/pli-tv-kd4/pli/ms#1.1.4) では `kena nu kho mayaṁ upāyena` と疑問詞と手段を表す名詞が離れて呼応し、[Brahmāli英訳](https://suttacentral.net/pli-tv-kd4/en/brahmali#1.1.4) は疑問の “How can” で始まる。格が具格というだけで一般の手段を示す独立の助詞とは定まらない。この例は歴史シンハラ語の全用法を制約しないし、手稿本文がパーリ語だという証拠でもない。

## 再検算

`PLAN.md` は出現集計前、`SIGNS.md` は集計後・追加判定前の条件。写本や別テーマの分析歴がある資料で、著者や検証者にとって完全未見の資料とは扱わない。主検査の結果は `audit.json`、図版による位置の再確認は `imagecheck.json`。検査者の読みの留保は `READERS.md`。資料ID・版・全SHA256は `sources.txt`。公開資料のプログラムは実行せず、語彙表とスコア条件の集合だけを読み、`key.py` と `audit.py` で計算した。転写の異読を勝手に1つに定めず、特定できない語は場所を残して照合から除いた。

このディレクトリで Python 3.12。外部からの取得は fetch.py のみ。データは別ディレクトリにダウンロードし、確認スクリプトは同名の派生結果を再生成する。位置表は [Ryan Allen, Voynich Glyph Map](https://ryanallen.com/voynich/glyph-map/) の自動注釈（CC BY 4.0）から再計算する。

```sh
export VOY_MARG_DATA=/path/to/empty-cache
python fetch.py
python -B audit.py
python fetch.py --visual
python -B imagecheck.py
# 判読票の再作成は追加で Pillow 13 と DejaVuSans が必要
python -B sheet.py
sha256sum -c LOCK
sha256sum -c SIGNS.lock
sha256sum -c SHA256SUMS
```
