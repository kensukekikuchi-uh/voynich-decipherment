# 公表された「原文」と、写本の当該ページは一致するか

**D. A. Burgos Córdova の提案では、辞書の数字は再現できたが、公表された「原文」は、1ブロックも丸ごとは再現できなかった。** これは中世語の同定ではなく、翻訳の入力が正しい版面を指すかの検証。公表資料に基づく限界であって、意図や作成過程を断定しない。

## 実物で確認できる1か所

[Yale f7v の7行目前後](https://collections.library.yale.edu/iiif/2/1006089/1370,847,800,406/full/0/default.jpg) で、上から2段目の文字が花の先の左右に分かれている。[電子転写 LSI 0d](https://www.voynich.nu/data/beta/LSI_ivtff_0d.txt) をテキストエディタで開き、`<f7v.7,` を探すと、同じ位置について4転写 H・C・F・U が並ぶ（ダウンロードしたファイルの3727–3730行）。どれにも `<!plant>` が入っている。[編集者の説明](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/) のとおり、これは植物図で行が途切れることを示す注で、写本に英単語が4回書かれたわけではない。

ところが [付録Aの辞書CSV](https://zenodo.org/api/records/17070155/files/Appendix%20A%20%E2%80%93%20EVA_Romance_Master_Lexicon.csv/content) ID 3555 の `plant` の頻度は4,890。**LSIで本文内に埋め込まれた編集注4,579件と、#で始まる注記311件を足すとぴったり4,890になる。全転写の本文だけなら0件。** この語には要確認の印もあるので「著者が植物と訳した」とは言えない。では、要確認の印のない項目や別の表も同じ処理で説明できるか。

## 1　訳に使った入力列を、指定された紙面から先に照合

対象は[2025年9月8日のv3原資料](https://zenodo.org/records/17070155)。[論文本体 p.3 §2.1](https://zenodo.org/api/records/17070155/files/Burgos_EVA-Romance_v2_Voynich_Translation.pdf/content#page=3) は Takahashi 転写、Stolfi 版と記すが、版番号・正規化手順は特定できない。したがって照合の主軸は[1998年版1.6e6のH](https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/text16e6.evt.gz)。これを著者が実際に投入した単一ファイルと断定しない。次節の頻度の来歴検証と区別する。

- 論文 p.19 の付録案内を読み、D～G 各表で番号のそばの **EVA (raw text)** 欄だけを収集。枠の座標は PyMuPDF、文字列は PyMuPDF と Poppler の独立した2抽出で135/135一致。セル内の折り返しは空白。綴り・大小文字は編集しない。訳文や詩の欄は照合入力にしない。
- D と本文例を確認した時点で [PLAN.md](PLAN.md) を固定。E～G はファイル名・サイズ等は既知だが表の中身を見ずに手順を決めた。時刻認証済みの事前登録ではない。著者は全書を解析しており、元の分析の未使用テスト集合という意味でもない。
- H は同一位置の複数転写から1つだけを使い、`!` の幅合わせを除く。読めない部分は推測で飛ばさない。①同じ転写行の連続する語、②ラベルや改行・段落・図による中断も越えて同一パネル内で連続する語、③語間も改行も無視した連続文字列の3条件。表示順ではなく当該転写ファイルの掲載順。折込の f102r は2区画、f68r は3区画をすべて含めて探すが、区画間はつながない。

| 原資料 | 公表ブロック数（異なり） | 公表語数 | H の語欄数（不明を含む） | 公表 qokedy → H | ① / ② / ③ 一致 |
|---|---:|---:|---:|---:|---:|
| [D f1r](https://zenodo.org/api/records/17070155/files/Appendix%20D%20%E2%80%93%20Poetic_Translations_F1r.pdf/content) | 37（14） | 226 | 212 | 167 → 0 | 0 / 0 / 0 |
| [E f7v](https://zenodo.org/api/records/17070155/files/Appendix%20E%20%E2%80%93%20Poetic_Translations_F7v.pdf/content) | 38（13） | 228 | 73 | 174 → 0 | 0 / 0 / 0 |
| [F f102r](https://zenodo.org/api/records/17070155/files/Appendix%20F%20%E2%80%93%20Poetic_Translations_F102r.pdf/content) | 30（14） | 178 | 243 | 135 → 0 | 0 / 0 / 0 |
| [G f68r](https://zenodo.org/api/records/17070155/files/Appendix%20G%20%E2%80%93%20Poetic_Translations_F68r.pdf/content) | 30（14） | 176 | 248 | 137 → 0 | 0 / 0 / 0 |

**分かち書きの違いだけでは足りない。** [f7v 全面](https://collections.library.yale.edu/iiif/2/1006089/full/full/0/default.jpg) は上部9行。[第1行](https://collections.library.yale.edu/iiif/2/1006089/458,296,1940,287/970,/0/default.jpg) は背の高い横棒付きの字で始まり、H では `polyshy.shey.tchody.qopchy`。対するEの最初は `shedy qokedy shol qokedy`。H の同面には判読不能印がなく、空白を全部消しても q は7文字しかない。174回の qokedy を作るには q が174文字必要で、語間と語順だけを変えても届かない。6種類あるEの語をばらし、すでに使った語を二度使わずに同じ語形を自由に拾っても、一致できるのは228語中最大6語。

部分一致もある。[f1r](https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg) の D 第1ブロック冒頭6語は H と同じ。7語目は表の `cthy` に対しH/ITは `cthres`、ZLは `[cth:oto]res`、RFは `ctoses`。紙面のこの部分は薄く、細部は転写者間でも異なる。争いのある1字だけで判断していない。[f102r](https://collections.library.yale.edu/iiif/2/1006251/full/full/0/default.jpg) は合成画像の中央・右に植物片と容器・本文がある。左の f101v は含めず、中央の本文冒頭（IT f102r1.3）`polaiin` と [f68r](https://collections.library.yale.edu/iiif/2/1006196/full/full/0/default.jpg) の区画1本文冒頭 `shokchy` も位置確認した。全書の全字を画像から独自に読んだという意味ではない。

**別のページ、別の転写ならどうか。** 135ブロックは実は全体で異なり25列。これらが H の別ページに丸ごとある例も0。論文 p.6 §3.2 と図1が f1r の逐字例として挙げた `shedy qokedy chol daiin` も H のどこにもなく、付録D内にも連続しない。[IT・ZL・RF](https://www.voynich.nu/transcr.html) でも上の3通りで0。1.6e6・LSI 0d の転写記号18種もそれぞれで同じ結果だった。部分転写や同じ転写からの派生版を含むため、独立した多数の検証とは扱わない。たとえばITはHの派生。未知記号の補完、別綴りを同一視する変換、未公開の記号置換までは排除していない。

**検出の対照。** 元表を見せる前に別の判定者がIT・ZLで転写行内の窓を固定し、E～Gの公表列、同面から採った実在列、実在列の語順を変えた列を混ぜて、ページ指定のまま見つけられるか判定した。IT または ZL で公表0/98、実在98/98、並べ替え0/98。匿名ID化したが語の偏りは見える。実在例は判定対象の転写そのものから抽出したので、これは一致検出器の動作確認。翻訳の精度や有意確率ではない。同様に4版・4面で各長さの実在列を使い、3条件すべてで52/52を検出した。

**本文中で混同しやすい数字。** p.5 表1の qokedy は270、付録A ID5 は986、D～G の4面だけで613。§2.1 は約170,000、§3.1 は約147,645と母数にも複数の数値がある。p.7 表3の節の数は、何を節末と認定したか特定できず、行末と同一視しない。参考に表のブロック末の `daiin` は Dで0・Eで1、E の直訳列で `radix` は0。辞書の綴りも意味も一意とは限らない。たとえば辞書 ID6 の `qokeedy` は fecit、Eの第2ブロックでは miscet。これらの訳語を自由に選んで原文不一致を埋めることはしない。


## 2　辞書の頻度が指すもの

数字はどのファイルの何を数えたものと一致するか。これは上の入力検査を終えてから始めた探索で、事前に未知の訳語を予測した試験ではない。**[LSI の旧版](https://www.voynich.nu/data/beta/LSI_ivtff_0d.txt) を、行番号や編集メモも含むファイルのまま読み、小文字 a–z が連続する部分をすべて数えると、付録Aの全12,801行の絶対頻度に一致した。** これは数字の再現方法を示すだけで、著者が実際に使ったソフト・入力・経緯を一意に示すものではない。

```python
from collections import Counter
from pathlib import Path
import re
data = Path('LSI_ivtff_0d.txt').read_bytes().decode('utf-8', errors='ignore')
counts = Counter(re.findall(r'[a-z]+', data))     # 大文字の小文字化をしない
denominator = sum(counts.values())              # 243459
```

- 付録Aの辞書見出しは重複を除くと11,852種類で、元から頻度ゼロのものが3,107種類。これらだけでなく、**正の頻度を持つ8,745種類もすべて整数単位で一致**。同じ見出しの重複行は語彙の異なる裏付けとしない。相対頻度は上の分母で割ると全行で誤差が10⁻¹⁵未満。印字値との最大絶対差は約4.204×10⁻¹⁸、通常の浮動小数点で完全一致するのは8,357行。別の実装でも正規表現を使わず逐字走査して一致した（実装者は集計仮説を知っていた）。
- 一方、ファイルに現れる13,667種類のうち4,922種類・60,169回は辞書の見出しにない。掲載語の頻度を各1回足すと183,290。**分母243,459は写本の実語数でも、掲載された頻度の合計でもない**。複数版の同時収録、書式タグ、数字や大文字で分断された語の断片を含む。
- [注・本文の区別](origin-sections.tsv) はコメント行・見出し・位置情報・行内注・各転写者が書き取った本文で分離したもの。本文と呼ぶものにも幅調整記号などがあるので、この段階での「本文の連続英小文字列」は厳密な単語ではない。

| 辞書ID：見出し | 付録A | # 注記 | ページ見出し＋位置情報 | 行内注 | 全転写の本文 | うちH |
|---|---:|---:|---:|---:|---:|---:|
| 3555：plant | 4,890 | 311 | 0 | 4,579 | 0 | 0 |
| 958：replaced | 129 | 129 | 0 | 0 | 0 | 0 |
| 1781：windmill | 22 | 22 | 0 | 0 | 0 | 0 |
| 1443：diagram | 98 | 80 | 0 | 18 | 0 | 0 |
| 181：f | 21,601 | 2,914 | 18,280 | 354 | 53 | 18 |
| 5：qokedy | 986 | 0 | 0 | 0 | 986 | 271 |
| 1・671：daiin | 3,132 | 1 | 0 | 0 | 3,131 | 909 |

本文欄に一度も現れない正の頻度の見出しは124種類、合計14,504回。英単語と断片を含む。最初の4語には要確認の注があるが、同じ数え方はその注の付かない `f` にも当てはまる。21,601回のうち18,053回が `<f7v.7,…>` のような位置情報、227回が見出し。**これを頻度の高い写本の文字列や文法語の根拠にはできない。**

編集注を含まない `qokedy` でも、[986回の内訳](origin-lsi-witnesses.tsv) はH 271、F 264、C 200、V 162、T 45、U 24、G 20。違う人が同じ紙面を書き取った分を合算している。Hだけで幅調整等を処理し、語として比較すると272回。辞書行には要確認が8,408行あり、異なる訳欄を持つ同綴りの見出しは176種類。異なる文字列が必ず異義語という意味でもない。集計過程の一致と、一意な訳語が分かったことは別である。

### 元の探索を追う場合

1. [最初の検査記録](ORIGIN.md) のとおり、Stolfi 1.6e6 全文をそのまま小文字の連続で切ると8,745種類中8,701種類が一致し、[残りは44種類](origin-differences.tsv)。圧縮方式・分割ファイルによって変わらない。大文字を小文字にしてから同様に数えると8,579種類に減った。注と位置情報を除き、語の整形をしないHだけなら809種類。
2. [第2の検査記録](ORIGIN2.md) で [転写配布ページ](https://www.voynich.nu/transcr.html) にあるLSIのIVTFF版を指定した。無加工の版は8,744種類が一致し、`n` だけ3,192対3,191で1回多く、分母は243,462。正の頻度が1つ合わず、当初の条件を完全には満たしていない。
3. 追加の文字コード感度検査で、UTF-8として読めない17バイトを飛ばすと上の全件一致になった。Latin-1 や不正文字を置換する読みでは一致しない。違いを作る小文字列は[注記の3行](origin-encoding.tsv)だけ。38,856行目、38,926行目、38,931行目で、それぞれ2片が1片になり、真ん中の行で `pin` と `n` が `pinn` に変わる。これで分母の3と `n` の1の双方が説明できる。[比較全条件](origin-versions.tsv) は保存した。
4. この分析により付録Aは数値として再現できたが、**その頻度から文字列の順序は戻せない**。原文のブロックを写本に対応付けるには、どの位置からどの変換で各行を作ったかが追える資料が必要。現状で付録のラテン語を対訳本文として次の解読の鍵にする理由はない。

## 出典と再実行

[David Aarón Burgos Córdova, 2025, v3.0](https://doi.org/10.5281/zenodo.17070155)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）の版名と配布ファイル名は異なる。Zenodoメタデータのrevision=4は第4版という意味ではない。v3掲載の本体ファイル名はv2で、§2.6の参照先は[9月6日の版](https://zenodo.org/records/17069020)。両版のD〜Gは配布側の各ファイルMD5が一致する。[manifest.json](manifest.json) に使った10ファイル（付録Hの図版PDFのみ除く）と転写類の原名・取得先・ハッシュ。LSI 0d のSHA-256は `3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa`。版更新時は同一ファイルか確認する。丸ごとの写本画像・文献はこの資料には同梱しない。

Linux、Python 3.12.16、PyMuPDF 1.26.6、Poppler の pdftotext 25.03.0、curl、sha256sum を使用。空の一時フォルダに公開資料を取得。スクリプト位置で以下を実行する。採点前の判定者は公表列を見ずに転写行の全窓を固定しており、再実行はその照合処理を再現するもので、未見状態を再現するわけではない。

```bash
set -e
sha256sum -c SHA256SUMS
P=$PWD
IN=$(mktemp -d)
python -B fetch.py "$IN"
python -B inputs.py "$IN" "$IN" "$IN"
mkdir -p "$IN/structure" "$IN/work"
cp "$IN/IT2a-n.txt" "$IN/structure/"
cp -R blind "$IN/work/"
(
  cd "$IN/work/blind"
  VM_ROOT="$IN" python -B parse.py
  sha256sum -c LOCK.sha256
  python -B score.py "$IN/candidate.tsv"
  sha256sum -c SCORE.sha256
)
(
  cd "$IN/work"
  python -B "$P/trial.py" "$IN" "$IN"
  python -B "$P/origin.py" "$IN"
  python -B "$P/frequency-audit.py" "$IN" > frequency-audit.json
  for x in *.tsv *.json; do cmp "$x" "$P/$x"; done
)
```

[画像座標と原本ハッシュ](images.tsv) は [Yale University Library, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046) 原寸写真の左上から x, y, 幅, 高さ（px）。写真の対応表は [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html) 2026-11-22版（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)、協力 nablator、christopear、Shlomo1、EMZS、powder9、元座標 Voynichese Project / Apache 2.0）から書き換え・抜粋。独自に検査箇所を決めた。画像の任意検査は別の作業フォルダで `python -B "$P/covers.py" /path/to/glyph.zip f1r=/path/to/1.jpg f7v=/path/to/2.jpg f68r=/path/to/3.jpg f101v+f102r-part=/path/to/4.jpg`。公表元・転写者の承認を意味しない。

