# 検証記録：初期資材とDocs MCP

確認日：2026-12-30。

## P1初期資材（PR #1）

| 確認 | 結果 |
| --- | --- |
| Python helperのユニットテスト | 29件成功。版/言語の分離、別名・日本語JSON、導入の上書き拒否、単独skillの参照、PMSM計画の単位と未確認状態など |
| skill形式 | 5件をskill-creatorのバリデーターで確認し成功 |
| 公開Docsリンク | 日本語/英語×2026.09/Nextの446 URLをHTTP確認し全件200 |
| 参照整合 | JSON構文・重複キー、catalogの重複ID、ローカル相対参照、skill同梱のライセンス/リンク集を確認 |
| PMSM計画 | 4極/1,500 rpmの50 Hz、周期20 ms、120点の要求刻み1/6000 s、正弦波3 Armsの振幅を確認 |
| 外部出典 | 公開eMotorSolutionの固定セットアップURLと提供元のHTTP URLを確認。提供元のHTTPSはこの環境でTLS接続できなかったため、元資料と同じHTTPリンクを使用 |

索引は各公開Sphinx検索indexのハッシュ・取得日時を記録しています。リンク確認はその時点の取得可否であり、本文の全条件・数値例や製品の受理を全件検証した意味ではありません。

P1時点の未実施：MCPサーバーの実装/接続、独立agentによる行動評価、製品ビルド・実行、Dモデルのreader受理・収束・基準との物理量比較。CAD/完成入力/メッシュ/参照結果の同梱はありません。

公開Docsの非公開リポジトリやeditorの原稿を取得して配布する処理はありません。helperのライブ取得は公開サイトの索引とリンク確認だけです。


## 公開Docs MCP

PR #1の最終確認後にmainへマージし、そのmainからDocs MCPを実装しました。

| 確認 | 結果 |
| --- | --- |
| 自動テスト | P1互換31件＋MCP43件、計74件成功 |
| stdio実接続 | 4 tools、version resource、文書resource、エラー応答を確認 |
| 公開ページの本文取得 | 日英×2026.09/Nextの446ページを確認。442件は本文あり、4件は公開側の空ページとして明示 |
| コード保持 | 公開励磁源ページを7分割で取得・再構成し、POTNODEのSMAT_ID=10と他のJSON値・配列を確認 |
| wheel | catalog 446件・実行module・ライセンスを同梱。moduleがソースと一致 |
| 隔離導入 | 別venvのsite-packagesから、checkout外で起動。公開日英取得とofflineの明示版検索が成功 |
| 版と障害 | Nextは明示指定。latest取得不能時は明示版の選択を要求。期限切れcacheは明示許可時だけ使用 |
| skill | 5件の形式、単独導入と参照を保持 |

空ページは両版/両言語のtutorials/turorialsです。内容を推測で補わずcontent_status=emptyと出典を返します。全ページの意味・入力条件の再監査や、任意の全文フレーズ検索を完了したという意味ではありません。

確認環境はWindows、Python 3.13.12、MCP SDK 1.28.1。stdioではprotocol 2025-11-25で接続しました。pydantic-settings 2.16.4のSDK内部forward-reference警告がstderrに出ますが、抑制せず接続・呼出しを確認しました。

この段階でも製品実行、入力checkerのMCP adapter、Dモデルの実解析、ユーザーのMCP設定変更は行っていません。MCPが参照するのは既公開Docsサイトで、非公開原稿やeditorではありません。
