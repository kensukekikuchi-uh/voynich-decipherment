# 15｜オスマン語説の「約9割」は解読率なのか

**公開プログラムが数えるのは、単語の一部が辞書の見出しと一致した回数。訳の正しさは調べていない。** 公開辞書の500項すべての意味を別の見出しへ一つずつずらすと、当たった32,439語の意味は全部変わった。ところが命中率は **32,439 / 37,740＝85.95%のまま** だった。原著者が明示した語の分割自体は機械処理の一部で、分割できることを意味の確認とは区別する。

対象は [Kouta Matsumoto の公開研究 v1.0.1](https://github.com/Oshiruko3/voynich-decipherment/tree/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8)。「15世紀のオスマン語・東地中海圏の膠着語」という仮説と、逐語訳の再現手順を公開したもの。以下はその**公開版の対応範囲**の検査。別の未公開の処理や、著者の意図について推断しない。

## 最初の単語で追試する

![第1語と、訳をずらした対照](first.png)

[原本 f1r](https://collections.library.yale.edu/iiif/2/1006076/full/full/0/default.jpg)の冒頭は、[配布転写](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/data/voynich_raw.txt#L3)でも既存4転写でも `fachys`。これは字の形を記録するEVAで、発音を示す英単語ではない。

1. [論文の例](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/paper/voynich_paper_en.tex#L207-L208)は `[f+to bind+ys]` とし、中央部分に「結びつける」という意味を置く。[同じ論文の別表](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/paper/voynich_paper_en.tex#L266)ではこの語を未同定の例にも挙げている。
2. [実際の規則01](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/scripts/01_morphological_parsing.py#L8-L9)は語頭から取り得る最長の接頭辞、残りの語尾から最長の接尾辞を取り除き、1字以上残った部分を語幹にする。接頭辞リストに `f`、接尾辞リストに `ys` はない。したがって [配布CSVの第1語](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/results/voynich_full_sequence.csv#L2)は、接頭辞なし・語幹 `fachy`・接尾辞 `s`。
3. [辞書検索03](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/scripts/03_generate_leipzig_gloss.py#L75-L82)はこの語幹を[500項の辞書](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/lexicon/voynich_ottoman_lexicon_top500.json)で探す。該当せず、掲載例の訳ではなく `[[NONE]+[UNKNOWN / Hapax: fachy]+s]` が出る。仮に論文に合わせて両端を外したとしても、残る `ach` 自体が登録されていない。

これは候補の英訳が似ているかどうかの問題ではなく、印刷例の分割と辞書検索を再現できないケース。第三者のコードを実行する代わりに、当該処理を独自に書き直し、分割については**配布CSVの全37,740行・全7列と一致**した。さらに別のAIが論文・CSV・先の集計を見ずに、01・03／入力／2つのJSONだけから独立に再実装し、全体と指定4面の件数、第1語の分割・出力まで一致した。

## どこまで数値を再現できたか

| 対象 | 掲載値・見出し | 公開ファイルでの追試 |
|---|---:|---:|
| [全体](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/paper/voynich_paper_en.tex#L116) | 33,439 / 37,308（89.63%） | 32,439 / 37,740（85.95%） |
| [代表「20面」](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/paper/voynich_paper_en.tex#L185-L193) | 5,856 / 6,499（90.11%） | 記載された21個の異なるIDすべてで4,591 / 5,280（86.95%） |
| [03の指定4面](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/scripts/03_generate_leipzig_gloss.py#L34-L45) | 見出しの固定値92.5% | 874 / 1,007（86.79%） |

- 全体の33,439は、辞書の保存済み `frequency` 欄500件を足すと再現できる。ただしCSVの語幹を再集計すると、この欄の頻度と異なるものが476件。100見出しは配布CSVの語幹として一度も現れない。論文の母数に至る別の前処理は特定できていない。カンマの連結／分割・疑問符のある語の除外／疑問符だけを外すという4通りでも、分母は37,003～37,740で完全に同じ数字にはならなかった。
- 配布辞書のうち332項は、見出しを2種類の汎用表記に挿す形で、個別の意味を指定しない（`templates-plan.md` で定義）。これを除くと29,948 / 37,740（79.35%）だが、残る意味が正しいと検証したわけでもない。辞書にない5,301語を全て一度きりの語とも呼べない。うち3,022語の語幹は複数回現れる。
- 一方、記載の全21IDを除く32,460語で単純に頻出語幹500個を選ぶと、残した21IDでも4,794 / 5,280（90.80%）がそのリストに含まれる。一語のオスマン語訳も与えずに得られる。接辞リスト自体が全体由来なので、純粋な未見テストとは呼ばない。**語幹として切り出した同じ形が他の面にもある**ことを示すにとどまる。

## 例文側の差と、拾える部分

[論文の5例](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/paper/voynich_paper_en.tex#L201-L236)をすべて照合。面番号の後の `.1` は転写者の記録単位で、必ずしも文章の先頭ではない。図札もある。

| 面 | 論文の語数 | 公開データでの第1記録 | 語順を保った共通部分の最大語数 |
|---|---:|---:|---:|
| [f1r](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/data/voynich_raw.txt#L3) | 10 | 10 | 10 |
| [f57r](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/data/voynich_raw.txt#L1558) | 4 | 9 | 0 |
| [f57v](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/data/voynich_raw.txt#L1570) | 4 | 1 | 0 |
| [f86v4](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/data/voynich_raw.txt#L3691) | 10 | 41 | 10 |
| [f103r](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/data/voynich_raw.txt#L4510) | 9 | 13 | 8（弱い区切りを連結すれば9/12） |

- f86v4やf103rは、同じ行から語を選んだ抜粋なら説明できる。f57r/vは図の種類と行の指定を見直す必要がある。天文図として扱われる[表 f57r](https://collections.library.yale.edu/iiif/2/1006186/full/2200,/0/default.jpg)には植物と本文、[裏 f57v](https://collections.library.yale.edu/iiif/2/1006187/full/2200,/0/default.jpg)には環状図と短い札がある。既存のIT・VT・ZL・RFの同じ記録番号でもそれぞれ0語。転写が対象をどう区切ったかと、記事がどの位置を指したかを同一視しない。
- 37語すべてを著者掲載の綴り自体から直接分けて、辞書の語幹に当たるのは32語。03が先頭に取る英語の見出しと印刷された英語グロスの「+で分けた一項」との字面の完全一致は0語。他のカンマ区切りの訳も許した場合は3語。**同義の意訳までは否定できない**。第1語のように規則・辞書上の対応自体がない場合とは分ける。
- [文法表](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/lexicon/voynich_grammar_matrix.json#L53)には `che` 等の説明があるが、03が読む `prefix_slots`／`suffix_slots` とは違うキー名で、01の分割候補に `che`、`pche`、`she`、語末の `eey`、`dain`、`iin` はない。従って論文で挙げた二つの接頭・接尾の組合せの実例は**この分割の出力としては**0件。見た目で同じ文字列から始まる語は多数存在し、「手稿にない」という意味ではない。
- [02](https://github.com/Oshiruko3/voynich-decipherment/blob/e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8/scripts/02_quantitative_benchmarks.py)は参考値の表を表示する。語順だけを変えても各語の出現数は変わらず、一致指数や頻度エントロピーは不変。論文の「接辞の組合せも変更」の厳密な条件や約1,000語の標本が特定できないので、別の置換検定を原論文のものとして代用しない。

公開物の範囲で得られたのは、**再現できる分割と、未知語のまま残る箇所**。見出しに関連語源や候補の訳はあるが、未登録の手稿語を独立のオスマン期資料で照合できる綴りや音に変換する手続きまでは特定できない。このため、既知の語源名を別資料から見つけて正解とする検査には進めなかった。これだけで手稿の言語、または別バージョンの方法まで否定はできない。

## 版・追試

- 対象 [GitHub v1.0.1](https://github.com/Oshiruko3/voynich-decipherment/releases/tag/v1.0.1) は `e4be0946a8b28bc6bf8bffe662cb1ed11e38f3a8`。[DOIのメタデータ](https://api.datacite.org/dois/10.5281/zenodo.22113996)はv1.0.0。GitHubの初版タグの先頭は全角 `ｖ` で、[初版の実体](https://github.com/Oshiruko3/voynich-decipherment/tree/9b52d8918c4d97873e1e18ed4d44b77db2832542)も直接取得・比較。両版の入力・辞書・スクリプト・CSVは同一、英語のTeXは294行目の入手先記載のみ変更。Zenodo配布ファイルそのものとGitHubのバイト一致は未検証。
- 作業内容は `PLAN.md`、追加条件は `templates-plan.md`、`variant-plan.md`。筆者の保存したSHA-256は内部照合用で、外部機関による事前登録や署名ではない。`results.json` は対象版内のファイル指紋、面別内訳等。`diagnostics.csv` は掲載37語の分割照合記録。`blind_m15.py` は別担当の独立実装。
- Python 3.11以上、標準ライブラリで主要部を再実行可能。外部転写を使う補助比較だけ兄弟フォルダ `round13-pahlavi/transcriptions.json` が必要。未知のコードは実行せず、配布ZIPを展開せずに読み取る。初回は公開資料へ通信し、指紋が合わなければ停止。以下はこのフォルダ内から。

```sh
export VOY_MARG_DATA="$PWD/inputs" PYTHONDONTWRITEBYTECODE=1
python check.py --fetch
python variants.py --fetch
python blind_m15.py "$VOY_MARG_DATA/m15sha.zip" | cmp - blind_m15.json
python verify.py
sha256sum -c locked*.txt
```

写真を含む解説図だけ任意に `python figure.py --fetch`。Pillow、Noto Sans CJK、DejaVu Sans Monoを使う。ライブラリや書体が異なると画像のバイトは変わり得る。
