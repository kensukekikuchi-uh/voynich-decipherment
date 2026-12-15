# 55　薬草書 Macer の「こしょう」は、字列 cht の意味を固定するか

**いいえ。** 著者の19面の集計を再現すると、出現する面が完全に一致し、双方の候補が各1つに絞れるのは確かに **`cht` と piper**。しかし該当するのは f48v と f28r のわずか2面で、両方とも仮説の材料。しかもラテン語側を1478年の現存写本に替えると、片方はその語の前に次の章に移る。提示された「こしょう→酢」等の順序を、対応するラテン語の文として確かめることはできなかった。

[Clément らの4例](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/README.md#L66-L104) は[同梱論文 §3.4](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/PUBLICATION.md#L189-L204) で f48v の線形な読みに別資料での裏付けがないと明記した例示。ここで検査するのは提示された箇所・語形・引用・統計で、確定訳を主張したとして批判するものではない。史料上の語の同定のみ扱う。事前固定と既知情報は [PLAN.md](PLAN.md)。

## 何が実物にあるか

左は README で強調された2語。右は著者配布の [Macer 77章本文](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer_complete.json) の対応章を、著者の語形辞書で照合した結果。EVA は便宜転写。章・行番号はこの配布版。

|MS 408、EVA|4版の行全体一致|ラテン語での予想|対応章の実際|
|---|---|---|---|
|[f48v.10](https://collections.library.yale.edu/iiif/2/1006169/full/full/0/default.jpg) chtol / cthey|IT・VT|piper → acetum|7 Ruta：aceto が2回、**後で** piper。逆順・別文|
|[f48v.8](https://collections.library.yale.edu/iiif/2/1006169/full/full/0/default.jpg) chkedy / otolychdy|なし|oleum → sal|7 Ruta：oleo の後で sale はあるが別文|
|[f9v.2](https://collections.library.yale.edu/iiif/2/1006093/full/full/0/default.jpg) chkaiin / cthor|ZL・IT・VT・RF|oleum → acetum|40 Violae：acetum / aceto は oleum より前|
|[f28r.4](https://collections.library.yale.edu/iiif/2/1006128/full/full/0/default.jpg) chtol / cthol|なし|piper → acetum|41 Aristolochia：pipere の後は没薬を表す形。酢の形なし|

- 特定2語を同じ行に同順に見出すだけなら全版3/4。必ずしも隣接せず、f48v.10 の2語間は ZL に図による中断もある。行全体は ZL 3b と RF 1b 拡張が1/4、IT 2a と VT 0e が2/4。ZL の弱い空き `okar,ar` を別語とすると f48v.10 も通る。著者の ZL 2b 由来とされる別データでは1・3番目が行全体一致。転写版同士を独立の4票とは数えない。
- f48v.8 はどの版も第2語 `chkey`、第7語 `otoly` に続き `chey` が別にある。示された2語の原綴りは双方ともこの行にはないが、[7項目の表](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/README.md#L147-L159)を**収録された root にだけ**当てれば `chk` と `otoly` は回収でき、間に `yk` も入る。同様に f48v.10 の第4語も `yk`。表は動作する解読器そのものではない。[同梱スクリプト](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/final_hypothesis_decode.py#L42-L82)の当該辞書には前5項目しかなく、別判定が先にある。公開した仮説表とコードでの出力を混同しない。
- 4つのラテン語の引用は、途中省略を認めても残りの断片が同順で全て揃う例 **0/4**。3番目の前半は実在するが後半はない。原文どおりの引用ではなく要約と見ても、明記の2語が対応章に共存するのは3/4、章内同順は1/4、同じ文中で順序一致かつ間10語以内は**0/4**。全章で一律に -que と -ve を外してもこの判定は変わらない。`.` `;` `!` `?` での切断は近代校訂の編集上の規則で、中世の原句読法ではない。

## 「別の章で別の語」を確認する

第1例の引用にある句は、[1832年 Choulant 版、印刷 p.31、詩行67–68](https://api.worldherblibrary.org/pdf/De-viribus-herbarum-compressed.pdf#page=47)で **3 Absinthium** にあり、Ruta ではない。語列は `… huic salque piperque / Cumque mero`。README の引用では huic が落ちる。**mero は merum（ワイン）の奪格で、酢の aceto と別**。[植物ラテン語辞典](https://www.mobot.org/mobot/latindict/keyDetail.aspx?keyWord=wine) 参照。近くに実在する acetum は別文。単に別の頁に同じ材料名があったという話ではない。

- [Wellcome MS 458、北伊・1478年](https://wellcomecollection.org/works/cfqd658f)、[f1v](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0006.JP2/full/full/0/default.jpg) 下部の見出しは De Absintio、[f2r](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0007.JP2/full/full/0/default.jpg) に同じ塩・こしょうの略記と次行冒頭の mero。独立の [1482年ミラノ印本、Basel 蔵](https://doi.org/10.3931/e-rara-105899) も [PDF4頁](https://www.e-rara.ch/download/pdf/28639155.pdf#page=4) の同じ見出しの下にこの句がある。これで語・章の取り違えを近代の電子版の異同だけで説明するのは難しい。
- ただし**別の場所での語の有無は系統に依存**する。1478年写本 [f5v](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0014.JP2/full/full/0/default.jpg) で De Ruta 開始。[f6r](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0015.JP2/full/full/0/default.jpg) から [f6v](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0016.JP2/full/full/0/default.jpg) に油・酢・塩の形はあるが、校訂の313行に相当する句のすぐ後で De uiola に移る。その句の末字は写真では acris とも見え、字面の同一を主張しない。[1482年印本 PDF95–98頁](https://www.e-rara.ch/download/pdf/28639155.pdf#page=95) には Ruta の続きがあり、323行相当の piper が実在する。
- [1478年 f7r](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0017.JP2/full/full/0/default.jpg) の Viola でも油は酢より後。[f7v](https://iiif.wellcomecollection.org/image/b19209113_ms_458_0018.JP2/full/full/0/default.jpg) の DE ARISTOLOGIA は pipere の直後に別の m…ra 形。[1482年印本 PDF48](https://www.e-rara.ch/download/pdf/28639155.pdf#page=48) も同じ並び。したがって著者がこしょうを根拠にした2面のうち、**1478年写本で同じ章にこしょうを確認できるのは1面分**。同写本の全19章を新たに採点したのではない。1478年写本を MS 408 の直接の原本とも仮定しない。
- 委託した個別の目視と異読は [READERS.md](READERS.md) に限定して保存。写真は独立した文献証人だが、同じ著作の異本なので、独立した解読成功数として加算しない。

## 19面での「唯一の一致」がどれくらい生じるか

[登録済み探索の原集計](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/macer77_fingerprint.json) と、著者の [探索方法](https://github.com/CorwinFrPerso/Voynich/blob/953a6acb42ea2990f59802c83577cc7a3af57b7f/project_hope/session_14/phase2b_fingerprint_macer77.py) を別々に検算した。保存済みの77章の成分集合は77/77再現。仮の植物100面中81面は対応章なし。残りは19面（すべて薬草部 H）で、割り付けた異なる章は16。学名・通称由来の長さ4以上の断片と章名の双方向部分一致の最初を採る。Elleborus は同名章56→57へ上書き。例えば f34v と f6v は通称中の **plant** が Plantago と一致し、f6r・f93r・f27v は Acanthus 等の語尾 **thus** が Thus と一致する。字面では再現しても、同じ植物だという独立した根拠にはならない。

MS 408 の root は2字以上・全体3回以上、対象面で指定18語形を除き、両側とも対象2面以上。135種類の root と17種類の成分について、有無の19桁が同じで、その形が双方各1候補となる組を数えた。著者集計どおり1組。少なくとも片方がある面の内訳は次の通り（README の別集計と混ぜない）：

|仮説|双方|rootのみ|成分のみ|
|---|---:|---:|---:|
|cth / acetum|9|4|4|
|yk / mel|6|5|3|
|cht / piper|2|0|0|
|shocthy / mastix|0|2|0|
|shotch / nigella|辞書対象外|—|—|
|chk / oleum|3|3|0|
|otoly / sal|2|0|3|

- `cht` はプロジェクト全体で36回。この19面では2面を除くと両側とも0で、陽性の予測を別面で試せない。接語を外す感度でも唯一の組は変わらない。
- **特定**の2面対2面の組を最初から指定できたなら 1/171。しかしこの探索には、2面だけに現れ、その出現集合が他候補と重複しないものだけで root 42種、ラテン側4種ある。
- 毎回ラテン側の19行を一括で無作為に並べ替えた。各列の頻度・成分同士の共起を保ち、どこかで少なくとも1組が得られたのは **70,131 / 99,999**（+1補正 p=0.70132）。期待組数の理論値は、各支持面数 k ごとに双方の一意集合数の積を 19 choose k で割って足した 1.04964。模擬平均 1.05198。全体探索での1組は珍しくない。これはこの19行を交換可能と置いた特定の比較用モデルで、解読の正誤確率ではない。他の植物割付・辞書・探索法を全て補正した値でもない。

## 再計算

Python 3.12 標準ライブラリのみ。このディレクトリで実行。初回は公開資料を `sources` に取得してハッシュ照合し、不一致では中止する。既存資料は `VOY_MARG_DATA` で指定可。巨大な画像とPDFを省略するのが `--numeric`。外部のプログラムは実行せず、固定した辞書リテラル・JSON・文字列だけを解析。数値は写真の目視を再現・置換しない。入力の版・リンク・ハッシュは [sources.json](sources.json)、全行の比較・分母・乱数出力は [results.json](results.json)。

```sh
sha256sum -c SHA256SUMS
python3 audit.py --get --numeric > check.json && cmp check.json results.json
# 写真・校訂本も同じバイト列か検査する場合
python3 audit.py --get > check-full.json && cmp check-full.json results.json
```

`parse_full_macer.py` が元に挙げる [Wikisource](https://la.wikisource.org/wiki/De_viribus_herbarum) 自体の現在版ではなく、指定コミットで章分けされた現物を数値の基準にした。収録したのは独自集計・短い異読記録のみ。全写真・本文・外部スクリプトは同梱しない。
