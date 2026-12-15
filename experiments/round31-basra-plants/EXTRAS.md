# Basra V7 §8.6：再現範囲と照合記録

## 検証の順序

同一著者の箇所を内部照合した部分と、外部資料を用いた部分を切り分けた。これは翻訳のために留保した未知試料ではない。複数班がすでに MS 408 を機械処理している。PLAN.md と LOCK は初回集計前の対象、IMAGE.md と ILOCK は判読前の画像位置、LEXICON.md と DLOCK は現代索引の検索前、SOURCE-PLAN.md と BLOck は原典の対照前に固定。DIVIDE.md（ELOCK）、WHY.md（FLOCK）、SCOPE.md（GLOCK）、ADDRESS.md（HLOCK）は結果を見てから立てた診断で、各計算前の仮定を記録した。いずれも外部の時刻証明ではない。ZL3b、IT2a、RF1b とその簡約版は比較用であり、特に RF は ZL・GC に依存する（[転写解説](https://www.voynich.nu/transcr.html)）。4つの独立証言には数えない。

[マニフェスト](https://zenodo.org/api/records/20198001/files/MANIFEST.md/content)は V7 だがDBは同梱の V4 ZIP にある。このDBと宣言値が違うことは counts.json で再計算できる。比較のため指定コミットを [GitHub API](https://api.github.com/repos/kamb-code/Voynich/commits/d32bc5e) で照会し、同コミットの照会文・DBも raw.githubusercontent.com で試したが、この環境の公開HEADリクエストはいずれも404。公開状況の変更、非公開、短縮コミットの解決等は区別できない。未取得分に同じ議論は適用しない。

## 1. 一律選択と例外の幅

[selector.json](selector.json) の前提は、V17出力が完全に ch-uga になった81行を母集団とし、各EVA綴りに一つの採否フラグを与えること。綴り自体を標準化せず、DBの並びや注釈も条件としない。下表の3面は各部門にも含めた内数。

|綴り|HERBAL|ASTRO|COSMO|BALNEO|PHARMA|RECIPE|計|f29r|f49v|f88v|
|--|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
|chok|3|0|2|0|0|0|5|0|0|0|
|choky|19|4|5|0|8|3|39|1|2|1|
|chokchy|11|0|1|0|0|2|14|0|2|0|
|chokcho|2|0|0|0|0|0|2|0|0|0|
|choko|1|0|0|0|1|0|2|0|0|0|
|cheoky|1|1|1|2|3|1|9|0|0|0|
|chokam|2|0|0|0|1|1|4|0|1|0|
|cheooky|0|1|0|0|0|0|1|0|0|0|
|cheokam|0|0|0|0|1|1|2|0|0|1|
|cheok|0|0|0|0|1|1|2|0|0|0|
|cheokchy|0|0|0|0|0|1|1|0|0|0|
|計|39|6|9|2|15|10|81|1|5|2|

基本条件は f49v=4、f29r≥1、6部門全てに1例以上。追加条件は、これに f88v=2（V7の448行）を加えるもの。明記した面の数は論文の表記通りで、「全ての登場数を同一基準で数えた場合」を調べた。

|条件|基本|追加|
|--|--:|--:|
|総数条件なしで通る固定集合|128|64|
|最小総数|62|64|
|総数57で通る固定集合|0|0|
|総数57、BALNEO必須を外す|10|4|
|総数57、固定集合から1行のみ反転、重複を除く|36|12|
|総数57、位置ごとの選択自由|54,037,052,585,662,786,600|25,673,522,353,315,614,375|
|修正欄57行から保数で条件を満たす最小の入れ替え件数|1|2|

最後は同数の除外と追加を1組として数えた。例えば基本条件なら修正欄の57行から不要な1行を外し、入浴部のどちらか1行を加えられる（104通り）。綴りを一律に扱う仮定からの逸脱とは別の距離である。自由選択行は、必須部門と f29r を「欠席したか」で包除し、各残存集合で f49v から4、追加時は f88v から2を選び、残りで57を満たす組合せ数を数えた。12要素の人工対照を全列挙し、すべての対象サイズで式を照合した。注釈も言語も与えずに上表相当の件数だけを渡した別のAIが、独立にJavaScriptで最小値・57の解なし・1反転と自由選択数を再計算し、一致。これは計算の独立再検査であり、2冊目の写本の証言ではない。

陽性対照：choky・chokchy・cheoky・cheokam がすべて該当するとした人工の総数64、追加条件で集合はその1通り。この検査は特定基準の不整合を検出できるだけで、64という「真の件数」を提案するものではない。文脈で多義を認めればこの限定は外れる。

## 2. 区切りと集計の影響

### f49v：茎の両側をつなぐか

[原写真 f49v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006171) の IVTFF .40 と、V2 data/voynich_eva_transcription.txt の f49v.P.20;H は同じ箇所を異なる形式で記述している。後者の末尾は `kshar!dy-{plant}chokchy-`。ZL と IT は `kshardy<->chokchy`、RFとその簡約は `kshordy<->chokchy`。実在の筆画と機械的な区切りを同一視しない。

- 別のAI二者には原寸の矩形 xyxy=(1615,2186,2650,2313) だけを提示。1者目は x1633–1824 chaiin、x1882–2170 kshordy?、x2201–2238に緑帯、x2253–2295に所属不明の斜線、x2305–2545を chokchey?（末尾m/gも保留）。2者目は x1635–1822 cha[ii]n、x1881–2172 [k?/t?][ch/sh?]ardy、x2200–2245緑帯、x2270–2293の斜線は別画、x2305–2545 chok[e/ee?]y。2者目は欄外数字の報告を知る。いずれもこの位置の語の記憶なし。**左右の群の間の植物は識別したが、右端の綴りを両者が chokchy と確定したわけではない。**
- [divide.py](divide.py) はV2の入力処理2通りを実行せずに読み、別に書き直した。scripts/build_database.py 96–125行相当は両側をつなぎ、`kshardychokchy` の1語になる。DB全36,633行と位置・順・字列が一致。scripts/translate_book_v17.py 83行経由の h12_decoder.py 361–421行相当は空白を挟むがピリオドでしか区切らず、当該断片全体を除外。総数35,916。どちらも全体の ch-uga は81、f49v上の2綴りは4、ch-ugaは5。
- 診断として、最初の規則で文字通りの `-{plant}` だけをピリオドに替えた。540行が変わり、37,306語（+673）に。全体の ch-uga / ch-aga / ch-ulula は84 / 9 / 3。f49v は2綴りで5、ch-ugaで6。f29r に choky しかなく、この語を必ず取ると、f49v は2件が確定し、残りは chokchy が3、chokam が1。綴りを丸ごと選ぶと4件にできない。この診断は「茎が必ず語境界」を意味しない。

### 前方一致にした場合

V6 HERBAL_EXHAUSTIVE_REMAINING.md は f29r が2件、f49v が6件と記す。V17の完全一致なら1件と5件。ch-ugama や ch-ugala まで含めた前方一致なら、それぞれ2件と6件にできる。しかし全体は117件に増え、増分36件には修正欄の種名が完全一致する例がない。V6表から機械抽出した面と件数の16組では、完全一致が11、前方一致が14。先に見た2面を除くと11/14と12/14。前方一致でも f46v は0対1、f56r は5対3。語が前方一致で構成されると結論しない。選択規則は [WHY.md](WHY.md)、原表の行番号は [prefix.json](prefix.json)。

### 別の転写による感度

句点区切りの全小文字語と図区切りを用い、曖昧なコンマを含む語を採らない第一方式。データの精細度・コメント・符号化が違い、対象語数も違うため母数を区別した。コンマで分割／連結した場合や各位置の詳細は [counts.json](counts.json)→editions 所収。各読みにV2語彙を付けたV17規則を同じく適用。

|版|採用単位数|ch-uga|ch-aga|ch-ulula|
|---|---:|---:|---:|---:|
|ZL3b-n|30,721|76|7|2|
|IT2a-n|36,221|82|8|3|
|RF1b-e|32,196|78|12|3|
|RF1b-er|36,629|80|13|3|

## 3. 「単語だけの行」と札は同じではない

配布DBの is_label は、1語だけの行と全件一致する。実際に図と対になった名称かを判定した列とは扱えない。ch-uga 81件で該当するのは次の2行のみ。

1. [f99r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006246) #24620、L2:4、choky。原画の2段目、ゼロから数えた4番、ZL f99r.23。第3字 o の目視は READERS.md。古い種名は修正欄では ch-aga 異形。V19出力は choky、V20は ch-aga。
2. [f89v2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006234) #23130、L1:5、chokam。修正欄は未同定、V19・V20も字列のまま。V6 PHARMA_EXHAUSTIVE_ANALYSIS.md 295–307行には、この面の札13件があり、うち ch-uga を L3:5 とする。しかし V2 の ;H にこの番地はない。前から数えた第6の札 L1:5 が chokam であり、ZL・IT・RFの .6,@Lf と同じ綴り。

[address.json](address.json) に全照合。段番号・段内番号・出力の3つが一致するのは9/13。段番号を無視し段内番号と出力を比べると13/13が各1箇所に一致する。299、300、306、307行で不一致、L2:2 には2つの異なる語が割り当てられている。事後に段名だけを一律に付け替えた6通りも最大9件。この表は段を個別に直せば配布DBと対応するが、そのこと自体は種名の根拠ではない。

位置確認は f89v2 の原寸 xyxy=(185,150,3988,1062) に限定。上段の長い本文より上に何群見えるかを尋ね、語義・候補数・予想綴りを伏せた。A/Bは READERS.md と同じ別文脈のAI。それぞれ原写真の指定ハッシュを確認した。両者ともこの箇所を個別に見た記憶はない。Bは位置のない数表による前述の別計算も担当したため、対象の研究内容全体については完全な盲検ではない。

- A は左から x665–865、1145–1280、1735–2000、2212–2457、2580–2744、2853–3068 の6群。最右は `eeo[ll/t?]a[?]y?`。低い開弧2つがつながるか、縦画上端に閉じた輪があるか不明で、余分な淡い縦線は独立札に含めない。
- B は x中心≒745、1210、1880、2335、2655、2970 の6群。左端は器と根の間で帰属不確実。最右は `[ch?]o[t/k?][a?][?]`。上部の連結と末画が不確か。右端の離れた斜線を別札に含めない。

画像は6群の配置を支持する。最右が厳密に chokam であるとは確定しない。なお V19・20 なら、81行中それぞれ79、80行が ch-aga に変わる。版をまたいだ同じ区別を前提にしない。V7自体が V17 とEVAを指定した問題である。

## 4. 語源を選ぶ外部証拠はあるか

[lexical.json](lexical.json) に原典の書名別のページ、画素座標、見出しの仮読を収録した。ローマ字綴りは古い植物誌と現代索引で異なるため、無断で表記を揃えていない。先に市販・公開の索引等で候補名を確認しており、これは出典検査であって未知語の予測性能ではない。

- [Clough 1892 p.222](https://archive.org/download/sinhaleseenglish00clourich/page/n461.jpg) は nuga-gaha を Ficus bengalensis とする一方、[同428頁](https://archive.org/download/sinhaleseenglish00clourich/page/n873.jpg) は Bulu と Terminalia belerica、[同436頁](https://archive.org/download/sinhaleseenglish00clourich/page/n889.jpg) は attikka と Ficus glomerata を関連づける。この辞書は提案者の参照資料から独立しているとは限らない。
- [Trimen 4巻 p.86](https://archive.org/download/handbooktoflorao04trim/page/n97.jpg) は Maha-nuga で F. benghalensis、[同87頁](https://archive.org/download/handbooktoflorao04trim/page/n98.jpg) は Nuga で F. altissima var. Fergusoni。後者は [Kewの変種名](https://powo.science.kew.org/taxon/60451173-2)と[対応する種の記録](https://powo.science.kew.org/taxon/60451175-2)も参照。Modern indexの nuga は Ficus fergusoni の表記で、mahanuga は Ficus benghalensis。先行版の nuga の扱いは同著者の補遺 PLANT_VISUAL_CROSSCHECK_EXTENDED.md §4 でも見直されている。n復元をV7の唯一の仮説とはみなさない。
- Melbourne の一覧は本文473項から矢印がない1項、先頭にローマ字見出しがない3項を除外し、469項430異名。NFKD、小文字化、a–z以外除去のみ。全見出し単位で一致を判定。正規化前の語形の近さから編集距離を調整する手続きはない。V7が記すように b の脱落や接尾辞の分離を許せば bulu への一案は作れるが、その仮説を評価するために当の摘出語を使うと循環する。
- V7の1359、1361行は ulu に9例の裏づけを挙げ、同梱 V3 の628行は Bodleian の資料に言及する。配布DBでは V17 の単独 ulu は0、ch-ulu は3。後から ch-ulu と ch-ulula で始まる語を合算すれば9にはなるが、それが公表定義かは不明。[excerpt.json](excerpt.json) はV2の scripts/bowern_suite_metrics.py の自然言語対照49語（21異形、反復水増しなし）を、[Liyanaratne 1992年、JEAS第2巻41頁](https://archive.org/download/journalofeuropea02unse/page/n48.jpg) のMS Sinh.a.2(R)掲載抜粋と照合。1r1の冒頭22語と1v2–3の末尾38語、及びコードの49語のいずれにも独立形 ulu・bulu・ulula は0。コードの最初の9語は印刷の末尾抜粋と連続一致し、校訂候補を採ると10語。抜粋間の空白を無視して、間を飛ばしてよい最長共通部分列でも23/49語、校訂版24/49語。対照の一部とは結び付くが全49語の出典確定には至らない。[同51頁](https://archive.org/download/journalofeuropea02unse/page/n58.jpg) の bulu は[前頁](https://archive.org/download/journalofeuropea02unse/page/n57.jpg)から続く別写本 MS Sinh.d.5(R) の30r2。未刊部分、手書き原本、他の資料全体について「存在しない」とは言えない。

## 5. 再現

Python 3.12.16（sqlite3.deserialize対応）、Pillow 13.0.0 で確認。作業ディレクトリは本フォルダ。配布資料内のプログラムは実行せず、ZIPに入ったデータと著者コードの適用箇所だけを読み出す。データの短い英語注釈や手書きの仮読を含むが処方等の復元はしない。p41.json は手で分割した読字の照合用ハッシュ列で、excerpt.py の v がASCII語のSHA-256先頭16桁を算出する。原写真の目視判定・語切り・資料同定は自動再現ではない。

```bash
set -eo pipefail
sha256sum -c SHA256SUMS
for lock in LOCK ILOCK DLOCK BLOck ELOCK FLOCK GLOCK HLOCK; do sha256sum -c "$lock"; done
export VM_ROOT="$(cd .. && pwd)"
# 既存の別実装 ../round33-sinhala/key.py を必要とする（ハッシュは sources.tsv）
# パスは利用者が選んだローカルの空の取得用キャッシュに変更可能
export VOY_MARG_DATA="$VM_ROOT/downloads/basra-archives"
export VM_BS="$VM_ROOT/downloads/basra-references"
export VM_YALE="$VM_ROOT/downloads/basra-yale"
export VM_GLYPH="$VM_ROOT/downloads/basra-map"
# 不足ファイルのみ sources.tsv の公開HTTPSから取得。既存ファイルは置換しない。
python3 -B fetch.py core edition historical index paper yale map
python3 -B plate.py --build
python3 -B plate.py
for m in counts lexical divide excerpt prefix selector address; do
    python3 -B "$m.py" | cmp - "$m.json"
done
```

- オンライン取得時に版が変わった場合は中止。例外は現代索引のHTMLの装飾の差であり、抽出本文の固定SHA-256が変われば lexical.py が停止する。素資料は同梱していない。fetch.py は取得の補助であり、全URLが他の環境でも応答する保証はない。
- points.json からの版面の再生成は plate.py。画像を書き出す場合のみ未使用のパスを環境変数 VM_PLATE で指定する。目視に使ったPNGのSHA-256は `90734ff4675d6838db0e9571c6559d0373b4d404633a0d10bbf01981f319f1dd`。自動抽出した対照の位置の再計算は --build。[Ryan Allen の glyph-map](https://ryanallen.com/voynich/glyph-map/glyph-map.zip) の字形中心を利用（CC BY 4.0、抽出位置を並べ替えた）。写真はYale Beinecke MS 408。対象3点は手で選択しており、特定の3点から一般の誤読率を推定しない。
- 位置や頻度を他の表に移す場合、DBの token_id、段、line_no、position と IVTFF の通し行番号を混ぜない。counts.json→comparisonのrowsはDBの0始まりのpositionを保持し、editions内のword indexは1始まりで、棄却した断片も位置として数える。

