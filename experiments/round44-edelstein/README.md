# ヴォイニッチ手稿の蟹座は『宝石』65番寓話の挿絵を写したのか

**ベルン写本で「尾の節に脚が付く1匹」は再確認できた。ただし、この特徴は寓話以外の『自然の書』にもある。比較した4枚の寓話図には、手稿の2匹と図全体をそのまま写し合わせられる例はなかった。文字の解読は0語。**

2026年の[提案](https://www.voynich.ninja/printthread.php?tid=6349)は、手稿f72r3の甲殻類2匹と、Ulrich Boner『Der Edelstein』65番寓話の親子を結び付ける。狭く検査したのは、同じ2匹を描いただけでは一致と数えず、体の配置、後部の節への脚の付け根、2匹の間の線がそろうか。Aでベルンと手稿を読み、閾値・比較頁は先に固定した。Bで同寓話の3枚、Cで同手稿の魚座を照合した。Frankfurtは後から選んだ、別ジャンルの陽性対照。図の比較方法を再現したもので、新しい暗号鍵や図像の発見ではない。

## 観察結果

| 原画 | 比較の位置づけ | 確認したこと |
|---|---|---|
| [Yale MS408 f72r3](https://collections.library.yale.edu/iiif/2/1006203/full/full/0/default.jpg) | 蟹座の基準 | 逆を向いた2匹が上下に並ぶ。上側には後部に複数の脚。下側の後部境界と、中央の長い弧が両方の口に結び付くかは保留。 |
| [Bern p.104](https://www.e-codices.ch/en/bbb/Mss-hh-X0049/104) | 提案の主例 | 右の1匹に該当する脚が見える。2匹は同じ高さで向き合い、両口の間に独立した線はない。 |
| [Heidelberg Cpg794 f.50r](https://digi.ub.uni-heidelberg.de/diglit/cpg794/0105) 約1415年 | 別葉 H4 | 体軸が斜めに離れ、どちらにも基準を満たす後部2本はない。 |
| [Heidelberg Cpg314 f.35v](https://digi.ub.uni-heidelberg.de/diglit/cpg314/0108) 約1443–47年 | 別葉 H2 | 上下逆向きだけは一致。脚が節へ入るかは上側の読者間で割れ、下側はなし。両個体間を横断する線なし。2022年以前に挙げられていた比較箇所。 |
| [Wolfenbüttel 2.4 Aug.2 f.34v](https://diglib.hab.de/mss/2-4-aug-2f/start.htm?image=00070) | 別葉 W1 | 2匹とも右上へ向く。後部への歩脚2本と動物間の線はない。 |
| [Yale MS408 f70v2](https://collections.library.yale.edu/iiif/2/1006200/full/full/0/default.jpg) | 同一写本の別葉 | 2匹が上下逆向きに並ぶ構図は魚座にもある。ただし細い線は各々が別の星へ向かい、両口を直接は結ばない。 |
| [Frankfurt Ms. Carm.1 f.169v](https://sammlungen.ub.uni-frankfurt.de/msma/content/pageview/1971928) 約1440年 | 別ジャンル・既知陽性 | 『自然の書』の水辺に甲殻類1匹。小さい付属肢2対以上が、胴甲より後ろの明瞭な節に付く。2018年の[指摘](https://herculeaf.wordpress.com/2018/09/12/laubers-buch-der-natur-bull-and-crayfish/)を原画で再確認。 |

Bの実測3枚中、上下逆向きは1枚、確定した全条件一致は0枚。H4/W1は配置で脱落し、形が最も近いH2でも中央をつなぐ線の構造が異なる。「今ある4枚のどれかをそのまま形を保って写した」は支持されないが、同寓話の別の失われた型、図柄を変えた借用、同時代の共通素材は未判定。Bern由来を否定する一般定理でも、文字の言語・制作地を推定する独立した証拠でもない。

[バーゼルAN III 17](https://kdih.badw.de/datenbank/handschrift/37/1/2)（約1420年）は、[ベルン写本の公式目録](https://www.e-codices.ch/de/description/bbb/Mss-hh-X0049)では65番の本文はf.22rにあり挿絵が欠落。原画で未照合かつモチーフは判定不能、分母に入れていない。任意のBnF対照2葉も画像未取得のため除外。羊皮紙の分析年代は文字や下絵を描いた日の直接測定ではない。H2・Bern・Frankfurtの現存本の日付だけで借用の向きを確定できない。共通の脚位置が寓話以外にもあることは確認したが、寓話の外で「2匹」がどの頻度で描かれるかは測っていない。

## 再現

1. SOURCES.tsv の7画像を取得し、解像度・SHAを確認する。Bernだけはページの Download → JPEG maximum size の公開操作で同じ画像IDを選ぶ。W1は表示欄の 00070 / 34v を確認。座標は各の JPEG 版に依存する。
2. 表の xywh で切り出し、OBSERVATIONS.md の位置を見る。各図を全頁と比較し、前側の大きなはさみとその小付属肢、別の触角、尾扇を分ける。厳密な口接点は仮補完しない。3枚は資料名を伏せた2番目の読者でも見て、割れた2項目は保留にした。
3. PLAN-LOCK、A-B-LOCK、EXPLORATORY-LOCKで段階文書を確認。python3 read_scores.py の結果は RESULT.json。これは凍結した目視票の再集計器で、自動画像認識や確率推定ではない。SHA256SUMSに全テキストとスクリプト（原画は未同梱）のハッシュを収載。
