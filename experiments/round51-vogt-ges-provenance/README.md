# Vogtの「day = ges」候補：第三者出力の由来と原画の語境界を検証

**結論：字列の解読は確認できなかった。** 二つの公開レポートで「day, dawn」が出る5箇所は、辞書から新たに得られた結果ではなく、該当する転写を見つけたら載せるとあらかじめ書かれていた仮説だった。現代ロマ語で「日」を表す ges は実在する。ただしその語がヴォイニッチ手稿のどこにあるか、という別の問いには答えていない。

## 何を確かめたか

[Derek Vogt本人の2016年追記](https://stephenbax.net/?p=1550)は、手稿の「日」が ges に近いとする予測を、ロマ語を考える理由として説明する。本稿で原文確認できたのはその文章まで。続く画像の直リンクと、別実装が参照する本人のPart 1の映像・字幕は取得できなかった。したがって、**Vogt自身がどの全用例を割り当てたか・どんな音変化規則を使ったかは保留**し、第三者のEnochianの公開データにある EVA の otol 対応だけを検査した。語義がレポートにあったことも設定の所在も事前に一部見ていたため、新しい予測の事前登録や、未知の問題の発見実験ではない。

## レポート上で起きていたこと

[歴史コミットの設定](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/samples/hypotheses.json)に、入力 otol、仮説見出し ægæS、意味欄 day, dawn: Romani 'ges' の組がある。[処理](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/source/Enochian/Flow/Steps/DTWMatcher.cs#L155-L214)は入力文字列が一致すると設定の訳を仮説として出し、辞書の音の近さを計算する別の処理に渡す。[表示](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/source/Enochian/Flow/Steps/MatchReport.cs#L246-L272)ではこの項目を option-hypo で明示的に区別している。第一表示であることは辞書の第一候補であることを意味しない。2018年4月のレポートに先行する公開コミットと、その後の固定コミットの設定は同一バイト。稼働環境の厳密なハッシュは不明だが、公開された各HTML自体のタグと内容を別途検算した。

| 公開レポート | 表に含まれる入力区画 | otol の仮説表示 | 通常のRomLex候補に完全一致 ges |
|---|---:|---:|---|
| [f70v1](https://chalcolith.github.io/enochian/voynich_f70v1.html) | 26 | 1（1ラベル） | 0（全区画） |
| [f71r](https://chalcolith.github.io/enochian/voynich_f71r.html) | 91 | 4（外周の3項目と1ラベル） | 0（全区画） |
| [f32r: 表示の陽性対照](https://chalcolith.github.io/enochian/voynich_f32r.html) | 77 | 1 | 1（別入力 ytsho） |

区画数は手稿全体や葉の全語数でなく、そのHTMLに含まれ、元入力と照合できる区画数。対象2葉に出た otol 5件には各12件の通常候補があり、単独の「day」「dawn」相当の定義も0だった。通常候補を表に載せる上限・候補の範囲があるため、全辞書を引き直して「候補にし得ない」としたわけではない。陽性対照の f32r には通常候補の ges と英語 day が出るが、Locus f32rP4H の3項目目の **ytsho** に対する12番目の候補。これも異なる字の真正な訳を立証しない。

同じ資料の単純な1字ずつの規則（o → æ̃、t → g、l → S）から otol を機械的に出すと、表の別欄にも載る æ̃gæ̃S になる。仮説の見出し ægæS や現代辞書 ges と同じ文字列ではなく、音韻体系全体・異綴統合・文脈規則を実装した検査でもない。

## 原画と、時代の分かる対照

- [Yale MS 408・f70v1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006201)・現行番号 .11：星に接する斜めのラベル。IT は otol.ypsharal、ZL は otal.ypsharal、RFの拡張EVAは ot@221;l.ypsharal。問題は第三字の読み。定義を示す数字や翻訳は図の局所に見えない。
- [Yale MS 408・f71r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006202)・現行番号 .13：星の右のラベル。IT は otol.chdy、ZLとRFは otolchdy。問題は **otol を独立語と数えるか**。原画で字列は位置同定できたが、切れ方の正否や語義は決められない。
- [Manchesterの現代話者サンプラー・YU004](https://www.kratylos.org/~raphael/romani/interactive/sampler/yu004.html)の「day」の音声リンクの横に ges が実際にある。別の[RomLexの固定スナップショット](https://github.com/chalcolith/enochian/blob/0719595e39e5c8d1f68133fccdb8e372b77ac634/resources/lexicons/romlex/romlex.json)でも38,268行中に見出しが完全一致する1記録（Banatiski Gurbet Romani、day）。これは同地域系の現代方言の記録であり、15世紀の同じ綴りや「dawn」までは示さない。語源を断定する必要もない。
- Bordeの1542年成立の文章を収める[1870年校訂本の218頁](https://archive.org/details/fyrstbokeofintro00boor/page/218/mode/1up)の印刷画像は、英語 Good morow! に Lach ittur ydyues! を対置する。[Adiegoの原資料研究](https://www.academia.edu/46972157/Adiego_2020_Historical_Sources_of_the_Romani_Language)の校訂では後者は「よい日を」に相当し、dives が「日」。こちらも原音の独立測定ではなく史料表記の分析であり、別地域・後代の1例で ges を排除しない。
- c.1515 の [Grafing語彙欄（BSBの該当Canvas）](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00077167/canvas/237)は十二宮を含む早い羅・ロマ語資料。該当行の dies は見えるが、その直後は本検査でロマ語の形として安全に読めず、公刊校訂の本文も未取得。**ここを歴史的な「日」の肯定例にも否定例にも数えていない。**

原画2箇所は別葉・別折丁でも同じ十二宮モチーフであり、既出レポートから選んだため新規の意味テストではない。どちらにもそのラベルが特定の日を指すと独立に確認できる直接の指示（明瞭な日番号／既知暦の対応／二言語の訳）を確認できなかった。**語義を検証できる観測点は0箇所。** 誤訳と判定したという意味ではない。次に判定可能なのは、同じ音対応・語境界の規則を先に明示し、既出2葉に合わせず、日付や対訳が図と別の資料から独立に固定される別葉で結果を確認できるとき。

## 再現

- PLAN.md / PLAN-TIME: 取得済みの事前知識を含めた検査境界。IMAGE-NOTES.md: 画像の照合矩形と限界。
- sources.tsv の required=yes を取得し、そのファイル名で別ディレクトリに置く。変化した公開ページは同じ資料とみなさずSHAを比較する。required=no は原画・刊本の目視資料を再チェックするときだけ使う。資料画像・辞書そのものはパッケージに同梱していない。
- Python 3.12、lxml 6.1.1 の環境で python check.py /path/to/inputs を実行し、results.json と照合する。該当欄／分類の照合には公開コードを読み取るだけで、実行やライブラリの導入、辞書ランカーの再起動はしない。
- パッケージの改変検査は sha256sum -c SHA256SUMS。画像の観察は自動検証の対象外であり、原画と座標で追試できる。元資料の変更なし。
