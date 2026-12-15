# Llorca の Here Begins (Fachys)、同名 v3.1.5 の三資料は同じ結果を与えるか

結論：冒頭を「読める」とする **プログラムの合格表示は再現できるが、印刷の語分解や、特定の図の横にその語があるという根拠、英訳の正しさは別**。新しい訳は得ていない。別著者による同じ冒頭語の検査とは別件。

## 1. 何を別々に検査したか

Apollo Llorca, Zenodo, CC BY 4.0。巻末やメタデータに載る代表DOIでなく、実際に入手したファイル単位で区別した。日付は登録ページの公開日（UTC）。原ファイル名・SHA-256・取得URLは sources.json。

* [2026-12-14 実装・統計別冊](https://zenodo.org/records/25174702) §2–3、Python 114–345行の判定、369行以降の例。実装自身の CORPUS_STATS は2,050件段階。第三者のコードを実行せず、記載順に判定・寄与イベントを独立実装した。英訳の逐語複製はしない。
* [12-15 5,000件報告](https://zenodo.org/records/25218022) pp.1,3–4。番号と綴り、指定面。全5,000項の一覧や定義不明の指標をこちらで補作しない。
* [12-15 数式版](https://zenodo.org/records/25219931) PDF内の日付は14日。pp.2–4、7層の説明、式I・II、4語の計算例。後発報告に未公開の変更があった可能性は残す。

## 2. 正しく再現できたことと、そこで落ちる情報

[Takahashi IT2a](https://www.voynich.nu/data/IT2a-n.txt) f1r.1 は10語全てが別冊§2と一致。初の判定は10/10受理、掲載の割当て順序も10/10一致。自己試験に列挙された拒否例は11/11棄却。これは著者自身の提示例であり、新規テストでの解読率ではない。未公示の全入力を追試できたとはしない（著者記載は55語×5条件、ほかに陰性25）。ZL3bの7語目は [cth:oto]res、RF1bの4・7語目は原綴りが異なる。

一方、規則のどれにも当てはまらないと、316–317行では出力を加えず1字進む。それ以外の部分で1つ以上の割当てがあれば受理し得る。冒頭では5語、計10/43字がこの枝に入る。

| IT2a語 | 割当てに残った部分 | この枝で飛ぶ字（順） |
|---|---|---|
| fachys | f・ch・ys | a |
| ykal | k・al | y |
| ataiin | t・aiin | a |
| shory | sh・y | or |
| cthres | t | c h r e s |

実在する別の綴りでも起きる。例えば f1r.1 の shory と同面の f1r.6 (=Pt) の ydaraishy は三転写ともこの綴り。後者は先頭6字を飛ばし、どちらも sh・y の同じ出力になる。ITの f1r.5 の cthaiin と f1r.1 の ataiin も同じ t・aiin。HERBAL 固定・1語ずつ、直前語反復処理なしに限り、冒頭10語のうち4語に同面の別綴り、8語に他面の別綴りが同じ順序のイベントを与える。文字数まで同じなら0と3語。f66r.63 の fchedys はITだけでなく ZL にも選択肢としてあるが、RFの末尾は r なので写真上確定扱いしない。仮作の fchys, fechys, fichys, fochys も fachys と同じ出力、三転写に確実な単独語としてはない。これは逆が一意でない例。「同義語や綴り違いがある言語は不可能」とは言っていない。

## 3. 位置と綴りを別に確認

5,000件報告p.3の番号と指定面を固定して突き合わせた。IT、[ZL3b](https://www.voynich.nu/data/ZL3b-n.txt)、[RF1b](https://www.voynich.nu/data/RF1b-e.txt) の全記録対象。RFは ZL・GC を合成したものなので3人の独立投票ではない。[転写と注記](https://www.voynich.nu/transcr.html)。

| 番号 | 紙面の綴り | 指定 | 三転写での明瞭な一致 | 12/14実装に与えた場合 |
|---|---|---|---|---|
| 1 | fachys | f1r.1 | 有 | 受理 |
| 2029 | qotolkeedy | f90r1 | 無 | 受理 |
| 4057 | okcheolkeedy | f76r.13 | 無 | 受理 |
| 4463 | olkeeolkeedy | f112v | 無 | 受理 |
| 4544 | qotolkeolkeedaiin | f115r | 無 | p/f/t/k が3字で棄却 |
| 4869 | qokcholkeolkeolky | f33r–66v | 無 | 同3字 |
| 5000 | qokcholkeolkeolkeedy | f103r–116v | 無 | 同4字 |

後ろの6例はいずれも対象を全文に広げ、異読を展開し、行中の全ての空白まで取り去っても完全一致なし。図を跨ぐ分割なども連結する、発見に極めて有利な感度分析。各 ? または @数字;（拡張字、必ずしも欠損でない）を任意の1字に緩めても指定位置にはなし。指定外の RF f85r1.10 に限り、#4057 は2つの拡張符号を置き換え隣語と連結すると o?che?lkeedy にできる。result.json の run_with_single_wildcard は *1箇所ごとに* 1字の意味で、穴は複数許す。もし各穴が任意の長さなら、その穴だけで全語が書けることになり、除外不能な行も出る（supplement.json）。異なる転写、原本上の未知の文字や未収録行を否定するものではない。

* [Yale 1006235](https://collections.library.yale.edu/iiif/2/1006235/full/1300,/0/default.jpg) は左から f89v1・f90r1・f90r2。[折丁解説](https://www.voynich.nu/q15/index.html)と照合。#2029 が壺の脇とする f90r1 は中央の大きな植物図、容器は左区画。Allen の位置表でも本文の矩形は、左 1,066–2,914px、中央 3,117–5,036px（9行）、右 5,711–7,480px と横に分離している。文字列の発見も、壺の横という位置づけの裏づけも得られなかった。
* [Yale f76r.13 付近の中央行](https://collections.library.yale.edu/iiif/2/1006210/296,730,2270,220/full/0/default.jpg) は IT の最初が qokeedy、途中に okeedy。#4057 の完全な綴りは3版ともなく、未知部分で補える行でもない。[f1r 冒頭](https://collections.library.yale.edu/iiif/2/1006076/498,337,1928,286/full/0/default.jpg)も確認。座標計算は Ryan Allen, [Voynich glyph map](https://ryanallen.com/voynich/glyph-map/glyph-map.zip) 2026-11-22 CC BY 4.0 の箱を集約。f76r.13 の箱は10語分で行全体を覆わないため照合の本体は3転写。写真と箱は位置合わせであり、新たな字形同定ではない。

## 4. 紙面の式・語彙数と上限

数式版の表で fachys を末尾 ys に区切るが、同版式IのS4には ys がない。実装の終端リストにはある。5,000件報告p.3では同じ語の末尾を s に切る。これは **提示された経路** の違い。S3が任意の英字列なら全文字をS3に吸収できるため、別の経路での受理まで否定できない。別例 cheolkeeol の印刷の括弧を字順に連結すると chkeoleeol となり、そのままでは元に戻らない。ch/k と k/ch は式IのS2列挙にない。斜線が再順序化のメタ記号なら、そのための規則が別途必要。qotolkeedy はS3の字列を許すと式Iに通るが、ee・ol があり式IIのTier1除外条件に当たる。例の3層指定と、式をそのまま読んだ2・3層の区別が必要。実装は初期値にTier1を含む。Σ_core の内容は明示不足。1字に橋を0–1個付ける仮定と任意非空EVA列という両極を別計算した。前者の生成53,352通り・53,282語は全列挙で認識器と相互検算。いずれも著者の確定した辞書としない。

N語、M種類のうちK種類だけの**完全一致**でカバーできるのは、未収録の M−K 種類が最低1度ずつ現れるため、高々 N−(M−K)。報告の数を同じ集計とすると 37,919−(8,114−5,000)=34,805語 (91.78776%)。97.6%以上なら合計少なくとも7,204種類を扱う必要がある。追加の規則や異綴り正規化で別の2,204種類以上を扱ったとする指標ならこの矛盾はない。実測による訳の正しさとは別。

[Reddy–Knight 2011 §2.2](https://aclanthology.org/W11-1511.pdf#page=2) の **Currier 表記** の公表数はこのN,Mと同じ。[著者データ](https://github.com/sravanareddy/deciphervoynich/tree/643b881b2937bae8193814d8ff5d6e99a48bf7c5) voy.ann.wds の上位5千種類は実測34,805語。Llorcaの入力がこの資料だとは認定しない。ITでは未処理表記をそのまま含めると37,919語で8,151種類と異なる。読めない160語を全て当たりに加えてもIT上位5千語は92.02%以下。ZL・RF各版と不確かな空白を結合・分離した5条件全てで最大94.10%未満。これらはこの切り方の上限であって、作者の未公表の全辞書を採点した値ではない。なおITの通常文字37,759語中、コードの単語受理は34,804語、末尾の素通り分岐を1回も通らない受理は18,721語（assigned）。後者でも複合分岐での無出力消費を除くため、「全字に個別の意味がある」数ではない。

## 5. 再計算（Python 3.11以降、標準のみ）

PLAN.md、ADDENDUM.md を各対象の採点前、SUPPLEMENT.md を主結果後・補足実験の前に記録した。ハッシュは現在の内容の固定であり、外部時刻証明ではない。既知の箇所を初見データとは扱わない。gate.py のイベント名は当方による記号化であり原版の文字列表示そのものではない。result.json の各位置はIVTFFのlocus番号で、必ずしも写真上の物理行番号とは同じでない。

```sh
# このディレクトリで。VM_ROOT 直下に ZL3b-n.txt、structure/ 下に IT2a-n.txt・RF1b-e.txt。
export VM_ROOT=/path/to/data
# 上記GitHubの codeload.github.com/sravanareddy/deciphervoynich/zip/643b881b2937bae8193814d8ff5d6e99a48bf7c5
export VM_RK=/path/to/643b881b2937bae8193814d8ff5d6e99a48bf7c5.zip
python3 -B audit.py | cmp - result.json
python3 -B supp.py | cmp - supplement.json
# 任意。Allen ZIP と、position.json にある4枚を Yale 番号.jpg で保存したフォルダ。
VM_GLYPH=/path/to/glyph-map.zip VM_IMAGES=/path/to/photographs python3 -B position.py | cmp - position.json
sha256sum -c LOCK LOCK2 LOCK3 SHA256SUMS
```

