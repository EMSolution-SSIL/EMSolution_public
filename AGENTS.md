# EMSolution公開支援資材を扱うagentへ

このrepoは利用者向けのskills・公開資料索引・ケースの準備と、公開Docsの読取り専用MCPを管理する。EMSolution/pyemsol本体や計算実行サーバーは含まない。

## 作業を選ぶ

- 仕様を探す場合はskills/emsolution-docs、入力の確認はemsolution-input-checkを読む。
- 一般の解析はemsolution-analysis、保存結果の確認はemsolution-resultsを使う。
- Dモデルを明示した作業ではemsolution-case-pmsm-dmodelを読む。一般的なPMSM依頼を勝手にDモデルへ置き換えない。
- 変圧器・リアクトルの設定はemsolution-transformer-reactorを使う。最小のギャップ付き鉄心リアクトルは設定準備用で、完成した解析モデルではない。
- ソレノイド・電磁アクチュエータの固定位置での力評価準備はemsolution-solenoid-actuatorを使う。静止位置のケースから運動応答まで検証済みと広げない。
- 一度に全skill・全Docsを読まず、該当するreferencesから進む。
- 公開仕様の取得にemsolution_docsを使う場合は、各skillのreferences/docs-mcp.md（生成元docs/using-docs-mcp.md）を必要時に読む。MCP未導入でも公開URLを参照できる。

## 根拠・版・モデル

公開Docsの版と言語を記録する。MCPでは公開list_docs_versionsのlatestを解決して版を固定し、同梱helperではdocs/catalog.jsonのsnapshotであることを示す。Nextのガイドを参照する場合は明示し、対象製品の機能に自動適用しない。利用者の製品/pyemsol/checkerの版と検査範囲を別に記録する。

入力・メッシュ・材料・巻線・回路・境界・ユーザー指定の数値条件を保持する。抜粋は元入力へ統合する案として示し、未提供のID・結線・相基準・倍率を推測しない。既存結果は上書きせず別フォルダーで比較する。

「文書を見つけた」「入力を静的に確認した」「readerが受理した」「収束した」「基準と比較した」を分けて報告する。未検証を成功と書かない。

## 公開範囲

公開DocsのURLと公開可能なオリジナル資材だけを扱う。非公開原稿・editor・製品ソース・ライセンス・顧客データを持ち込まない。外部CADや他製品のcaseを同梱するときは出典と配布条件を確認する。

## このrepoを変更する場合

一般のPython helperは標準ライブラリを基本とする。Docs用MCPは別パッケージで公式SDKを使い、製品Pythonとは分離できる。判定ルールを本体readerから再実装せず、導入済みchecker/APIに接続する。

変更したhelperはpython -m unittest discover -s tests -vで検証する。索引更新時はpython scripts/catalog.py refresh、python scripts/catalog.py renderを実行し、python scripts/validate_kit.py --check-liveで公開リンクを確認する。生成されたtopic-mapとskill内リンク集は手で別々に編集しない。

MCPを変更したときは、導入済みの専用venvでpython -m unittest discover -s mcp_servers/emsolution/tests -vを実行する。wheelにもcatalogとライセンスを含める。ライブ試験は公開サイトへの読取りに限定する。

ユーザーのAGENTSやMCP設定を自動上書きしない。skillの動作にMCPが必須でないことを保持する。
