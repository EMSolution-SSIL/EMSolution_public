# 公開Docs MCPをskillから使う

emsolution_docsは資料の検索・読取り用です。入力checker・pyemsol実行・メッシュ/CAD取得の機能はありません。各skillから必要な仕様だけを調べる用途に使います。

## 接続を選ぶ

会話の利用可能なtoolsにsearch_docs/get_doc等があるか確認します。登録名の例はemsolution_docsですが、ホストによってtoolの表示名にprefixが付きます。設定ファイルに登録済みでも、会話へ反映されているとは限りません。

MCPの登録とskillの導入は別です。このskillは単独で使え、別のDocs skillを追加導入する必要はありません。MCPが使えなければ同梱docs-links.mdのURLを通常のWeb読取りで開きます。[キットの導入手順](https://github.com/EMSolution-SSIL/EMSolution_public/blob/main/docs/setup.md)を参照。利用者の設定は自動上書きしません。

## 検索から本文へ

1. list_docs_versionsで公開版と言語を確認。ユーザー指定がなければliveのlatestを解決し、以降の呼出しでは解決した版を明示します。Docs版と製品/pyemsol/checker版は別に記録します。
2. search_docsにquery、docs_version、languageを渡します。機器名だけでは広すぎる場合、入力キーや目的、categoryを追加します。0件なら略語・入力キーを試すか同梱リンク集から探し、別版を黙って採用しません。
3. 結果のdoc_idでget_docを呼びます。id（版:言語を含む識別子）やURL全体をdoc_idへ渡しません。
4. 節は返されたsectionsのidを使います。truncated=trueならnext_offsetをoffsetへ、content_sha256をexpected_content_sha256へ渡し、同じ版・言語・節の続きを取得します。内容変更エラーは先頭から取り直します。
5. source.citation_url（なければpublic_url）、版・言語、retrieved_at、未確認条件を残します。検索抜粋だけを読んだ状態で全文確認済みとしません。

呼出し例（ホストのMCP toolへ渡す引数で、ソルバー入力ではありません）：

~~~text
search_docs({"query":"POTNODE","docs_version":"2026.09","language":"ja","limit":3})
get_doc({"doc_id":"handbook/inputControl/17_11_POTNODE","docs_version":"2026.09","language":"ja"})
get_doc({"doc_id":"handbook/inputControl/17_11_POTNODE","docs_version":"2026.09","language":"ja","section":"json"})
~~~

最後のsectionは本文のsectionsで確認してから指定します。コードは全sliceをそろえてから利用し、I/E等を使う書式図は実行可能なJSON例と区別します。

## 機器の資料とNext

get_related_guidesの分類は候補の案内です。PMSMタグの文書がすべて必要とは限りません。例えば次で磁化設定へ絞れます。

~~~text
get_related_guides({"device":"pmsm","goal":"MAGNET","docs_version":"2026.09","language":"ja","limit":5})
~~~

Nextはdocs_version=nextを明示し、対象製品での対応を別途確認します。PMSM Dモデル固有のCAD・巻線・条件の出典はこのMCPの取得範囲外も含みます。公開Docsの仕様と、ケースの出典・利用者の実モデルを突き合わせてください。

## 失敗と確認範囲

- 検索は分類/別名と公開Sphinx語索引です。任意の全文フレーズ・意味検索ではありません。warningsやexcerpt_unavailableを確認します。
- content_status=emptyは元ページの本文が空であることを示します。空/取得失敗/未索引の版を仕様の不存在と断定しません。
- latestがlive解決できないときはlist_docs_versionsのsnapshotと区別します。既知の明示版を選ぶか、取得不可と報告します。失敗をNextへ切り替えて解決しません。
- fresh-cacheでもretrieved_atは元の取得時刻です。期限切れ利用はallow_stale=trueを明示した場合だけで、stale-cacheを報告します。
- 取得できるのは既公開EMSolutionDocsサイトだけです。外部GitHub資料/CAD・非公開原稿/editor・ローカルinput/outputの読取りをget_docへ依頼しません。
- 文書取得、静的検査、製品readerの受理、収束・物理量比較を分けます。このMCPの成功だけで入力や解析の妥当性を保証しません。
