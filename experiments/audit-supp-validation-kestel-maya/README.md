# 独立追加点検｜Kestel VII・VIIIの方位語と写本上の位置

**判定：要再検証（VIIIの東西候補に限定）。** R56の字形と固定外挿の集計自体は再現した。北とされた札の asar は転写・写真で支えられず、南の nohol は実在するが写本の札を南とは確定できない。R56でゼロ件だったのは作業者が設定した東西の固定外挿で、VIIでは著者が東西を保留する。しかし、**VIII §1bは同じ盤について別の東西候補を具体的に挙げている**。この別説はR56のゼロ件で退けられない。以下に綴りまで検査した範囲を分けた。

## 原図・転写

- 元173件外の非著者点検。元R56の SHA256SUMS は 2e674a598e3bf9fae49cc0f217cf05fea4fea808f138c84af74ca81003bf1fa7。内訳5件と、元スクリプトの標準出力が凍結 results.json と一致。公開原図の3ファイルのSHAも確認した。記事VII/VIIIのSHA固定HTMLは本文を確認したが、著者が注記した写真の同一画像は再取得していない。Yaleの原図を読むときにはすでに予想を知っていたため、盲読の新票には数えない。
- **北：** f67r2.70 L0 はZL・IT・RFがすべて osar。原写真の矩形(3475,1640,3660,1820)、PIL回転−150°では、初字は単独の小さい閉輪に見え、3字目と同じ形の反復が成り立つとは見えない。隣の丸を含めず、3版の同じ1字群を採る。第二字からは弱い画もあり、後半を写真だけで一意に決めた結果ではない。固定値 osar→onal、4文字の反復型1234で、著者の asar→anal の1213ではない。同じ盤の8札（.64〜.71）には asar がない。f67r1.18 Ri は3版とも okeey.sar、.7 Cc にも sar があるが、前者は区切られた2字群、後者は円周の文中。どの星を指すか、sarだけが固有名かは画像から確定しない。
- **南：** f67r2.65 L0 はIT/RF soeor、ZL soe[a:o]r。矩形(3440,1150,3605,1355)、PIL回転−34°で1つの札。低い再出の画は丸みがあるものの、4字目の a/o を原画だけで押し切らず、南候補の固定値 nohal / nohol を区別する。二つの転写が同じなのは同じ羊皮紙の読みで、証拠2件という扱いにしない。
- **配置：** Yale 1006194の同じ面の単語群を結ぶ中心角は、凍結座標で116.99°、星の線が集まる所からの監査側の概中心(3678,1486)で121.98°。中心±30px、名札の中心各±20pxを両軸に足し引きした729通りでは94.15–140.57°。これは測定誤差の推定ではなく手選び座標への感度。ページ全体を回すだけではこの隔たりは180°にはならない。ただし八芒図に確実な北印はなく、札と放射・外側の区画を別の仕方で対応させる余地は残る。ヨーロッパ式の物理的な反対方向、古典期のマヤ図での対（例：Copánの読みを巡る上下仮説）、植民地期ユカテクの語を同じこととして扱わない。
- **他の既出例：** f57v.1はIT/RF dairol、ZLは1字群の dairal。左上の単独字群・線の近くが見えるが、始点や語義は別。f68r2.11 shdar は3版にあり、Yaleの切片では星状図の**すぐ右寄り**に見える。固定表だけでは tz'mal、VIIIの Itzam(al) には補いがいる。古い地名の存在は、星の名前の裏付けにならない。

## 東西：二つの異なる試験

1. **元R56が設定した外挿。** Hopkins & Josserandが16世紀資料から挙げる lik’in / lak’in（東）と chik’in（西）の、t/f という単独字を使う逆引き ritis/ratis/fitis。VII §3.2ではこの札のVoynich綴りを提示せず、文法後に先送りしている。元の比べ方は同じ盤と比較4面で合計0一致。比較4面の主分母は230/232/227字群、曖昧区切りを変えると範囲227–241。円内は8 locus だが正規化した字群は9または10。この数は確認済み東西札の数ではない。後から全手稿を検索した0件も独立な予測ではない。補足としてVIII §1dが同じ音とする t/cth と f/cfh だけを加えた全8形（別途 recheck.py）も、三転写・三つの区切り設定で、全手稿に完全一致・明示異読とも0。母音補いその他の読法までは試していない。
2. **著者がVIIIであとから挙げた別案。** VIII §1bの本文は racthey と Cpheey を方位盤の候補として挙げ、既知の太陽 k’in ではなく水 ha’ と関連づけ、Lak’ha’ / Chhha’ と提案する。これらは上の歴史語の固定逆引きと別。cpheey は f67r2.66 が3版で一致し、写真でも近い高字と低画が見える。racthey は三転写に厳密一致・明示異読とも0。円内で形の近い候補は .69。ZL/RFが s.a{cthh}y、ITが sacthhy、写真(3641,1665,3883,1824)でも先頭の長い曲線と、その次の小さい画の間に比較的大きい空きを見る。ここで頭の r/s、分かち、中央の短画を著者の注記付き画像無しに確定しない。従って「racthey が原図のどの札か」や「cpheey が西の水方位を意味する」までは未検証。この別案を不成立とするには著者の指示する札の同定と、両方の水を使う方位名または新しい独立予測が必要。

## 歴史資料・留保

- [Boot pp.61,62,88,102](https://www.mesoweb.com/resources/vocabulary/Vocabulary.pdf#page=61) の古典マヤ語彙集に北の nal/xaman、南の nohol。[p.12](https://www.mesoweb.com/resources/vocabulary/Vocabulary.pdf#page=12) の a- は所有や焦点標識の候補で、anal を「一般的な冠詞＋北」とする根拠ではない。[Hopkins & Josserand p.1](https://www.famsi.org/research/hopkins/DirectionalPartitions.pdf#page=1) の16世紀資料を引いた植民地期ユカテク語には xaman/nohol と歴史的東西の語が載る。古典期の表記も論文中で別に検討している。両語彙に anal が見つからないことは、全マヤ諸語・全時期での不在証明ではない。
- Boot [p.32](https://www.mesoweb.com/resources/vocabulary/Vocabulary.pdf#page=32) は ha’ を水とする。二つの提案された水方位名が史料にある、とまでは示していない。Bollesの既存合本PDF3527枚目には節に先行する mail の用例があるが、名詞「始まり」としての mailob の書証ではない。[Bolles §4](https://www.famsi.org/research/bolles/grammar/section04.htm) の一般則では子音語末の名詞に -oob、母音語末に -ob。この一般則を子音終わりの mail に適用しても、著者の綴り・語義が直ちに出るわけではない。別時期の綴りと名詞化は未判定。[Landaの本文](https://www.biblioteca-antologica.org/es/wp-content/uploads/2018/03/LANDA-Relaci%C3%B3n-de-las-cosas-del-Yucat%C3%A1n.pdf#page=8) の Yzamal は集落・建物の文脈で、f68r2の星の同定資料ではない。

## 出典の固定と追試

[著者VII](https://www.academia.edu/164671159/7_THE_CORRESPONDENCE_OF_THE_KEYS_OF_THE_VOYNICH_MANUSCRIPT_WITH_ANCIENT_MAYA_LANGUAGES_Directional_Scale_Analysis_and_the_Maya_Language_Hypothesis_Article_Series_VII_XXVI) と [著者VIII](https://www.academia.edu/164671248/8_GRAMMATICAL_ANALYSIS_OF_THE_VOYNICH_MANUSCRIPT_A_Phonographic_Model_Based_on_the_Maya_Logo_Syllabic_System_and_Analysis_of_Affix_Structure_Article_Series_VIII_XXVI)。[Yale f67r画像](https://collections.library.yale.edu/iiif/2/1006194/full/full/0/default.jpg)、[f57v](https://collections.library.yale.edu/iiif/2/1006187/full/full/0/default.jpg)、[f68r像](https://collections.library.yale.edu/iiif/2/1006196/full/full/0/default.jpg)。原画像・IVTFF版・HTMLのハッシュは元R56 sources.tsv。元R56 check.py の再実行は元報告の手順どおり。当監査は Python標準ライブラリで python -B recheck.py ＜workspace＞ ＜固定kestel7.html/kestel8.htmlの所在＞ | cmp - observed.json、次に sha256sum -c SHA256SUMS。数え上げも図の近接も意味の確定とは別。
