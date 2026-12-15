# 提案された「太陽」は、太陽のそばでも読めるか

**辞書にこの意味はある。しかし原本で、同じ読みによって別の場所の太陽を指せた例はなかった。** 一つの語義を選ぶための検査で、太陽を必ず同じ名で表記しているという前提は置けない。

## どの語を検査したか

[原本 f115r.36 第3語](https://collections.library.yale.edu/iiif/2/1006274/374,2408,535,202/full/0/default.jpg)の転写は `qoek`。前段の [図形と両稿の突合](../round12-hindi-second/README.md)で、同じ字形列に対して [Aboulfotouh 2024 p.35](https://zenodo.org/records/11180632/files/H-Aboulfotouh-Decoding-MS-408-11-5-2024%5B1%5D.pdf#page=35)が「私は咳をしている」、[2026 p.24 f.115r₂](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=24)が bhām「太陽」としたことを確認した。

1. 主検査：確実な語境界の間にある **1語全体** が `qoek` に一致するか。EVAは代用記号で読みでも訳でもない。
2. 補助検査：別の綴りでも同じ番号列 **2,5,1,13** に変換できるか。以前固定したEVA→番号列と[改稿の図4](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=9)の置換を全該当記号に適用。著者の「一部の語だけを変換」は選別規則が確定しないため、この実装は全解法ではない。
3. 同じ候補図像を先に調べた[別試験の判定位置](../round8-solar-object/ROLES.md)を借用し、主検査・補助検査とも固定。文字列を探してから絵の範囲を変えない。今回だけの未見葉ではない。母音補充、略字展開、語の一部、近くの本文への拡大なし。

## 実測

| 原本と位置 | 確実な語数 ZL / IT | そのうち番号列が計算可能 ZL / IT | 語一致 / 番号一致（各版） |
|---|---:|---:|---|
| [f68r1 上の光条の内側](https://collections.library.yale.edu/iiif/2/1006196/1010,550,470,480/full/0/default.jpg)、図内の短い3行 | 3 / 3 | 3 / 3 | 0 / 0 |
| [f68r2 下の光条円の専用環](https://collections.library.yale.edu/iiif/2/1006196/3240,2275,505,535/full/0/default.jpg) | 9 / 11 | 9 / 11 | 0 / 0 |
| 同じ面の三日月の環 | 6 / 7 | 5 / 7 | 0 / 0 |
| 同じ面の24の星札 | 23 / 25 | 23 / 25 | 0 / 0 |
| 原点 f115r.36 第3語 | 1 / 1 | 1 / 1 | 1 / 1 |

- ZLとITは**同じ原物の2転写**。2つの太陽候補も同じ1枚の折葉。太陽の環でZLの不確かな2欄は数えていない。環には別種の文字が混じる可能性もある。別折丁の[九ロゼット図の左上](https://collections.library.yale.edu/iiif/2/1006231/835,335,535,475/full/0/default.jpg)は、円内か付随する専用環に文字列を確認できず、失敗でなく**検査の機会なし**。
- 全巻の確実な単語欄 32,548 / 37,757（うち番号列計算可能 32,359 / 37,253）を集計しても、当該の綴りおよび番号列はどちらも**同じ f115r.36 の1件だけ**。ラベル属性Lだけでは992 / 1,023（計算可能978 / 1,000）中0。語の一部なら f6v.2 `qoekchar` など、境界の疑わしい例なら f105v.21 のZL `qoek,eeykeody` がある。「この字の並び自体が他にない」という意味ではない。
- 読める写本での対照は[Walters W.73 f3r](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000007_sap.jpg)の区切られた6円盤に各1回、[f5rの異種2図](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000011_sap.jpg)と[f5v左軸](https://www.thedigitalwalters.org/Data/WaltersManuscripts/W73/data/W.73/sap/W73_000012_sap.jpg)にも SOL がある。明示的に同じ物体名を書く伝統なら別図にも移る実例で、異なる時代・構成のこの1冊でMS408の記載確率を推定できない。候補が原点以外に出ないので推計上の有意差も主張しない。

## 辞書が裏付ける範囲

[改稿 p.8](https://zenodo.org/records/18404417/files/H-Aboulfotouh_Geometric%20Substitution%20Cipher_MS-408_2026%5BV2%5D.pdf#page=8)で言及する Platts (1884) の[シカゴ大学版、p.179 見出し bhām](https://dsal.uchicago.edu/cgi-bin/app/platts_query.py?qs=bh%C4%81m&searchhws=yes&matchtype=exact)に **भाम** がある。光や輝き、太陽に加え、別の語根では怒りや姉妹の夫の意味も載る。ローマ字とデーヴァナーガリーは改稿と一致するが、電子辞書のペルシア・アラビア文字は `بهام`、著者PDFは `بھام`（第2文字の符号位置は別）。文字列の完全一致とはしない。Plattsがその語を特定の原稿から採録したとも、著者がその1行だけに依拠したとも仮定しない。

別の辞書 [Apte 1890 p.813 左列](https://www.sanskrit-lexicon.uni-koeln.de/scans/AP90Scan/AP90Scanpdf/pg_0813.pdf)にも भामः が複数の意味で記載される。これはサンスクリット語形で、提案された中世ヒンディー語が同じ時代の写本で実証されたわけではない。[電子版](https://github.com/sanskrit-lexicon/csl-orig/blob/6fc1ae9665faeac7297a693c717f944a2e98217d/v02/ap90/ap90.txt#L189285-L189293)の項目22105と当該影印を照合。原語に実在する意味でも、MS408のこの一語がその語義を表すかは別に確かめる必要がある。

## 再現

同階層の round8-solar-object、round11-abjad-transfer、round12-hindi-bridge、round12-hindi-second の凍結ファイルを参照。Python 3.12、PyMuPDF 1.26.6。外部作業用ディレクトリに [ZL3b-n.txt](https://www.voynich.nu/data/ZL3b-n.txt) と [IT2a-n.txt](https://www.voynich.nu/data/IT2a-n.txt) のUTF-8原ファイルを置く。対象2版のハッシュは native.py の FILES で照合。空白とピリオドのみで区切り、図境界を分離、確実な小文字だけの欄を集計。コンマ、代替候補、欠損、波括弧などを含む欄は丸ごと除外する。

```sh
sha256sum -c SHA256SUMS
python -B test_solar.py "$DATA" | cmp - results.json
```

本検査は著者が例示した後の追試。PLAN.md を先にローカル固定。Platts HTML 取得時 SHA256 `9603de00db86a92762ccd5436d85eff5fdd72ffd6ae68b8423b9f7cb069c7ac8`（動的ページのため要再確認）、Apte p.813 `7097a88234513997db8542a458a1c2016a2a010ab51ce11902189ebae3014cfc`、Apte電子版 `b051d08c08cb4f0c5ff0216347d780508704592e3496e98aebc8dac537036929`。画像は公開原典を参照し、別冊の本文や影印の転載はしていない。
