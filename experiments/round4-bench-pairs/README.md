# 隣の図の札は「横棒を重ねる／右に続ける」だけで同じになるか

**同じ綴りと扱ってよい根拠はまだない。** きっかけの見開きを除くと、違いがちょうど一つの組は離れた植物図に1組だけ。隣の図では0組だったが、決めておいた文字数と位置を満たす比較候補自体が0組だった。「隣では起きない」とも言えない。

## 発見と写真（得点外）

[Yale MS 408 f67vの全体](https://collections.library.yale.edu/catalog/2002046?child_oid=1006195)で、右の太陽図の外周12札の一つ [f67v1.9・上下逆](https://collections.library.yale.edu/iiif/2/1006195/3740,2630,330,235/full/180/default.jpg) は EVA の `ockhosam`、左の四隅に顔のある図の [右下 f67v2.22](https://collections.library.yale.edu/iiif/2/1006195/2140,2397,280,143/full/0/default.jpg) は `okchos,am`（IT、RFは切れ目なし）。`ckh` と `kch` 以外の字は同じ。向きも違い、対象の中心は概ね (3930,2740) と (2280,2480)。間隔約1,670画素は画像全幅5,059の約1/3で、折り目を挟んで隣り合う2単語ではない。EVAは字形を英字で記録する方式で、ここでの k は発音の提案ではない。

2014年の画像では前者の縦棒の左下に小さな点が見える。[2004年と2014年の画像提供元の説明](https://www.voynich.nu/gallery.html)に基づき、[旧画像A（上下逆）](https://voynich.jasondavies.com/f67v2_f67v1/5/16/22.webp)と[旧画像B](https://voynich.jasondavies.com/f67v2_f67v1/5/14/12.webp)でも照合。Aでは左に小さい鉤のような跡。Bでは左にその鉤はなく、縦棒の右に弧が続く。Aの横線が両縦棒を途切れずに横切るか、筆順がどうかまでは断定しない。[f67r2.73–74](https://collections.library.yale.edu/iiif/2/1006194/3327,2755,648,250/full/0/default.jpg) の赤い2語（ykchey）と下の qockhy、[f68r2.3–4](https://collections.library.yale.edu/iiif/2/1006196/3200,520,540,222/full/0/default.jpg) の okchol と下の qoeeckhy、qockheol ではより判別しやすい。対照箇所の位置検索だけに [Ryan Allen の文字位置データ](https://ryanallen.com/voynich/glyph-map/glyph-map.zip)を使用。採点には含めない。

## 決めた条件を他の図で試す

検査前の規則は before.md。内部の `cGh` と `Gch`（G は k,t,p,f のいずれか）を一箇所だけ入れ替え、G 自体と前後の全ての字が同じ場合だけを数えた。f67は両面の全札を除外。別図の区画番号が同一面上で1つ違うものを隣とした。比較は同じ分類の図・同じ推定筆者の中だけ。ZL3b・IT2a・RF1b-e の三版で同じ箇所に同じ1語を置く339札が主検査。ZLの弱い切れ目は他二版で連続した場合だけ連結。[転写原典の表8・注](https://www.voynich.nu/transcr.html)の通り RF は ZL と GC の合成で、独立3票ではない。

|図の位置／札の分類|比較組数|無変換で同じ|Gが同じで一方が重なり型、他方が右続き型|さらに総字数と該当位置が同じ|残りの字が全て同じ|
|---|---:|---:|---:|---:|---:|
|隣・同じ分類|1,068|2|3|0|0|
|隣・異なる分類（発見と同じ大枠）|40|0|0|0|0|
|同じ区画・異なる分類|163|0|0|0|0|
|間に1区画・同じ分類|247|0|2|0|0|
|同じ葉の表裏・同じ分類|2,035|3|6|0|0|
|葉番号差2以上・同じ分類|6,091|8|7|1|1|

位置と札は別。同一区画でも器と隣の植物など個々の幾何的な近さは主張しない。無変換なら隣で f72r1.8–f72r2.7 および f72r2.8–f72r3.22 を検出。ZLのみに緩めた686語でも隣の同分類4,708組のうち無変換9、Gの条件を満たす4、長さと位置が合うもの0。異なる分類の159組にはGの条件を満たすものがない。事後のコード点検としてGの条件を満たす隣の各組について、片方だけを仮想的な対応語に置換すると主検査3/3、ZLのみ4/4を検出。ただし字数または位置が変わるため、実資料の検出力ではない。

## 唯一の候補

[植物図 f88v.2](https://collections.library.yale.edu/iiif/2/1006233/1025,337,270,153/full/0/default.jpg) の `cheocthy` と [f99r.27](https://collections.library.yale.edu/iiif/2/1006246/2145,1097,260,113/full/0/default.jpg) の `cheotchy`。前者は左に開く弧と低い横線が縦棒に重なり、後者は両縦棒の右に弧が続く。別記法 GC2a（v101）でも `1coK9` と `1cok19`、発見例は `oHosap` と `oh1os,ap`。同音や同じ植物と解したわけではない。札の種別、図群、筆者、重なり別、G、総字数と位置を固定し、条件内で札を5,000回入れ替えても、毎回この1組。同じ条件下に交換相手がなく、偶然ではないことを示せない。図との対応は別実験で調べる。

## 追試（原資料画像は同梱しない）

Python 3.10 以上。原転写は上記の転写原典、画像は Yale の IIIF と Voyager。初回は `export BENCH_CACHE=/tmp/ms408-bench` 等の後、次を実行。--fetch はファイルがないときのみ curl で指定資料を取得。次回以降は --fetch なしでよい。配布ファイルが変わると SHA-256 検査が失敗する。

1. `python3 -B bench.py --fetch`。事前規則と入力転写のハッシュを検査し、summary.json 全体と照合。ZLの緩い条件も別出力。再計算に画像不要。
2. 写真の確認には Pillow が必要。`python3 -B accents.py --fetch`（discover.py を含む）、`python3 -B pair.py --fetch`、`python3 -B old.py --fetch`。キャッシュ内の sharp9、sharp22、oldA、oldB は発見組、88v-detail、99r-detail は遠隔組、controls、ctrl68a、ctrl68b は字形の確認用。自動読字ではない。old.py はさらに GC の上記4箇所を検査。
3. 事前規則の SHA-256 は 3539f71ee4c42120ab15bd34c5f2c7867ffacfac6b63106b468cf3acfedfba12。関連する[先行検討（EMS、2021）](https://agnosticvoynich.wordpress.com/2021/08/01/can-we-unpack-bench-gallows-no/)は主に筆者1の語頭・行頭分布。このテストは語の内部、異なる図の札を対象にした。
