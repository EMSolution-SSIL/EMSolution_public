---
name: emsolution-transformer-reactor
description: "EMSolutionの変圧器・リアクトルで鉄心・ギャップ・巻線励磁・境界・磁束やインダクタンスの設定を整理するときに使う。ギャップ付き鉄心リアクトルの最小ケースから準備し、電流規格化・飽和・積層条件と実モデルの不足を確認する。"
license: "See references/licensing/LICENSE.md"
---

# 変圧器・リアクトルの設定を準備する

1. 機器・評価目的、対象製品ビルド、既存input/mesh、単位を確認する。最初のケースは[ギャップ付き鉄心リアクトル](references/case-brief.md)。一般の変圧器をこの構成へ置き換えない。
2. 必要な[材料・ギャップ](references/transformer-reactor-guide.md#materials-202609)、[励磁・ポテンシャル領域](references/transformer-reactor-guide.md#excitation-202609)、[境界・メッシュ](references/transformer-reactor-guide.md#boundaries-202609)と[公開Docs](references/docs-links.md)を読む。静磁界の電流指定、B-Hによる飽和、交流/過渡の電圧励磁を区別する。
3. ケースの[設定確認表](references/case-brief.md#settings-review)で実モデルの材料・巻数・電流・ギャップ・次元・積厚・境界・IDを対応付ける。NIの二重計上、通常ギャップと専用GAP_ELEMENTの混同、全領域への一律のPOTENTIAL設定を避ける。PHICOIL流入面と対称面は電流方向を含めて確認する。
4. [計画テンプレート](assets/study-request.json)の未提供値はnullのまま残す。これはソルバー入力ではない。仮のID・材料値・寸法を不足への回答として採用しない。
5. B、断面磁束Φ、巻線鎖交λ、割線/増分L、全体/縮小モデルの換算を区別して確認計画を作る。最小ケースの手順でエネルギー出力や実機損失まで検証済みにしない。

## MCPで仕様を探す

[任意のDocs MCP](references/docs-mcp.md)が使えれば、2026.09・jaで次を調べる。MCPがなければ同梱の公開URLを読む。他skillの導入は必須ではない。

~~~text
search_docs({"query":"COIL","docs_version":"2026.09","language":"ja","limit":3})
get_doc({"doc_id":"handbook/inputControl/17_1_COIL","docs_version":"2026.09","language":"ja"})
search_docs({"query":"BH","docs_version":"2026.09","language":"ja","limit":5})
get_doc({"doc_id":"handbook/inputControl/16_1_3D_Element_Properties","docs_version":"2026.09","language":"ja"})
search_docs({"query":"BOUNDARY","docs_version":"2026.09","language":"ja","limit":3})
get_doc({"doc_id":"handbook/inputControl/13_Boundary_Conditions","docs_version":"2026.09","language":"ja"})
~~~

sectionsの節IDを使い、truncated=trueならnext_offsetとcontent_sha256で続きをそろえる。GAP_ELEMENT・MAG_FLUXが検索0件でも、リンク集から16.2・11章を取得して探せる。device=transformerは候補の絞込みであり、境界資料などを取りこぼす場合はdeviceを外す。reactorという未定義タグを必須にしない。Nextは明示選択し、製品の対応と区別する。

## 引き渡すもの

設定候補と根拠URL・Docs版、元入力からの変更案、未確定項目を優先順で残す。資料取得、静的検査、製品reader受理、実解析・収束、物理比較を分けて報告する。[manifest](assets/manifest.json)の状態を、結果やログなしに確認済みへ変更しない。

本版は設定準備用。実解析を依頼範囲に含めるかは利用者の指示に従う。実行が保留の場合はsolverやpyemsolを起動せず、再開に必要な情報をまとめる。
