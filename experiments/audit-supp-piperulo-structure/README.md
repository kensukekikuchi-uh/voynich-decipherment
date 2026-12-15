# 独立追加監査 R64: pshodaiinの直後は別葉でも同じか

**判定：限定した実験の結論に重大な漏れなし。** 第1群の連続が唯一読めるという意味ではない。f102r1では広く採られる転写で `pshodaiin.qoorar`、同じ第1群が出るもう1箇所 f106rでは `pshodaiin.opchy`。両原図で第2群の頭の形でも相違を確認できた。これで「同じ2群が別葉のもう一箇所にも出る」は不成立。Hamidullinが第1語の意味に対して同じ後続語を常に要求した証拠はなく、手稿の語義も決まらない。

元 `round64-piperulo` 凍結 SHA256SUMS `0cc362e5eb24c349fb541c2443fdbfc7f38e5a0e7c1464d871166ba135132cd6`、6/6。既存の再実行結果はバイト一致。別パーサーとWhitaker語幹を先にまとめて逆向きに作る別実装で、入力33点のSHA、転写の有効行・群数、UDの分母、辞書2版の各分岐と適合表面形も照合した。元173件とは別枠。元資料・Gitは変更していない。

## 固定された2群と写真

- [Hamidullin 2017](https://www.academia.edu/32318184/Possible_key_to_the_Voynich_manuscript_2_0) の §4.4 が f102r1の第2段落・第1群を `pshodaiin / piperulō`、§4.5 が同段落の第2群を `qoorar / cavaverāre` とし、後者を `cavavēre` に関連づけている。両候補の由来を別の箇所から合成したのではない。§4.10の -āre 単数／-ō 複数は動詞についての作者の仮説で、§4.4の名詞候補 -ō や普通の完了3複の証明ではない。
- R64はR63の結果から1語を選び、既知の発見面と2回出ることを知ったうえで、未確認の第2出現の直後を固定した追試。最初の組が独立な成功ですでに2回出た、とは数えない。Hは5,118行・37,350非空欄、ZLは5,225行・38,480非空欄。どちらも第1群2回、第2群1回、同じ行で強い区切りを挟んだ組1回。弱いコンマの追加候補は0。別葉の1地点では0/1。同じ行・同じ版の区切りに限定した同綴り現象で、同じ意味、強い語境界の唯一性、統計的p値ではない。
- 通常光の画像は [f102r1の第2段落の頭](https://collections.library.yale.edu/iiif/2/1006251/3000,1540,685,200/full/0/default.jpg)（Hのf102r1.P.4、IVTFF .8）と[f106rの星付き段落](https://collections.library.yale.edu/iiif/2/1006260/227,2584,629,161/full/0/default.jpg)（Hのf106r.P.38、IVTFF .38）。f102r1第2群は4状の低い初画に丸2つ。f106r第2群は低い丸の次に上の輪を持つ高い柱、丸二つの列ではない。どちらも先頭群との空きが見える。前の高字・低橋に付く返り、短い画の数、f106rの第2群末部の連字の分解は写真の票が一致しない。監査者自身は以前f102r1を既視と申告し、当時その枠と関連史料を見た。同じ観察を新たな票にはしない。H/Fおよび現行5版が同じ結果を出すのは同じ写真2枚の異なる転写で、独立した成功ではない。T/Uの供給範囲が異なることを別葉の実物の欠落としない。

## 文字、辞書の形成、実物のラテン語は別

| 対照 | 原典・表から確認したこと |
|---|---|
| 第1群の `piperulō` | §4.4の提案。母音の選択を緩めた符号パターンには通る。[Whitaker 2016固定版](https://github.com/mk270/whitakers-words/tree/9f9151f09c7b663add142452f69c9eced3142ca9)の2つの `piper` 見出し × 性一致の -ul- × 与格/奪格単数により、**1綴り・4解析**。通常名詞0/156,554、性保持1段名詞1/314,862、形容詞化 -ul- 2/216,307。辞書の生成可能性は原典での用例でも、同綴りによる唯一の語義でもない |
| 第2群に `cavaverāre` | 文字の緩和条件には合う。第2群の有根表では当該形が通常の動詞経路にない。Oに当たる子音2箇所を保持した上で少なくとも r が異なる2位置に必要なので、rが1つの `cavavēre` や `cavaverunt` は母音の長短を全て無視しても合わない。通常V経路は0/634,202。補足としてこの分母は INFLECTS のラベルが **V** の表面形（不定法を含む）で、別ラベル VPAR、SUPINE、自由な派生や合成語を全列挙した結果ではない |
| `cavavēre` と `cavāre` | 前者の `cavav-` + `-ere` と `-erunt` は完了能動直説法3複。後者は `cav-` + `-are` の現在能動不定法（量を落とした同表面形には2単受動の直説法・命令法の解析もある）。通常Vにはどちらの表面形も生成できるので、合わないのは辞書の語幹欠落のせいではない。第3語幹の完了語幹に現在不定法を直接追加する根拠はない |
| -ar- 一段の補助対照 | ADDONS 906はX→N、909はN→ADJで、示した規則にV出力はない。名詞4/226,608と形容詞3/166,390はともに15434行の `cybiari-`（辞書に dubious と注記）からの生成で、史料の実在形・著者の新造動詞規則の確認ではない |
| UD 5資料・各train/test | 整数ID 903,662（句読点101,385も含む）。NOUN 187,229、VERB 132,818（AUX 35,017は別）、文内で隣接する NOUN→VERB 34,283。NOUN/VERB各位置の符号条件は0、提案形や適合対も0。これは訓練／テストというファイル名の合計であり、研究の学習・外部予測検定でも、文法上の目的語・動詞関係を数えたものでもない。出現ゼロはラテン語全体で不存在という意味ではない |

## 歴史的証本（今回の監査で再加算しない）

- [Basel UB e-raraの1671年アムステルダム版Petronius断片 `Integrum ... fragmentum`, Cena Trimalchionis](https://doi.org/10.3931/e-rara-18551)、印刷p.61＝PDF32の字は `piper triuit`。正規化した `piper trivit` の [UD Perseus](https://github.com/UniversalDependencies/UD_Latin-Perseus) テストの `phi0972.phi001.perseus-lat1.xml@999` では、Fortunataが主語、molaは奪格、piperは中性単数対格でtrivitの目的語、trivitは完了能動3単。実際に直接目的語がわかる陽性例で、名詞の単数与／奪格候補 `piperulō` を実証しない。版とデータは同じ句。もう一つの `piper` は同作品の@136。
- [BSBマニフェスト bsb10737653 Canvas 338](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb10737653/manifest) はFelix Fabriの *Evagatorium* 第1巻、Hassler校訂1843年、印刷p.326。指定画像と[Gutenberg #P125-B](https://www.gutenberg.org/files/58528/58528-h/58528-h.htm#P125-B)は同じ節。antiquiが文法上の複数主語、petrasが目的語、改行後冒頭に `cavaverunt.` と10字＋点。著者は15世紀だが、直接見たのは19世紀校訂の活字であり、写本自体でも `cavavēre` の用例でもない。
- [Jonston 1650 Frankfurt、Merian、Historiae Naturalis De Piscibus Et Cetis Libri V, p.127](https://mateo.uni-mannheim.de/camenaref/jonston/vol1/jpg/s152.html)。公刊電子化は `ex cavavere` の語間を入れているが、[同じ頁の活字](https://mateo.uni-mannheim.de/camenaref/jonston/vol1/jpg/jonst152.jpg)の指定部は一続きの `excavavere`、その後に空き＋ `ſcrobibus`。この乖離は独立した無接頭辞 `cavavere` の陽性根拠にならない。辞書の prefixed `excav-` は別の項目。

原典の語の実在、書物・年代、語形の生成、記号の同綴りの再出現は相互に別の検証。著者の全版・文脈・新造規則は未判定であり、手稿内容や意味の訳を採らない。
