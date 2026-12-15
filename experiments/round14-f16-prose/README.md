# f16rの「この箇所だけ英語」説はどこまで戻せるか

**Don Hoffmann の2016年の記号列は、第16葉表の末尾3行の転写から空白を外すと41記号すべて一致した。英語の物語まで復元できたわけではない。** 2013年の音を2025年の対応表で戻すと、著者の補筆案を採っても3記号ぶん食い違う。2016年の修正を無視して「そもそもその文字列がない」と結論すべきではない。

## 誰が何をどこから読んだのか

- [2013年5月30日、本人名義のコメント10項](https://voynichthoughts.wordpress.com/2013/05/29/dons-fumbly-thing/#comment-1872) は、第16葉表の下から3行目の最後の6記号と、続く2行全部を読み、山の長老とその配下に関する話と結び付けた。第12行の丸い字1か所に下へ向かう線を足すことも指定した。ここでは著者の音列と記号の対応を調べ、歴史上の人物や植物の同定は前提にしない。
- [2013年6月4日の追記](https://voynichthoughts.wordpress.com/2013/05/29/dons-fumbly-thing/#comment-1895) は、最後の行の冒頭語が他に5例あるという。文脈が違えば同一の音や意味になるとは著者も言っていない。
- [2016年2月の説明](https://www.voynich.ninja/printthread.php?tid=416)と[同8月22日の具体的な転写と読み](https://www.voynich.ninja/archive/index.php/thread-665-2.html)を確認。前者は第2行先頭を出発点とし、後者は末尾3行を作字前後とも指定する。先に2013年の試験条件を固定して原本を開いてから、この2016年のより直接的な資料を発見した。後者は追試であり、新しい盲検ではない。
- [2023年12月26日の本人の補足](https://voynichthoughts.wordpress.com/2023/12/24/time-for-an-inventory/#comment-5068)と[2025年10月12日、第10稿序文・第5章・付録C](https://www.academia.edu/144430098/The_solution_to_the_Voynich_Manuscript_12Oct25_10th_draft)でも、同じ第2行先頭で音を得たことと、この面だけ数行を通常の音読文と扱うことが確認できる。**当てたい語から音価を決めた箇所なので、そこで音が合っても独立な予測にならない。**

## 最初の固定試験と追加資料を分ける

[原写真](https://collections.library.yale.edu/iiif/2/1006104/full/full/0/default.jpg)を共通の出発点とする。EVAは慣用的な字形記号で、発音記号ではない。専用フォントの変換は[前回と同じ固定表](../round13-hoffmann/grid2.py)を適用し、ch、sh、cth 等はそれぞれ1記号として数えた。境界を全て消す場合でも行を入れ替えたり前後の文字を足したりしていない。

|位置|ITの文字列|2013年に指定した音を2025年表で戻したもの|2016年の本人が掲げた元の字列|
|---|---|---|---|
|[第11行末6記号](https://collections.library.yale.edu/iiif/2/1006104/1080,1185,560,195/full/0/default.jpg)|`…y.chy.kchy`|`ychykchy`|`…y.chykchy`|
|[第12行](https://collections.library.yale.edu/iiif/2/1006104/350,1320,1360,145/full/0/default.jpg)|`dychokchy.shcthy.shtshy.sho.tchokyd`|`dychy.kchy.shcthy.shtshy.oktchokyd`|`dychokchy.shcthy.shtshy.sho.tchokyd`|
|[第13行](https://collections.library.yale.edu/iiif/2/1006104/345,1392,975,132/full/0/default.jpg)|`qokchor.dl.dy.shey`|`qokchkor.dl.dy.shey`|`qokchor.dl.dy.shey`|

- **2013→2025**：手稿41記号対42記号。空白を無視した最小1字編集数は4。著者の指定する第12行先頭の一部を `o` → `y` としても3（第12行で `sh,o` と `o,k` の違い、第13行で `k` 1個）。これは2013年時点の鍵を復元した試験ではない。現在の表で昔の同じ音を再現できるかを問うもの。2013年時点の同版の完全な音表は未確認。
- **2016→原本の転写**：元のままの41記号が一致する。著者が明示的に補った後の変形列とも同じ1文字を変えれば一致する。最初から補筆が実在したという意味ではない。ITは第11行末の空白が1つ多い。[旧対照のH・F](https://www.voynich.nu/q02/f016r_tr.txt)も空白を除くと一致（Fでは第12行先頭にも区切りが増える）。旧Cは星印が残る。ZL第13行の `qok[{oh}:ch]or` は第1候補を確定できず、RFも `{oh}` の特殊字。ZLに明記された第2候補 `ch` を採りコンマをつなぐ場合に限り、2016年の原字列と区切りまで一致する。複数の転写は同じ原本の別読で、独立資料ではない。
- **原図だけの照合**：第13行について、音列を伏せ、別担当の二つのAIに同じ切り抜きだけを提示すると両者とも `qokchor.da.dy.shey` と仮読した。語頭6記号はITと一致するが、第2群末は転写の `l` と異なる。第4群の帽子の有無にも不確かさがある。1体は同面の第1・10行、もう1体は植物図や全体転写の機械集計を以前に見ている。これは専門家の独立した校訂ではない。
- **他の箇所へ戻すと**：古い発音から得た `qokchkor` は全3転写で該当0。2016年の `qokchor` はf16r以外にZL 8、IT 10、RF 7か所の明瞭な1語。2025年の付録C第774区画でも頻度は全9。Stolfi の[旧対照表](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/voynich/00-EXPORT/99-01-16-concordance/)には異読や複数転写の統合があり、著者がどの時点のどの抽出を使ったかは確定できず、追記の5例が誤りとは断定しない。

## 元の物語を伏せて、同じ位置から何が読めるか

2016年の説明では最後に通常の英語へ読み替える段階がある。そこは記号変換から自動では出ない。例えば第13行冒頭6記号の音表どおりの英字は `presru`（最後は v も可）。通常の英語動詞 *preserve* に戻すには、u/vのほかに2つの e を補う。末尾3記号も `ilh` のままでは *hill* にならず、前の語の末尾 h の取り込みと末音の説明が要る。2016年著者が `(ya)` とまとめた箇所の原字は専用フォント `98` で、第10稿第5章の2音を順にあてれば `ha`。この意味づけを暗黙に辞書へ組み込まなかった。

そこでITで `qokchor` を含む本文全11か所を対象に、中央6記号＋その前15・後7記号を同じ段落内から取り、語間を消して同じ表で置き換えた。対象は第12行の `shcthy` から末尾までで、補筆部や第2行のきっかけ語は含まない。12本目に同じ字数・同じ中央部で前後だけ素直な英語にした**自作校正**を混ぜ、別の3体のAIに順不同で提示。[条件](BLIND.md)・[提示と対応](packet.json)・[事前に意味を知らせなかった読影結果](readers.json)。

- 3体とも校正Kの前後の英単語を回収した。中央を *preserve* としたのは1体。これは粗い陽性対照で、15世紀の実物や同難度の比較ではない。
- 残りでは **3体とも「英文として読める1本」の選出を棄権**。全員が対象Fの断片にも言及し、1体が末尾の丘を候補にした。鉄・シリアを意味する語を自力で拾った例はなく、計画した3語義中2語の回収には至らない。
- 同じモデル系・小標本の定性診断で、復元不能や他言語であることを証明しない。なお3体の読者への事前打診では「1面のみの英語」「ある語が訂正込みで3回」の提案への既知の有無を聞いた。この3回の区間は匿名音列から外した。全員が具体的な内容を事前に知らなかったと回答。出題者は原字・著者の解を知っており、研究全体の二重盲検ではない。

## 再現

[全計算結果](result.json)。先に固定した [PLAN.md](PLAN.md) の最終行を含む予想は、末2行の周辺を既に見たあと、かつ以前の大量集計で同面の処理歴もある。最終行の冒頭が第12行の切り抜き下に一部映り込んでいた。第13行の全面と既存転写をこの試験として意図的に開いたのは予想を書き出した後だが、新しい葉からの予言ではない。

Python 3.12の標準ライブラリ。外部DATAフォルダに以下を保存し、同階層の round13-hoffmann-loci、round13-hoffmann、round8-solar-object を利用する。各転写はバイト単位、著者プレビューは本文ハッシュ、WordPressはコメント番号と本文を正規化したハッシュ、2016年8月分は記事内の印字行を照合。HTMLは配信時のテンプレートにより変化し得る。参照の一次画像は Yale University Library, Beinecke MS 408, f16r。
- [ZL3b-n.txt](https://www.voynich.nu/data/ZL3b-n.txt)、[IT2a-n.txt](https://www.voynich.nu/data/IT2a-n.txt)、[RF1b-e.txt](https://www.voynich.nu/data/RF1b-e.txt)、[old16](https://www.voynich.nu/q02/f016r_tr.txt)
- [pub.html](https://www.academia.edu/144430098/The_solution_to_the_Voynich_Manuscript_12Oct25_10th_draft)、[comment2013.html](https://voynichthoughts.wordpress.com/2013/05/29/dons-fumbly-thing/)、[comment2023.html](https://voynichthoughts.wordpress.com/2023/12/24/time-for-an-inventory/)、[ninja2016.html](https://www.voynich.ninja/archive/index.php/thread-665-2.html)

```sh
sha256sum -c SHA256SUMS
python -B blind.py "$DATA" | cmp - packet.json
python -B score16.py "$DATA" "$DATA" | cmp - result.json
```

