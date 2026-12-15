# R48｜f49v：欄外記号から、隣の行の頭を予測できるか

**本文末の語頭に3拍子が続くが、同じ欄外記号に戻ってもその語頭は再現しない。** [R47](../round47-pentad/README.md) で確認した左の5枠に対して本文の出だしを照合した。左記号から右の語頭を直接引く表にはならない。筆写上の役目や、位置ごとに規則が変わる可能性は残る。

## 原本で確かめられる違い

[f49v 原画](https://collections.library.yale.edu/iiif/2/1006171/full/full/0/default.jpg)（2935×3769、SHA256 3c03e0e8b3d3e75f93ba7a7619a029b7ffbe33d7243f32222ad59ac7555dfd96）。上から本文を数える。ZL・IT・RFの本文 locus 番号はその2倍で、左欄の番号はその1つ前。濃さと位置による形の読みは、転写を知る当方の追認で、初見の判定ではない。文字名は音でなくEVAの記号。

* [3行目・1組目の第2枠](https://collections.library.yale.edu/iiif/2/1006171/771,617,630,284/full/0/default.jpg)：2に似た欄外形の右で、先頭は低い二つの弧をつなぐ形（ch）。欄外の下端の折れはほかの2組と異なる可能性がある。
* [11行目・2組目の第2枠](https://collections.library.yale.edu/iiif/2/1006171/800,1180,600,350/full/0/default.jpg)：左の小さな丸の1つ下。同じ行の右に、くびれた8状（d）＋低い横橋。第1語は dchol。
* [18行目・3組目の第2枠](https://collections.library.yale.edu/iiif/2/1006171/740,1810,650,317/full/0/default.jpg)：同じく丸の下。右は下へ長く出る4状と続く小丸（qo）、高い両輪。第1語は qotcho。ZL・RFは11、18行目の左をともに @192; とする。ITでは欄外のこの字を不読としている。

## 提案内容と、追加した予測を区別

[d2kx の Attack 37](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack37_marginalia_numeral_and_key_alignment.py#L7-L17) は、行頭の周期と、欄外の高字＋5記号が計6枠になることを関連づける。**著者の行頭26語とクラスを ZL で全件再現**し、IT・RFでも次の値は同じ。3転写は同じ原葉で独立試行ではない。

- 隣り合う行で同じクラスは0/25。3行離れて同じクラスは7/23。18–26行は qo, ch, o の反復に8/9一致し、最後だけ y。3行離れた自己一致は5/6。最後の y は著者の列挙でも同じで、こちらが見つけた転写ミスではない。
- 当方の強い追加条件（PLAN.md）：18–21行の4枠を起点に、欄外の対応枠で同じ語頭が出るか。期待は qo, ch, o, qo。3–6行は ch, o, sh, qo で1/4、11–14行は d, o, qo, G（高字）で0/4。計 **1/8**、第1組の r とほかの @192; の同一視を止めても **1/7**。全語の一致 **0/8**。これは決まった4枠への一致数であり、有意確率ではない。
- 補助：先行高字から6枠ずつを3組、同一の位相で読む。3組の一致数は位相0で1,0,4、1で3,4,0、2で0,0,0。各組ごとに有利な位相を選んで足さない。逆に1組目の最初の3個を起点とする周期で、2組目の5枠を予想すると3/5。位相が異なるだけでなく、規定外の頭も入る。

3組の場所も最後の9行も既知、主試験は未見標本の予測ではなく、強い読法が成立するための整合条件である。3周期の発見者が「左の1字だけが右の語頭を確定する」と述べたわけではない。これだけで数字の意味、記号体系、記入の年代は決まらない。

## 追試

このフォルダで実行（Python 3、標準ライブラリ、curl）。外部のプログラムは照合するだけで実行しない。入力3ファイルの SHA256 は prefixes.py 冒頭で照合。3転写は固定アーカイブ内の data/corpus/。句点までを1語、注記を除去、異読は先頭、曖昧区切りは結合。主要比較8枠について先頭クラスは変わらない。result.json の sample は異読等を残す。

```sh
D=$(mktemp -d)
export VOY_MARG_DATA="$D"
base=https://raw.githubusercontent.com/d2kx/voynich-research/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c
curl -fsSL "$base/tools/attack37_marginalia_numeral_and_key_alignment.py" -o "$D/m47p37.py"
curl -fsSL "$base/data/attack37_marginalia_numeral_and_key_alignment.json" -o "$D/m47p37.json"
curl -fsSL https://codeload.github.com/mruckman1/voynich/zip/59472f00905ad923258bf529ea1420b35694ffa3 -o "$D/m43repo.zip"
python3 prefixes.py | cmp - result.json
sha256sum -c SHA256SUMS
```
