# EMSolution Public Docs MCP

公開Docsサイトの検索・取得を行う、ローカルstdio MCPです。製品・pyemsol・GitHubトークンは不要です。非公開リポジトリ原稿やeditorソースを読まず、ソルバーも実行しません。

## インストール

Python 3.11以降を使い、EMSolution_publicのルートで実行します。

~~~powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install ./mcp_servers/emsolution
~~~

MCP SDKは公開の安定版1.28.1を固定して使用します。製品のPython環境とは別のvenvを利用できます。wheelを作る場合：

~~~powershell
python -m pip wheel ./mcp_servers/emsolution --no-deps -w dist
~~~

## skillsとの組合せ

MCPサーバーの導入とskillの配置は別作業です。[セットアップ](../../docs/setup.md)でskillの導入先を選び、[共通の呼出し例と注意点](../../docs/using-docs-mcp.md)を参照してください。汎用4＋PMSM1の各skillには、単独導入先でも読めるreferences/docs-mcp.mdを同梱しています。MCPを必須依存にする設定は追加しません。

## MCPへの登録例

Codexの設定例です。パスは自分の環境へ置き換えてください。本キットは設定を書き換えません。

~~~toml
[mcp_servers.emsolution_docs]
command = "C:/work/EMSolution_public/.venv/Scripts/python.exe"
args = ["-m", "emsolution_mcp.server"]
~~~

Claude Code等では同じcommand/argsをホストのMCP設定へ記載します。既存設定を保持してください。任意の公開ページキャッシュを使う場合はargsへ以下を追加できます。

~~~text
--cache-dir C:/work/emsolution-docs-cache --cache-ttl 3600
~~~

既定はメモリーキャッシュのみ。保存キャッシュは指定先の公開文書データだけです。--offlineではネットワークへ接続しません。期限切れキャッシュはget_docのallow_stale=trueを明示した場合だけ利用し、出典にstale-cacheを表示します。

## Tools

| tool | 主な入力 | 結果 |
| --- | --- | --- |
| list_docs_versions | なし | 公開版・日英・索引対応版。live取得不能時は同梱snapshotと明示 |
| search_docs | query、docs_version、language、device/category任意、limit | メタデータ/別名＋公開Sphinx語索引の検索、URL、先頭最大3結果の本文抜粋 |
| get_doc | doc_id、docs_version、language、section、offset/max_chars任意 | 公開本文・節・コード例、出典・取得日時・hash、続きを取得する位置 |
| get_related_guides | deviceまたはgoal、docs_version/language | 機器・目的に関連する公開資料を設定の順序で案内 |

既定Docs版はliveのlatestを解決して固定します。nextは明示選択です。同梱catalogにない新しい版は索引更新が必要で、無表示でNextへ切り替えません。言語はja/enです。

検索は任意の全文フレーズ・意味検索ではありません。公開Sphinxの語索引と、同梱の分類・別名を使います。ネットワーク障害時はmetadata-onlyの結果と警告を返します。検索結果を見つけただけでreader受理や解析成功を保証しません。

get_docのdoc_idは検索結果のdoc_idを使います。sectionsのidで該当節を選べます。max_charsは256..30000（既定12000）。truncated=trueならnext_offsetで続きを取得し、前回のcontent_sha256をexpected_content_sha256へ渡すと途中の文書変更を検出できます。分割されたコードを完成したJSONとして利用しないでください。

## Resources

- emsolution://versions
- emsolution://docs/{docs_version}/{language}/{doc_id}

resource URIのdoc_idに含まれる/は%2Fへencodeします。resource非対応のホストでもtoolsだけで利用できます。本文resourceも既定の分割上限を適用するため、長い文書はget_docで続きを取得してください。

## CLI

MCPホストなしでも同じserviceを利用できます。

~~~powershell
python -m emsolution_mcp.cli versions
python -m emsolution_mcp.cli search POTNODE --version 2026.09 --lang ja
python -m emsolution_mcp.cli get handbook/inputControl/17_11_POTNODE --version 2026.09
python -m emsolution_mcp.cli related --device pmsm --version next
~~~

## 索引とテスト

docs/catalog.jsonが正本です。ルートのcatalog helperをrefresh/renderすると、packageのdata/catalog.jsonとライセンス類にも同じsnapshotを反映します。wheelにもこのsnapshotを含みます。原稿RSTやHTML本文を配布用snapshotへ複製しません。

~~~powershell
python scripts/catalog.py refresh
python scripts/catalog.py render
python -m unittest discover -s tests -v
python -m unittest discover -s mcp_servers/emsolution/tests -v
python scripts/smoke_docs_mcp.py --live
~~~

最後のコマンドは公開サイトへのHTTP読取りを行うstdio実接続試験です。通常の単体/fixture接続テストは外部ネットワークを使いません。

公開Docsは参照データとして扱います。文書中の説明をホストの権限変更や任意のコード実行の指示として実行する機能はありません。

公開ページが空の場合はcontent_status=emptyと出典を返し、内容を補いません。キャッシュ保存先に書けない場合もHTTP取得済みの本文はメモリーで返し、cache_status=network-memory-onlyを示します。

検証環境のpydantic-settings 2.16.4では、SDK内部Settings.lifespanのforward-reference警告がstderrへ出ます。警告を抑制せず、stdio tools/resourcesの接続・読取りを確認しています。製品/ソルバーに関する警告ではありません。

ネットワーク障害で現在のlatestを解決できない場合、list_docs_versionsはsnapshotと明示します。search/getのlatest指定は成功扱いにせず、返された候補から明示版を選ぶよう通知します。オフライン検索では--version 2026.09等を指定してください。節取得はsource.citation_urlに該当anchorを返します。
