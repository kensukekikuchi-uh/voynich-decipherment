# f77v の「全語解読」例を原紙・公開辞書・眼科書で照合

**原紙の9語は特定できた。9語とも訳が出たのは公開表に9語とも登録済みだからで、この行から独立にイタリア語が復元できたわけではない。** 公開表で「視力・視覚の検査」を表すとされる2語の綴りは、比較した眼科書3篇では確認できなかった。イタリア語一般を退ける証明ではない。

## どこまで再現したか

1. [Vlegels の指定例](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/HANDOFF.md#L142-L147) の f77v.P.25 は、同梱 Takahashi 版の**本文**25行目。[現行転写](https://www.voynich.nu/transcr.html)には冒頭に図銘5項があるので、IVTFF の項番号は **f77v.30** になる。版ごとに P0 を先頭から数えて固定した。f77v.25 は別の行。IT2a-n、ZL3b-n は .30 の9語が語順も含め完全一致。RF1b-e では5語目と7語目に拡張符号 @152; があるので、無変換の一致は7/9。RF は既存転写を合成した版で、3票の独立な検証ではない。
2. [Yale Beinecke MS 408 f77v 原画像](https://collections.library.yale.edu/iiif/2/1006213/full/full/0/default.jpg)の該当箇所9点と次行3点を順不同にして、別々のAIに画像だけで読み取らせた（[実際の12切片](tokens.png)、対応と座標は panel.json、読取記録は blind.json）。Aは12/12、Bは10/12を疑問符なしで読み、残る2点も第一候補は一致。Bは対象面を知っていたが選択本文を記憶していない旨申告。両方とも原文1語目の e は1つ、3語目は2つと判定。A・Bは同系のAIであり、筆者の音価や意味を検証したものではない。座標の手掛かりは [Ryan Allen glyph map](https://ryanallen.com/voynich/glyph-map/glyph-map.zip)。切片は写真から直接採取し、1語目は手で枠を設定、記号のマスク加工なし。
3. [固定コミットの辞書](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/voynich_folio_decode.py)を静的に読み、同梱コードは実行せず、優先順位と接頭辞規則を別に実装。[同梱転写](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/data/voynich_eva_takahashi.txt)を[配布版と同じ区切り・記号除去法](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/generate_corpus.py)で再分割し、[配布JSON](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/results/voynich_corpus.json)全37,024語の項識別子・入力・伊語・星数・訳付きフラグと一致した。辞書141行（al・cheo・sheo の重複は後勝ち）、最終138語。辞書直引き16,487回、派生1,552回、計18,039回。解説本文の18,034とは5回の差。18,985回は訳なし。これはこの配布版の**置換率**であり、正解率ではない。
4. [qok表の8例](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/HANDOFF.md#L97-L115)は、掲載された綴り・回数・訳と公開表の照合がすべて通った。8例とも既登録で、規則だけから予測した未登録語ではない。別箇所の「12予測」全件を検証したものではない。

## 逆向きに原文を取り戻せるか

例の原文 shey と sheey（1語目と3語目）はともに sciede になる。**1語目と3語目を入れ替えても公表されたイタリア語の列は変わらない。** 同じ孤立語に必ず同じ綴りを返す符号化では、元の書き分けを復元できない。

公開例と同じ9組の区切り（5番は la chiede を1組）を与えたうえで、各組が同じ表示訳になる入力の組み合わせを全列挙し、1列ずつ順方向に再計算した。辞書内の綴りだけなら **128列**、公開コーパスにどこかで実在する個々の綴りに公開の派生規則も許すと **384列**が同じ表示訳になる。これらの列全体が写本に実在する、同じ確率で生じる、または方言差を許せないという主張ではない。綴りの選択条件や文脈規則があれば別の仮説になる。

公開物に既存語を読む表はあるが、[説明に挙がる](https://github.com/leonvlegels/Voynich/blob/ba3ffea6d517721b389e22af3a67f78db3674e73/HANDOFF.md#L174-L183) voynich_reverse_match.py と voynich_phoneme_map.py はこのコミットにない。音素対応の例はあるが、未知の伊語表現から順序や例外を含め、どの綴りを選ぶかは再現できない。推測で規則を足していない。

## 実際の眼科語彙と照合すると

「検査」とされる occhigione と occhigion は、配布版では直接表の4綴りから889回、派生2綴りも含めると**計1,000回**出る（分母は全37,024語）。これらが眼科の文章で実際にその語義で使われるか、[クルスカ学会の書誌](https://scaffaledigitale.it/opere/volgarizzamento-del-trattato-della-cura-degli-occhi-di-pietro-spano/1221)をもとに [Zambrini 校訂本（1873年刊、写真）](https://upload.wikimedia.org/wikipedia/commons/c/cb/Volgarizzamento_del_Trattato_della_cura_degli_occhi_di_Pietro_Spano_-_codice_Laurenziano_citato_dagli_accademici_della_Crusca_ora_per_la_prima_volta_stampato_%28IA_b24872945%29.pdf) の3篇で確認した。原書そのものと写本が同時代・同方言だとは仮定しない。下は紙面からの再OCR（伊語、210dpi）で、標題と注を含む。印刷番号に36を足すとPDFの通し頁。計82頁を処理し、白紙の54・78頁は写真で確認して下表から除いた。

| 対照 | OCR語数 | occhi / occhio | occhigione / occhigion |
|---|---:|---:|---:|
| 1–52頁：Pietro Spano『眼の治療』系本文 | 8,349 | 75 / 89 | 0 / 0 |
| 53–75頁：『貧者の宝』第8章。15世紀刊本を1494年版と校合したもの | 3,448 | 91 / 34 | 0 / 0 |
| 77–83頁：Aldobrandino の眼と視力の章 | 843 | 14 / 0 | 0 / 0 |
| 計 | 12,640 | 180 / 123 | 0 / 0 |

原文は小文字化し、非文字で区切り、同ページ内の行末ハイフンのみ連結。指定の2語だけでなく、accede, acceede, sciede, chiede, occhiar, occhial の完全語も0。固定の4断片（occhig, ochig, occig, cchig）や、指定8語から1文字挿入・削除・置換した7文字以上の候補も検出なし。元のPDFテキスト層でも同じ陰性。元の層はレイアウト解釈2通りで眼の単複形計295／300回、再OCRでは303回で、**同じ紙面でもOCRの読落としはある**。2つの独立した写本を数えたのではない。

各篇で比較語 occhi, occhio, olio, sale が見つかった最初の箇所を元の印刷画像で照合した（各処理10箇所）。同じ sale でも16頁では「上がる」、64頁は「塩」。一致した文字列だけで薬の材料を認定することはできない。検査を表すこの綴りの語を**この3篇で独立に確認できなかった**という結果に留まり、他地域での使用や未指定異綴りを否定するものではない。

## 再検証

- 先決め順は PLAN.md → 原文・辞書確認 → EYE-PLAN.md → 比較書の抽出。計画以前に著者の説明と一部の辞書・文献検索結果に接しており、完全な未見予測ではない。語形の全逆像列挙は確認後の追加検査。画像判定は切片作成者と異なる読み手。
- macOS／Linuxの作業用コピー内で python3 -B verify.py を実行すると、配布チェックサムと主要数値の整合を確認する。通信なし。
- 全再実行は python3 -B verify.py --repeat all --fetch 。未取得の公開原資料のみ inputs/ に保存し、結果は一時ディレクトリで再生成して照合。--fetch なしなら既存ファイルだけを利用。--repeat native で辞書と転写、panel で画像生成、eye で比較OCRに限定可能。既存IVTFFがある場合 VM_ROOT を親、PAGE を f77v.jpg に設定。事前計画の EYES.sha256 は当時の main.zip のバイト列を固定。再取得は同じコミットのURLを使うため圧縮書庫のルート名が異なるが、11ファイル全ての中身とコミット識別子は一致を確認した。
- 参照環境：Python 3.12.16、Pillow 13.0.0、Poppler 26.05.0、Tesseract 5.5.0、[伊語データ固定版](https://github.com/tesseract-ocr/tessdata_fast/blob/87416418657359cb625c412a48b6e1d6d41c29bd/ita.traineddata)。別版では画像圧縮やOCR出力が一致しないことがある。lex.json は白紙上のOCR誤検出もそのまま含めた生集計、verify.py で白紙を除外。native.json は分岐別数・原文の一致箇所・全逆像の構成・検査語の内訳を収録。画像の人為判断・意味解釈はコードで自動採点していない。
