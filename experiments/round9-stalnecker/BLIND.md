# 原字の分離検査（補助）

**転写を一つに決められなかった。** 本文の照合後、版差が実際に字形で決着するかを調べた。[語・位置・判定基準](B1.md)を画像送付前に [コードとともに固定](blind-lock.sha256)した。2人分の判定は、互いの回答を知らない2つの同系統のモデルによるもの。人間の古文書学者による独立証言とは扱わない。実験者は著者の主張と既刊転写を既に見ている。判定側には論文・転写・前後の文・位置と正解を渡さず、画像6点だけを示した。両者とも他の研究で手稿を見ているが、この6箇所の位置は特定していない。

|原資料（画像リンク）|判定対象|第一読|第二読|
|--|--|--|--|
|1 [f56v.1 第4語](https://collections.library.yale.edu/iiif/2/1006185/1335,415,275,117/full/0/default.jpg)|対照 qokoiin|`e?ok?oiin`|`?ov?oiin`|
|2 [f17v.3 第1語](https://collections.library.yale.edu/iiif/2/1006107/811,839,223,99/full/0/default.jpg)|公表例 oldaig|`oldaig?`|`oydai?`|
|3 [f30r.11 第6語](https://collections.library.yale.edu/iiif/2/1006132/1368,2272,196,124/full/0/default.jpg)|公表例 soiin|`soie?n`|`?oeen?`|
|4 [f17v.1 第1語](https://collections.library.yale.edu/iiif/2/1006107/845,677,213,117/full/0/default.jpg)|対照 pchodol|`pcho?dol`|`t?eeoday`|
|5 [f56v.1 第1語](https://collections.library.yale.edu/iiif/2/1006185/823,379,255,156/full/0/default.jpg)|公表例 kchet|`kche?at?`|`k?eeo?`|
|6 [f30r.11 第9語](https://collections.library.yale.edu/iiif/2/1006132/1960,2320,189,100/full/0/default.jpg)|対照 daiin|`daiin`|`daiin`|

? は字や境界に残る不確かさ。公表例は各0/3、同面でZL・IT・RFの揃う易しいはずの対照も各1/3しか疑義なし完全一致しなかった。2の第一読は最後の字に限って g が第一候補だが、上輪と下の開いた脚から d/m の可能性も指摘。第二読は下端の細線から d/m 系か特殊字とした。3では第一読も低い弧の部分に ii の可能性を残したので、`soiin` を不可能とはしない。5は両者とも末尾を不確実とした。これらの不確実性を取り除いて得点を上げず、[本文](README.md)では公表されている版差のまま扱った。3はITにある唯一の同面候補で、著者がこの場所を読んだことまでは立証しない。

## 再構成

[blind.py](blind.py) に元写真のSHA256・切り出し矩形・順序を収載。Yale University Library, Beinecke MS 408 の各原寸 JPEG は [f17v](https://collections.library.yale.edu/iiif/2/1006107/full/full/0/default.jpg)、[f30r](https://collections.library.yale.edu/iiif/2/1006132/full/full/0/default.jpg)、[f56v](https://collections.library.yale.edu/iiif/2/1006185/full/full/0/default.jpg)。ファイル名を f17v.jpg、f30r.jpg、f56v.jpg として同一ディレクトリに置き、Python 3.12 と Pillow で `python -B blind.py 画像のディレクトリ 匿名画像.png` を実行する。切り出しと最近傍2倍、番号のみ。提示したPNGのSHA256は `b783e6231903eb142e0fb5fd7565a9416a4561afb04b1523c903a7597a0788f1`、RGB画素列は `562d6459e94d9d03014b1f7cd57c58cbc5e1d70cc6d23e628dbf28a2b102b71a`。環境の既定フォント、圧縮ライブラリで再生成画像のハッシュは変わり得る。配布物に原写真は含めない。

位置の起点：Ryan Allen, [Voynich glyph map](https://ryanallen.com/voynich/)、2026-11-22 データ（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）、nablator, christopear, Shlomo1, EMZS, powder9 ほか、基礎の語座標は Voynichese Project（Apache 2.0）。矩形は上下左右の原写真を見て調整し、f56v 第1語は次語の座標と写真から新規設定。地図ファイルの同定は [入力照合コード](../round2-units/prepare.py)を参照。

