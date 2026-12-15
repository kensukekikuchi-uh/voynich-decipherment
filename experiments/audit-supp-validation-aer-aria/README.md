# R66 独立点検｜並びの再現と、訳を一つに決めることは別

**判定：中心の結論に重大な漏れなし。本文の転写分母・モードに2点訂正。** 同じ順の `aiir ar` は f115r、逆順は f39r に置ける。これは隣接の観測であって、前者を「空気」、後者を「aria」と一意に読む証拠ではない。Hamidullin の辞書にしても、歴史的なラテン語やイタリア語にしても、別の根拠が必要。元173件・差し戻し35件とは別枠の追加監査。元資料、既出の R66 パッケージ、Git は変更しない。

## 実物と分節、数値の訂正

凍結済み R66 の全ファイルとソースJSONのSHA付き全入力を検証し、R66のコードで results.json とバイト一致。別実装では、強い空きを取る5版、弱い空きで分かつ ZL 1版という結論を保つ。f115r.40 は段落開始（他の段落を下に1つ残す）。[原画](https://collections.library.yale.edu/iiif/2/1006274/full/full/0/default.jpg)指定矩形では第1群と第2群の空きが狭く、後二つの間はそれより明瞭。最後の小さい丸の底は続く背高字の脚とおおむね同じ基線、その高字とは近い。丸を低く離した `@` と肯定する所見は独立には得られない。2つの比較箇所の原画では、f39r.10前群は右に足のある `a` 寄り、f105v.33同役は閉じた丸で `o` 寄り。閉じ方の判断に留保し、刊行版は上書きしない。本点検の目視は結果を知らされた後。私が既に担当した旧来の史料切片の読影も別の盲票に数えない。

| 対象 | R66の見出し／記述 | 実測と意味 |
|---|---|---|
| ZL `aiir`／`ar` | 「コンマを残すと14／230」 | コンマを保持して強い境界だけなら **14／229**。コンマ削除・連結なら14／230、コンマ分割なら22／326。順の陽性は分割のときのf115r.40だけ。 |
| Stolfiの Takahashi H | 「P系全行」3,869 | 3,869は行番号末が数値だけの記録。末尾a/b等の37件（例 f15r.P.11a、f37v.P.19a/b）も別の記録として含めると **3,906**、強区切り分節32,852→33,103、ar 274→275。物理行への無根拠な合体はしない。対象二語の順逆の候補位置は同じ。 |

IT・VT・Hで f105v に逆順がもう1件（別版3つは前の字が `o`）という差を維持。複数の転写・縮約RFは同じ手稿であり、別の用例6点ではない。

## 公開規則と辞書で何が限定されるか

[Hamidullin 2.14](https://www.academia.edu/118585077/Note_on_the_Voynich_Manuscript_2_14) 2024-05-05、表1・2と§3.3：`a` は[A]、`aii` は[I]、`r` は[R]。a/iの直後・tの直前に挿入しない主条件では `ar` の a と r の間に e を補えず、`aer` とならない。rの後に母音を補えば `aria`・`area`・`ara` を区別しない。§5のr↔ryの暫定提案を取り込んでも、語尾yを通常の -is/-us と取れば `aries` には届かない。yを語尾でありながら非語尾型[S]に扱うのは別の緩和。`aiir` では [I] を e、語頭補間を a とする（量の厳密条件を適用しない）と `aer/aera/aere/aeri` が候補。語末の `-m` や `-s` はこの列から出ず、M/S相当を表示する追加写し、または明示的な省略規則が要る。版の一語 `aiirl` はこの探索範囲では0件。省略の可能性は、存在や適用の証拠とは区別。

別実装で WW 新旧2版について、R66と同じ**意図的に広い**母音・環境の近似および通常のN/ADJ/V語幹と屈折欄の直結を使用。可能な綴り数は `aiir=62, ar=32, qokar=25, @peedain=1, opchdain=0` で一致。これは独立した意味の数でも、著者の全方式の上限でもない。母音環境・長短・派生実装を固定した確定デコーダではない。丸を先に落とす場合の1綴りは `petroleo`。通常表の直結に `pigrello` はなく、2016版 ADDONS の -ell の入口はいずれも名詞、`piger` の入口は形容詞。著者は名詞・形容詞に対する派生の相互流用を認める場合があり、それを禁じる検査ではない。通常の女性単数 `aria` とラテン語形容詞として機械的に一致させるなら -ō では合わない、という条件つき所見に留める。

## 日付のある史料は、どこまで補うか

- [BSB 42行聖書II](https://www.digitale-sammlungen.de/de/details/bsb00004648)（1454/55）では [II 312v](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00628/full/full/0/default.jpg) に主格 `aer`、[II 260v](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00524/full/full/0/default.jpg) に対格 `aera`、[II 259r](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00521/full/full/0/default.jpg) に e に横線のある `aerē`（統語で `aerem`）、[II 137v](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00004648_00278/full/full/0/default.jpg) に s を含む `aries`。UD PROIELの同じ箇所を別の原典として集計しない。UD Latin 10ファイルでは903,662整数ID、`aer` 42・`aera` 5・`aere` 27・`aerem` 14、`aria` 0；`aera` は `aer` 4・`aes` 1、`aere` は20・7。対象の順逆対は同一文内で0、この10ファイルだけの結果。
- [Calepino 十言語辞書](https://doi.org/10.3931/e-rara-6737)は**1594年ジュネーヴ版**。[p.53](https://www.e-rara.ch/i3f/v20/11348242/full/full/0/default.jpg) の `aria` は `ITAL.` の欄の `aer` 対訳。[p.137](https://www.e-rara.ch/i3f/v20/11348326/full/full/0/default.jpg) の別見出しは、固有地名（地域と島）および樹木。一般的な区画の意味と同じではない。辞書の `AĒr` の横画と、聖書本文での鼻音の略記を混同しない。この版で確認できたのは後代の欄分けであって、MS408の成立時期における著者の語義は確定しない。
- **追加対照**：WW2版で `acutare` が動詞の正常直結として出ず、形容詞の男性単数呼格としてだけ出るのは事実。ただし「動詞が歴史的にない」とは言えない。[Szerémi『Epistola』の校訂刷](https://real-eod.mtak.hu/6013/1/szeremi_gyorgy.pdf#page=13) 印刷p.13 cap.8 §2 に不定詞 `acutare` があり、後に `facerent` が続く。1857年版p.24にも同じ語（同じ著作の別版）。[所蔵館の書誌説明](https://oszk.hu/en/node/5766) は執筆を1543年〜1548年初め頃とする。記述する過去の時代をこの語形の用例日としない。原写本 Fol. Lat. 4020 の写真は未確認。
- [Mombritius 約1477–78年の刊本、BSB](https://inkunabeln.digitale-sammlungen.de/Ausgabe_M-556.html) では、[Bonifacius本文の相当箇所](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00067878_00307/full/full/0/default.jpg) の実際の動詞は **accui**。後の [Du Cange, s.v. ACUTARE](https://mateo.uni-mannheim.de/camenaref/ducange/bd1/DuCange_glossarium_a-c.html) が同じ物語の異なる版から掲げる **acutarentur** とは一致しない。この刊本を `acutare` の15世紀の実例にはできない。比較は紙面の動詞1語に限った。

以上で増えたのは外部ラテン語に対する上限・書誌の確かさであり、MS408の訳の裏付けではない。

## 再現

```sh
sha256sum -c SHA256SUMS
python3 -B recheck.py /path/to/voy_marginal /path/to/round66-aer-aria > /tmp/r66-alt.json
cmp recheck.json /tmp/r66-alt.json
```

R66同梱の sources.json が示す全SHA付きデータが必要。追加史料・写真の位置とSHAは SUPPLEMENT-SOURCES.tsv。新旧辞書の変格・コンマ模式・候補綴り一覧は recheck.json。元論文・写真は再配布していない。
