# 「名付けの標識なら、その隣は名詞」を原画と照合する

**指定例の原綴りは著者リンクの12件ともIT/VT版の該当面にある。一方、新たな位置で隣の語が何を指すか確かめられた例は0。** その理由は、別の著者例に対応する隣語が転写4版の一致範囲に一つもないため。未知の隣語を名詞でないと判断したわけではない。

## 何が予測されたか

Agnieszka Kałużna・Jacek Syguła (2017) [The Key to the Voynich Manuscript](https://www.academia.edu/33425527/The_Key_to_the_Voynich_Manuscript) のWeb著者稿、f1r第四署名の語例と謝辞直前の検査案。仏語を使った命名表現の前後は対象を特定する名詞になる、とする。語例のEVAリンクには `dchaiin` と `daiin` が別々にあり、後者の分解が末尾の `8aun` という略記および `et au nom` の提案と整合するため、**本検査で後者に対応させた**。原稿中の特殊字形を完全再現して置換表にしたわけではない。著者は同綴りの繰り返しに複数の解釈を認めるので、文字を見ただけでどちらの機能か決まるとはしない。

- [原画 f1r 下部](https://collections.library.yale.edu/iiif/2/1006076/1900,2946,370,124/full/0/default.jpg) の第4段末には8形のすぐ右に横につなぐ低い画が見える。4転写とも .28 Pt に dchaiin。daiin は同葉の別位置でITなら7個。**同じ署名を二通りに読んだという論拠にはしない。** 候補の存在を調べる12件は手稿と校訂者の対応を固定したもので、絵の同定や訳の一致ではない。ZLでは7件、RFでは6件、IT・VTでは各12件が同面に一致。版に由来する差を語の不在と取り違えない。
- [条件固定](PLAN.md) 後、著者例と直前の探索で使った葉を表裏とも除外。各P0本文行の中で、明瞭に区切られた daiin の左右の接点を計数。共通位置とは、行IDとその行で何個目の daiin か、左から何語目か、左右どちらで隣語自体が何かの全てが一致する場合。ZL 889、RF 789、IT 1,108、VT 1,164、4版共通538。共通中で著者の12例に当たるのは10接点だが、全て同じ daiin 同士の隣り合い（5組を左右から計数）。残り528接点はこの表だけでは未判定。ITとVTで他に1接点あるのは f35v.12 の dchaiin だが、ZL・RFで隣語の切り方などが異なる。
- すべての位置で同じ機能の標識と仮定すれば、同じ標識が続いた場合に、片方の直隣の名詞がもう一方の標識自身となる。4版で連続数まで一致する2連は全体6行、除外後4行（f5v.3、f25r.5、f32v.8、f78r.35）。「左右どちらかが名詞」でよいなら2連は反例ではない。**3連は4版共通で0行**。同語で別機能を使い分けたり、名詞句の一部でもよいならこの一律の判定はできない。後から未知語に任意の品詞を割り当てない。

## 反復に見える2行と、切れ目で変わる1行

1. [f5v.3](https://collections.library.yale.edu/iiif/2/1006085/675,784,1205,147/full/0/default.jpg) と [f25r.5](https://collections.library.yale.edu/iiif/2/1006122/325,528,1700,322/full/0/default.jpg) は除外後の先頭2葉。後者は4転写とも `cthain.daiin.daiin.cthain` の順。原画の独立仮読では両端にだけ2柱を横切る低い橋があり、中央の2群の頭は8形。空きは共通に目視できたが、**両面とも中央の短い斜画を何本と数えるかは一致しない**。校訂の文字列と、原筆で完全に同じ記号であることを区別する。
2. [f89r2.8](https://collections.library.yale.edu/iiif/2/1006233/5575,1135,970,92/full/0/default.jpg) は冒頭語の後がIT・VTで3連、ZL・RFは3つ目とその次が `daiinody` の1群。これは主検査後の追加観察。別の2者は判読せず強い空きで区切ると5群（切片右端の断片を含む）と見た。**3つ目の直後の候補間隙は10–16px。そのすぐ右の o/d 間 11–14px と同程度で、前後の大きな4つの空き43–60pxには届かない。** 写真の明暗の閾値を3通り・高さを3通り変えて確認した値。実際に語の途中か、字間と同じ狭い語間かの確定ではない。ここは3連の確証に使えない。条件と仮読は [READERS](READERS.md)。

## 当時のフランス語との補助照合

[古フランス語 PROFITEROLE](https://github.com/UniversalDependencies/UD_Old_French-PROFITEROLE) と[中期フランス語版](https://github.com/UniversalDependencies/UD_Middle_French-PROFITEROLE) の表層で、大小だけを落とし au と nom が文内で連続する場合。古仏語237,750表層単位（句読点込み）では0例、中期155,379単位では2例。異綴りを拾わない狭い照合で、頻度の推定には使わない。

- [Jehan de Paris, 1494, sent_id 462](https://github.com/UniversalDependencies/UD_Middle_French-PROFITEROLE/blob/master/frm_profiterole-ud-train.conllu#L10522-L10528) は `pour et au nom du roy`。et込みの左は前置詞、右の du は前置詞＋定冠詞で、名詞はその次。この例は著者語例と同じ3語が実在しても両隣の名詞が必須でないことを示す。
- [Chroniques, 1381, sent_id 1905](https://github.com/UniversalDependencies/UD_Middle_French-PROFITEROLE/blob/master/frm_profiterole-ud-train.conllu#L38155-L38164) は左が形容詞表記、右が接続詞。

古仏語・中期仏語でそうした表現があり得ることは、この手稿の語の外国語対訳ではない。逆に著者が独自の文法を想定するなら実在文献側の用法だけから反証できない。

## 再計算

Python 3.12。spacing.py のみ Pillow 13.0.0。事前に指定した除外範囲・位置は PLAN.md。入力は公開の版に固定し、ハッシュ違いでは止める。写真の直リンクと同一画像からの再切り出しはJPEGの再圧縮で画素が異なることがあるので、数値再現には必ず sources.txt 記載URLと指定切片を用いる。著者稿は語例の12本の Voynichese リンク末尾と末尾検査案を手作業で確認し、対象面と短いEVAだけを check.py の src に転記した。原資料一式は同梱しない。

```sh
export VOY_MARG_DATA=/path/to/cache
python -B fetch.py --visual
python -B check.py | cmp - score.json
python -B french.py | cmp - french.json
python -B spacing.py | cmp - spacing.json
sha256sum -c SHA256SUMS
```

score.json の runs は同一行の最大連続単位ごとに行・対象出現序数・連続長・左からの開始語番号。neighbors の接点とは分母が違う。異なる投票者4人を想定していない。IVTFF の小文字以外の記号を勝手に置換・消去せず、語に曖昧なコンマを含む場合は一致させない。図による割り込みを越えない。UDの件数は取得版の全区分で、複合語の表層を1単位にし、注釈内部を二重計数せず、文をまたがない。文書名・年は配布元の doc_id による。
