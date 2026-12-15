# 点検台帳と再実行

この追加監査では元パックを編集せず、検証用ファイルを別に作った。以下の位置は監査で再確認するための台帳で、追加の盲票、正解ラベル、音の持ち出しとして数えない。

## 既定の五葉の転写

転写3版は元SOURCES.tsvのSHAに固定。GCは別の記号体系である。表の後続語を使って3版の位置を揃え、語区切りの差を残す。用語・原画像の追加採点はしない。

| GC単独の場所（コンマを切る版） | コンマを結ぶ版 | 他転写での位置付け | 原図範囲 |
|---|---|---|---|
| f2v.6 #6 | 単独 #6 | ZL/IT/RF `keol` 後の `chy` の位置 | Yale 1006079、(600,2210,1790,2440)、(1360,2310,1550,2390) |
| f3v.4 #4 | 単独 #3 | ZL/IT `eey`、RF `chy`、次群 `kcheol` | Yale 1006081、(600,660,1440,785)、(960,703,1094,765) |
| f4v.2 #3 | 単独 #3 | ZL/IT/RFとも `chey` と `cthy` の間の `chy` | 転写照合のみ |
| f4v.14 #2 | 次群と結合して非単独 | ZLは `chy.key`、IT/RFは `chykey`。区切りの差 | 転写照合のみ |
| f6v.15 #4 | 単独 #4 | ZL/IT/RFとも対応は `chy`。その前の `or` / `os`、後ろの空きは異読 | 転写照合のみ |
| f6v.19 #3 | 単独 #3 | ZL/IT/RFとも `chy`。その前は `kchos` / `kchor` | 転写照合のみ |

f5v はどちらの区切り政策でも完全単独 `19` 0、P0 6行、文字列自体は長い1群の中に1回。代表 f2v と f3v は「最初に条件を満たす」候補だけなので、ここでの写真の対照を全候補の一致率にしない。f3v.4では色境近く、2つの低い弧の上に続く水平橋が一意に見えない。Yaleの同じ元写真の非加工拡大のみ。

## 実行結果

`round73-matarrese-timau/` で次が両方出力差なし。元ハッシュ11/11。本文の物理行とPt、同一原画像の色地による留保、比較した版と校訂時代を独立に確認。変更なし。

```
python3 check.py /tmp/voy-matarrese.lxxYXb .. | cmp - result.tsv
awk -f check_independent.awk /tmp/voy-matarrese.lxxYXb/remote-GC2a.txt | cmp - check_independent.out
sha256sum -c SHA256SUMS
```

追加監査内で以下。元マニフェストと全原パックファイルのSHAに加え、公開5入力、版3入力を検証してから標準ライブラリだけでカウントを出す。写真オプションをつけた検査ではYale 3点のSHAも照合した（座標の目視は別）。写真のオプションの有無で集計JSONは変わらない。著者公開HTMLの行位置は元の凍結 `locations.tsv` を使い、本文および画像は同梱しない。校訂論文PDFはソースSHAを照合したが、表や時代の推定はコードではなく原資料を読んで判断した。

```
python3 independent.py /tmp/voy-matarrese.lxxYXb .. | cmp - independent.json
python3 independent.py /tmp/voy-matarrese.lxxYXb .. --photos <3写真をYale-ID.jpg名で置いたディレクトリ> | cmp - independent.json
sha256sum -c SHA256SUMS
```

位置表の妥当性を自動得点から独立させるため、特に1・8・22はHTMLの両段と写真、GC／ZL／IT／RFの実際の本文を照合した。その他のHTML全28をPDF写真で独立に植字・検証したわけではない。意味予測の対象は固定キーと外部正解の両方なしなので未成立。
