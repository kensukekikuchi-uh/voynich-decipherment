# R47｜「1～5」の横で同じ記号列が繰り返される。別の図で同じ数を指すか

**[f49vの欄外](https://collections.library.yale.edu/iiif/2/1006171/640,445,435,635/full/0/default.jpg) は1～5が並ぶ位置で、5枠のうち4枠が下の2組でも同じ順で現れる。残り1枠の字形まで同じとは決められない。** これは反復の裏づけであって、記号を数字に訳せる根拠ではない。移送候補の [f69rの星](https://collections.library.yale.edu/iiif/2/1006198/965,1460,570,565/full/0/default.jpg) に、数字と別の原記号を対にした独立の列はない。

## 2枚を分けて確かめた

1. [d2kx の説明](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md#L391)・[Attack 170 の区分表](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/VISUAL_TWINS_MARGIN_KEYS_AND_STAR_PARITY_CODE.md#L38-L47) では、先頭の高字に続く5文字が数字と対になり、その型が全部で3回出るとする。対応を示す順は上から数えた左欄の**記号の順位**。転写の行番号は本文と交互なので、欄の2番目は f49v.3 であって f49v.2 ではない。
2. [ZL 公開版](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/ZL3b-n.txt#L2124-L2188) とRFで同じ結果となった。第2枠を無条件に同じとせずに読むと、1周目に固有の r と後2周の @192; が異なる。2人の独立したAI読者も、1周目の第2枠だけ左下が濃く折り返す違いを指摘した。第4・5枠の薄い画はすべての形が独立に読めるわけではない。ITの「?」は一致でも反証でもない。詳しくは OBSERVATIONS.md。
3. 数字の並記は1組目だけ。[Zandbergen の f49v 記載](https://voynich.nu/q07/index.html) では葉番号に似た筆とされる。筆者・時代や、書き手が5つの原記号を数えたのか、行を数えただけか、別の目的かは物理的な並びだけでは決まらない。

| 左欄の位置 | ZLの冒頭 locus | ZL・RF（EVAの符号） | IT |
|---|---|---|---|
| 2～6 | f49v.3 | o r y e @140; | o r y e ? |
| 10～14 | f49v.19 | o @192; y e @140; | o ? y e ? |
| 17～21 | f49v.33 | o @192; y e @140; | o ? y e ? |

4. [著者が別に示す f69r](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md#L487) は6個の数字候補（8, 9, 2, 3, 6, 9）。[Attack 182 の実装](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack182_f69r_star_numerals_and_spoke_ring_coupling.py#L250) の数列はコードに書き込まれた注で、画像から抽出した結果ではない。[原転写の中心欄](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/ZL3b-n.txt#L3339-L3346) の ThP に関する「番号」は転写者側で振られた 1～6 の位置注。8,9,…という値がそこに印字されているわけではない。原資料の別の位置でThP自身がどの見解だったかは未確認。
5. 予想文字を見ない別のAI読者2名が、中心星の六つの隙間すべてに1群ずつ、独立した第2群との対は **0/6** と判定した。[Zandbergen の f69r 記載](https://voynich.nu/q10/index.html) と [1998年の集成](https://www.ic.unicamp.br/~stolfi/EXPORT/voynich/98-12-28-interln16e6/text16e6.evt.gz) も区画ごとの字群を扱う。時計上の上端から時計回りにすると、ZLは d, o, l, s, e[d:g], y、ITは5番目だけ em、RFは同じく ed。1998年の H/U/V もその順で em/ed/ed。ZLの配列は左上の y を先頭にしているので1つずらして比べた。もし二重に同じ墨を数字と文字と読んでも、六つの異なる字群に二つの9が同じ表記で入る並びはない。12の回転・反転のどれでも2=r、3=yの両条件を満たさない。
6. **2面間での数値の移送は当方の試験**で、著者自身がその2面の同じ対応を主張したわけではない。R41で確認した [BSB Cgm 7958, 14v](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00144181_00032/full/1500,/0/default.jpg) は、対照的に1区画内に内側の字と外側の数を2層で追える（R41の先行読影で最初の a と iij、次の b と xxviij 付近。後者の値は別読あり）。同じ写本の別の盤は数の値が異なる。二つの字列を識別できることと、固定の暗号表であることは別である。

## 反復の程度

[Attack 170 の計算](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack170_key_like_sequences_and_f49v_cycle_proof.py#L45-L90) は r と @192; を同一視してから全26枠を1万回シャッフルする。配布スクリプトは実行せず、同じ乱数種と並べ替えを独立に実装。反復対象が1回も出ないのは9,986列、1回が14列、2回以上は0列、著者の標準化値 80.20 を再現した。1万回中0は確率0を意味しない。分布は正規ではない。

- 正確計算：5字列に自分と重なる接頭辞・接尾辞がないので、n枠にj個の同順列を置く方法は C(n−4j,j)。母集団の字数を c とすると、特定の配置の確率は各字の下降階乗 (c)j の積を (n)5j で割った値。ちょうど3回が上限で、同一視後に26枠を完全無作為化した場合、3回出る確率は 1/89,237,148,000。第1～6位置を固定し残り20枠で2回なら 1/17,635,800。番号のある第2～6位置だけ固定する場合は 11/370,351,800。抽選条件が異なる。
- 事後の感度検査：問題の **第2枠を何の字でも可** とし、番号のある5位置だけ固定する。残る21記号を無作為化したとき、第7～26の間に二つの「o・任意1記号・y・e・@140;」が出る確率は 11/4,748,100。今回は各組で4枠ずつ指定。同じ記号数を保ち必要な4種類以外をまとめた全24,443,218,800列のうち56,628列となることを、別の整数再帰でも検算した。
- **これらは固定配列を仮定した参考値。** 探索で選んだ配列・異体・位置・解析候補数や、文脈に依存する書字、意図的な繰り返しを含んだ確率ではない。表、覚書、書き取り、周期的な符号のどれでも反復は生じ得る。言語・解読の正解率に換算しない。

## 追試

同じディレクトリで Python 3.12 標準機能を使用。入力は acquire.py の固定URL、ハッシュは check.py の検査。公開ファイルを新しい作業領域に読み込む。外部のソースコードは文字列とハッシュの比較用データであり、実行しない。写真と外部コーパスは同梱しない。集計は result.json と sensitivity.json。

```sh
sha256sum -c SHA256SUMS
export VOY_MARG_DATA="$(mktemp -d)"
python3 acquire.py
python3 check.py | cmp - result.json
python3 sensitivity.py | cmp - sensitivity.json
```
