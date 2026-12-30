# 変圧器・リアクトルskillの検証範囲

2026-12-30確認。作成対象はemsolution-transformer-reactorとギャップ付き鉄心リアクトルの設定準備資料。

| 確認 | 結果・範囲 |
| --- | --- |
| 既存helperテスト | 31件合格。6 skillの配布構造、単独コピー時の相対リンク、既存PMSM計算・未検証状態の保持を含む。 |
| skill形式 | skill-creatorのquick_validateが合格。自動選択の品質や解析能力の認証ではない。 |
| 新skillの単独配布 | 14ファイルを一時フォルダーへコピーし、相対リンクとライセンス、計画の未確定ID、reader/solver未実行状態を確認。 |
| 生成元との同期 | catalog.py renderを繰り返し、追加差分なしを確認。既存5 skillと446件の索引データは変更なし。 |
| 公開リンク | 新skillの分類リンク48 URL（日英・2026.09/next）が取得成功。Nextの内容を2026.09の仕様確認へ使用していない。 |
| MCPによる本文 | 2026.09・jaの12文書を確認。10文書は全ページ、時間関数18.1とMAGNETIC出力は選択節の全体。長い3ページはhashを固定して続きを取得。 |
| skillの手順からの検索・取得 | 新規SKILL.mdをファイルから読み、COIL/BH検索とTIME_ID・BH_CURVE_ID・GAP_ELEMENTの節取得を確認。グローバル導入や自動検出の検証とは別。 |

根拠のURL・取得日時・hashと確認範囲は[MCP取得記録](transformer-reactor-mcp-evidence.json)に保存する。公開ページは後日変わる可能性があり、文書版と製品ビルドを別に記録する。

実モデルのreader受理、実解析、収束、メッシュ・境界感度、実測/基準値との比較は未実施。計画用JSONはソルバー入力ではなく、実解析は保留。未確定項目は[ケース資料](../case-studies/gapped-core-reactor/README.md)の優先順で扱う。

この追加ではMCP runtime、製品ソース、導入済みskills・ユーザーMCP設定を変更しない。誘導電動機skillは今回の対象外。
