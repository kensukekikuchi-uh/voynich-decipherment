# Vogtの「日」候補：公開デモの由来と、回収できた本人の説明
     
**独立点検の判定：第三者デモの表示由来は確認。原著が未取得だった点は一部更新。手稿の語義は未確認。** Enochianの公開表で `day, dawn` が出た5件は、辞書検索の成功ではなく、入力 `otol` に対する事前登録の説明。公開アーカイブに残るDerek VogtのPart 2の33:23で、本人が候補を挙げる理由を原スライドから確認できた。30の周辺像を1か月の日々とみなせるなら「日」または「夜明け」かもしれない、という条件付きの仮説で、個々の札と特定の日付を独立に固定する表ではない。

基準は `round51-vogt-ges-provenance`、凍結 `SHA256SUMS` = `7e2e0fa441892530cbde0ac1493abedddad5d530c3496763cdb352392645bc28`。原パックの `check.py` を入力の照合付きで再実行し `results.json` とバイト一致。以下のHTML照合は別の標準ライブラリパーサーで再計算した。過去173件とは別枠。原資料・Gitを変更していない。

## 本人の説明と、第三者がプログラムに入れた説明

- [Vogtの2016年4月追記](https://stephenbax.net/?p=1550)では「日」に相当する音とロマ語を予想の根拠に挙げる。旧点検で見られなかった添付画像そのもの（`164874.jpg`）は今回も403で、本表と同じ画像ファイルとは断定しない。
- [Internet Archiveの公開保存版](https://archive.org/details/voynich_202311)のPart 1・Part 2のMP4を取得し、配布元のSHA-1と一致した。**Part 2 00:33:23** の冒頭行に青い手稿字形と `agaš`／`eges`、比較先に `ges` が見える。黄道図の周辺の札でよく使う、という位置の主張と、30の図像が日を表すなら、とする語義の条件を分けている。表にはこの行で個々の葉・順番・日番号を指定していない。確認したのは原映像のスライドで、音声の全文再検査、削除されたYouTube版とのバイト同一性、原著者の別資料や実例の全件回収までは行っていない。第三者設定のグループ名は `Part1` だが、今回直接確認した所在はPart 2。設定の文字列を原著者自身の唯一の固定規則とは扱わない。
- [歴史版の設定](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/samples/hypotheses.json)にEVA `otol`、見出し `ægæS`、英語の意味が既にある。[ソース](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/source/Enochian/Flow/Steps/DTWMatcher.cs#L155-L215)では入力との完全一致で仮説を別タグで加え、その後に辞書距離を計算する。[HTML生成](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/source/Enochian/Flow/Steps/MatchReport.cs#L260-L272)が `option-hypo` を表示。全対象行でその分類と定義を実物のHTMLと照合した。稼働バイナリ自体は同定していない。
- 表中の字毎の表示 `o→æ̃, t→g, l→S` から再現する `æ̃gæ̃S` は、設定の見出しとも本人の映像の二綴りとも同一文字列ではない。また [encoding表](https://github.com/chalcolith/enochian/blob/6b6b49653df969a0420101ff544fee8738e9ff88/resources/encodings/vogt.json#L142-L160)では `o` の表示にチルダがある一方、照合用に記した2本の特徴ベクトルはともに `-Nasal`。ここから鼻母音の実測や距離計算上の同じ処理を推定しない。

| 公開HTML | 照合対象の入力区画 | `otol` の手動仮説 | 通常RomLexの見出し `ges` |
|---|---:|---:|---|
| [f70v1](https://chalcolith.github.io/enochian/voynich_f70v1.html) | 26 | 1、星札 | 0 |
| [f71r](https://chalcolith.github.io/enochian/voynich_f71r.html) | 91 | 4、外周行3語と星札1 | 0 |
| [f32r](https://chalcolith.github.io/enochian/voynich_f32r.html) | 77 | 1 | 1、別の入力 `ytsho` の第12表示 |

指定の各 `otol` には通常候補12件が載り、すべてRomLex由来。そのいずれも `ges`、単独の `day`／`dawn` ではない。これは表示件数の上限内の事実。辞書全体で候補に絶対なり得ないとは言えない。f32rの一致は通常表示が実在する対照で、`ytsho` の訳を独立に支持しない。区画数は各HTML内の処理対象で、原図の葉全体の語数ではない。

## 星札と周回文はどう違うか

原画を固定ハッシュから再読影。析出位置が既知のため、盲読の追加票にはしない。

- [Yale f70v1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006201) の斜めの札 (.11、原寸xyxy約685,1135,982,1508) は星のそばで、最初の短いまとまりと次の濃淡のある長いまとまりに明瞭な間隔がある。最初の第3字は閉輪か脚付きかを確定しなかった。ITは `otol.ypsharal`、ZLは `otal.ypsharal`、RFは `ot@221;l.ypsharal`。RFは拡張符号を保持し、第三の物理的証人とは数えない。
- [Yale f71r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006202) の星の右の札 (.13、1400幅の画像で545,545,704,645) では、`l` と次の低い連字の間に小さい空きが見えるが、他の字間に対して明瞭な単語境界とは確定しない。ITは `otol.chdy`、ZL・RFは `otolchdy`。外周線の3回とは別の物理位置。現行 f71r.1 では転写ITで厳格3、ZLでは厳格2、コンマの不確実な切れを許すと3。
- 各札に結びつく独立の明瞭な日番号・曜日・対訳は確認できなかった。中央の[後筆とされる月名](https://www.voynich.nu/writing.html)や両面各15像の数は暦の発想と両立するが、特定の札を1日と同定しない。30区分なら度数も取りうる。**独立に語義を評価できた試験は0機会。** 相違を見つけた綴り検査は試験したが、「日でない」を意味しない。

### 本人の「多くの図像の札」の限定的な全数検算

[ZL3b](https://www.voynich.nu/data/ZL3b-n.txt)・[IT2a](https://www.voynich.nu/data/IT2a-n.txt)の黄道12面にある、同じ299個の `Lz` 位置（30と数え直すのではなく記載された札を使用）。同じ札の一致は2回と数えない。「多く」は原著の定性的表現で件数閾値がない。旧点検の対象を知った後で行った記述的比較で、別葉の盲検ではない。完全なEVA区切り単位・連結した冒頭・異綴りを別に保持。

| 299個の物理位置 | ZL | IT | 同じ位置で両翻字 | どちらかの翻字 |
|---|---:|---:|---:|---:|
| `otol` が独立した厳格語として札のどこかにある | 0 | 2 | 0 | 2 |
| `otal` が独立した厳格語として札のどこかにある | 5 | 7 | 4 | 8 |
| どちらかの綴りが独立語。翻字ごとに異なる綴りも許す | 5 | 9 | 5 | 9 |
| `otol` から始まり、同じ語にもっと字が続く | 5 | 7 | 3 | 9 |
| `otol` または `otal` から始まり、同じ語にもっと字が続く | 25 | 22 | 19 | 28 |

厳格 `otol` 2件はITのみ、旧点検で見た2札だけ。コンマを語切れにしてもこの2件は不変。編集記号・不確かさを含む行を別記（厳格ZL40札、IT4札、末尾や後続部分だけの不確実性も含む）。長い冒頭の一致は共通接頭辞という解釈を採用したことにはならない。別集計の周回文36行には、厳格 `otol` がZL3語、IT4語（いずれも2行に分布）。星札でも周回行でもない行にも厳格66語、75語。これらは長さや書記の揃っていない記述比較で、割合や有意差から語義を推定しない。字毎の広い読み替えや不明字補完はしていない。

## ロマ語の語彙は証拠の種類が異なる

- 現代語の `ges` = day は、[Manchester YU004](https://www.kratylos.org/~raphael/romani/interactive/sampler/yu004.html)の録音付き表示と、RomLexの固定辞書38,268行の厳密見出し1件で再確認。別の [MD001](https://www.kratylos.org/~raphael/romani/interactive/sampler/md001.html)にも同じ見出し。別の資料・方言見本だが、同じ時代の綴りや「夜明け」の同義までは検査しない。
- c.1515の[Grafingの語彙欄・BSB Canvas 237](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00077167/canvas/237)、紙面114r。星の語の後に `dies` と読める箇所はあるが、右の語の原綴り／言語は確定せず、[公刊校訂](https://doi.org/10.3828/rs.2010.1)の該当本文は未取得。肯定・否定の例に数えない。
- 1542年成立のBordeは[1870年版 p.218](https://archive.org/details/fyrstbokeofintro00boor/page/218/mode/1up)の印刷原綴りでは `ydyues`。近代校訂の `dives` とは表示上区別。追加で1668年Gümülcineのオスマン語記録を校訂した[Friedman/Dankoff §3, 印刷p.163](https://humstatic.uchicago.edu/slavic/archived/papers/Friedman-OldestBalkRmiw-BDankoff.pdf#page=10)には、トルコ語の「毎日」に対応する `G[J]IS` の校訂がある（同紙§4で `gis`）。現代綴りと似た後代の音形を一例補うが、それは原字を現代の `ges` と同じ綴りで記録した例でも、15世紀の手稿の語義や出身地の証拠でもない。

## 確認手順

```sh
sha256sum -c SHA256SUMS
python -B audit.py /path/to/round51-vogt-ges-provenance /path/to/its/pinned-inputs \
  | diff -u independent.json -
# 別途、同じSHAの part2.mp4 から直接フレームを確認する場合
ffmpeg -v error -ss 00:33:23 -i part2.mp4 -map 0:v:0 -frames:v 1 -update 1 view.png
```

`CENSUS-PLAN.md` は映像を発見したあと、全数集計出力を見る前に固定（SHA `e134b57fd9a1c362b29da50fe4f9fee22d8454d693d960f5e1d408606545178f`）。`sources.tsv` の追加資料・動画・画像・字幕は同梱しない。語義の検証に必要なのは、異綴り・区切りの扱いを読む前に固定し、別の情報から日付まで一意に確認できる札に適用すること。
