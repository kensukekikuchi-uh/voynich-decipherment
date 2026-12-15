# 同じ植物名を数えているか：Basra V7 の2語を原写真から検証

**文字列を符号列に置き換える手順は再現できた。そこから植物種を選ぶ段階は再現できなかった。** 「57例」と「全部門に出る」は、この配布DBでは違う列の集計を使えばそれぞれ再現できる。同じ綴りは常に同じ扱いにする、という条件では両立しない。辞書や写真でも、どの例を植物として残すべきか独立には決められなかった。新たな訳文は得ていない。

## どの主張を、どの版で調べたか

[Basra, Candidate Decipherment V7（2026-05-15）](https://zenodo.org/records/20198001) の paper_v7.md §8.6（テキスト行 1095, 1102–03, 1117–18）は、語形・図の形態・同じ語の別部門での再出を条件としている。3件のうち、別に検証済みの Piper betle を除き、残る2件を選択した。EVA は手稿の筆画をローマ字の組で写す慣例で、発音ではない。以下の矢印右辺も著者の出力ラベルであり、シンハラ語の実証済みの読みではない。

- `chololy → ch-ulula`。f3r の木を Terminalia bellirica とし、処方部での再出を挙げる。
- `choky / chokchy → ch-uga`。f49v に4件、f29r にもあり、全部門にわたり57件とし、Ficus racemosa を当てる。比較対象は、同じ論文が別のものとする `chyky / chykchy → ch-aga` 7件。

**版の制約。** V7 のマニフェストが同梱の voynich_v4_release.zip を指定しているので、その中の translation/voynich_v20_corpus.db を使った。ただし、実物のSHA-256は `947e429d…`、マニフェストでコミット `d32bc5e` と共に指定されたハッシュは `9de4c703…` で一致しない（counts.json→meta）。指定の照会文 CANONICAL_PLANT_IDENTIFICATIONS.md もこの配布物とV6補遺、それに初期[V2](https://zenodo.org/records/20023733)のコード・資料束には見つからない。著者が別の版や文脈判定を使った可能性は残る。以下は引用された集計の意味を、手元の配布版に即して検査したもので、未入手の版全体の否定ではない。

## 81件・57件・53件の違い

36,633行を、著者の指定どおりV17で読んだ。V2語彙を添えた別実装（../round33-sinhala/key.py）とDBの decoded_v17 で、上記3出力に該当するかどうかが全行で一致した。語彙なしで実行すると5行で食い違う。発音候補と種名の注釈を混ぜないように、次の条件を別々に数えた。

| ch-uga のどの例を取ったか | 件数 | 部門数 | f49v | f88v | BALNEO |
|---|---:|---:|---:|---:|---:|
| V17出力欄が完全一致 | 81 | 6 | 5 | 2 | 2 |
| 論文に挙げた2綴りだけ | 53 | 5 | 4 | 1 | 0 |
| 種名が meaning_fixed に残る行 | 57 | 5 | 4 | 1 | 0 |
| 論文の2綴りかつ種名が残る行 | 52 | 5 | 4 | 1 | 0 |

元の meaning には81行に同種名がある。修正欄の57行は **choky 38 ＋ chokchy 14 ＋ chok 5**。残り24行のうち13行は nuga などの別扱い、6行は未同定、4行は別義、1行は ch-aga の異形扱い。修正後に種名が残る行は45面にまたがるが、入浴図のある BALNEO の2例はいずれも含まれない。PHARMA の2つの単独語欄（f89v2、f99r）にも同種名は残らない。V7がこの欄から57を得たという推定まではしない。

### 同じ綴りなら必ず同じ意味、という条件下の下限

V17で ch-uga になる11綴りについて、どの綴りを採用するかは自由とした。f49v では choky 2、chokchy 2、chokam 1。綴りごとの採否を0/1の x,y,z とすれば **2x+2y+z=4**。これを満たすには最初の2綴りを取り、最後を取らないしかない。全体ではこれだけで **39＋14＝53件**。さらに BALNEO の f80r と f82r は共に cheoky。ここを含めるには cheoky 全9件が必要なので、**合計は最低でも62件**。f88v にも2件という同論文448行の条件を追加すると、cheokam 2件も必要になり最低64件。6部門は同論文675、1297行の区分を使用した。

selector.py は2,048通りすべてを調べ、この下限に達する例も確認した。f29r・f49v・6部門を満たす集合は128通りあるが57件にはならない。BALNEO を必須としなければ57件が10通り。逆に、同じ綴りのうち1か所だけ扱いを変えてよいと、6部門を含む57件の選び方が36通りになる。**従って、拒めるのは「同じ綴りはいつも一律」の説明だけ。** 文脈別の読みを検証するには、どの文脈で何を読むかを先に固定し、未使用の箇所で判定する必要がある。

### 別の木は同じ語で再出したか

f3r.5第2語の chololy は該当する。V17で同じ出力になるのはさらに f21r と f47r の cholol 各1件だけで、3件すべてHERBAL。RECIPE・PHARMAには同じ出力はない。RECIPEの修正欄には同種名に関連する文字列が22か所あるが、出力は ch-ulura など14通りで、同じ語の再出の証拠にはならない。反対に ch-aga は7件（chyky 4、chykchy 3）で数は合った。各グループ計91行はすべて証拠区分Cであり、V7自体も個別に実証した語でなく規則から生成した語と区別している。

## 画像と辞書でさらに絞れたか

- [f18r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006108) では第2行第3語 chykchy と第11行第2語 chokchy の違いは3文字目の y と o。尾のある輪と尾のない輪を識別するため、対象位置と語義を伏せて画像を混ぜた。同じ手稿の[f99r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006246)の第23行も併せ、2者とも対象3件と対照12件が転写と一致。**字形は見分けられるが、木と蛇のどちらかを見分けたわけではない。** どちらの語も f18r にある。READERS.md と points.json に収録。
- [Trimenの植物誌 p.96](https://archive.org/download/handbooktoflorao04trim/page/n107.jpg) は F. glomerata に対して Attika を載せる。種名は[Kewの F. racemosa の異名](https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A852906-1)。[同書別巻 p.159](https://archive.org/download/handbooktoflorao02trim/page/n172.jpg)で Bulu は Terminalia belerica。[スリランカの資料](https://www.mwfc.gov.lk/wp-content/uploads/2023/07/E-Book-1-.-Publication-English.pdf#page=126)にも Bulu と T. bellirica がある。
- [メルボルン大学の現代名称索引](https://www.plantnames.unimelb.edu.au/Sorting/Sinhalese_index.html) の対象469行では attikka、bulu は想定の種に対応したが、uga、ulula、ulu は独立見出しになかった。n を戻して nuga にしても別の種になる。ulu に b を補えば bulu に届くが、b をどこで落とすかを裏付ける一次例は確認できなかった。現代資料で中世の綴りを排除することはできない。

**次に必要なもの。** V7指定ハッシュのDB、件数と用例を生む照会文、対象ごとの異読条件、別写本で意味が確定する同じ綴り。現段階で出来るのは符号の再計算と記録上の整合性確認までであり、種名を既知の平文として解読鍵に採用しない。

[詳細・反例・再現手順](EXTRAS.md) ・ [資料URLと固定ハッシュ](sources.tsv) ・ [全件の位置と条件別集計](counts.json) ・ [全探索結果](selector.json)

