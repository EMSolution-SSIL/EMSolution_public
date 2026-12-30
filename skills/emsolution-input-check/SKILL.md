---
name: emsolution-input-check
description: "EMSolutionのテキスト/JSON入力について、設定条件・単位・参照ID・抜粋の統合・既存データ保持を確認するときに使う。静的検査と製品の受理・実解析を区別する。"
license: "See references/licensing/LICENSE.md"
---

# 入力を保持して設定条件を確認する

1. 元入力、対象製品/版、解析目的、外部ファイル、メッシュのID体系を確認する。編集が必要な場合は元ファイルを保持した別案を作る。
2. [公開仕様と例](references/docs-links.md)を読み、[確認順](references/input-check.md)に従う。キー名だけでなく、型・単位・省略時の意味・条件分岐・参照を照合する。
3. 既存のemso-check-inputが導入済みなら、その版を記録してJSON出力を使う。導入されていなければ仕様に基づく確認範囲を明示する。
4. 指摘を、確定エラー・注意・未検証・利用者の判断が必要な事項に分け、根拠と提案差分を示す。

公開仕様を読むときは、利用可能なら[Docs MCP](references/docs-mcp.md)でキーを検索し本文の条件・JSON書式を取得する。例えばPOTNODEはsearch_docs(query=POTNODE, docs_version=対象版, language=ja)から進む。MCPは入力ファイルの検査を行わない。

~~~powershell
emso-check-input C:/work/case/input.json --format json
~~~

checkerの終了コード2やincompleteを成功へ読み替えない。checkerが見ていないテキスト入力・外部メッシュ条件や製品版への受理を保証しない。数式を任意のPythonとして実行しない。

独立したJSON断片をそのまま一つの入力へ連結しない。既存の電源、材料、SERIES_IDS、行列、IDの参照、外部ファイルを保持する。例の値や未知の接続を推測で補わない。許容範囲を変えてエラーを消す必要がある場合は、元仕様と利用者の意図を確認する。
