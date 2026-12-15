# p/fの直後にeが稀なことは、ke/teの略記を示すか

**稀であることは4転写で確認。ゼロと断定できず、稀であることだけでは略記の向きも決まりません。** 基線近くの低い弧を高字自身の払いから区別できる原画候補はあります。一方、略記案をそのまま別折丁へ適用すると、展開後の語が見つかる率も、続く字の予測も、末尾に e を足さない対照を下回りました。書記上の選択的な略記まで否定せず、語義は0件です。

## 元の説と今回の試験

[Currier 1976・観察2](https://www.voynich.nu/extra/curr_main.html) は小さいC形（現行EVAの e）が p/f のすぐ後には現れないと述べた。[Stafford 2022・方法と第5習慣](https://ceur-ws.org/Vol-3313/paper13.pdf#page=2) は p の次が e に見える少数例を、おもに巻いた払いとの見分けの問題とした。[Davis 2022・§5.1](https://ceur-ws.org/Vol-3313/keynote2.pdf#page=7) は p→ke・f→te とし、p/f と ke/te の後ろが似ると解釈した。一方 [Averyanov #295](https://voynich.site/publications?lang=en) は別の生成方式に p/f の後の e を ch で書く規則を追加した。これらは同じ仕組みではない。今回の4版は現在公開の版であり、著者ごとの当初のデータセットを同一と仮定しない。

本文P0の曖昧でない字群で、高字の後ろに別記号が続く全箇所を分母とした。ch/sh と横橋つきの cph 等は組を1単位にし、裸の p/f と区別。図をまたいだり、明瞭な空白を消したりして pe を作らない。

| 転写 | 裸のpまたはf→e | 裸のkまたはt→e | 横橋つきcphまたはcfh→e |
|---|---:|---:|---:|
| ZL3b | 2 / 1,357 | 4,434 / 12,276 | 76 / 228 |
| IT2a | 9 / 1,595 | 4,856 / 13,813 | 72 / 267 |
| RF1b-er | 7 / 1,557 | 4,856 / 13,569 | 84 / 298 |
| VT0e | 9 / 1,598 | 4,861 / 13,829 | 72 / 267 |

ZLのP0本文では数字が p→e 2、f→e 0。ITは p→e 5、f→e 4。IT/VTの同じ字群が数多く重なるので、転写を足して写本の件数にしない。先頭異読も許すとZL全体で6件、厳格な全種類では3件。許す空白・異読次第で数字は変わる。[COUNTS.tsv](COUNTS.tsv) は全文と段落位置・手・折丁も別表。裸の pd／fdを一律に禁じる形の主張にも、本文P0では ZL 26／2、IT 30／4の転写上の候補がある。著者の特定例 qopdy 1群があることと、pd が広く禁則かどうかは別。けれども、これらを写真で全件再読した訳ではない。高字・e・高字という裸の3記号は ZL/RF 0、IT/VT では f102r2.9の1候補で、写真確認はしていない。

## 原画で見えたこと

事前選定の10件と6対照を、場所・転写・役割を伏せた2人に個別に提示。[票と位置](READERS.tsv)・[切り出し座標](IMAGE-KEY.json)。例えば [f26r.7](https://collections.library.yale.edu/iiif/2/1006124/1629,879,319,139/full/0/default.jpg) では、背高画の横の払いとは別に低い弧2つ。[f50r.1](https://collections.library.yale.edu/iiif/2/1006172/1102,358,301,165/full/0/default.jpg) は、転写で高字を p とする直後に3つ。[f46r.9](https://collections.library.yale.edu/iiif/2/1006164/510,836,214,125/full/0/default.jpg) も3つが追えるとの一致。[f103r.2](https://collections.library.yale.edu/iiif/2/1006254/1118,241,192,121/full/0/default.jpg) は少なくとも1弧で、直後の複合低画の分け方には留保。全候補のうち、両者が留保記号なしで独立した低弧を認めたのは6/10。

ただし、[f48v.7](https://collections.library.yale.edu/iiif/2/1006169/1520,994,258,129/full/0/default.jpg) は弧が3つ見えても高字と低弧の間が広めで、ZLはそこで分かちに留保する。11番は一方が独立弧、他方は横橋。p/fの後が通常 ch/sh とされる対照でも、16枚中の07・12で一人は開いた弧を数え、他方は橋または留保とした。普通のke/te対照3点は両者一致。従って「少数の例はすべて高字自身の払いの誤読」という説明だけでは保留が残るが、**この読影で新しい pe/fe を6件解読したことにはならない**。弱い空き・chとの違い・時点不明の筆の連続は別問題。15世紀後半の比較資料にも、字として別の e と、p に画を加えた略記が同じ行に共存した。典拠の年代も照合し [HISTORY.md](HISTORY.md) に記録。

## 固定した展開を別折丁へ移す

裸の p/fを1箇所だけ持つ明瞭なP0字群を使い、展開後の字群全体が**他の折丁の未編集本文**に出るかを見た。比較の辞書には対象折丁を含めない。ITの例を示す。[他の版と全折丁の数](EXPANSIONS.tsv)も保存。

| ITで保留した折丁 | 対象字群 | p→ke・f→te | p→te・f→ke | p→k・f→t | p→t・f→k |
|---|---:|---:|---:|---:|---:|
| 第13折 (f75–84) | 208 | 90 | 66 | 152 | 150 |
| 第20折 (f103–116) | 587 | 121 | 73 | 334 | 339 |

これとは別に、他の折丁の ke と te の後ろ、または k と t の後ろから、対象の p/f に続く字を予測した。直前の記号・段落位置・A/Bを揃え、例が少ない場合は折丁外の全体頻度を混ぜる。第20折のITで e/dを除く（著者の例外を許した）比較でも、Davisの組は **3.83 bit/字位置**、eを入れず直接対応させる対照は **2.41**、eを入れず逆に対応させる対照は **2.22**（低いほど予測しやすい、574件）。同じ同年代語を読めた件数ではなく、EVA表記の転移と次の形の比較。文字幅・語長・書記が特定の段落では略さないなどの事情が残る。短い形は辞書と偶然一致しやすい点もあるので、**eを足さない方式を鍵として選んだわけではない**。

## 著者が示した具体位置

- [f1r.1 #1](https://collections.library.yale.edu/iiif/2/1006076/521,345,294,264/full/0/default.jpg) の fachys と [f116r.1 #1](https://collections.library.yale.edu/iiif/2/1006276/216,182,192,140/full/0/default.jpg) の kchdpy は4転写で一致。提案の teachys／kchdkey に機械的に展開できる。文意や外部の同名語は示さない。前者の大字は写真でかなり薄い。
- [f75v.1 #5](https://collections.library.yale.edu/iiif/2/1006209/1371,353,183,144/full/0/default.jpg) の明瞭な高字直後に8状の画がある qopdy は4転写で同位置。この完全な綴りと、全pdの少なさを混同しない。
- [f71v.10](https://collections.library.yale.edu/iiif/2/1006203/728,1775,134,156/full/0/default.jpg) の札 opalar は4転写が一致。相手は [f72r2.5](https://collections.library.yale.edu/iiif/2/1006203/5678,455,190,136/full/0/default.jpg) の札で、ZL/RFの okealar なら展開どおり、IT/VTの okeolar なら中の低い字が異なる。同じYaleの見開き画像に載るが折込の別のパネルで、写真の弱い小輪だけで異読は解消しない。元のCamilleriの修論p.112とDavisの編集済み補足版は直接入手できず、別の題名の学士論文や空の応答を原典に代えない。同じ対象を指す札とまでは判定していない。

## 再現

事前の [PLAN.md](PLAN.md) と、メタデータの修正 [METHODOLOGY-CORRECTIONS.md](METHODOLOGY-CORRECTIONS.md) を参照。`python3 -B count.py ZL3b-n.txt IT2a-n.txt RF1b-er.txt VT0e-n.txt /tmp/pf-replay` をこのフォルダーで実行すると、公開版4ファイルを読み、指定したJSONと例外表を出力する。入力は [INPUTS.tsv](INPUTS.tsv) の一致を確認、通信なし。`python3 -B export.py /tmp/pf-replay.json /tmp/existing-dir` で全文を保存せず集計を再生できる。Python 3.12.16。写本・写真・第三者のコードは再配布していない。写真の座標出典は [Simone Systems Researchの公開Explorer](https://simoneresearch.com/research/voynich/explorer/data/)（Ryan Allenの字形位置を含む）、原画はYale。機械座標は撮影位置決めの補助で、独立票には数えていない。
