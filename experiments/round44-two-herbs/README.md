# 第44段　植物名が「当たった」2面を原図・転写・生成規則へ戻す

**Ruckman のプログラムが2面を選ぶところまで再現した。2つの植物名が手稿に書かれているとは確認できなかった。** 1件目は合成ラテン語の一つのひな型から生じる単語の並び、2件目は不明な接辞の扱いと分かち書きに依存する。そもそも1件目の植物の同定は、指定された研究者の公開図表の一つと合わない。

## 何を再現したか

[Ruckman 公開版の記録](https://github.com/mruckman1/voynich/blob/59472f00905ad923258bf529ea1420b35694ffa3/METHODOLOGY.md#L720-L731)の **f90r1 → achillea** と **f96v → ruta** だけを先に固定した。これは著者が事後に報告した成功例の点検で、未知の面を先に予言した試験ではない。[論文](https://mattruckman.com/papers/voice-but-not-the-song/voice-but-not-the-song.pdf#page=1)も解読の証明とはしていない。

* [Phase 13](https://github.com/mruckman1/voynich/blob/59472f00905ad923258bf529ea1420b35694ffa3/src/voynich/phases/phase13.py#L53-L124)の既定の簡易経路を別実装。著者が別途作成した可能性のある Phase 12 保存ファイルを読み込む経路は対象外。対応表や転写、語彙、ひな型の定数を直接調べ、外部のプログラムは実行していない。
* 既定の ZL で、プログラム上のA群114面・10,791位置。このうち植物同定と照合名が揃う22面で2面だけが一致した。[公刊手順のランダムな再割付け](https://github.com/mruckman1/voynich/blob/59472f00905ad923258bf529ea1420b35694ffa3/src/voynich/modules/phase13/illustration_correlation.py#L301-L356)まで再現した。seed=42、全114面から重複なく22面分を選ぶ1万回中、0面5,196回、1面3,861回、2面866回、3面73回、4面4回。2面以上943回、0.0943で著者の0.094と丸め一致。再割付けでは完全一致以外に語幹の一致も数える。解読の正しさの確率ではなく、同じコード仮説の追試である。
* 公開版は転写の読めない字や弱い空きの一部を削除し、IVTFFの非本文位置も一部含める。照合位置は行内1始まり、全ページ内通しの添字はJSONの number 欄が1始まり、left_i/right_i は0始まり。表記は音価でなく比較記号である。

## 1. f90r1 の achillea を選んだのは何か

[Yaleの三つ折り画像](https://collections.library.yale.edu/iiif/2/1006235/full/full/0/default.jpg)の中央部、第5行9群目。ZL・RFの表記は kchol、ITの表記は keol。それぞれ高い柱の後の低い横線の扱いが異なるが、同じ K-L 形に落ち、別実装ではいずれも achillea が出る。これは逆に、**出力が揃うことが綴りの確定にならない**例である。

|判定段階|内訳|
|---|---|
|語形だけで可能な位置|当該面4/68、他21面すべてに計148/1,977。初回の接辞除去後に残るものは当該面では0。|
|未解決を再判定|対象面34番目だけが採択。語全体から achillea, cola, colli, oculi が競合。|
|左・右の根拠|11位置前の chockhy に仮置きされた quia と、4位置後の otchol に仮置きされた coque を使用。実際に隣接する2語ではない。右による加点は4候補全て0。左も achillea のみ2/140、他3語は0。|
|連鎖の出所|学習列50,027語の該当2対は、いずれも同じ合成文ひな型 _template_recipe_first の中。異なる医学原本による2例ではない。|

語彙も頻度も変えず、このひな型に触れる遷移だけを外すと当該位置が未決になる。前後の参照を各3語以内に限っても未決。実在ラテン語の段落内に限った遷移を2種類、別々に入れても未決だった（history.json）。これは機構の感度であって、新しい有意差検定ではない。

**図の出典にも問題が残る。** [公刊の正解表](https://github.com/mruckman1/voynich/blob/59472f00905ad923258bf529ea1420b35694ffa3/data/json/botanical_identifications.json#L336-L348)は Sherwood を出典とし確信度を低とする。しかし、同じ青い頭2つと中央下の根を描いた [Sherwood図112](https://web.archive.org/web/20221229183449id_/http://www.edithsherwood.com/voynich_botanical_plants/images/plant89vmiddle_tp.jpg) は [同表13頁](https://web.archive.org/web/20250304091405id_/http://www.edithsherwood.com/voynich_botanical_plants/plant_list.php?page=13)で「89v middle」、Actaea spicata である。同表の90r図113の方は、枝に多数の細葉と花が3つある [別の面 f90v2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006236) に対応する。これは番号のずれだけでなく、**図を同じものに揃えても名前が異なる**。Sherwood の全著作に他案がないとの結論ではない。どちらの名を正しいとも扱わない。

## 2. f96v の ruta には、空白と二つの未登録接辞が効く

[Yale f96v](https://collections.library.yale.edu/iiif/2/1006245/full/full/0/default.jpg) 第7行。冒頭の明らかな1群の右側。既定の転写処理では1語 choraryctol。cho と ol を除くと中央 raryct が R-T 形になる。当該面で到達可能なのはこの1/54、他21面では6面に計6/1,991。

[初回得点規則](https://github.com/mruckman1/voynich/blob/59472f00905ad923258bf529ea1420b35694ffa3/src/voynich/modules/phase12/budgeted_csp.py#L147-L177)は、接辞があるのに表が引けないと、空文字で始まる・終わるかを判定する。どんな語でも両方が真になるため、両候補とも採択閾値20に既に達する。あとは訓練列の出現数、ruta 30対 ortu 1。最終得点20.00059968対20.00001999。実際、22面中の ruta 出力4件はいずれも両接辞が未登録で、表す図が別々の4面に出た（reproduce.json）。不明な接辞に点を与えないと f96v は未決、頻度の微小な加点だけを切ると同点時の辞書順で ortu になる。

|転写|第7行の対象部分|再計算|
|---|---|---|
|ZL|chorary{cto}l|ruta|
|RF|chorory,{cto}l（弱い空きは削除）|ruta|
|IT|chor.ory.ctol|出ない|

[旧転写比較の第7行](https://www.voynich.nu/q17/f096v_tr.txt)も H・F が最後の高字の前で分ける。ZLのほかの条件を変えず末尾 ctol だけを分けても消える。原画だけを見た別のAI読者2者はその空きを明瞭1、曖昧1とした。したがってITが正しくZLが誤り、とまでは決められない。[Sherwood 図124](https://web.archive.org/web/20230621202500id_/http://www.edithsherwood.com/voynich_botanical_plants/images/plant96v_tp.jpg)は[表14頁](https://web.archive.org/web/20230621202458id_/http://www.edithsherwood.com/voynich_botanical_plants/plant_list.php?page=14)で Tamus communis。今回の正解表の出所は multiple とだけあり、同じ図に Ruta graveolens を与えた元の複数資料はその欄だけでは特定できない。

## 3. 実在の語と、原画の意味を分ける

[1531年刊ラテン語版の2頁](https://api.digitale-sammlungen.de/iiif/image/v2/bsb10147813_00030/full/1500,/0/default.jpg)上部、4列の最右、第4行に Ruta. がある。独立に切り出した読影でも一致。言葉自体は実在する。しかし [Arabic and Latin Corpus 0.4.0](https://doi.org/10.5281/zenodo.21065898)（D. N. Hasse 編、CC BY-SA 4.0）Abeng_SimplMed／Avic_Canon の本文には ruta が37／64件あり、同じ R-T に縮む小文字 a–z の語形はそれぞれ40／75種。辞書の2候補は言語の全候補ではない。同列の achillea、millefolium、millefolii の完全一致はこの2本の本文・見出しでは0。Avic_Canon の見出しに別綴り rutha が2件あるが、主条件に入れない。本文は同一段落内のみ、改行の分綴を連結し注記と corr は除外、見出しは別集計。これは中世に語が存在しなかったという判定ではない。

追加の出典対応は [Sherwood図97](https://web.archive.org/web/20221229183614id_/http://www.edithsherwood.com/voynich_botanical_plants/plant_list.php?page=11) のf53r（Achillea の別種）では、1か所の K-L は未解決で全56位置中の語の出力0。[図89](https://web.archive.org/web/20221229183620id_/http://www.edithsherwood.com/voynich_botanical_plants/plant_list.php?page=10)のf48v はB群のため対象外。これらは事後の参考比較であり、独立した正解札ではない。以上から2語とも解読辞書に採らない。図と植物の同定が独立し、前後の仮置きや空欄の加点なしで、別の未使用箇所を同じ読みで予測できることが次の条件になる。

計算手順・入力・確認範囲は [NOTES.md](NOTES.md)。
