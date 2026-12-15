# 2行のラテン語略号説は、写本のどこまで再現できるか

**Nicholas Gibbs が図にした行は、イェール大学 MS408 の [f2v 上の最初の2行](https://collections.library.yale.edu/iiif/2/1006079/675,537,1810,329/full/0/default.jpg) にほぼ対応する。図の一部分は次の行にも同じ読みを当てている。しかし上段の例だけでは、下段25箇所のうち10箇所の略号を一つに決めて再現することはできなかった。** これは記事が内部でいくつ読み方を指定しているかの点検で、15箇所が「解読できた」という意味ではない。

## 何を照合したか

[2017年の署名記事](https://www.the-tls.co.uk/articles/public/voynich-manuscript-solution/)は、各記号を文字というより略された語として捉える。現行の掲載先から原図を取得できなかったので、著者・掲載日が付いた[本文の再掲](https://www.bibliotecapleyades.net/ciencia2/esp_ciencia_manuscrito11.htm)にある[模写と略記の対照図](https://www.bibliotecapleyades.net/imagenes_ciencia2/manuscrito11_01.jpg)を使った。再掲画像と掲載当日のファイルがバイト単位で同じかは不明。

検査担当は図中の対訳も見た。別のAI1件には文字の模写だけを見せた。2人分の[読み](READS.md)は有意な空白を除くと両行一致。この共同調査では f2v の写真や文字を以前にも参照しており、初見の試験ではない。特に kooiin で始まる2面は[既知](../round9-bax-second/README.md)。[事前に定めた候補](PLAN.md)で、[ZL3b-n](https://www.voynich.nu/data/ZL3b-n.txt) と [IT2a-n](https://www.voynich.nu/data/IT2a-n.txt) の1つの見出しの下に記録された文字列全体を単位に、単語の間隔と絵で切れる箇所を取り去って照合した。英小文字だけで比較できるものは各4,422/5,385、5,100/5,215。見出しの数は物理行数と同じとは限らない。複数行をつなげたり、部分一致に切り替えたりはしていない。

- 上段は基本の読みのままでは、どちらの転写にも完全一致なし。事前に挙げた背の高い1字の別読 f → p を採れば、両転写とも **f2v.1 のみ** 完全一致。
- 下段は事前の候補を含めて完全一致なし。元の仮読と1字だけ違う **f2v.2** が両転写で唯一最も近かった。下段の先頭2組は模写を `kchy kchy` と読んだのに対して、ZLでは `kcho,kchy`、ITでは `kcho.kchy`。空白の確かさも異なる。近似一致であり、模写と原字の一致と数えていない。
- [実物の該当部分](https://collections.library.yale.edu/iiif/2/1006079/660,660,435,192/full/0/default.jpg)を、ほかの10箇所と混ぜて[別に判定](PHOTO-PLAN.md)した。両担当とも対照は o が5/5、y が4/5。第1の末尾は片方が o、もう一方が不明。第2は両方とも y。第1の右下に見える短い線の扱いが割れたため、**写本に同じ形が2回あるとは確定しなかった**。同系列AIの判定であり、独立した写本や古文書学者の鑑定ではない。

## どこで別の答えが必要になるか

図の括弧を手がかりに、EVA の ch のような複数の文字やローマ数字のまとまりを1単位にした。[原図の分け方](MAP.json)を下段にも与えているため、写本を自動で区切り、読めたかどうかを試すよりも易しい条件。上段に前例がある各単位に、その上段で使われた略記だけを当てた。

| 下段の略号の行方 | 箇所数 | 具体例 |
|---|---:|---|
| 1候補で図の答えと一致 | 15 | k → fl、ch → et など |
| 1候補だが図の別の答えと不一致 | 2 | y の con と cum、sh の eamt と eius |
| 複数候補のうちの一つ | 3 | o は上段から d と oz の両方が候補 |
| 上段に用例なし | 5 | ol と qo が各2、eees が1 |

最長の繰り返しは上段・下段とも末尾近くの **ch / o / r / d / a**。5単位に付けられた略記は2か所で一致した。つまり図の中に再利用できる対応は実際にある。一方、下段冒頭の模写で同形に見える2組の最後は、著者自身が一方を cum、他方を con と区別している。ここは写本の違いと、略号自体の多義性を分ける必要がある。また同じ sh とした箇所でも、模写では上の小さな弧が下の横画に接するかが違う。EVA で一つの形にまとめた側の影響もあり、著者が同一と考えた字形で矛盾を犯しているとはいえない。

**中世の略号でも複数の展開はあり得る。** 著者が挙げた Cappelli 辞典の[1899年版として公開された転記、印刷 XXIII 頁](https://it.scribd.com/doc/178360113/CAPPELLI-A-Lexicon-abbreviaturorum-1899-dizionario-di-abbreviature-pdf)で、数字の9に似た略号には両方の使い方がある。[後版の同項](https://warwick.ac.uk/fac/arts/ren/languages/manuscripttoprint/latin/manuali_hoepli_adriano_cappelli-lexicon_abbreviaturarum._dizionario_di_abbreviature_latine_ed_italiane-ulrico_hoepli_1999.pdf#page=26)と[チューリヒ大学の辞典掲載例113–121](https://www.adfontes.uzh.ch/ressourcen/abkuerzungen/cappelli-online/characters/down/144)でも確認した。con/cum を同種の表記と扱うなら単値で合うのが16、不一致1、ほかは変わらない。9形が cum にも接頭辞 con- にも使えるとしても、途中で省かれた文を補って具体的にどの動詞や数量にするかは別問題だ。今回の2行だけでは、選ばれた意味を第三の例でも正しいと定める証拠がない。

## 再現手順

Python 3.12.16、Pillow 13.0.0、PyMuPDF 1.26.6、NumPy、curl を使用。このフォルダで `sha256sum -c SHA256SUMS` に続き `python -B photo.py --fetch`、`python -B audit.py --fetch`。保存済み入力があれば --fetch は不要。入力用 LEAF_CACHE を指定可能。写真の切り抜きは研究用キャッシュにのみ再作成。全ての公開入力は同じハッシュが必要で、版や画像の圧縮が変わった場合は自動では入れ替えない。実装は採点対象の文字を復元するのでなく、公開資料と[2名の目視記録](READERS.json)から[照合結果](result.json)を再計算する。読影回答を後から変更していない。

写真原本：Yale University Library, Beinecke MS 408。[座標](coords.json)は [Ryan Allen, Voynich glyph map](https://ryanallen.com/voynich/)（2026-11-22、CC BY 4.0）の自動位置をもとに前字の高さ・当該字の中央から一律に作成した範囲。位置の指定以外に文字マスクは使わない。[写真の出典リスト](../round12-hannig-terms/plates.json)。
