# R58 Kenanidhs｜著者の転字が原図に戻ることと、アラビア語で読めること

**判定：3面の書かれた位置への対応は再現。著者の文の読み・発音・訳は未検証。** 第56葉の一致は著者の説明文／付録の使い分けを明記する必要がある。一方、第78・82葉の版差は同一RFの簡略EVAを照合すると説明でき、別人の独立読字が増えるわけではない。

対象は `round58-kenanidhs-arabic` の凍結SHA256SUMS `72e0595812f27eae02d7de519f76a0d4b76dd0b143bffe7278f9b81db849c0a7`。173件とは別。8ファイルとPLAN／SECOND_LOCK両SHAを照合。3転写・Tanzil固定入力で元の全JSONをバイト一致再生成し、別実装で主要値を照合した。図の出所はハッシュ固定のYale通常光写真、作者本文は[公開HTML](https://www.academia.edu/3466243/The_Voynich_manuscript_no_mystery_at_all_2002_revised_2026)を確認。著者の全図形表・初版はこの監査でも確保していない。各写真はすでに対象を知った監査者の再視認で、先行票への追加・人間古筆鑑定として扱わない。

## 位置・字形・事後調整

| 対象 | 観測と版差 | 言えないこと |
|---|---|---|
| p.56 → f56r | [1300px幅の写真](https://collections.library.yale.edu/iiif/2/1006184/full/1300,/0/default.jpg)の冒頭で、長い高字の横線が二群近くをまたぐ。第2群はITの `chchsty` が著者の挿入Tを含む試みに一致。ZL/RF拡張は `chchs@168;y`、同じRFの簡略版は `chchsfy`。この字を機械的にtとして全版一致にしない。第12行、第17行冒頭、第19行（著者付録表記）は3版で対応。 | 原図上で長い画の各脚をどの語に帰属させるか、また描かれた植物が特定種かは確定しない。第13行の字間は著者の厳密な分書と異なる。f56v・f28v・f29vは固定位置の組として同じにならないが、この照合は語義を用いない。 |
| p.78 → f78r .1/.2 Lt | [Yale通常光](https://collections.library.yale.edu/iiif/2/1006214/full/full/0/default.jpg)の上方の離れた2札。固定入力では第1 `okchdldlo` が3版一致、第2 `okchdy` はZL/IT一致でRF拡張 `okch@152;y`。RF簡略（`-er`）も第2を `okchdy` と出す。写真で第2札の該当字は第1札の明瞭な8形と完全には同じでなく、先行仮読の閉じ方の留保を残す。 | 「同じRFが別字形を同じ基礎字にまとめる」ことは「別人がもう一票dと読んだ」と違う。管の流れ、葉・扇の種類、固有名の同定は文字の近さから決まらない。 |
| p.82 → f82r .24/.26/.30 P0 | [Yale通常光 .24の冒頭](https://collections.library.yale.edu/iiif/2/1006222/639,1960,611,100/full/0/default.jpg)で、中央の3群の第1群後半は低い画の閉じが微妙。著者の `usten kqd lqSθ` に対応する .24の第3–5群はITが `qokeey.sal.raiin`、ZLは `qokeoy.sal.raiin`、RF拡張は `qokee@222;.sal.raiin`。RF簡略ではITと揃う。 `.26` の `ches.aiin` は固定3版で一致。 .30の `qoteey.raiin` はIT/ZLで成立、RFは後部に弱い空きがあり、かつ初語のtは追加候補の方。 | .24の写真だけで e/o等の争点は確定しない。 `.30` は後から固定した別表記・短い並びで、原文の長い句を完全に再現したものでもなく、好きな母音の補完で複数候補を一票に足さない。 |

### p.56 は原著内でも二つの表記

第4行の説明文は `usT bsl bsl bstsl`、末尾を分けた付録は `usT bsl bsl bst sl`。RFの確定、ZLを分割した場合に一致するのは **説明文の結合側**。固定候補のどの版でも、付録の `chok.or` という分かちのまま同じ冒頭列にはならない。第19行は逆に **付録の** `sTbrn trsd aqiΘ` から得る `otchey.keol.daiin` が3版一致し、説明文の小文字tを厳密に適用した `okchey.keol.daiin` にはならない。第10行末 `r.ok.aiin` はRFのカンマを分割する条件、ZL/ITは `r.okaiin`。したがって「単一の著者版・同一の厳密な分書で全位置が一致」ではない。

### 規則の追加は発見と区別

`b→ch` と `d→l` など7対応はf78rの札・f56r/f82rの既知箇所で調整した後に別ロック。これで同じ札、校正に使った本文が出ても独立に得た語義ではない。別葉f35v・f66v・f71rの本文＋札210〜222位置に適用したときは、f66vの結合形 `okaiin`、`otaiin` が2位置、明確に分けた句は0、f71r札は0。この限定的な転用に意味での陽性はない。全P0では結合四形653〜674、明示二群は各版・条件0〜1。qは語頭寄りだが、qを取った残りが別の確定群にもある率は約91〜92%、同じ手順のd対照は約93%。口語の特定の接続詞を識別する対照ではない。

小さな形式訂正：`<~>` は [IVTFF 2.0.1 §6.6–6.7](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf#page=25) では絵をまたぐ境界だが、凍結コードでは消している。ZL f34r.4–9の6件のみを境界にすると、コンマ保持P0の確定群28,485→28,491、語尾 y 12,077→12,081。上記の引用位置・結合四形・転用2位置の結論は変わらない。他2版は該当するマーカーなし。RF簡略は新しい版感度であって主計数の母集団には足さない。

## アラビア語の書証と、その句を読めること

- [1115年の T-S 18J1.17 1v 2行](https://geniza.princeton.edu/en/documents/38380/) と[ユダヤ・アラビア語 T-S 13J35.14 1r 31行](https://geniza.princeton.edu/en/documents/8087/) は、女性の複合名に `Sitt` が用いられた書証。後者の該当行は元の索引の「12ff」より正確には31行。名前の一部である用例であり、「女王」や神名という語義・統語まで裏付ける用例ではない。
- [クルアーン4:135第6語](https://corpus.quran.com/wordmorphology.jsp?location=%284%3A135%3A6%29) は `qisṭ`（正義）、根に非強勢音のsīn（س）。著者が `S` に関連させた強勢字とは異なる。 [7:137第10語](https://corpus.quran.com/wordmorphology.jsp?location=%287%3A137%3A10%29) の `bāraknā` は祝福する語根 b-r-k の書証だが、「正義を祝す」という組やf82rの語義の書証ではない。
- [古い料理書の刊本での باذنجان](https://www.safahat.org/books/93091736/7/) は「ナス」の既知のアラビア語表記。著者の聞き覚えによる候補と `bbk(T)n` から掛かる音価規則、あるいは図の種同定を与えない。[ORACC Q004754の1行](https://oracc.museum.upenn.edu/riao/Q004754) には実在名Adad・Anuが別々にあるが、アラビア語への伝承・ヴォイニッチの当該2札の語義とは距離がある。
- Tanzil Simple Clean（[現代的な正書法の無母音記号版](https://tanzil.net/docs/Quran_Text_Types)）の6,236節・78,248位置、末尾 ن 14,856・م 10,478を再計数。タンウィーン記号0は版の設定であり、発音の n の欠如ではない。固定された2語文字列 `ست [ال]قسط` がこのコーパスにはないことは、他の綴りや中世文献の用例を否定しない。語の存在・音形・統語・文脈を別々に立証しない限り、公刊の句の訳は承認できない。

## 再実行

```sh
# SNAPSHOT: 固定版、CORPUS: 4転写を含むvoynich-deciphermentディレクトリ
# AUTHOR_HTML: sources.tsvにある固定Academia HTML、TANZIL: 同じTanzil Simple Clean原ファイル
(cd "$SNAPSHOT" && sha256sum -c SHA256SUMS && sha256sum -c PLAN.sha256 && sha256sum -c SECOND_LOCK.sha256)
python3 -B "$SNAPSHOT/check.py" --voynich "$CORPUS" --tanzil "$TANZIL" | cmp - "$SNAPSHOT/results.json"
python3 -B recount.py "$CORPUS" "$AUTHOR_HTML" "$TANZIL" "$SNAPSHOT" | cmp - recount.json
sha256sum -c SHA256SUMS
```

Python 3.12、lxml。簡略RF1bは公開の [RF1b-er.txt](https://www.voynich.nu/data/RF1b-er.txt) でSHAはスクリプト先頭。原稿や転写全文、写真、アラビア語全文はパックに同梱していない。
