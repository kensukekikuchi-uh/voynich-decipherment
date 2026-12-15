# 器の中の1語を、別葉の同じ語幹で読めるか

[Hamidullin 2017](https://www.academia.edu/32318184/Possible_key_to_the_Voynich_manuscript_2_0) の §4.4 が第2の器に結びつけた語は、実際に [f99v でその器の中](https://collections.library.yale.edu/iiif/2/1006247/440,1238,220,120/880,/0/default.jpg) にある。しかし、**位置が確かなこの例だけで「小樽」とは読めない**。先頭の輪を黙字にする必要があり、[f89v1 の別例](../round62-tunella/README.md) と共通するのは辞書の同じ綴りの語幹であって同じ項目ではない。これは以前見た図・著者が選んだ語への追試で、新規の予言ではない。

## 6例を位置ごとに戻す

[Stolfi 16e6](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/) H、ZL/IT/VT について、問題の1群の形は次の通り。原葉の同じ字を転記したものなので、別証拠4件にはしない。@ は著者が「低いか、離れている」とする o を数えないための印。公刊転写には通常の o がある。著者の表1・2、§3.2–3.3から、子音と明記母音を保ち、h を除き j=i、u は補わず、a e i o の補入を許す。[R62](../round62-tunella/README.md) と同じく語中母音の開閉・長短、d/t 等を厳密には選ばない**必要条件**だけの検査。

| 原位置 | 記録された形 | 刊行例との相違 | 提案語（長音符を外す） |
|---|---|---|---|
| [f54r.1](https://collections.library.yale.edu/iiif/2/1006180/292,304,498,196/full/0/default.jpg) | podaiin | H/F は1群、C は分割異読 | puello |
| [f54r.2](https://collections.library.yale.edu/iiif/2/1006180/1430,488,415,142/full/0/default.jpg) | sockhody | 著者は先頭 s なしの ockhody | hydrulis |
| [f58r.26 第6群](../round60-pisello/README.md) | opydaiin | @pydaiin | pisello |
| [f82v.1](https://collections.library.yale.edu/iiif/2/1006223/747,173,690,200/full/0/default.jpg) | otechdy | @techdy | annotatorellus |
| f99v.14 | okoldody | @koldody | tunellulus |
| [f102r1.8](https://collections.library.yale.edu/iiif/2/1006251/3000,1540,685,200/full/0/default.jpg) | pshodaiin | 差なし | piperulo |

- 6行×6訳語の可否を固定し、6! = 720通りを全列挙。著者の掲げる形から @ を取れば対角6/6、6件通る割当ては1通り。H/ZL/IT/VT の現位置で o をそのまま読めば2/6、指定の3個だけを黙字にすれば5/6（この最高点だけなら1通り）。RF は特殊符号を残す版と別提供の簡約版を区別。簡約版は第5例が akaldody のため黙字仮定で4/6。これらは選ばれた答同士の区別で、未知語の的中率でも p 値でもない。
- 第2例は H/C/F と後続4版に s が余る。形だけの再点検でも先に高い「2」状の画が見え、直後は通常の語間より狭い。全文では ockhody 自体は2件、うち [f50r.2](https://collections.library.yale.edu/iiif/2/1006172/698,458,552,115/full/0/default.jpg) は同じ行番号。もう一つは f89v2.22。別葉への置換や語頭の削除を当たりには加えない。第4例の ch 対 ee も不確定。詳細は [読影記録](OBSERVATIONS.md)。
- f99v でZLが容器札とする4例は okaramy / okoldody / darolaly / oralas。いずれもそのままでは tunellulus に合わず、一律に先頭 o を許してみると第2だけが合う。先頭輪は他の形から大きく下がったり離れたりしたようには見えず、彩色のため全綴り自体も確定できない。器に結びつくという位置の再現は [別著者説の既検査 J](../round64-sygula-ldy/OBSERVATIONS.tsv) と重なる。f89v1.5 は位置の異なる本文。

## 辞書で本当に絞れる範囲

[2016年11月版 Whitaker](https://github.com/mk270/whitakers-words/tree/9f9151f09c7b663add142452f69c9eced3142ca9) の名詞19,622行に対し、通常屈折と、名詞第2語幹に [L723–731、759–767](https://github.com/mk270/whitakers-words/blob/9f9151f09c7b663add142452f69c9eced3142ca9/ADDONS.LAT#L723-L767) の -ell- / -ul- を一度だけ足してから屈折する方法を分離。後者は注記に合わせて原語の性を保つ（共性 M/F、X は指定なしのため固定検査では除外）。全格・単複・稀用語尾を含む。屈折表の誤長1行はコードに明記。表は**掲載された形**から @ を除いた条件での異なる文字列数。通常枠に派生枠を足した時の候補減少ではない。

| 掲載順 | podaiin | ockhody | pydaiin | techdy | koldody | pshodaiin |
|---|---:|---:|---:|---:|---:|---:|
| 通常、156,554形 | 9 | 3 | 3 | 0 | 0 | 0 |
| 同じ性で派生、314,862形 | 10 | 34 | 2 | 3 | 6 | 1 |
| 性不問で派生、565,726形 | 19 | 48 | 6 | 4 | 8 | 2 |

puello だけが通常の名詞項目で得られ、残り5例は同じ性の派生で作れる。後の辞書版では同じ性の ockhody が31、性不問の同じ箇所が44。他の表のセルに差はない。第6例の piperulo 1形にしても男性・中性、与格・奪格が残る。ここでの -ul-/-ell- は限定した演算であり、全ての語が史料に実在したとの主張ではない。

- f89v1 の koldal を女性単数対格に絞っても tunellam と thymelaeam。f99v の koldody を派生男性単数主格とすれば、同じ性を保った場合は tunellulus と -os 語尾の tunellulos が残る。共通の文字列 tunell- は一つ。ただし前者は **女性の辞書行37965＋屈折74**、後者の -us は **男性の別行37966＋派生762＋屈折138**。同一辞書行のままの転移は0。別の性の同族語を使う余地はある。
- [処理コード](https://github.com/mk270/whitakers-words/blob/9f9151f09c7b663add142452f69c9eced3142ca9/src/words_engine/words_engine-word_package.adb#L818-L843) の該当部では派生先に置換してから語尾を調べる。性を保持する辞書注と同じ制限を手続き全体が課すと仮定せず、性を問わない条件も比較した。これなら同じ女性行37965からでも出るが、植物名側の thymelae- も残る。形容詞 -ul- の L768 は別枠。どれもエンジン実行そのものではない。
- [1199年の書簡、1682年パリ刊 p.352](https://digital.ub.uni-paderborn.de/download/pdf/1123960.pdf#page=2) の unum tunellum vini rubei は [DEEDSの別文書](https://deeds.utsc.utoronto.ca/charters/04231113) の tunellam とは異なる実例。-um は男性単数対格か中性形かをこの語尾だけでは決められない。どちらももう一段 -ul- を足した語ではない。Latin UD 5系列 train/test の903,662語で6目標も tunellam も完全一致0。未収録のラテン語資料の不在に拡張しない。

再計算：Python 3.12 の標準ライブラリ。資料は [sources.json](sources.json) のハッシュとURLを参照。表記自体・観察は手入力、本文や写真は非同梱。該当版をキー名でディレクトリーに置き、本フォルダで `VOY_MARG_DATA=/path/to/inputs python -B audit.py | cmp - results.json`、`sha256sum -c SHA256SUMS`。全資料のうち著者のウェブ稿は手元転記の比較表で検査し、原サイト全体の再取得を要求しない。

