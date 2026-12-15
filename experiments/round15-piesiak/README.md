# 「次に」が6,421回あるという説で、実際に何を数えたか

**その数は再現した。ただし、数えたのは14面の自動転写に現れた綴りで、原稿で確認できる回数ではない。** さらに、3か所をつなぐ材料名とされた文字列のうち、公開画像に赤線を引いた箇所は、別の転写では一貫して `dairar` と読まれる。これはEVA（字形を書くための記号）であり、意味も発音もまだ分からない。著者の意図や自動抽出の具体的な失敗原因は推測しない。

## 1. 原図と同じ箇所を並べる

Mateusz Piesiakの[公開パッケージ v2.0.6](https://zenodo.org/records/17794596)（2025-12-03。[所収PDF](https://zenodo.org/records/17794596/files/voynich_paper_COMPLETE.pdf#page=3)の表紙は v2.0.5・DOI末尾17783445）節5と[図3](https://zenodo.org/records/17794596/files/figure3_petla_sandaraki.pdf)は、同じ材料名が保管容器から調製・略記へと短くなることを物理的な証拠に挙げる。以下は**公表されたEVA綴りが実際にそこにあるか**の検査。語義の推定はその後の問題。

| 主張 | 原写真・別転写 |
|---|---|
| f102r: `sandara`。[図3は瓶](https://zenodo.org/records/17794596/files/figure3_petla_sandaraki.pdf)、[作業記録は上段左から2番目の根](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/folio_analyses/Do_Analizy_Folio_102r.txt#L200)、[その上の札](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/folio_analyses/Do_Analizy_Folio_102r.txt#L300) | [Yaleの開いた面](https://collections.library.yale.edu/iiif/2/1006251/2730,200,5320,1150/1600,/0/default.jpg)の右端上段の根の上には、独立した札を特定できない。中央上段の札はZLで `otodeeodor`。どの瓶かで結論が変わらないよう、f102rの両区画・全11札（ZL）を検索。**順番だけ守って任意の文字を飛ばしても**1札内に `sandara` なし。他の版は収録数が異なり、欠落を陰性に数えない。|
| f104v: `sandar`。[作業記録が第7星の2行目と明記](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/folio_analyses/Do_Analizy_Folio_104v.txt#L462-L483) | [公開の赤線入り縮小画像](https://raw.githubusercontent.com/Mati83mon/voynich-morphemic-decryption/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/images/page-187.jpg)の赤線の上と、[Yale原写真](https://collections.library.yale.edu/iiif/2/1006257/1770,1512,490,278/full/0/default.jpg)の中央の語。前後の記録は `ckeckedy sandar kar`、7転写では `chckhdy.dairar.otar`。前後3語がそろうのは各版全体でここ1か所。第7星の2行目、すなわちf104v.23には、順番を保った飛び読みでも `sandar` がない。|
| f105v: `sand`。[作業記録](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/folio_analyses/Do_Analizy_Folio_105v.txt#L33-L57)は `tosang` を冒頭、その近くに `sand` | [第1星のすぐ右](https://collections.library.yale.edu/iiif/2/1006259/320,100,1140,390/full/0/default.jpg)は7版すべて `polairy`。面全体に `tosang` も `sand` も、語境界をすべて除いても出ない。|

公開作業記録は冒頭で `Raw_Text_Gemini.txt` の抜粋と記しており、論文本体と同一の主張とは限らない。例えば[旧案](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/folio_analyses/Do_Analizy_Folio_104v.txt#L237-L250)はf102**v**とする。今回の全書検索にはそちらも含む。上記3語に、別の2語 `tosang` と `ambor` を加えた5語は、使用7転写のいずれでも、全書で確実な単語としてはすべて0件。部分一致に広げるとIT・VT・LSI-Hのf72v2.20に `sandy` があるが、別の面の別の綴り。指定3面でこの短縮の系列が成立せず、提案の確率値はこの照合からは検証できない。

**物理位置の確認。** [画像判定の記録](READERS.md)と[照合結果](image_results.json)。候補語を示さず、1つの読み手がYale写真の星だけで場所を定め、もう2つの独立したAIの読み手が赤線周辺の切り抜きだけを見た。暫定読はそれぞれ `deiirar?`、`dai?ar`、`dairar`。同系のAIであって、独立した古文書学者3人の証言ではない。画素でも同じ箇所か調べた。画像枠の位置・大きさを上側の領域だけで調整し、赤線上の語を合わせるための調整はしない。赤線の縦横範囲は公開画像で (836,811)–(909,817)、Yale原寸なら概算 (1909,1703)–(2107,1719)。直上の語を含む領域の濃淡の相関は、[赤線なしの別ファイル](https://raw.githubusercontent.com/Mati83mon/voynich-morphemic-decryption/aa6dedc5b46da4f61db41e8abd4adafb00c09484/images/pages/page-187.jpg)と0.998、縮小した原図と0.806、原図を25縮小画素ずらすと0.200。赤線の位置は別資料の機械配置した語枠（w8、x=1926…2115）とも対応する。画像照合は位置を確かめる手段であり、文字の同定・解釈の統計検定ではない。

## 2. 6,421回の出所

[GitHubのv2.0.6表記](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/README.md)をコミット `aa6dedc5b46da4f61db41e8abd4adafb00c09484`（2025-12-31）で固定。Zenodo所収PDFと、後日のリポジトリの証拠は区別した。[著者の集計仕様](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/analyze_top_words.py#L13-L43)にある f108・111・112・113・114・115・116 の表裏14ファイルはいずれも、冒頭で画像を自動転写したものと記している。[f115rの入力](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/voynich_115r_raw.txt#L1-L23)と[それを使った翻訳例](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/PAGES_115r_115v_COMPLETE_TRANSLATION.md#L110-L125)を並べると、行番号の付け方は違うが冒頭の12語は同じ。最後の14語の例は末行から先頭1語を除いたものとも一致する。

- [原集計](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/analyze_top_words.py#L118-L130)と同じく各ファイルをUTF-8で読み、改行1つで結合。空白で分け、小文字化し `★.,;:!?-` を削除。空文字を除くと、見出し・説明を含む全15,541語中 `ytedy` は6,421（41.32%）。[著者の出力](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/top_10_analysis_results.json)の10語すべてで回数・割合が一致。本文ブロックのみで14,627語、角括弧内の注を除くと14,089語。いずれも `ytedy` は6,421で、見出しの混入はこの語の多さの説明にはならない。
- [位置と前後](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/analyze_top_words.py#L40-L116)は行をまたがず、星記号などの除去で空になった要素も位置として残す。行頭311・中5,731・行末379。直前も同語4,147、直前**2語がともに**同語2,831。後ろ向きも同じ。長い反復内では重複して数える。従って[説明文](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/YTEDY_DEEP_ANALYSIS.md#L33-L44)の2,831は単なる2連の回数ではなく、注目語自身を含めると3連にあたる。前後3語以内に同語が1つ以上あるもの6,267、直前3語以内に星318、直後は0。
- この14面では `chedy` 316、`ar` 4、`ol` 228、`sandara` 0。論文表1の残りの頻度は同じ集計では出ない。語内の部分一致に広げた値も [result.json](result.json) に保持。表に「形態素」とあり、別標本や別定義を使った可能性は除外できない。別の[引用の848回](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/DEINDE_DISCOVERY_SUMMARY_28NOV2025.md#L96)、READMEの接頭 `yt-` 848回、本文§3.4の同系6,797回も区別した。14面の注なし本文で単純な `yt` 前方一致は8,394回、28種。

### 原稿の同じ面ならどれだけ現れるか

| 転写 | 14面中収録 | 全書の単語 `ytedy` | 同じ対象面の単語 | 行内を連結すると¹ | 行内で `[oy]te+dy` も許すと¹ | 同じ対象面の `t` 数 | 同じ対象面の `k,f,p,t` 合計 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b-n |14|18|0|3|134|1,076|3,483|
| IT2a-n |13|21|0|3|135|1,075|3,484|
| RF1b-e |14|11|1|3|93|1,100|3,467|
| RF1b-er |14|19|1|4|140|1,100|3,483|
| VT0e-n |13|24|0|3|135|1,075|3,484|
| LSI-H |13|21|0|3|135|1,075|3,484|
| LSI-F |13|20|0|3|133|1,066|3,468|

¹ 同じ対象面に限定。境界や絵をまたいだ字列も許す、意味判定には使えない上側の参考値。`e+` は e が1つ以上。13面の版に欠けるのはf116vで、著者版も同面の `ytedy` は0。転写は独立な7検体ではない（ITはLSIからの抽出、RFは同じ転写の拡張・簡略形等）。[公開版説明](https://www.voynich.nu/transcr.html)。14面を含むZLの**すべての高い形の文字**を仮に `t` 扱いしても、3,483は6,421に及ばない。同じ転写記号の並びから語の区切りを変えるだけでは補えない。これは書かれた字数の絶対上限ではなく、判読不能記号を新たに読んだり記号体系自体を変えたりはしていない。

**f115rで照合。** [自動転写](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/data/v2/transcriptions/full_manuscript_extraction/voynich_115r_raw.txt#L18-L23)は空行を除く本文88行、1,291語中1,014回。対して別転写はすべて45行で0回、`t` 自体65～67個。論文§5.3のf115r引用は `olytedy` を1語・2語のどちらにしても、著者自身の同面に見つからず、他の7版でも同面はもちろん全書で確認できない。著者ファイルに `sandara` のほか `chedy`、`ar`、`ol` の単独語もない。

| 本文表示順 | 著者の自動転写の高字／そのうち t | 原図を別々に見た読み手A、B | 他の7版 |
|---|---:|---|---|
| [先頭行](https://collections.library.yale.edu/iiif/2/1006274/218,130,2090,231/1600,/0/default.jpg) | 10 / 5 | 7 / 4、7 / 4 | 各7 / 4 |
| [6番目](https://collections.library.yale.edu/iiif/2/1006274/208,443,2109,210/1600,/0/default.jpg) | 14 / 13 | 6 / 2、7 / 2 | 各6 / 2 |

6番目は同じ番号が同じ物理行を指すと仮定した診断。自動転写が途中で行を取り違えた可能性があるため、**同面全体**も確認した。1行に含まれる `k/f/p/t` は7版とも最大8で、表示行番号をずらしても14個の1行はない。原稿の先頭から追加の全行を手で厳密に数えたとは言わない。

### 見つかった例と、判読の限界

- [f26r.2](https://collections.library.yale.edu/iiif/2/1006124/1440,430,310,320/full/0/default.jpg)は7版とも当該語が `ytedy` だが、写真のみの2読者はともに `otedy`。初字の細い下向きの線の有無は難しい。この不一致を受けて表の `[oy]te+dy` を補助検査に追加。[f116r.20](https://collections.library.yale.edu/iiif/2/1006276/1550,1170,445,237/full/0/default.jpg)でのRFの1語も、他版は `otedy`。読みを多数決で消していない。
- 14面**の外**の[f81v.13](https://collections.library.yale.edu/iiif/2/1006221/940,1100,1050,288/full/0/default.jpg)に、実際に似た形が二つ並ぶ。IT・RF簡略・VT・LSI-Hは `ytedy.ytedy.dar`。ZLでは1つ目の左境界が曖昧、旧Fでは `tedy.ytedy.dar`。この箇所は反復を見つけた後の確認で、「続いて」という訳を立証しない。続きは `ykeda…` であり、READMEで説明用に示された `ytedy dar ol` そのものではない。全語境界を除くとf84r.32にこの短い例の文字列が入るが、実際は `…ytedy.tedy.dar.olkedy…` の前後まで別の語に続く。3単語としては0件。

## 3. 比較対象も同じ数え方か

[著者の典礼書比較](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/SMOKING_GUN_6_DEINDE_YTEDY_VALIDATION.md#L103-L116)は1**頁**ごとと1**処方・節**ごとを比べている。引用されたAI分析の「少なくとも4回」は典礼書の断片についての表現で、[資料の見えている文字列2枠](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/SMOKING_GUN_6_DEINDE_YTEDY_VALIDATION.md#L37-L90)だけなら11vに1、14vに2の計3。省略があるので「実際の2面は3例しかない」とは言えない。指定の[Internet Culturale](https://www.internetculturale.it/jmms/iccuviewer/iccu.jsp?id=oai%3A1939206.197.218.3186&mode=all&teca=marciana)の閲覧枠は開いたが、そこから指定される[資料記録](https://www.internetculturale.it/jmms/magparser?id=oai%3A1939206.197.218.3186&teca=marciana&mode=all&fulltext=0)はHTTP 500で原版を照合できなかった。Gitの転写1面ずつを星で分割すると、268区間で `ytedy` が0回71区間、1回15、2回0、3回以上182。星＝1処方とは未確認で、848回を算出した標本も別かもしれず、この比較から同じ使用率は確認できない。[検算値](comparison.json)

[Baccanelliに関する出典欄](https://github.com/Mati83mon/voynich-morphemic-decryption/blob/aa6dedc5b46da4f61db41e8abd4adafb00c09484/BACCANELLI_DISCOVERY_SUMMARY_28NOV2025.md#L323-L340)には、具体的な請求記号がない。図の1556年ヴェネツィア版に合う[イタリア文化省掲載書誌](https://immaginareisaperi.cultura.gov.it/scansie/47/1/98/guest)と[現存本の記録](https://nusk.upce.cz/exemplar/6479)は確認した。別の[1553年版](https://catalogue.bnf.fr/ark:/12148/cb300442806)は732頁、[1558年リヨン版](https://patrimoniodigital.ucm.es/s/patrimonio/item/623660)は1,054頁。版を同定しないまま同じ頁数を別本に当てられない。イタリア側がリンクするデジタル複製の該当頁は確認できていない。仮に後世のラテン語文献に同じ物質名があっても、手稿側の字列と独立に対応づけられなければ対訳にはならない。

## 追試

[当初の手順](PLAN.md)・[論文確認後の補足](PAPER.md)・[字形判定の詳細](READERS.md)。当初の「同語2連または3連」について、後で原集計プログラムを照合し、混同しないよう両方を計測した。追加版・写真較正・星間隔・f81v・前後語の検査は監査過程の追試であり、独立な未見予測ではない。

1. [入力一覧](manifest.json)に公開URL、バイト長、SHA256、Git入力は該当コミットのblob SHA-1も収録。画像・外部の全文・著者の実行環境を同梱しない。Python 3.10以降、curl。画像照合にPillow 13.0.0、NumPy 2.3.5を使用。バージョン次第で濃淡相関の末尾が変わり得る。
2. このフォルダで以下を実行。初回は空の作業用フォルダを指定。約27MB。外部コードの実行は行わず、プログラムの入力ファイル・数値だけを照合する。取得先が更新されればハッシュ照合で停止する。
3. 手稿転写はIVTFFの本文行のみ。タグ、コメント、旧版の桁合わせを除去し、確実なドットまたは行端の間が小文字a–zのみなら1語。コンマ・不明・図境界を含む欄は単語数から除外。隣接句は不確実欄を飛び越えない。文字列検索の連結条件ではドット・コンマ・図境界を取り、さらに同一パネル掲載順の全行を接続した条件も保存。不明字は補わない。文字を任意に飛ばす診断を「単語がある」とは数えない。原稿の面は並合せず版ごとに分析。

```sh
D=$(mktemp -d)
python3 -B fetch.py "$D" --download
python3 -B trial.py "$D" | cmp result.json -
python3 -B comparison.py "$D" | cmp comparison.json -
python3 -B register.py "$D" | cmp image_results.json -
sha256sum -c SHA256SUMS
```
