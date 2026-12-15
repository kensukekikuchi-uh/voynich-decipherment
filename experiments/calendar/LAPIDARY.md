# 『Lapidario』の比較表を照合する方法

[RBME 公式解説](https://rbme.patrimonionacional.es/s/rbme-expo/page/cod16) はトレド、1270–1275年頃の写本とする。[牡羊座 f.11r](https://imagenes.patrimonionacional.es/iiif/2/h-I-15%2FFOL-0011R.jpg/full/899,/0/default.jpg) では羊を囲む30区画があり、外周の数字はおよそ時計の9時から反時計回り。これは向きを一つに固定する根拠としてのみ使う。数字が他の絵と同時に書かれたとは仮定せず、天使とヴォイニッチの人物が同一とも仮定しない。

比較対象のデータは [Biblioteca Virtual Miguel de Cervantes の目次](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/) で第1部の各宮の石の章を順に数えた。本文は以下。分割境界をまたぐ場合も見出しで数える。

| 宮 | 章見出しがある画面（度は1〜30番目） |
|--|--|
| 牡羊 | [2](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/001a37de-82b2-11df-acc7-002185ce6064_2.html) |
| 牡牛 | 2:1–9、[3](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/001a37de-82b2-11df-acc7-002185ce6064_3.html):10–30 |
| 蟹 | [4](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/001a37de-82b2-11df-acc7-002185ce6064_4.html) |
| 乙女 | 4:1–23、[5](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/001a37de-82b2-11df-acc7-002185ce6064_5.html):24–30 |
| 天秤 | 5 |
| 蠍 | 5:1–28、[6](https://www.cervantesvirtual.com/obra-visor/lapidario--0/html/001a37de-82b2-11df-acc7-002185ce6064_6.html):29–30 |
| 射手 | 6 |

[lapidary_data.json](lapidary_data.json) は原文ではなく次の採録値。左から度順。原典の表記に不確実性があるため、異なる研究者の手分類で差が出る可能性がある。

1. **ascending**：当該星の働く時として上昇・東の地平の時を1（計107）、中天の時を0（計101）、両方を含む牡羊12と明記を確認できない天秤16を ? とした。星に関する段落およびその直後を確認。牡羊1、蟹15、乙女25、蠍24、射手14では同一段落の単純な ascend / medio cielo 検索だけに頼らない。
2. **plural**：複数の支配星を挙げる時1（計52）、単一を0。「3星のうち2番目」等は単星。牡牛11で位置特定のための両側の星は数えない。天秤22は二つの位置が並記されるので1としたが、文法上は単数扱いの箇所がある。
3. **mentions_sign**：星の説明段落で当該宮名 Aries、Tauro、Cancro／cangrejo、Virgo／Virgen、Libra、Escorpión／alacrán、Sagitario が明記されたもの1（計75）。図像同定から逆に補わない。先頭の星が別の図像であってもその説明に宮名が明記されていれば1。
4. **first_figure**：記述された星が最初に属する図像を人手で分類。同じ宮の中で同じ図像かだけを使う。河川・器・膝をつく者・手綱を持つ者などの別称をまとめた略号で、星座同定・恒星同定を主張するものではない。Val と Bui は単独の未確定分類。蠍の人物と手に持つ蛇、ケンタウロスと手に持つ獣などで分類の曖昧さがあり、この結果単独からは読解しない。
5. **name_lengths**：現代化版の見出しを小文字化しダイアクリティカルマークを外し、下の二つの正規表現に一致する接頭辞を順に一度ずつ除去。残り全体が a–z の単一語の時のみ文字数を記録した（計144）。説明文、複数の呼称を持つ章等を null とし、都合のよい別名に差し替えない。これは昔の語形の復元ではない。

```
^de la piedra 
^(a que (llaman|dicen)|que (ha nombre|es llamada|es|llaman|dicen)|a la que (llaman|dicen)) 
```

**評価の注意。** 人物に隣接する綴りと石の章が同じ対象を表していると仮定した場合の間接検定。30個あるだけなら、黄道の1宮30度という共通の図式で説明できる。星の描き方、人物の姿勢、図の色、異なる順序、未知の転写法までは検査していない。
