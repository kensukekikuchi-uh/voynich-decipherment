# R55 独立点検：Clément / Macer の章と19面の照合

**判定：依頼範囲に重大な漏れなし。** R55の中心結論を、凍結原本の再実行と別実装、Macerの写真で確認した。著者の特定の19面探索で得られる完全一致は **cht / piper の1組だけ**で、位置は f48v と f28r。2面はこの対応を発見した材料であり、別の葉で読めた箇所ではない。1478年写本では f48v に割り付けられた Ruta 章の範囲に piper を確認できず、1482年版では実在した。異本に依存する。R55が扱うのは図と仮の語義の点検で、医学的利用には触れない。

## 元の資料と章

- [2026著者READMEの固定コミット](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/README.md#L66-L104) は Macer の句を添えて4行を例示。[同じ固定コミットの論文§3.4](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/PUBLICATION.md#L189-L204) は f48v の位置による読みが例示に過ぎないと明記。READMEの7候補表、論文§3.3の16 anchors、今回照合した phase2b の19面の出現検査は母数とルールが違い、互いの成功数に足さない。README索引には ZL v3b と書かれる一方、固定された内部JSONの _meta は primary ZL v2b。R55は内部と現在の版を区別している。
- [Choulant 1832のPDF47＝印刷p.31](https://api.worldherblibrary.org/pdf/De-viribus-herbarum-compressed.pdf#page=47) の67–68行、[Wellcome MS458 f1v–f2r](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0007.JP2/full/full/0/default.jpg)、[1482年Basel版PDF4](https://www.e-rara.ch/download/pdf/28639155.pdf#page=4) を照合。引用元の塩・こしょうの行と次行頭の mero は **Absinthium**（写本・印本見出しは Abſintio/Absintio）にある。行中に rutae/rute があっても Ruta 章ではない。引用から huic が落ち、mero はワインの語、著者がそこに当てた酢（acetum/aceto）ではない。Choulant校異は別行71の **vinum acre** を酢と説明するが、68行の mero に対する説明ではない。同じ版の75行の aceto も別箇所。一般的な材料の同義や属種でなく、引用の同定という限定の点検。
- [Wellcome蔵の1478年北伊紙写本の書誌](https://wellcomecollection.org/works/cfqd658f) 自体が、通常の77とは異なる78章・順序の異同を記録。現物の f5v–f6v で De Ruta の開始から De uiola への切替までを確認。Rutaには oleo、aceto、sale が目視できるが、該当範囲で piper を確認できなかった。章末で蛇を表す行の後に直接見出し De uiola が来る。行の末字は写本で acris 寄りで、1832校訂の atris と完全同字とはしない。
- [Basel蔵1482年ミラノ印本の書誌](https://www.e-rara.ch/bau_1/content/titleinfo/28639155)。PDF95の De ruta から96・97・98頁が連続。97頁の対応行では atris、次の行群が続き、[98頁](https://www.e-rara.ch/download/pdf/28639155.pdf#page=98) 上部の **piper** は次の見出し De spica nardi の前、Ruta 内。少なくともこの異同は確認でき、1478年版の1葉だけ見て印本の語の不在とみなさない。1478全78章の読み直しではない。
- 1478 f7r の Viola では acetum / aceto が oleum の前、f7v の DE ARISTOLOGIA 内の pipere の直後は m…ra（形の仮読に留保）。[1482 PDF48](https://www.e-rara.ch/download/pdf/28639155.pdf#page=48) のその箇所は pipere & mirra。**同頁の上部の aceto はこの見出しより前**。同じ画像面に両語が見えても、同じ章・文に続く根拠にはしない。R55の読者C（f28r、1482 PDF4、1478 f7v）は今回の点検者自身なので新規の盲検票にしない。
- 4例の著者配布ラテン本文で、指定された引用は文字通りにも i/j・u/v を同じにしても0/4。普通の文分けを代用した条件（同じ文、指示順、間10語以下）も0/4。対応章に指定2語が両方あるだけなら3/4、章内どこかで指示順は1/4。ここでの0は公刊の引用・指定位置に限り、Macer全伝本の当該材料の不在や写本の翻訳が不可能という証拠ではない。同一のラテン著作の異本を、独立した解読成功として扱わない。

## 同じ写真からの転写と、同じ統計からの探索

- 照合4行はR55の各版で一致。f48v.10は IT/VT で著者の行全体と一致、ZLは okar,ar を分けると一致する。R55指定RF1b-eでは拡張文字を残し不一致だが、**同じ転写の別投影 RF1b-er** では行全体が一致し、行全体は1/4から2/4に変わる。指定2語が同順に同じ行にある判定はどちらでも3/4。これは版/表示の感度で、原筆の独立票や語義の新証拠ではない。f48v.8の著者綴り二つが普通の転写では揃わない点はそのままで、root一致と完全なEVA行一致を混ぜない。
- 著者の抽出コードを**実行せず**、固定した辞書とデータから別のビット集合実装で再計算。100の候補中81は最初に該当する章名なし。19面はすべて異なる面、章は16種類。章名の部分一致・同名上書きを再現した。これらは植物の同定を保証しない。比較候補はroot135列×ラテン17列。ラテン17には辞書の別分類 P_adeps も含まれ、原著が落とすのは Q_。完全一致は1組で双方1列ずつ。ある2面同士だけを前もって指定できた場合の 1/171 はこの探索の p 値ではない。発見2面を除いた17面では両方0件で陽性の別面予測を検査できない。
- **元の置換結果を全度数で独立再現。** ラテン側の19行を一括で置換し、各成分の面数と成分間共起を保つ。99,999回中どれか1組以上は70,131回、+1補正0.70132。期待組数 1.049644。最初から同じ章に割り付けられた Plantago 2面・Thus 3面を固定し、残る単発の14面だけを置換した追試でも **54,115 / 99,999（+1補正 0.54116）**。元の帰無モデルとは別の事後感度であり、他の候補探索や植物の割付誤りを補正するものではない。
- **異本を反映する局所感度**として、他を変えず Ruta に割り付けた1面の piper だけを「なし」にすると、piper の支持が f28r の1面となり、元の2面以上条件から除外。完全一致は0組になる。これは1478写本全19章の再採点ではなく、その1セルだけを入れ替えた結果。

## 再計算

凍結 R55 の6ファイルと公開入力のSHAを確認。原本の audit.py を全入力検証ありで実行すると原結果と同一。recount.py は元実装をインポートせず、固定zipの各バイト列を検証し、別のビット集合の計算と2つの帰無比較を実行する。loci.py は本文行、転写投影の感度、校訂由来データの4引用の別照合。外部のプログラムは実行していない。

~~~sh
sha256sum -c SHA256SUMS
python -B recount.py ../round55-clement-macer /path/to/public-cache | cmp - recount.json
python -B loci.py ../round55-clement-macer /path/to/public-cache ../calendar/RF1b-er.txt | cmp - loci.json
~~~

原典・画像の位置は [WITNESSES.tsv](WITNESSES.tsv) にあり、各ファイルのSHAと公開URLはR55の sources.json を参照。原図／原本は同梱せず変更もしない。
