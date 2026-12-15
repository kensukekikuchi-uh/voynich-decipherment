# 追加独立監査 R45：Niidome の字形・欄の分類・歴史資料

**判定：三つの局所語群と集計は再現。元の冒頭文だけ訂正する。削除で同じ綴りになったのは6組ではなく5組。残る1組は元から同形だが、両方に転写符号があるため別の綴りだった。** 16組中6組が「qokeey–qokeey」の分類から外れる、という元の計算は正しい。単位を表すという解釈は裏づかない。

## 欄の分類と分母

[Workwrite-Niidome 固定公刊版の計算](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/archive/scripts/validate_qo2.py#L12-L32)と同梱RF1b-eを確認。公刊のコードは実行せず、行・語群の選び方を独立実装した。

| RF-eの処理 | 行／全ての群 | qokeey | I=S（欄外の星印） | I=A（天文図、黄道を除く） |
|---|---:|---:|---:|---:|
| 公刊フィルタ、符号除去 | 4,197／31,796 | 340 | 201/11,542 | 対象行なし |
| パネル名も含めて符号除去 | 5,385／38,456 | 366 | 201/11,542 | 3/857 |
| 同パネル込み、希少字・リガチャ保持、図境界で切断 | 5,385／38,525 | 294 | 162/11,546 | 3/859 |
| 最後の処理、通常本文P0だけ | 3,885／33,575 | 285 | 162/11,526 | 1/181 |

公式[IVTFF v2.0.2, p.20](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=20)では S は欄外の星印、A は天文図で別分類。Sの201群中195は第20折、残る6はf58v。[Yale f103r](https://collections.library.yale.edu/iiif/2/1006254/full/full/0/default.jpg)の例では、星は本文の左欄外にある。この図像分類は本文の題材を確定しない。パネル名を通すとAの他にZ（黄道）1/1,267、C（宇宙図）2/2,218。Aの「狭いフィルタで対象なし」は、天文の面にはその字群がないという意味ではない。B＋P群と他の欄を分母付きで比較すると1.467→1.591倍、希少字保持・P0だけで1.394倍。旧版の大きな倍率はこの固定手順で再現しない。

## @152; と隣接対

[IVTFF p.24](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=24)の @＋3桁＋セミコロンは字形の符号で、無視する空白ではない。RF-eの qokee@152;y 72回・70行は、群数が一致する両版の同位置ですべてRF-erの qokeedy に当たる。狭いフィルタに70回。これは同じ写真由来の関係する二転写で、72の独立訳ではない。f78r.14 の qoke@152;edy は符号を消すと qokeedy を1回増やすが、保持または d に換えると別群。単独の符号を保持することで、元の処理で空になった9位置も復元された。

| 狭いフィルタ | qokeey／qokeedy | 同じ綴りの隣接対（それぞれ） | 両形をまとめた隣接対 |
|---|---:|---:|---:|
| 全符号除去 | 340／218 | 16／12 | 43 |
| @152; を別記号として保持 | 270／217 | 10／12 | 31（別記号形を加えると43） |
| @152; を RF-er にならい便宜上 d とする | 270／287 | 10／19 | 43 |
| 全希少字・リガチャを保持し図境界で切る | 270／217 | 10／12 | 31（別記号形を加えると43） |

- 元の16組のうち10組は元から qokeey 同士。**5組**は符号あり・なしの別形（f105r.3、f108v.6/.35/.49、f111r.31）。これだけが符号を消すと初めて同形になる。**1組**のf75r.38は両方が qokee@152;y で、消す前から同形。違うのは「その綴りが qokeey か」であって、元の集計10/12・10/19は変わらない。近い綴りのまとまりは残る。
- 絶対数は出現頻度にも依存する。除去条件で直後の語群がある出現だけを分母にすると qokeey は16/326、qokeedy は12/215で、絶対数と率の順位は一致しない。同じ行の群数・型別個数を保って無作為順にしたときの参考期待は9.608対、6.923対（d感度では6.216対、11.106対）。意味・音価・言語を判定する帰無検定ではない。
- f3rの.13第1群と.14第4群、f90r1.8第6群の qokeey は、4転写の分割／結合のどちらでも同位置。f90r1.8の全10群も合うが、著者が挙げた行で独立な意味の予測ではなく、元の狭い集計には入らない。写真24切片の個別採点は、元のText票を再加算しない。#12／#23の対象行が上下にずれる可能性、#14の字形保留は維持した。

## 版ごとの章と単位語の字面

[旧辞書](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/DEFINITIVE_DICTIONARY_AND_TRANSLATION.md#L430-L448)が提案した単位と、[論文v3](https://github.com/Workwrite-Niidome/voynich-manuscript-analysis/blob/c11c64137ff319d4fe30ef69970e8ec616fcd2c4/FINAL_PAPER_v3.md#L137-L149)で弱めた結論を分ける。旧辞書の比定からは実際の外部原文の同じ語は出ない。v3の特定単位に対する留保を維持する。

| 章の題 | Wellmann 1906 ギリシャ語 | Laguna 1555 スペイン語 | Osbaldeston/Wood 英語 |
|---|---|---|---|
| Anthyllis、検出対照 | III.136、単位語あり | III.147、dramas | III.153、該当語幹なし |
| Paeonia、対比 | III.140、なし | III.151、なし | III.157、なし |
| Madder、指定対象 | III.143、なし | III.154、なし | III.160、なし |
| Anagyris、検出対照 | III.150、単位語あり | III.161、drama | III.167、該当語幹なし |

- [Wellmann印刷本pp.152–153](https://archive.org/download/BIUSante_65865x02/BIUSante_65865x02.pdf#page=180)と[固定Greek TEI](https://github.com/OpenGreekAndLatin/First1KGreek/blob/master/data/tlg0656/tlg001/tlg0656.tlg001.1st1K-grc1.xml)。III.143本文と注の字面に指定語幹なし。前後で最も近い陽性は§136/150、それぞれ7章離れている。印刷p.145・158でも二つの語形を再読。WellmannにIII.160はなく、III.147はPaeoniaではない。番号差だけでは対象の語の陰性にしない。
- [1555年Antwerp刊本](https://tile.loc.gov/storage-services/service/gdc/gdcwdl/wd/l_/10/63/2/wdl_10632/wdl_10632.pdf#page=381)で両陽性を指定された画像の小範囲だけで再読。定めた章の本文と斜体注を分けた。同書の別言語訳であり、独立なVoynichの証人ではない。
- [現代英語訳 p.532](https://web.english.upenn.edu/~cavitch/pdf-library/Dioscorides_De_materia_medica.pdf#page=561)はMadderがIII.160。III.140–170に指定語幹はなく、古い版で陽性の二箇所にも英語では別の普通名詞を使う。この版単独では陰性を弁別できない。著者がどの版を念頭に置いたかは未確認。

以上は一つの外部対照が提案された字形の意味を裏付けなかったという結果。未知の写本・章・植物に同語がないとはいわず、候補単位の意味や使用法・用量・処方は評価しない。

## 再現

元SHA256SUMS自体は 07d789aec293a60351daf08747e163888bc6b56dd01bb5a7cbe6f1462d13ab51。元26項目・20入力・ZIP内8文書を照合し、元コードの隔離再実行で生成物も一致した。追加audit.pyは元プログラムをimportしない。画像の範囲はIMAGES.tsv、原画像・原PDFは非同梱。元173件とは別枠。

    set -o pipefail
    sha256sum -c SHA256SUMS
    python -B audit.py /path/to/round45-niidome /path/to/workspace /path/to/source-cache /path/to/image-cache | cmp - AUDIT_OUTPUT.txt

元のSOURCES.jsonの入力名とSHAを使用。workspaceには voynich-decipherment、voy_marginal、voy-cipher-facs、source-cacheには45で始まる固定資料、image-cacheにはglyph.zipとrawがある構成。公刊資料のコードはデータとして読むだけで実行しない。
