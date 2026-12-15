# 既刊の解読案で、同じ単語を別のページにも見つけられるか

**字形は追える。読みと訳は別の問題だ。** G. Cheshire が2019年の論文と付属の方法説明で、同じローマ字列を示した5箇所を調べた。文字表から先に予測した4字は5箇所とも確かにある。ただし次の語と一続きに、境界も込みで確認できるのは3箇所。さらに、後の別稿を照合すると、**同じ2語が並ぶ別の薬草図で、両方の語の訳が変わっていた**。その確認は [独立の続編](../round7-omor-pairs/README.md) にまとめた。これは音価も原言語も検証したことにはならない。

## 1　何を先に決めたか

[Cheshire の受理稿＋末尾の Method Paper、大学公開版](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf) の説明文は先に読んだ。ここでの5件は掲載例を再現できるかの検査で、未知の答えを発見した5件ではない。PDF p.48 の変換表と [EVA 対応表](https://www.voynich.nu/img/extra/eva01.gif) から、o→o、m→t、r→l を固定した。EVA は現代の記号名で、t が「ト」と読めるわけではない。2つ輪の高い文字を1つ輪にする場合、また末字の形を変える場合を区別するため、okol・otor を対照とした。方法説明の印刷に従い後ろの語も固定した。字と境界の予測は PLAN.md、比較対象外の全行は forecasts.tsv。ハッシュは作業中の記録であり、公的な事前登録ではない。

## 2　掲載例を同定した結果

| 出版物上の位置 | Yale の原稿と転写座標 | 予想した隣接形を、その位置で確認した結果 |
|---|---|---|
| [図32、説明は次頁](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=17) | [f77r 上](https://collections.library.yale.edu/iiif/2/1006212/full/full/0/default.jpg) .5 と .6 | otol と dchdy は彩色した管の左右の別ラベル。2つの綴りはあるが、これを文と読む根拠ではない。 |
| [図36](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=21) | [f23v](https://collections.library.yale.edu/iiif/2/1006119/full/full/0/default.jpg) .1 | otol.ol の2語。図の表記は「19, left」だが、放射状の青い花、左右の枝、冒頭の別の2群 podairol と odaiiily が f23v に一致。[19r](https://collections.library.yale.edu/iiif/2/1006110/full/full/0/default.jpg) と [19v](https://collections.library.yale.edu/iiif/2/1006111/full/full/0/default.jpg) の絵ではない。両方の葉を予測対象外とした。 |
| [図45](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=29) | [f85v＋86r 折込](https://collections.library.yale.edu/iiif/2/1006231/full/full/0/default.jpg)、fRos.45 | 画像右上の円の下、180°回転。otoldy で、最初の4字と最後の2字の間に確定境界なし。IT にはこの面の転写自体がなく、ZL と補助版 RF で照合。 |
| [方法説明・行5](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=44) | [f53r](https://collections.library.yale.edu/iiif/2/1006178/full/full/0/default.jpg) .5 | otol.cfhy の2語。先行する別の語には転写の異同あり。 |
| [同・行9](https://research-information.bris.ac.uk/ws/files/201563069/Full_text_PDF_accepted_author_manuscript_.pdf#page=44) | 同 .9 | otol.chol の2語。 |

予測位置で対照の2形はいずれも0件。単独4字は4/5、境界を無視すれば5/5。同じ転写行内の2語は3/5、境界だけ外せば4/5。残り1件は2か所のラベルを連結しないと成立しない。表裏ともに f19、23、53、77 と折込全体を除いた ZL の4,870行では、独立の otol は60回（58行）、境界を外せば173回。対照は独立で61回と29回。5つの予測した2語は上表順に0、0、0、0、6回、IT も同じ。低頻度の語を後から選んだという理由での有意性は主張しない。全条件は residual.json 参照。

## 3　別稿も読めるか

予測を全行分保存してから、著者の植物解説を開いた。各稿の JPEG 番号・挿絵の特徴・行数と番号付き解説を照合した。[第3稿](https://www.academia.edu/40805336/Plant_Series_No_3_Manuscript_MS408_Nymphaea_alba) は f2v 8行、[第4稿](https://www.academia.edu/40935442/Plant_Series_No_4_Manuscript_MS408_Euphorbia_myrsinites) は f3r 20行、[第5稿](https://www.academia.edu/41260989/Plant_Series_No_5_Manuscript_MS408_Hesperocodon_hederaceus) は f3v 14行、[第6稿](https://www.academia.edu/41594847/Plant_Series_No_6_Manuscript_MS408_Andromeda_polifolia) は f4r 13行、[第10稿](https://www.academia.edu/43403603/Plant_Series_No_10_Manuscript_MS408_Crepis_vesicaria) は f6r 14行。計69行にどちらの転写でも独立した otol はなかった。著者の本文ローマ字表記でも独立の omor は0。**的中させる機会が0で、69回成功とは数えない。**

別稿の表記を見る前に追記した補助検査（HOLDOUT.md）では、内部の otol は2件あった。f3r.18 右端 otolom に著者の o’morosa、f6r.2 右端 chotols に é’om と ors。アポストロフィ、解説用括弧、空白まで外せば字順は合うが、どちらも独立の語を取り出したことにはならない。対照の okol は f3r.5、.16、.20 の3件で omor はなし。.16 はZL・IT が qokol、RF は qokal で異読があるので、一律に著者の読み違いとは言えない。

## 再検証

- [転写資料と由来](https://www.voynich.nu/transcr.html)。[ZL](https://www.voynich.nu/data/ZL3b-n.txt)、[IT](https://www.voynich.nu/data/IT2a-n.txt)、[RF](https://www.voynich.nu/data/RF1b-er.txt) の該当版を同じフォルダに置き、このディレクトリで下記を実行。追加データ配信やウェブアクセスはしない。両主転写は同一原稿に対する注釈で、独立の写本ではない。括弧異読・合字・欠損は補わず、raw でも区画中断と改行は越えない。author.tsv は原稿ローマ字欄を目視した判定。coding.py はその記録の再構成で、目視を代行しない。
- images.tsv は [Yale University Library, Beinecke MS 408](https://collections.library.yale.edu/catalog/2002046) 原画像上端左からの x,y,幅,高さと回転角。該当6画像のSHAを照合。座標選択・画像ID照合には [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/glyph-map.html) 2026-11-22版（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)、協力 nablator、christopear、Shlomo1、EMZS、powder9、元座標 Voynichese Project / Apache 2.0）を参照し、範囲を拡張、または図と照合して新規に指定した。原画像・論考本文そのものは再配布しない。

```
python -B predict.py INPUT
python -B coding.py
python -B audit.py INPUT
python -B images.py INPUT/glyph.zip
sha256sum -c FORECAST.sha256
sha256sum -c SHA256SUMS
```

