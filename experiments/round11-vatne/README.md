# 植物名の公開案と英語の薬草索引を、同じ典拠の孫引きなしで照合できるか

**判定は採点前の対象不足。** Siv Bugge Vatne の [2022年の一覧](https://crackingthevoynichcipher.com/wp-content/uploads/2022/10/6_a_list-of_the-_plant_names_in_the_voynich_manuscript_siv_bugge_vatne_2022.pdf) は「原符号・最初の転写・中英語への補正・翻訳・既録の名称・種の同定」を別欄にしている。[鍵の2022年版](https://crackingthevoynichcipher.com/wp-content/uploads/2022/10/1_cracking_the_voynich_-cipher_siv_bugge_vatne_2022-1.pdf) の最初の転写だけで、別の薬草書にある語形が当たるかを調べる想定だった。後に本人が改訂した案とは別件。

比較先は [The Syon Abbey Herbal, ed. Adams & Forbes](https://syonabbeysociety.wordpress.com/wp-content/uploads/2021/07/herbal-a-final-text-jan-2020-with-images-1.pdf#page=84)。Betson の薬物名簿と先例の John Bray（BL Sloane MS 282）を対応させる版で、両者は独立した原語同定ではない。対応する実際の綴りを取り戻せるかの陽性対照なら使える。ただし両写本の現代学名の欄は主に Hunt 1989 を参照し、Vatne の「既録名」も同じ本を用いるため、これらを橋渡しにすると独立照合にならない。版の pp.84–86 には Π が見出しを示すこと、略字の展開、Hunt 依存と編者の不確かさが明記される。

そのため候補名の読みを比較する**前**に、以下が成立するかを判定した。

1. 最初に一覧の書式確認で見た4面を除き、表のセルから著者の学名欄先頭候補を拾う。属の仮候補まで取れる123行、異なる綴り111種。正式な二名法・異名の確定をまだ求めない、緩い入口。4面の学名欄がこの方法では空で、もう1行は続きの数字。PDF抽出の数字であって写本の植物総数ではない。
2. [Syon 版 pp.87–216](https://syonabbeysociety.wordpress.com/wp-content/uploads/2021/07/herbal-a-final-text-jan-2020-with-images-1.pdf#page=87) の罫線を使い、番号セル・Betsonの項・Brayの項だけを採用。番号を読めた1,551行中、主項記号を含む500行、Betsonの単独名がBrayの先頭項と一致するもの79群。そのうち同じ表の後続行で別名の一語ずつも対応するのは37群。
3. 123行の仮候補と、79群の見出しの綴りが共通なのは2つ。[p.114 第27行](https://syonabbeysociety.wordpress.com/wp-content/uploads/2021/07/herbal-a-final-text-jan-2020-with-images-1.pdf#page=114) の *Centaurea* は候補が複数面。[p.152 第12行](https://syonabbeysociety.wordpress.com/wp-content/uploads/2021/07/herbal-a-final-text-jan-2020-with-images-1.pdf#page=152) の *Levisticum* は f14v にだけ対応するが、次行のBray欄には言語を示す語もあり、セル全体が一語ずつという固定条件には入らない。いずれも文字列の対応のみで、当時の語が現在の分類と同じ植物を意味する保証はない。

必要最低数8項目に届かない。曖昧な複合語や選択肢が同じ行に現れるだけなら11行拾えるが、全体の条件を緩めて読みを選び直してはいない。実際の文字対応・翻訳の正否は判定せず、検討済み図との似姿も採点しない。この設計では独立に検証できないという意味で、薬草書でないことや中英語でないことを示す証拠ではない。

再現: `sha256sum -c SHA256SUMS` で保存ファイルを確認。外部原資料は同梱しない。gate.json 記載の3つのPDFを key.pdf, list.pdf, syon.pdf として VATNE_INPUT に置き、Python 3.12 / PyMuPDF 1.26.6 で `python -B gate.py` を実行する。保存結果と全体の一致を検査する。抽出は段組・セル内折返し・脱落に依存し、全頁の中世原筆を校合した版ではない。固定した規則は PLAN.md と LOCK に保存。
