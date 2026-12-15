# 再現用メモ

2026-12-15 UTC に確認。原表・画像・翻訳は転載せず、検査コード、比較結果、原資料の位置とハッシュのみ同梱。自分で取得できた版をそのまま使用し、ハッシュが違う場合はその版で同じ数値を再現できたとは扱わない。Python 3 標準ライブラリ。比較時に assert を有効にする（-O は付けない）。

## 入手先と版

- 本文2版：[ZL3b-n](https://www.voynich.nu/data/ZL3b-n.txt)、[IT2a-n](https://www.voynich.nu/data/IT2a-n.txt)、[転写の解説](https://www.voynich.nu/transcr.html)。いずれも既取得の公開版を使用。実行環境の自動取得では再取得時に HTTP 406 もあったため、手元の所蔵版照合が確実。predict.py の VMS に原バイトのハッシュ。IT と ZL は異版で、写本の別個体ではない。
- 原画：[Yale, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046)。[f16v 全画像](https://collections.library.yale.edu/iiif/2/1006105/full/full/0/default.jpg) 2840×3793、SHA-256 `0001f9fb64430a47afa2c9dfa94e8eba1b6423ab0d3c3b9ae2a7c43e406d3a5e`。[f21r 全画像](https://collections.library.yale.edu/iiif/2/1006114/full/full/0/default.jpg) 2649×3743、`0d28a9ed56ad63a46a0fa8be769600b635ea6cd703989016f1d07308cc067c88`。以下は元画像左上からのピクセル、左・上・右端を含まない右・下。IIIF のリンク自体は左・上・幅・高さ。
- [公開鍵・行表](https://voynichmanuscriptdecoded.com/key/index.html)：本表 main.csv（見出しは10/10/2026）、単純表 simple.csv、各葉区画表 full.csv。score.py の h にハッシュ。full.csv では E が字形、S が鍵適用後の名称列。列に書かれた文字名を抽出し、他の解説や意味選択規則を逆算していない。
- [f16v](https://voynichmanuscriptdecoded.com/folios/section1/16v/)、[f21r](https://voynichmanuscriptdecoded.com/folios/section1/21r/)。f21r の Gate 一覧を 21r.csv、年別元暦を E、時刻の横持ち判定表を P、候補一覧を windows と呼ぶ。interval.py の HS に全 CSV ハッシュ。1月1日起算、1400年2月29日あり。判定用横持ち表の行は先頭7行の後、暦表の行は先頭4行の後。日付、日の出入りの一致を検算。人が塗った色や線は CSV に含まれない。時刻は作者の提示どおりで、別ソフトで補正しない。
- [f16r ページ](https://voynichmanuscriptdecoded.com/folios/section1/16r/)は現在比較用の旧座標表を直接表示していない。旧公開先は urls.py の 16r-old-position.html（発見用のみ）。16v-doc2.html は当該葉に埋め込まれた Planetary Positions、21r-doc2.html は Planetary Reconciliation。HTML の可変部分は除き、物理チェックの physics.py が表とセルを正規化してハッシュを検査。各HTML の生バイトは順に `20ff5ccb6e4c099162edbdcb905f194cb2b6d2241a27edaab52c90e06ff4dcd7`、`418b463468eb93b739dd7decca426f8801affe0cd22c4bd882cc3cf7b5125c42`、`4c60851e0dbd86aaa258335e0520f6477a4f45ec0fa2129eb35bdcacfe16aa5e`。再アクセス時に生バイトが変化しても正規化した表のハッシュは3件とも一致。
- [著者の方法更新](https://voynichmanuscriptdecoded.com/updates/index.html)（2026年7月・8月）、[別葉での角度候補の扱い](https://voynichmanuscriptdecoded.com/research/f27r_Prospective_Harmonic_Transfer_Report.pdf)。f21r の本文で確認したのは90°、120°、180°。60°も加えた場合を別に表示。後発の別葉の規則で旧座標表を補わない。
- [JPL の近似軌道、表2a](https://ssd.jpl.nasa.gov/planets/approx_pos.html#table2)、[USNO の真太陽時と時角](https://aa.usno.navy.mil/faq/eqtime)、[高度・方位角](https://aa.usno.navy.mil/faq/alt_az)。真太陽時と民間時の差は不明なため、真太陽時基準と2時間幅の感度試験を分けた。水星の上限は地球月重心の近似値に余裕を取った幾何。JPL の簡易式を日単位の精密観測値には使っていない。

## 原画と予測の照合

- f16v.7 [470,1013,1665,1205) を指定し、仮説・転写・期待する字を明かさず、ほかの2つのAI作業者に字形を尋ねた。第1群の高字2個・第2群・第3群で左右両方に輪、第4群の高字だけ右に輪、第4群終端に9状の字を見たことは一致。最初の4つが両輪でも字種まで自動では決まらない。A は f/p と低い線の区切り、末群 r/s を留保。A は画像の機械処理経験はあるがこの行の記憶なし。B は第4群を暫定的に f と読み、低い線の連結を留保。B は当該行を初見と申告。実験者は予測を知るため二重盲検ではない。独立の人間専門家の一致率とは扱わない。
- f16v.1 [495,482,1740,677)、f16v.4 [510,778,1505,944) は不一致を知ってから再確認。表への修正なし。f21r.1 [1180,600,2120,852) も非盲検で4状＋丸形を確認。写真だけから時間や惑星を読んだのではない。
- f16v の確認で順方向の候補は第7行1件。延長で f17v.1 は2転写が異なり、f18r.1 は別区画に分かれた。f21r.1・.4 は時間帯方式。f21v.1 と f22r.4 はそれぞれ2件だが、閲覧した葉の表に同型の時刻・方角の組を確定できず、物理検査の確認成功にも失敗にも含めていない。逆順検索の結果も matches.json の flags に収録。葉・行・表の1始まりの行番号を保持。
- 当初の PLAN.md の記号照合と、解釈を伴う物理検査は別。INTERVAL-PLAN.md は先に原資料の代表例を見た後、総当たり前に固定した補助試験。その後の diagnostics.py の日別切り分けは事後診断。入力が足りない記号、薬草名、自然言語の助詞などを創作しない。

## ローカルで確認する

`python3 -B urls.py` は入力名と公開先のみ表示し、通信しない。原資料を閲覧できる人が自分の比較用ディレクトリに同名で用意する。生成先を変更する必要はなく、以下は読み取りだけ。再取得時の表変更や転写配布元への一時的な接続不可は解読結果の変更とは区別する。

```sh
# この資料のディレクトリで実行。SRC には urls.py が列挙するファイルを用意
SRC=/path/to/public-inputs
sha256sum -c SHA256SUMS
sha256sum -c LOCK
sha256sum -c INTERVAL-LOCK
python3 -B verify.py "$SRC"
```

転写と表が別ディレクトリなら `python3 -B verify.py "$TABLE_DIR" "$TRANSCRIPTION_DIR"`。既存ファイルには書き込まない。5つの JSON を再計算して同梱値と比較する。原表が手に入らなくても `python3 -B -c 'from physics import sky; print(sky())'` で幾何の数値は再計算できる。個別の試験を再実行する場合は predict.py に転写ディレクトリ、score.py / physics.py / interval.py / diagnostics.py に公開表のディレクトリを渡す。intervals.json の counts_by_year のキーは fqkpt に対する順番通りの置換。各年の数値は順に全工程の通過数、角度3種付き、角度4種付き。暦年をまたぐ開始日は推測しない。元の対応で各年の先頭・最終候補日の通過はなかった。
