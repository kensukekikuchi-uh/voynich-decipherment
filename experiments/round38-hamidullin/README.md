# daiin が2回でも、同じ一語が同じ姿で2度書かれたのか

**著者が挙げた二つの候補なら、別の5抜粋にある対象11語をすべて含む。ただし一方だけを自動選択する規則は得られなかった。** 同じ研究の別ページでの整合性であり、手稿のラテン語解読ではない。

## まず字形、次に読み

Konstantin Hamidullin [Note on the Voynich Manuscript 2.14（2024-05-05）](https://www.academia.edu/118585077/Note_on_the_Voynich_Manuscript_2_14) 表1・2、§3.3、§4、§5。以下はWeb公開の著者稿から読んだ文字列。特殊フォント・下付き字の抽出損失を除外できず、印刷版の全異体がこの通りという意味ではない。最初から非決定的と断る説である。

1. [f36r 冒頭第3行](https://collections.library.yale.edu/iiif/2/1006144/300,275,1710,740/full/0/default.jpg)。§4の20・21語は Web でともに `daiin`、読みは順に `aliī / hālī`。だが第2語初字は ZL/RF で特殊記号 @152;、IT/VTでは g。独立の位置限定仮読2件でも第1語の8形に対し、第2は確定せず（[READERS](READERS.md)）。ここを同一綴りの重複という証拠に使えない。
2. **同じ筆形のすべてが別字という逆推論も不可。** RFで同じ特殊記号が1個だけあるIT共通行1,075中、他の全文字と区切りを変えずに英小文字1つだけを当てたとき一致する294行では d が291、g が2、l が1。f36r は少ない g の側。ページや行ではなく対象筆形の比較で、転写同士に継承もある。飾りや異体の可能性を除去できない。
3. [f37r 第6・7行末](https://collections.library.yale.edu/iiif/2/1006146/100,100,2600,1600/full/0/default.jpg) は両方とも4転写が `daiin` で一致するが、§4の40語目は H、45語目は I（下記）。画像では6行末は2者がaの小輪を認め、7行末では2者とも閉じが不確か。**現代転写で同じ**というところまで。9行末は前語との境目、11行末は a と短斜線の区別で転写も分かれた。大きさや間隙で意味を後付けしなかった。

## 固定した対照

[事前条件](PLAN.md) 後の原文欄と訳語欄を空白順で位置合わせ。f37r, f42r, f83r, f84r, f115r は順に76,12,15,11,15語。対象は最初の2面で10＋1、残り3面は0。著者の別稿や外部の正解ではない。a/iの統合による後付けの移動なし。d は L（l か ll）、aiin/ain は Ī/Ō。h無視。長短を分けず L と語末 i/o を要求し、長音記載も別に保持。著者の §5 は母音をさらに広げる可能性に言及しており、この試行は提案すべてを尽くすものではない。

|対象|daiin → H / I|dain → O / V|分類一致|各入力に1出力を最適固定する上限|
|---|---|---|---|---|
|著者の5抜粋|8 / 2|1 / 0|11/11|9/11|
|4転写とも指定位置で単語が同じ|7 / 1|1 / 0|9/9|8/9|

H＝hālī、I＝aliī、O＝aliō、V＝hālō。長音指定は11件全て一致した。採用形を最初から2通り許し、非対象語からの誤検出や逆向き一意性は検査していない。ここから任意の新しい文を読めたことにはならない。

### 外部のラテン語だと候補はどれほど残るか

[UD Latin ITTB](https://github.com/UniversalDependencies/UD_Latin-ITTB)、[UDante](https://github.com/UniversalDependencies/UD_Latin-UDante)、[LLCT](https://github.com/UniversalDependencies/UD_Latin-LLCT)、[PROIEL](https://github.com/UniversalDependencies/UD_Latin-PROIEL)、[Perseus](https://github.com/UniversalDependencies/UD_Latin-Perseus) の手稿とは独立な文章で、訓練718,103語の同条件は i末尾で729件8形、oで1,009件8形。未使用テスト80,807語では i末尾で74件6形、oで190件6形。訓練最多の illi / alio だけで当たったのは48/74と78/190。テストの alii は20件、hali は0件。ジャンル、綴り、時期が異なるため作者の異形を否定するデータにはしない。[Poggioの15世紀ラテン語笑話](https://sourcebook.stanford.edu/text/bracciolini_joke_5/)（1538年バーゼル刊本によるStanfordの校訂資料）第5,13,27,54,81話では548語中 i/o に1件ずつしかなく頻度比較に使えない。

[Whitaker's Words 移植版](https://github.com/mk270/whitakers-words) の [DICTLINE.GEN](https://github.com/mk270/whitakers-words/blob/master/DICTLINE.GEN#L21905) と [INFLECTS.LAT](https://github.com/mk270/whitakers-words/blob/master/INFLECTS.LAT#L1104) では hal- の動詞は第1活用。素の語幹＋通常の活用語尾だけなら halo は作れるが hali は作れず、現在受動不定詞なら -ari など。第3活用には -i がある。著者は活用変更を許し独自の表4を置くので、通常辞書からの直接出力と追加規則を区別した。著者使用の正確な辞書版や全派生語解析までは復元していない。

## 追試

Python 3.12、当フォルダで以下を実行。fetch 以外の通信は不要。配布元が変わればハッシュ不一致で停止。写真は --visual 指定時のみ。原データは再配布しない。

```sh
export VOY_MARG_DATA=/path/to/new/cache
python fetch.py --visual
python -B probe.py | cmp - score.json
python -B latin.py | cmp - latin.json
sha256sum -c SHA256SUMS
```

- 著者の公表Web版の表現を別途再照合する場合、同版§4で f36r first paragraph, f37r, f42r beginning of the third paragraph, f83r, f84r, f115r の各欄を、原文転写 x と作者ラテン文 y に分ける。欄間のページ表記・抽出不能な欄外記号を含めない。各欄は空白ごとに分割しラテン欄の句読点・括弧のみ取り除き、大小・@・長音を保持しUnicode NFC。英訳は使わない。各面に配列 x,y をもつJSON（例 `{"f36r":{"x":[...],"y":[...]},...}`）を用意し `python author.py /path/input.json | cmp - witness.json`。公開抽出と原PDFの非同一の可能性は留保。witness は対象の序数・符号、各欄の半角空白再結合SHA256、語数だけ。本文セクションのURLに学術誌による保証があるとはしない。
- probe は対象語だけ、4版の対応位置を照合。f37rの1,4,6,7,9,10,11行とf42rの17行。行内左からの序数または行末からの距離、10行目は図による割り込み直後にある次語から左へ1語。IVTFFでは図をまたぐ記号は境界、曖昧なコンマは境界とみなさない。@152; の比較も同じ表面の正規化、重複行番号は除外。英小文字1個に限るので全異体を網羅しない。
- latin はCoNLL-Uの整数IDの語形、Poggioはbodyの #Transcription のみ。大小・アクセントを落とし j→i、h無視、標準側は a/e/i/o と連続する l 1組（1–2字）のみ、末尾 i/o。感度側は母音に u/y も含める。これは綴りの制約で、真の語源・長短・発音や著者の全競合規則を自動判定しない。Whitakerは hal（動詞）とali（形容詞）のみ、品詞・活用番号の一致または共通語尾による直接生成。
