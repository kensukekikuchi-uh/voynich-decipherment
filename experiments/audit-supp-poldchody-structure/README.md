# R50 poldchody｜本文先頭と末葉の欧文様の行の独立追加点検

**判定：f11vの冒頭1箇所は転写で再現。f116vの指定された物理行の右端から同じ字列は確かめられず、公表資料の対応付けは画像抽出結果ではない。** 末葉の摩滅部を未判読のまま残す。これで異なる綴り／文字体系に同じ意味が存在し得ないとは言えない。

点検対象 `round50-poldchody`、凍結 SHA256SUMS `6a233158d28dcb9f14b95124eb299a0f0a4df862de28c6fff59fe38dc1eac7e5`。173件とは別枠。元凍結の6ファイルと入力17点のSHA、元実験の標準出力のバイト一致を確認。外部コードは実行せず、資料・Git・原パッケージは変更しなかった。

## 何を読み、何がソースに書いてあるか

| 対象 | 再確認 | 検査の限界 |
|---|---|---|
| f11v本文左端 | [Yale通常光](https://collections.library.yale.edu/iiif/2/1006097/755,1910,870,200/full/0/default.jpg) の第1群。冒頭の高さ・2輪・左払いに続き、小円、交差形、8形、低い橋、小円、8形、末尾の下行9形が見える。ZL/IT/RF/VTの第1群は `poldchody`、続く2群は `shcphy.shordy`。旧集成のH/C/F/Uも同じ本文位置を転記。 | `p o l d ch o d y` の8字形単位＝表記上9文字。先行の別AI仮読では3番目の形が割れ、隣の2群にも保留。4版の系譜は共通し、写真だけから全字を確定したわけではない。 |
| f116v指定位置 | ページ上端の短行ではなくその下の第1長行。[Yale右側](https://collections.library.yale.edu/iiif/2/1006277/1370,286,1180,148/full/0/default.jpg) の十字の右、x1913–2131に1群。細い下行画と小円等、末に近い8形1つ。そこから右は十字と短い弓状の画、さらに十字様の画と淡い痕。 | 末葉の筆者や表記の系統、同じ意味の可否は未検証。淡い画の字数や字名を補完しない。8形が1個見えたことだけで `d` や欧文の読みに決めない。 |
| 数字の付いた転写ID | [公開ZL](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/ZL3b-n.txt#L8503-L8508) の `f116v.1,@Lx` は実物の下側、3番目の長行の左端の2群 `oror.sheey`。上の第1長行は同じファイルでは番号付き本文でなくコメント。1998年の集成も上を欧文注記、下の2群だけを `f116v.P.3;U` とする。 | 同じ数字の「1」を対応付けない。通常のコーパス検索に上の行は入っていないため、出現1回という数だけでは上の行を反証しない。主判定は写真での比較。 |

採取した左の通常光先行2票のうちBは今回の監査担当。再視認を新規の盲検票にしていない。右の確認は原報でも既視あり・盲検でない。f11vの固定位置とf116vの摩滅箇所を、事前知識のない独立人間専門家2人が横断検査した結果でもない。

### 通常光、PSC、PCAはどう揃うか

通常光全図 1006277 (2686×3697) x1370–2550, y286–434 と、[Lazarus/Chester F. Carlson Center for Imaging Science (RIT) の処理像の公開来歴](https://manuscriptroadtrip.wordpress.com/2024/09/08/multispectral-imaging-and-the-voynich-manuscript/) にあるPSC（写真を180度回した版）・PCA（直立）、両方 x4010–6125, y720–1150 を照合。十字、上の穿孔列、候補字群、右の紙端が対応する。PSCとPCAは同じ葉の同じ多波長撮影から得た処理像で、独立写本ではない。PCAは交差や丸い画を見やすくする一方で地の斑も強める。いずれも、二つの上輪と左払い・離れた二つの8形・最後の長い下尾までそろう別の連続列は読み取れない。右端を切った可能性は、通常光の x2150–2686, y260–488（紙端はこの高さではxおよそ2525）も続けて見て除外した。これで未判読部分の存在を否定したわけではない。原版のIIIF切り抜きと全体JPEGの座標対応への平均ピクセル差は両画像で再計算。画像変換差を筆線の同一判定には使っていない。全波長の生データは試していない。

### 手入力の対応と、実際の探索結果

[Attack 39のPython 153–157行](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack39_f116v_and_f17r_multilingual_crib_forensics.py#L151-L157) はID、末尾に置く語と `pol` の説明を固定文字列で出力。[Attack 40の184–187行](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/tools/attack40_reduplicated_paradigm_and_bilingual_f116v_synthesis.py#L184-L188) も末葉の語とf11vへのリンクを固定している。構文木とデータ出力まで追った。人が採った説を表に載せたものと、画像から第二例を見つけた結果は区別する。[Attack 39の集計](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L885-L907) はf11v.1の1例だけ。公開4版の5,385/5,215/5,385/5,207索引行を別実装で調べ、カンマ両極端・個別の可変区切り・明記された異読の許容でも、独立完全一致はそこだけ。別の長い語の内部の連続一致は凍結の両条件で0。著者のf11v.1の「6」は図による区切りを消す処理で再現し、IVTFFの図の境界を保つと7、コンマも区切ると8。冒頭の順位は不変。

## pol の母集団

[同じ著者の語数集計](https://github.com/d2kx/voynich-research/blob/7489d4fdc2371fa391b2ccb527a7bde9d1445d9c/data/attack39_f116v_and_f17r_multilingual_crib_forensics.json#L694-L698) と別実装は、独立語 `pol` 16件・行内第1群12件で一致。番号付き区画全体の16には円環文字列 Cc 1件がある。段頭印 `<%>` は、行の先頭一般と同じ条件でない。

| ZL公開データ、著者相当の前処理 | 位置数 | 行頭 | 行頭かつ段頭印 |
|---|---:|---:|---:|
| すべての役割・独立 `pol` | 16 | 12 | 7 |
| P本文のみ・独立 `pol` | 15 | 12 | 7 |
| 全役割・`pol` 前方一致、独立を含む | 90 | 78 | 71 |
| `pol` 前方一致、独立を除く | 74 | 66 | 64 |

図境界を保ち不読記号を削らない別処理でもこの集計は同じ。説明文の数値85・62.4%は固定文字列。以上の公開手続には対応する母集団がなく、別の未記載集計があるかは不明。件数や先頭位置が `poldchody` の構成語・語義・同じ語の末葉への出現を証明するわけでもない。

## 再実行

```sh
# SNAPSHOT は固定round50-poldchody、CACHE はsources.json記載の公開ファイルを同名で用意した一時ディレクトリ
(cd "$SNAPSHOT" && sha256sum -c SHA256SUMS)
(cd "$SNAPSHOT" && VOY_MARG_DATA="$CACHE" python3 -B check.py | cmp - result.json)
python3 -B recount.py "$CACHE" "$SNAPSHOT" | cmp - recount.json
sha256sum -c SHA256SUMS
```

`recount.py` は元のスクリプトを呼ばず、入力SHA・同一位置と語群・別の分割数・ソース定数の行・画像情報を再計算する。写真、外部原稿、転写全文はこの監査に含めない。
