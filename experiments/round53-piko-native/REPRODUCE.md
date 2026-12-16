# 資料の版、入力と再検算

数値と計算方法の同一性を検査する手順。独立の新資料が増えるわけではない。検査にはこのパックと、鍵および二つの証明計算を固定した第52段のパックが必要。原資料そのものの再配布やダウンロード、外部から得たスクリプトの実行は行わない。

## 版と配置

SOURCES.json の各キーでコロンより左を以下のディレクトリ、右を相対ファイル名とする。パスは絶対パスで指定する。UTF-8のJSONを加工せず、ZIPは展開不要。公開サイトの現在の応答が改版されていれば同一内容の版を利用し、揃わないときに旧結果と新結果を混ぜない。記録したSHA-256は真正性や時刻を保証する電子署名ではない。

- **R** = VM_ROOT。第52段を `round52-piko` として配置。同フォルダの SHA256SUMS のハッシュは `327a2b924c6303416ed3e3931c2710dd034002fb3f1f7397a81a7d3da2749391`。全54点のファイルを検査した上で、字表・IVTFF処理・参照書の正規化・部分写像の生成／枝刈りに当調査で作成した関数を利用する。R直下に [ZL3b-n.txt](https://www.voynich.nu/data/ZL3b-n.txt)、calendar/ 配下に [IT2a-n.txt](https://www.voynich.nu/data/IT2a-n.txt) と [RF1b-er.txt](https://www.voynich.nu/data/RF1b-er.txt) を配置。元のLatin-1と改行を保存。3本は同一写本についての[転写資料](https://www.voynich.nu/transcr.html)であり、統計的に独立ではない。
- **M** = LEAF_CACHE。[Ramban](https://www.sefaria.org/Ramban_on_Genesis.1.1.1) のヘブライ語 Sefaria Vocalized Edition、公開APIの5書のJSON（CC0、出エジプト記は hsearch5.json または han-Exodus.json）。版照合に5書必要、参照は最初の4書に限る。第52段の hooks.py は R/round12-hannig-terms/historic.json がなければ既知の書誌ハッシュだけのJSONを新設、既存なら一致を検査。元データを置き換えない。
- **C** = VM_ASC。再計算する2ファイルは [Torat Emet 363](https://www.sefaria.org/api/v3/texts/Mishneh_Torah,_Sanctification_of_the_New_Month?version=hebrew)（53Mish1.json、版の利用表示 CC-BY-NC）と [Wikisource Mishneh Torah](https://www.sefaria.org/api/v3/texts/Mishneh_Torah,_Sanctification_of_the_New_Month?version=hebrew%7CWikisource%20Mishneh%20Torah)（53Wiki.json、同 CC-BY-SA）。同書同章であり別作品としない。本文ハッシュは versions[0].text のJSON配列を空白とUnicodeエスケープなし、UTF-8で符号化したバイトのSHA-256。Mも同じ。Cの2版は応答バイト自体のハッシュも検査するため、版情報だけの更新でも完全な同一性の検査は止まる。
- **W** = VOY_SOURCE_DATA。[Open Scripturesの固定版](https://codeload.github.com/openscriptures/morphhb/zip/db6c5c9b46b8f39346f10915ddb1a70dcd429901) を `db6c5c9b46b8f39346f10915ddb1a70dcd429901.zip` として保存、SHA-256 `607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a`。wlc/内でVerseMap.xmlを除く39書のXMLのみをデータとしてメモリで開く。ファイル別ハッシュ、節・語・位置数は full.json の osmhb.books。
- **画像の再確認だけ**なら Y の [f58r](https://collections.library.yale.edu/iiif/2/1006188/full/full/0/default.jpg) を用意。C の52番台は Piko の[実演](https://nirunghuton.fc2.net/blog-entry-20.html)、[表R49](https://nirunghuton.fc2.net/blog-entry-25.html)・[R50](https://nirunghuton.fc2.net/blog-entry-28.html)等の公刊資料。図・記事の確認に必要な情報として索引に残した。R53単独の計算はYやCの52番台を読み込まない。第52段の公刊図との照合を読み直すには同パックの REPRODUCE.md に従う。

## 再計算

Linux で CPython 3.12.16、lxml 6.1.1、g++ 14.2.0、bash と coreutils を使用。C++20対応、/tmp等の一時ディレクトリでコンパイル・実行可能であること。証明の検査に assert を使うため Python -O や g++ -DNDEBUG は不可。ディレクトリ構成の例（検査用の複製で実行）：

    export VM_ROOT=/path/to/R VM_ASC=/path/to/C
    export LEAF_CACHE=/path/to/M VOY_SOURCE_DATA=/path/to/W
    cd "$VM_ROOT"/round53-piko-native
    sha256sum --quiet -c SHA256SUMS
    python3 -B sources.py
    python3 -B tables.py
    bash run.sh
    python3 -B tables.py
    sha256sum --quiet -c SHA256SUMS

最初と最後のハッシュ検査だけは外部資料不要。sources.py 照合は第52段の索引と同梱JSONが必要。tables.py は本文中の表4個、差の下限、外部入力のハッシュを照合する。run.sh は自作 C++ と Python のみ。一巡の実測は約6分、環境で異なる。結果ファイルを削除せず、既存結果との**完全一致**を save() で確認する。各段階を別に試す際もLOCK等の対象は残す。内部の確認ファイルの一部は以前の計算結果のハッシュも含む。

## 読み順

1. baseline.py → calendar.json。暦法書と注釈書はHTMLタグを除きエンティティを展開、NFC後の結合記号を除き、5種の語末形を通常形へまとめる。א〜תの連続を1語、ASCII丸括弧内の本文と参照を除く。中断箇所・各節／注の前後を接続しない。章、節、分断後の断片、語番は1始まり。WLCは語ごとにヘブライ字を抜き出し、語末形をまとめる。行単位の別対照は各行の語数以上の最初の未使用断片の冒頭を必要語数だけ採用、開始断片を全て順に変えても同一試行で一周以上は使わない。二語の長さによる対照と混ぜない。
2. exact.py → exact.json。引用を引く前の二つの方向と一律分離・結合。strict.py → strict.json は旧読み、strict.py --full → full.json は組版の小文字等の子要素も含めた主報告。異なる4種の対象は語組であって転写版ではない（cross.json の editions_changed_on_WLC は旧フィールド名）。候補集合以外の主結果が変わらないことを cross.py で確認した。
3. intervals.py → intervals.json、conflicts.py → conflicts.json。行の分かちを個別に全列挙し、位置の和集合による上限を、実際に成立する分かちと照合する。写本側に旧約由来の除外なし。実文だけの旧約除外の下限は strict.json と同じ方式を元に算出したが、変更された4種が暦法書に1か所もないため、full.json の方式で同じになる。詳しくは METHOD.md。
4. cross.py → cross.json で別の位置生成規則、引用位置、別のC++による2条件を再検算。rollup.py → rollup.json は同一条件の分母・分子と一様な範囲をまとめ、章・版・方向をまたいだ下限と上限を区別する。
