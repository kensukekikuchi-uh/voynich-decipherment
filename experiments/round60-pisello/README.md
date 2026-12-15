# f58r 第3段の6語を切り離すと、どこまで再現できるか

**掲載の6対を与えれば同じ順で対応する。手稿だけからその6語を得る方法ではない。** 第4語の細い斜線の数は限定した写真で著者と合うが、後ろ4語の先頭の小円をすべて読まないという選択を、写真だけで一律に固定できない。公刊辞書を使うと第3語では、文字だけ連結できても活用を許す条件が一致しない。

## 1　原文と選択

[Hamidullin 2017年版](https://www.academia.edu/32318184/Possible_key_to_the_Voynich_manuscript_2_0) §4.10 にある例を、[原図](https://collections.library.yale.edu/iiif/2/1006188/full/full/0/default.jpg)、[Stolfi 16e6](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) と4転写に戻す。第3段は Stolfi の H/F と ZL・IT で第26行から。続く第7語 podaiir は掲出例の範囲外。この6語だけで完結した文と仮定しない。著者の @ は実物の符号でなく「基線より低いか語幹から離れ、発音しない o」を表す著者記法。

|位置|著者入力→掲出形|規則変化だけの異なる候補綴り数|後述の接尾辞込み|
|---|---|---:|---:|
|1|kshar → Adparāre|19|19|
|2|shoky → fervidus|64|70|
|3|@pcheear → pātratitāre|0|0|
|4|@fadain → salī|4|4|
|5|@psheolaiin → opportūnō|1|1|
|6|@pydaiin → pisellō|5|7|

- @ を o に戻した外形は H・ZL・IT・VT が6件とも一致。F は第4語だけ ofadaiin で相違。RF は後ろ3箇所に異体字や拡張転写を含み、この表で保留。弱い空白を切るかどうかでは変わらない。転写版の系統を独立した証本とは数えない。
- **第4語の -ain / -aiin は区別できる余地あり。** 全体仮読で斜線数がぶれた後、[同じ葉の表裏](OBSERVATIONS.md)の13対照に当該1枚を混ぜた。両者とも独立した短斜画1、4転写の -ain と H の読みに合い、F の2本よりも有力。ただしこの結果だけから -ī という字価を選べない。
- §2、§3.2 の定義どおり4箇所の @ を概要から与える。表1–2の子音順と顕在母音だけを要求すると、掲出6語の並べ替え720通り中、全6対が通るのは掲出順だけ。ところがその4箇所も o=V として残すと、後ろ4件は他のどの訳候補にも通らない。原図の4小円は飾りの下だが基線の他の低字とほぼ同高で、離れた記号と断ずる広い隙間は確認できない。これは通常 o を必ず発音するとの証明でもない。どの位置を無音にするかを、意味と無関係に再現できるかが分岐点である。

## 2　実際に辞書の活用規則を通るか

[Whitaker 移植の2016年11月6日時点](https://github.com/mk270/whitakers-words/tree/9f9151f09c7b663add142452f69c9eced3142ca9) と[後の版](https://github.com/mk270/whitakers-words/tree/e958a5bbc17327884dacfcfe8ec5df789a30eaa4)で、著者の6綴りは同じ判定。著者は辞書のファイルを用いた自作プログラムと明記しており、同じ版・実装の使用を仮定しない。

- 1、2、4、5は普通の語幹と屈折表のみで作れる。長短を落とした adparare は能動不定法／受動2人称単数など、fervidus は男性単数主格（副詞でない）。sali は名詞与格単数などのほか動詞の命令形にもなり得る。著者が別途想定した -āre の3人称単数や -ō の3人称複数をここからは選べない。単独の格の一致だけで全文の係り先は確定しない。
- **第3語**。公開辞書の [patrat](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/DICTLINE.GEN#L29504) は第4語幹。[it](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/ADDONS.LAT#L1035-L1037) を加えるとつづりは patrat-it-are。だが接尾辞が指定する派生先の語幹番号は1、-are の3行はすべて2（[屈折表](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/INFLECTS.LAT#L993) 993,1091,1101、旧版972,1070,1080）。[比較演算](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/src/words_engine/words_engine-word_package.adb#L801-L807) は通常の大小でなく同値または右辺0、[派生時](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/src/words_engine/words_engine-word_package.adb#L857) に番号が上書きされ、[例外](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/src/words_engine/words_engine-word_package.adb#L906-L911) は左辺0のときだけ。したがってここでは不適合。番号を無視すれば第3位置はこの候補を含む8綴りが残る。**全ラテン語で語が存在しないとする判断ではない。**
- **第6語**。[pis](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/DICTLINE.GEN#L30606) の第2語幹＋ [ell](https://github.com/mk270/whitakers-words/blob/e958a5bbc17327884dacfcfe8ec5df789a30eaa4/ADDONS.LAT#L729-L731)＋ o は 0→2 の例外を満たす。opportuno と中性与格・奪格の単数で一致できる。ただし同じ緩和条件で phaselo も可。これも名詞男性単数の与格・奪格で opportuno と一致し得る。辞書上は豆と小舟の双方があり、実際に見つかった [Cicero, Att. 1.13.1](https://github.com/UniversalDependencies/UD_Latin-PROIEL/blob/master/la_proiel-ud-test.conllu#L12004-L12015) の phaselo は錨を上げた文脈で、豆の証拠でない。語形・文法の一致も語義を固定しない。

## 3　実物の語形と環境

[ヴァティカン Urb.lat.1146](https://digi.vatlib.it/view/MSS_Urb.lat.1146) の Apicius V では、[28r](https://digi.vatlib.it/iiifimage/MSS_Urb.lat.1146/Urb.lat.1146_0065_fa_0028r.jp2/full/full/0/default.jpg) に PISA の見出しと pisum、[28v](https://digi.vatlib.it/iiifimage/MSS_Urb.lat.1146/Urb.lat.1146_0066_fa_0028v.jp2/full/full/0/default.jpg) に Pisam. Indicum pisum が見える。[オンライン本文](https://www.thelatinlibrary.com/apicius/apicius5.shtml)とは語順・屈折を自動で同一視しない。同巻で pisellō は検出せず。[TLIO pisello](https://tlio.ovi.cnr.it/voci/031458.htm) §0.2 は *pisellum を復元形として挙げる。§1[4] の1348年の説明では piselli は俗称。[5] の passellus は別の表記で、ここから中世ラテンの実例 pisellō は確定しない。後から気づいた外見上一致する passello はこの辞書の候補でもあるが、辞書中の pass- には葡萄酒や歩幅という別義がある。これも称呼の裏付けにしない。

独立に UD Latin の ITTB, LLCT, Perseus, PROIEL, UDante を照合。整数IDを落とさず文をまたがない。訓練側811,210位置で掲出綴り自体は opportuno が2件だけ。試験側92,452位置でその6綴りは0件。ほかの候補もすべて許す場合でも両集合とも連続した対応の最長は1語。料理書に限定した標本でなく、希少語がないこと自体は反証ではない。

## 範囲と再現

[先行計画](PLAN.md)。表の候補は後の辞書版の N 19,619、ADJ 9,159、V 7,791行を規則一致させ、後から全動詞→動詞接尾辞と名詞→名詞 ell の1回のみを追加。派生語幹番号の差、2016年版への6語の照合、無記名画像試験は補助検査。規則変化は屈折の種別・番号・名詞の性・形容詞の級の部分照合で、欠如動詞等まで排除するエンジンではない。旧版の無関係な長さ不一致1件（INFLECTS.LAT 242）は除外。接頭辞や別解析を網羅せず、候補数は著者の完全な辞書出力でない。

照合は h を落とし、j を i、長短を統一。u, y は子音として扱う。転写しない a/e/i/o を字の前後・間に許し、表の ch, sh, ain, aiin を長い単位優先で適用。sh の母音1以上・語末 y の母音・書いた母音を保持、全母音を無視する補助試験も記録。原則6–7や開閉・c/t の位置制約を課す前の緩い必要条件にすぎない。後置母音も許しており、厳密な語尾検査なら候補はさらに減り得る。2024年版の別規則で補わない。

[sources.json](sources.json) の image と read-on-web を除く各ファイルを同名で inputs/ に保存し、Python 3.12 で `python audit.py | cmp - results.json`。代替入力先は VOY_MARG_DATA で指定。画像のロケータ・転記・投票は[観察記録](OBSERVATIONS.md)、計算の全出力は [results.json](results.json)。画像の再生成には1006188.jpg・1006189.jpgも用意して Pillow と DejaVuSans.ttf を使い `python i_count.py local-only.png`。外部辞書・本文・画像をここでは再配布しない。
