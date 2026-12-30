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


## skillsからのDocs MCP利用確認（2026-12-30）

会話で利用可能なMCPを直接使い、既存5 skillsの手順を読んで、次の代表的な検索/本文取得経路を確認しました。skillの自動選択・全機器での振舞いや実解析を保証する試験ではありません。

| skill | 対象版・代表経路 | 取得結果 |
| --- | --- | --- |
| Docs | 2026.09 ja / POTNODE検索→本文 | 2候補、本文3,162文字 |
| 入力確認 | 同POTNODE→返されたjson節 | JSON書式286文字、キーを保持 |
| 解析計画 | 2026.09 ja / pyemsol・execution分類→Python実行 | 2候補、本文4,086文字 |
| 結果確認 | 2026.09 ja / output.json検索→出力定義 | 8候補、本文26,988文字 |
| PMSM Dモデル | 2026.09 ja / pmsm＋MAGNET→磁化ソース | 1候補、本文27,873文字 |

上記本文はtruncated=falseを確認。検索0件でも仕様やモデルの不存在を意味しない例として、2026.09のDモデル検索0件を確認しました。Nextの同検索は部分モデル換算ガイド1件ですが、Dモデル固有の完成入力ではありません。ケースの外部出典はこのMCPの範囲外と案内します。

MCPの接続登録とskill配置が別である点、単独導入に必要な呼出し例、doc_idとidの区別、版/言語・節・分割、失敗/空本文/cache、資料取得と検査/実行の区別を補足しました。agents/openai.yamlにMCP必須依存や新しい起動ポリシーは追加していません。

共通案内の正本はdocs/using-docs-mcp.mdです。scripts/catalog.py renderで5 skillのreferences/docs-mcp.mdへ同一内容を配布します。skillを単独コピーしても他skillやrepo相対パスに依存しません。
