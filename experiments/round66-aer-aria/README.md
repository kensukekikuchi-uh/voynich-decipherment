# R66｜「aiir ar」の隣り合う二語に意味の違いは出るか

**綴りの対立は残る。二つの意味は確定しない。** 公刊鍵にできることを、(a) どこに何があるか、(b) どの綴りにできるか、(c) 同時代の用例からどの語義に限定できるか、に分けた。第1段階はかなり再現、第2段階は制限もあるが多対多、第3段階を結ぶ証拠はない。

## 1. 原文と紙面

[Hamidullin 2024, v2.14](https://www.academia.edu/118585077/Note_on_the_Voynich_Manuscript_2_14) §4末例、f115r末尾から2段落目の第7–10欄は `qokar aiir ar @peedain` → `acūtāre āēr aria pigrellō`。§5は ar に āēr, aria, ariēs を候補とし、āēr にはむしろ aiir がよいとする。「音楽」「空気」をこの aria の著者確定訳としない。ここで問うのは、隣り合う短い異形を同じ規則で異なる語に絞り込めるか。

[Yale f115r実物](https://collections.library.yale.edu/iiif/2/1006274/full/full/0/default.jpg) で4群が見える（仮読は OBSERVATIONS）。oとchに戻した基準列は IT、VT、RF通常・縮約、Stolfi-H の5転写で強い境界4群。ZLだけは `qokar,aiir.ar.opchdain`、前の弱い空きを語間とする必要がある。Stolfi-HではP.39、他は.40。RFの2版などは同系であり、多数決の6票ではない。さらに最終群頭の丸は小さいが基線上で高字直前に接近する。著者が @ と扱う「基線下／語から離れた o」だとの独立した肯定所見はない。oを消してから作るラテン語は条件付きのまま。

各版P系全行（3,869–4,130、版別の範囲と組版は異なる）で同一行・無補完・図で遮断し探索。順序 `aiir.ar` はこれ以外0。逆 `ar.aiir` は [f39r.10](https://collections.library.yale.edu/iiif/2/1006150/full/full/0/default.jpg) に6転写共通、[f105v.33](https://collections.library.yale.edu/iiif/2/1006259/full/full/0/default.jpg) にIT・VT・Hのみ、後者はZL・RF両版と局所再読では or 寄り。ZL の aiir と ar は「,」を残すと各14・230群、分けると22・326群。結果の nonempty_segments は未解決の異読を含む分節数で、標準化した語数ではない。逆転の再現は隣接の事実であって訳の再現ではない。

## 2. 原表から残る制約

- 表1・2、§3.3で「a/i の直後、tの直前を除く位置に母音列を挿入」「全子音を残す（hは別扱い）」を基準とする。ar は [A][R]。そのままなら語頭の a と r の間に e を足せず aer に届かない。語尾の母音ならあり得、aria、area、ara などを区別しない。ariēs は s も不足する。
- §5にある r/ry 互換の提案で y を語尾 -us, -is とすれば arius, aris となり aries ではない。y を語尾ではない [S] とする追加緩和で初めて aries も入る。元から f など [S] がある場合と区別。a と r の間に [#] を例外挿入すれば aer も入る。これらは主規則ではない。
- aiir は aii=[I], r=[R]。最初の母音挿入 a＋[I]の e＋r で長短を緩めれば aer が残る。同じく aera, aere, aeri が残るが、aerem の m と aeris の s には別の表示が要る。例えば aiirl は末を[M]にできるが本検査の6版P列に当該単独群0。語尾が常に無視できるとはしていない。
- 前後も照合。両版の [Whitaker](https://github.com/mk270/whitakers-words/tree/9f9151f09c7b663add142452f69c9eced3142ca9) 基本表で acutare は ADJ acutar- の単数男性呼格（旧表 DICT 699 × INFLECTS 537）のみで、不定詞の裏付けではない。pigrello は直結0。旧表 ADDONS 723/726/729 の ell は名詞入力のみ、piger（30517）は形容詞。著者流に形容詞へ拡張して pigr+ell+ō としても通常の形容詞 -ō は男性・中性の与／奪単、通常の aria（4722）は女性単数の主／呼／奪。aria と同じ名詞句で女性形に一致させるなら -a または -ae などを要す。これだけで別の構文や著者の自由な変化形を排除してはいない。
- 量と子音環境の細部を緩めた明示的な正規表現（audit.pyの primary、母音隙間 [aeio]*、hを除外、j→i）は同型の多さを見る探索用。一切の発音・例外・派生を網羅する厳密なデコーダでも全候補の数学的上限でもない。新旧の通常 N/ADJ/V、非空語幹と対応屈折の直結で aiir 62、ar 32、qokar 25、頭の丸を消せば @peedain 1、残す opchdain 0綴り。例えば aer と同時に era, erro、aria と同時に ara, area が候補。唯一の1は **petroleo**（旧30362）で著者の選択とは異なる。後続R67でその競合自身も同じ厳しさで試す。数字は可能な異綴り数、実在した同時代の語義数ではない。

## 3. 語義と屈折を外部で固定できる場合

[BSB 42行聖書II](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00004648/manifest)（1454/55）の活字に [主格 aer](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00628/full/full/0/default.jpg)（黙示9:2）、[対格 aera](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00524/full/full/0/default.jpg)（一コリ14:9）、[対格 aerē](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00521/full/full/0/default.jpg)（一コリ9:26、末e上線で aerem）がある。上線による省記と無印の r 終りは別。対格2形は辞書の同じ aer にも別々に立つ（2010×359/360）。[ダニエル8:3](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00278/full/full/0/default.jpg) の雄羊 aries では語末 s がある。

[Calepino十言語辞書1594](https://doi.org/10.3931/e-rara-6737) の p.53 では aria は aer の **イタリア語訳**。p.137 のラテン見出しには土地・樹木が別々に並ぶ。WWの別義（空き地）は area の類。時代・言語・欄の違いをまたいで意味を固定しない。これらは実際の語形と役割の比較であり、写本の翻訳元を見付けたとの主張ではない。

R65で固定したUD Latin 10ファイル、整数ID903,662単位（句読点も整数なら含む）。aer 42、aera 5（4 aer／1 aes）、aere 27（20 aer／7 aes）、aerem 14、area 15、aria 0、aries 4、acutare・pigrello 0。aer aria と逆順とも同一文内直続0。aera 等が複数の名詞に振られる具体例である。PROIELの当該聖書句は写真と同じ本文の別表現で独立2例とは数えていない。欠如はこの10ファイルに限り、ラテン語全体の非存在ではない。

## 再検査

PLAN.md は事前条件、OBSERVATIONS.md は後の局所票。sources.jsonのsha256付き項目をキー名で inputs/ に用意し（代わりに VOY_MARG_DATA）、Python 3.12 標準ライブラリで `python audit.py | cmp - results.json`、`sha256sum -c SHA256SUMS`。スクリプトは版・表・写真ハッシュ、IIIF頁、対応数と代替規則を照合する。写真の字面・原著の読解・訳は目視・解釈による別の工程で、数値再計算はそれらを証明しない。原写真・配布辞書・公刊本文の複製は含めていない。

