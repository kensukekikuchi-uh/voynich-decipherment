# R73独立点検：動物の口・根・札と、MNHN 326の書誌訂正

**判定：書誌は要訂正。原画判定・分母・語の比較未成立は再現。** 1914年目録の番号は526ではなく326。[Calamesの現行公式EAD、Tome II, record 129](https://calames.abes.fr/oai/oai2.aspx?verb=GetRecord&metadataPrefix=oai_ead&identifier=oai%3Aoaicalames.abes.fr%3A129) で該当書誌と現行棚番号、1487年の年代を確認した。ただしMNHNの指定3葉の原画像は依然未確認。f25vの接点から *Dracontea* や別名を読む根拠にはならない。元173件とは別枠。元パックを変更しない。

## 時代・台帳・画像を分ける

- [1914年目録の印刷65頁](https://archive.org/download/cataloguegnr021909fran/page/65/full/pct:35/0/default.jpg) の原画像（既存のSHA検証済み、原寸2115×3420）。左欄 xyxy=(90,1700,430,2590) で、*Icones plantarum* の番号325の初字と末字は別の活字。「Recueil de dessins coloriés de plantes, d'origine italienne」の先頭番号は**326**、W. Lewinは327。上のGuettardの行は323–324。 [同資料番号を使うPiotr Daszkiewiczの原調査、注47](https://rep.up.krakow.pl/xmlui/bitstream/handle/11716/990/PM522--Pobyt-i-badania-przyrodnicze--Daszkiewicz.pdf?isAllowed=y&sequence=4#page=41) も323–324。先頭3を5としたOCR系の数字を訂正する。旧目録はそこで16～17世紀、紙2＋110葉、310×220 mmとする。
- 所蔵館 [MNHNの案内](https://www.mnhn.fr/fr/collections-documentaires-archivistiques-et-artistiques) が指す Calames の公開 OAI-PMH を利用。ListSets が示す同館の集合は751059807、ListIdentifiersのoai_eadに識別子129がある。129内のコンポーネント PA2010827 は **現行 Ms Res 326、旧 Ms 326、1487年**。題名・イタリア語の注・紙2＋110葉・310×220 mmが旧目録の項目と照合できる。1487は現行の館メタデータであって、写本の年記を自分で判読した値ではない。1914年の年代との相違がなぜ生じたかは未確認。該当要素の正規化SHA256は authority.json。レスポンス時刻の変わるOAI外枠を除く。
- 同EADにデジタル公開の館リンク（MNHN_MS326）があるが、今回の公開HTTPS取得は403。旧URLに対するWayback Availabilityはスナップショットなし。Gallica SRUとBHLは今回の接続で403のため、両者に画像が「ない」とはしない。[所蔵館の公開案内](https://bibliotheques.mnhn.fr/fr/politique-de-numerisation) もデジタル図書館NuMusがアクセス不能と記す。従って書誌は特定、図と見出しを同時に見られる f32r・f50r・f13r の原画像は未取得。未確認3件を陰性にも陽性にも加えない。
- [Thomas 2017年8月28日](https://voynichanalysis.wordpress.com/2017/08/28/an-herbal-with-snake-dragon-and-head-roots/) は f32r の葉に接する2体と *Erba Gengiana*、f13r の根近傍の図と *Ditanio Bianco*、f50r の別植物にも2体を報告。f50rの *Carlina* および葉への向きは [同人のフォーラム追記](https://www.voynich.ninja/archive/index.php/thread-1546-4.html) による。これらの具体的な字面・接点は上のカタログ確認からは分からず、同一人の二記録を独立画像に数えない。次に必要なのは、同館Ms Res 326の対象葉でラベルと図の両方を確認できる画像。

## Yaleの4面：接触と字の帰属を別判定

指定原画像をハッシュ検証後に再注視した。f25vを以前の匿名4枠でも見ており、初見盲検を追加しない。私の今回の観察は同じ撮影像上での再読であり、独立した物理証拠として加算しない。

| 面 | 口・葉、根の輪郭、札 | 採点範囲 |
|---|---|---|
|f25v|小図の左を向く口様線と緑葉先が原画 x≈2250, y≈2950 で接するように見える。かすれの小さな隙間・噛み動作は決めない。下の足が緑面の縁に重なるが、左の褐色根への連続線は確定できない。小図の内書き・指示線なし。|探索面。口は写真上の接触寄り、根接触は未判定。|
|f43v|褐色の曲がった輪郭が上端で茎・葉柄に連続。葉先と独立した口は識別不能。局所の札なし。|別面。口は除外。独立体ではないので、厳格形の条件は満たさない。|
|f55v|動物風の突起と左の太い根が一体の輪郭。右先端付近に緑葉先はない。上は本文行で線なし。|別面。接触なし、根との輪郭一体化あり。|
|f102r2|右折込上段の採点した小輪郭は、緑葉先にも太い褐色線にも隙間がある。折れの淡い別候補は体か判定しない。直結した札なし。下方2群は別の図群の近くで、上の動物へ接する線はない。|別面。採点した輪郭のみ接触なし。面の全図を陰性認定しない。|

- 明瞭な別面の指定輪郭では口–緑葉先の接触0/2。別面の総数3のうち1面は口不明で除外。さらにf102r2の淡い候補は独立した4件目に数えない。厳格形（独立した1体、口–緑葉先、体–根線あり、根と別輪郭）はf25vで未判定、別3面の指定形は各々既知の1条件以上が外れる。事前選定の小標本であり、属種の診断や未知図の網羅的陰性としない。合成判定の根拠は independent.json に各成分別に保存。
- 4面とも動物・接点に内書き、あるいは指示線がつくA級なし。探索と別面の両方が必要なので、語の比較は**適格0試行**であり「予測して0件命中」ではない。版ごとの役割数は独立実装で再現：f25v/f43v/f55vは各版P0のみ（7/16/12行）。f102r2はP0 15、Lf 2、LcはZL/RFが5、IT/VTが3。f102r2.21の koldarod は4版共通、.22はRFだけ odalydyry、他は odalydary。転写のLfは図の近くの植物断片札とされるが、それらを上部の小図の札とはしない。VTはITに依存する参考層で、4つの出典を別原稿として数えない。
- [d2kx固定版 §19](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/notes/PLAIN_ENGLISH_VISUAL_READERS_GUIDE.md#19-folios-f2r--f25v--why-illustrations-were-painted-first--how-scribes-jumped-over-plant-stems--) には右下の図の語呂解釈と、上側の葉を回る本文 .6–7 が別にある。図の語呂は著者説で、上側の本文を下側の札にすることはできない。ガイドが例にする綴りと順序も、採用4転写の当該切れ目の生文字列とはそのまま一致しない（.6の左端にqotoral/qokoralの差、ITはchoの後に分岐、.7の右側はorchaiin、VTは切れ目を明記しない）。独立JSONに原行を残す。著者の別転写・解読システム全体の反証ではない。

## 取得済み歴史対照の読み

- [Sloane 4016 f38rのBL公式画像](https://bl.digirati.io/images/ark:/81055/vdc_100165751215.0x00004d/full/769,1024/0/default.jpg) で、右の植物見出し *Dragontea* と左下の動物近くの *Draco magnus* を区別。口様線は緑葉先まで届かない。右下の長い小図は球根側で、緑葉先に向かう例ではない。ラテン語が読めることと、図の幾何学的位置だけで直接帰属できることは別。*Draco magnus* は明瞭に動物近くに置かれた字だが、内書きや指示線は見えず、Yaleに課した厳密なA条件の陽性対照ではない。同じ基準ならB寄り、既知の読める別名の陽性対照としてのみ扱う。Moleiro写真は同一葉、追加票なし。
- [MoleiroがAdd MS 22332 f54rと呼ぶCiboの写真](https://www.moleiro.com/en/press/how-to-draw-plants-in-the-middle-ages.py) は赤い見出しを *Dragontea magiore* と読む同時代植物名の比較資料。赤字の個々の連綿と重記された右上の葉番号は写真だけで外交的に固定しない。別の研究版も見出しの転記を *Dragontea magiore* と出す。植物に重なる龍・蛇は見えず、遠景の2人物は対象外。f25vの植物種を決定しない。
- [Egerton 747 f93v](https://commons.wikimedia.org/wiki/File:BL_Egerton_747,_f.093v.jpg) のSerpentaria近くに茎を巻く細い動物様輪郭、口が緑葉先に届く描線なし。事後探索例のため比較分母に足さない。Harleyの指定3箇所は原画像に入れず、目録と現物を区別する。全て図像・書誌・字面のみ。処方や効用の検証はない。

## 再現

元パックの SHA256SUMS は 7913f7f6d66aaf2218cf71708651ef29ef64bce0af73db99e4806049312e7665、元 results.json は 8a864a60ae4255bf84427dcc0e6700b5e9673840eb865fec6c1bf5358416fa9a。4転写を含む全14入力のSHAを確認して元 replay.py を実行し、結果JSONと完全一致。固定画像の照合箇所は元 OBSERVATIONS.md と LOCATORS.tsv。新しいJPEGや全EADは同梱しない。

1. 元パックで sha256sum -c SHA256SUMS と python -B replay.py --inputs /path/to/inputs | cmp - results.json。
2. 本パックで python -B verify.py ../round73-dragon-contact /path/to/inputs | cmp - independent.json。台帳の機械集計と転写の別実装であり画像認識はしない。
3. python -B authority.py | cmp - authority.json（公開OAI照会）。同じXMLを手元に保存している場合は --input で抽出のみ。ライブ台帳が更新されれば差分が出る。
4. sha256sum -c SHA256SUMS。
