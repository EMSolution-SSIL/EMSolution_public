# EMSolution公開支援資材を扱うagentへ

このrepoは利用者向けのskills・公開資料索引・ケースの準備を管理する。EMSolution/pyemsol本体やMCPサーバーは含まない。

## 作業を選ぶ

- 仕様を探す場合はskills/emsolution-docs、入力の確認はemsolution-input-checkを読む。
- 一般の解析はemsolution-analysis、保存結果の確認はemsolution-resultsを使う。
- Dモデルを明示した作業ではemsolution-case-pmsm-dmodelを読む。一般的なPMSM依頼を勝手にDモデルへ置き換えない。
- 一度に全skill・全Docsを読まず、該当するreferencesから進む。

## 根拠・版・モデル

公開Docsの版と言語を記録する。既定はdocs/catalog.jsonのlatest。Nextのガイドを参照する場合は明示し、対象製品の機能に自動適用しない。利用者の製品/pyemsol/checkerの版と検査範囲を別に記録する。

入力・メッシュ・材料・巻線・回路・境界・ユーザー指定の数値条件を保持する。抜粋は元入力へ統合する案として示し、未提供のID・結線・相基準・倍率を推測しない。既存結果は上書きせず別フォルダーで比較する。

「文書を見つけた」「入力を静的に確認した」「readerが受理した」「収束した」「基準と比較した」を分けて報告する。未検証を成功と書かない。

## 公開範囲

公開DocsのURLと公開可能なオリジナル資材だけを扱う。非公開原稿・editor・製品ソース・ライセンス・顧客データを持ち込まない。外部CADや他製品のcaseを同梱するときは出典と配布条件を確認する。

## このrepoを変更する場合

Python helperは標準ライブラリを基本とする。判定ルールを本体readerから再実装せず、導入済みchecker/APIに接続する。

変更したhelperはpython -m unittest discover -s tests -vで検証する。索引更新時はpython scripts/catalog.py refresh、python scripts/catalog.py renderを実行し、python scripts/validate_kit.py --check-liveで公開リンクを確認する。生成されたtopic-mapとskill内リンク集は手で別々に編集しない。

ユーザーのAGENTSやMCP設定を自動上書きしない。skillの動作にMCPが必須でないことを保持する。
