---
name: emsolution-results
description: "EMSolutionの保存結果について、系列・単位・平均窓・相/線間・実効値/振幅・全機換算・出典を確認し、CSVや図の作成方針を整理するときに使う。未計算や未収束を成功としない。"
license: "See references/licensing/LICENSE.md"
---

# 保存結果を条件付きで評価する

1. 今回の入力・版・実行条件に対応した出力か確認する。ファイルの存在と計算の成功は別に扱う。
2. [出力の公開資料](references/docs-links.md)と[評価の確認項目](references/results-check.md)を読み、必要な系列・単位・座標系・時刻/角度窓・倍率を確定する。
3. emso-postが導入済みなら対応するoutput.jsonを別の出力先へCSV化する。対象量や収束/メッシュ情報が未対応なら、対応済みと説明しない。
4. 平均値、基波、実効値、ピーク等は定義と窓を付けて報告し、出典の異なるデータを区別する。

~~~powershell
emso-post export C:/work/case/output.json --out C:/work/case-exports
~~~

出力の定義を調べる際は[任意のDocs MCP](references/docs-mcp.md)でsearch_docs(query=output.json, docs_version=対象版, language=ja)から該当本文/節を取得できる。ローカルの結果データはMCPへ送らず、出力定義と手元のファイルを別に照合する。

保存波形が整数周期や等間隔でないとき、FFT/基波/THDを無条件に算出しない。変換で捨てる点や窓の取り方があるなら説明する。2D積厚やセクター換算が既に適用されていないか確認し、二重換算を避ける。

公開レポートの数値を自分で再計算した値として報告しない。未収束、出力定義不足、必要な損失未計算は、観測値とは分けて残す。
