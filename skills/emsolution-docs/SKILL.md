---
name: emsolution-docs
description: "EMSolutionの公開Docsを、版・言語・入力キー・機器・解析目的から探して根拠を示すときに使う。資料検索や仕様確認を対象にし、解析の実行は別のskillで扱う。"
license: "See references/licensing/LICENSE.md"
---

# 公開Docsを探して出典を示す

1. 対象製品と確認したい内容を整理し、Docs版と言語を決める。指定がなければ公開latestを使い、解決した版を回答へ書く。
2. [分類済み公開リンク](references/docs-links.md)から必要なページを選ぶ。キット全体があればscripts/catalog.py searchで入力キー・日本語/英語の別名・機器を検索できる。
3. MCPが導入済みならlist_docs_versionsで版を確認し、search_docsで候補を探しget_docで該当節を読む。機器/目的からはget_related_guidesを使える。truncated=trueならnext_offsetで続きを取得し、content_sha256を引き継いでからコード例を利用する。MCPがなければ通常のWeb読取りで同じ公開URLを開く。このskillにMCPは必須ではない。
4. 文書版、該当ページ/節、要点、未取得/未確認の内容を示す。

## 版と根拠

Nextだけのガイドを使う場合はNextの参考資料と明記する。対象製品にその機能があるとは推測しない。文書名や索引だけを読んだ状態で本文を確認済みとしない。

リンクが読めない場合はURLと取得失敗を示し、同梱リンク集や既公開サイトの索引から別経路を探す。非公開リポジトリへのアクセスや非公開原稿の転載を一般ユーザーへ要求しない。

出力には「質問への回答」「公開出典」「適用版と残る条件」を含める。全Docsや他のskillを一括で読む必要はない。
