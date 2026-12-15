# Parker 50.5｜公開語彙を最大限つないでも一致は17%未満。黄経表による星名の裏付けもない

**できた判定は「この公開表で、どこまでの綴りを生成できるか」**。解読率や読めた意味の割合ではない。別に、個別の語を星名とする公刊例を、15世紀に筆写された実際の黄経表の宮に照らした。現存する宮の7件で該当は0件だが、そもそも通常の単独札としての出現が少なすぎる。星名を9!通り入れ替えても主得点は全て0。**後者からは真偽を識別できない**。

## 公開鍵の検算

- [リリース固定版](https://github.com/stankydank634/TheParkerKey-VoynichSolved/blob/c293289f47085049b82f84f5aa3ac395b93e8a2e/The%20Parker%20Key%20v50.5#L1-L10) は230、99.99%と記載。[同じコミットのREADME](https://github.com/stankydank634/TheParkerKey-VoynichSolved/blob/c293289f47085049b82f84f5aa3ac395b93e8a2e/README.md#L2) は98%。[別名ファイル](https://github.com/stankydank634/TheParkerKey-VoynichSolved/blob/c293289f47085049b82f84f5aa3ac395b93e8a2e/The%20parker%20key%3F#L32-L42) は IVTT 2024、99.99%、厳格99.82%と記載。実行結果の対応位置や処理済み入力のハッシュを伴わない。著者が指す版・分母の断定ではなく、公開4転写での再計算。
- 実際のRelease JSONの `morphemes` は **EVA 118＋接尾3**。別ファイルはコメント行があり厳密なJSONではないが、完全な1行の辞書要素を読み合わせると105＋3。105は全て118に含まれ、付加による増分なし。個別EVA項目を全て語幹に使えるものとして扱い、`al,ar,edy` を順不問、0～12回接尾。さらに用法を無視しどの登録素片でも語頭・語中・語末に無制限に許す上限を各綴りの先頭から全探索した。登録外の縮約、表にない零表記・境界移動等は勝手に足さない。
- 分母は各版の英小文字だけの完全語。IVTFF第一案、注釈を除き、弱い切れは連結、図の切れは分割。未詳・拡張符号などを含む語を分母から外し、f89v2.26 の裏写りも除いた。4版は同一写本で、独立4回の追試ではない。

転写|完全語|単独登録語|接尾も許可|自由連結の上限
:--|--:|--:|--:|--:
ZL3b-n|35,967|4,802|4,878 (13.56%)|5,672 (15.77%)
IT2a-n|37,759|5,382|5,447 (14.43%)|6,348 (16.81%)
RF1b-e|33,809|4,563|4,631 (13.70%)|5,507 (16.29%)
VT0e-n|37,885|5,387|5,452 (14.39%)|6,355 (16.77%)

ZL の `shedy` 380、`chol` 334、`chey` 294 と IT の `or` 363等は、寛容な規則でもそもそも最初の1素片がない。別のAIがリリースファイルのみから要素数とこの4例を独自計算して確認。事後補足：別ファイルの「>1000」欄の6複合語（54–59行）を個別にも検算。ZL の独立語として順に5,0,3,4,3,6件（計21）、ITで計20、RFで15、VTで20件。各語の内部出現数を含んでも個別10に届かない。公開登録項目のままでの一致数であって、他の未公開表・違う単位の頻度を否定するものではない。

## 固有名による条件付き検査

歴史的な同時代例は [ヴァティカン所蔵 Pal.lat.1368 pt.1](https://digi.vatlib.it/view/MSS_Pal.lat.1368.pt.1)。[写本書誌](https://ptolemaeus.badw.de/ms/582)は f.45ra に1426年、同筆の ff.34–68 もおそらく同年・ヴォルムス近辺とする。**計算の基準年1400はその筆写年とは異なる**。[書誌p.3](https://www.thesaxlproject.com/assets/Uploads/MSS-Descriptions-Tabulae-stellarum-Pal-lat-1368-16-Jan-2025.pdf#page=3) と [f58vb末尾の赤い3行](https://digi.vatlib.it/iiifimage/MSS_Pal.lat.1368.pt.1/Pal.lat.1368.pt.1_0103_fa_0058v.jp2/full/full/0/default.jpg) の年を照合。直前の1420年用座標表とは別。割当ては星座でなく ff.57vb–58vb 各行の黄経の宮。例えば [f57vb下段](https://digi.vatlib.it/iiifimage/MSS_Pal.lat.1368.pt.1/Pal.lat.1368.pt.1_0101_fa_0057v.jp2/full/full/0/default.jpg) は **双子** の見出し下に Aldebarā と、別の所属欄に牡牛を示す略記を並べる。[f58r](https://digi.vatlib.it/iiifimage/MSS_Pal.lat.1368.pt.1/Pal.lat.1368.pt.1_0102_fa_0058r.jp2/full/full/0/default.jpg) でも天秤の見出し下に Spica azimech と乙女の所属表記が同居する。文脈を外した星座名読みへの切替えはしない。
- 星の別名は [Oxford HSM 35146, ca.1500](https://www.mhs.ox.ac.uk/astrolabe/catalogue/reteReport/Astrolabe_ID=246.html) の刻字と同定、[Linden 1596, Epact 92429](https://www.mhs.ox.ac.uk/epact/catalogue.php?ENumber=92429&Level=Detail) の二言語表、[Avelar の MS 1711 研究 PDF p.179](https://talk.vonabisw.de/HelenaAvelar/Dissertation.pdf#page=179)で照合。後代器の座標、アストロラーベの南中などをこの表の黄経に置き換えていない。
- 公開表は黄道図・ロゼットでの星名優先を記載するだけで、この1400年の表やLz単独札・黄経対応を指定していない。以下は仮にこうした黄経表の役割を写本の札が持つなら、という別の仮説。9語と方法は PLAN.md、原表を読んだ上での位置は POSITIONS.json に先に固定。位置の既知性と写真照合は OBSERVATIONS.md。
- [公開星名](https://github.com/stankydank634/TheParkerKey-VoynichSolved/blob/c293289f47085049b82f84f5aa3ac395b93e8a2e/The%20Parker%20Key%20v50.5#L29-L38) のうち、黄経が山羊の Altair=otar / Vega=yteey は現存パネルなし。12面10宮は [既定配置](../round4-zodiac-layers/geometry.json)。Lz単独札がZL・ITの同面同番号で同一語、かつその宮に限ることを要求。共有299箇所のうち両版完全一致185、1語一致175。9語のうち実際に一致したのは3種類6札。

宮|写本の実名の対応（現代名）|Parkerの綴り|ZL・ITの同じ単独札がある面
:--|:--|:--|:--
双子|Aldebaran、Capella|otaral、chedal|魚 f70v2.23、なし
蟹|Sirius、Canopus|sheor、okal|なし、双子 f72r2.9/.11・射手 f73v.27
獅子|Regulus|otal|双子 f72r2.23・蠍 f73r.28
天秤|Spica、Arcturus|otolal、oteey|双方なし

どの候補も所期の宮で見つからず、判読・異名にやや留保のある Arcturus と Canopus を外しても0/5。ZL・IT・RF・VTの各単独版でも所期の単独札0/7。**唯一1宮に絞れる `otaral` の宮がそもそも7候補の目標に無い**ため、星名の全置換362,880通りが全て同じ主得点0（同点込み1）。ランダムな並びより悪いとさえ言えない。環状の連続本文では例えば `oteey` が天秤f72v1.33に出るがZLで他の宮も含め19回、短い独立札に戻したり星名と決めたりはしない。

## 追試
Python 3.11以降、標準ライブラリ。公開の他者プログラムの実行なし。外部データは非同梱。sources.json の固定SHA・URLに従い同名で別ディレクトリに準備して、このディレクトリで `VOY_MARG_DATA=/path/to/data python check.py --check`。空の既存ディレクトリに直接取得する場合は `--get` を追加（curl、公開写真・論文を含む、版差でハッシュが違う場合停止）。入力のうち写真・別名史料は目視による位置・綴り確認用で、プログラムでは固定ハッシュのみ照合。点数・主指標・付加検算を result.json に照合できる。図と数の目視・判断自体は再読が要る。`sha256sum -c SHA256SUMS` はこのフォルダの整合性だけを検証。

