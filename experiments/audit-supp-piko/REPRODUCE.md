# 追加点検を再生する

元とは別の書込可能領域 W で行う。ここで R は転写3ファイルのルート、O は凍結 round52-piko、C はFC2の8記事、M はSefariaの5 API JSON、Y はYale JPEGの各ディレクトリ。INPUTS.tsv の19入力のバイトSHAを先に検査。元ファイルも sha256sum -c で確認する。記事HTMLは非実行で読み、図は埋込み印刷の字を目視のみ。Python 3.12.16、g++ 14.2.0。監査側の計算は Python 標準ライブラリと g++ のみ。元プログラムの別領域完全再生は元の再現文書の構成を使用し、54ファイルの検査を含め exit 0（検査ログSHA cb60f81e67ae8dd73fafc8d9de71ff48b72c35040c7f00ba822854ab3259efcc）。監査では下の別実装も実行した。写真の出典と原寸矩形は README-ja.md。

    A=/path/to/frozen/audit-supp-piko
    mkdir -p "$W/public"
    cp "$C"/52piko{19,20,22,25,26,28,30}.htm "$W/public/"
    test ! -e "$W/public/52piko27.htm"
    python3 -B "$A/mechanical.py" pre "$W/public" "$W"
    sha256sum "$W/candidate.txt"  # 先に保持してから次を行う
    python3 -B "$A/mechanical.py" post "$W/public" "$W" "$C"
    g++ -std=c++17 -O2 -fPIC -shared "$A/editcost.cxx" -o "$W/editcost.so"
    python3 -B "$A/line_align.py" "$W/editcost.so" "$R" "$W/public" "$O" "$W/ALIGN-AUDIT.json"
    python3 -B "$A/corpus_audit.py" "$C" "$M" "$O" "$W"
    g++ -std=c++17 -O3 "$A/verify_upper.cxx" -o "$W/independent-certifier"
    python3 -B "$A/cert_summary.py" "$W/independent-certifier" "$W" "$O"

照合対象は PHASE-1.json、PHASE-2.json、ALIGN-AUDIT.json、CORPUS-AUDIT.json、INDEPENDENT-CERTIFICATE.json。凍結時刻は結果と分離。手順は当初の公刊記事の掲載順や筆者のワークブックの動きを検証するものではない。公開元改版でINPUTS.tsvのバイト一致が失われた場合、元パックに沿い本文配列や埋込み図の内容ハッシュを個別確認する。異なる版で移植した結果を、ここでの凍結結果と混ぜない。
