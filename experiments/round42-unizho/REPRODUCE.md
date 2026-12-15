# 再計算

同梱したのは解析用の自作コード、ハッシュ・要約・位置情報、Yale 原写真の小切片。外部のコードは実行しない。公刊記事の全文、全概念対応表、第三者の転写コーパスは同梱しない。出力は既存の JSON と比較できる。Python 3.12.16、lxml 6.1.1、Pillow 13.0.0 で検査。実行時に Python の assert を無効にしないこと。

1. SOURCES.json の各 URL から6ファイルを取得する。名前の通り、作業用フォルダ内に 42japi.json、42j.htm、text16e6.evt.gz、ZL3b-n.txt、calendar/IT2a-n.txt、calendar/RF1b-er.txt と保存する。Zenn記事の本文は UTF-8、校合ファイルは圧縮したまま。
2. 同梱ファイルのあるディレクトリで実行。VM_ROOT は ZL3b-n.txt の親。VOY_MARG_DATA は text16e6.evt.gz、VM_ASC は二つの Zenn レスポンスの親。3つを同じ絶対パスにしてもよい。
```bash
export VM_ROOT=/path/to/downloads
export VOY_MARG_DATA="$VM_ROOT" VM_ASC="$VM_ROOT"
sha256sum -c SHA256SUMS
set -eo pipefail;export LC_ALL=C.UTF-8
sha256sum -c LOCK;sha256sum -c SLOCK;sha256sum -c INPUTHASH;sha256sum -c VH
python3 -B aggregate.py|cmp - INPUT.json;python3 -B validate.py|cmp - result.json;python3 -B edges.py|cmp - edges.json
python3 -B locations.py|cmp - LOCATIONS.json;python3 -B peer-star.py "$VM_ASC"/42japi.json "$VOY_MARG_DATA"/text16e6.evt.gz|cmp - peer-star-results.json
```
3. 画像切片の再作成も行う場合、LOCATIONS.json の photos 内の yale URL の原寸 JPEG を 3 枚取得し、書き込み可能な別フォルダに移動して `python3 -B /path/to/package/locations.py 75.jpg 77.jpg 78.jpg` （この順）を実行。元写真の SHA を確認し、元の画素をリサイズ・補筆・強調せずに矩形で保存。PNG の圧縮方法や読み込み時の色丸めはライブラリに依存する。写真の目視判定そのものは自動で再現しない。
4. Zenn の読者数など本文以外が変化すると当時のWeb応答ファイル全体の SHA が合わない。そうした場合に限り `python3 -B fresh_check.py` で同一の article.body_html の SHA と、HTML と API それぞれから取り出した全行・分類・メタデータを一致確認したうえで主計算を行える。本文の差し替えや転写の更新は許さない。別実装 peer-star.py は原Web応答に限る。

## 再現の読み方

* PLAN.md → aggregate.py → INPUT.json に先に固定した仮説と校正対応のダイジェスト。入力ファイルは SOURCES.json。validate.py は公表169行と各法の照合。result.json の index が候補で per_line が各行。unseen_leaves が f76r・f78r、verse は f75v、sameface は f75r の7行目以降。index.inverse は校正対応内でラベルを一意に逆引きできるかだけを数えたもの。
* 先に置いた比較 H/P は区画名が厳密に P のものしか拾わず、.R や .P1–.P4 を落とすので主結果にしない。SUPPLEMENT.md と edges.py が補う。edges.json の fair は区画を修正した比較、counts は3転写、P0とP0＋P1、記事掲載面・未掲載面・生物図分類・各面の全組合せ（B_rest は記事未掲載16面、B_other_leaves は掲載葉の別側も除外）。matching_printed は主候補と合致した148行、reconstructed.printed は候補が作れた168行で、本文の実際の行とは別。99という不対応番号があるため169行にならない。
* `[見える綴り]` と `【ラベル】` は別の出力単位。前後 `*` は主判定から外すが角括弧内部の `*` はワイルドカードでなくリテラル。不確定な1件の扱いは READERS.md。語を既知として比較した位置は校正表で上書きしない。peer-star.py は独立再実装により長さ・可視の一致・既知表示の転移を検査。行が足りない場合の前方比較は採点の主分母にしない。
* 頭文字の比率は全文字が [a-z] の語を確定語に限定。非確定語は行内の位置を保持。内部コンマを結ぶか割るかは、各固定区間をコンマで切って v1…vm とし、D0=0、Dj=max(i<j) [Di+f(v(i+1)…vj)] とする。f は 4 接頭辞に該当または不確定なら +3、それ以外は −7。固定区間ごとの Dm を足したものが threshold_max。よって閾値70%と比較した**差の最大値**は厳密だが、最大比率を求める手続きではない。長さ1–5で5記号から作った計3,905例を全分割と突き合わせた。別の玩具例で接頭辞8/10を維持したまま `-dy` 終わりを2/2→1/2に変えられることも確認。
* 行順の条件付き対照：総語数 n、多重度 m(w)、指定位置数 k、各指定語の必要数 h(w) として各行で ∏w (m(w))下りh(w) / (n)下りk。固定の各語を同一語内で交換しても一致判定が変わらないことを織り込む。公開表に残る綴りの位置の同一性に対する対照であり、全世界の解読仮説の比較や安全な探索後有意確率ではない。
