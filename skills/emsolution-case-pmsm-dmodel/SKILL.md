---
name: emsolution-case-pmsm-dmodel
description: "電気学会の4極24スロットPMSM Dモデルを明示したEMSolution解析の設定・再現準備に使う。D1や一般のPMSMと区別し、公開資料・巻線・励磁・運動・換算・結果の確認を行う。"
license: "See references/licensing/LICENSE.md"
---

# PMSM Dモデルの設定と再現を準備する

対象は電気学会の4極24スロットDモデル。D1や任意のPMSMをこのケースへ置き換えない。

1. [ケースの出典と手順](references/case-brief.md)を読み、対象データ、目的、利用者が持つ既存input/mesh、製品/pyemsol環境を確認する。
2. [PMSMの設定・評価](references/pmsm-guide.md)と[公開Docs](references/docs-links.md)を必要な箇所だけ読む。2026.09では[磁化・励磁・運動の対応](references/pmsm-guide.md#settings-202609)を使う。巻線、材料、磁化、位相、機械角/電気角、積厚・セクター・回路換算を照合する。
3. assets/study-request.jsonは計画の例でありソルバー入力ではない。1,500 rpm、0/3 Arms、120点は参照ケースの条件として扱い、既存モデルへ自動適用しない。
4. 4極/1,500 rpmなら50 Hz、電気1周期20 ms、要求120点なら約0.166667 ms。正弦波の3 Armsは約4.24264 A振幅。実際に許容される刻み・相基準・保存条件は別途確認する。
5. CADから準備する場合は提供元から取得する。完成したEMSolutionモデルがない場合は不足データを示す。eMotorSolutionの公開形状生成経路を使う作業は、同製品のセットアップと区別して進める。
6. 実行依頼があれば入力差分と条件をまとめて通常の製品環境を使う。誘起電圧、平均トルク、コギング等を同じ定義・窓・倍率で評価する。

公開仕様は[任意のDocs MCP](references/docs-mcp.md)でも取得できる。get_related_guides(device=pmsm, goal=MAGNET, docs_version=対象版, language=ja)等で目的を絞り、本文を読む。Dモデル固有の出典はcase-brief.mdに従う。Dモデル検索0件をモデル未対応と断定せず、一般仕様から巻線・磁化・条件を推測で補わない。

## 未確定の対応を保持する

実モデルの物性/系列/座標/時間関数/運動ID、相順・進角基準、ロータ初期角は[ケースの未確定項目](references/case-brief.md#model-bindings)に従って未確定のまま記録する。仮のIDや初期角0で不足を埋めず、PHASE4の省略時0も未確定位相の採用値にしない。参照条件の換算値と、元モデルへ採用した値を分ける。

## 引き渡すもの

採用した入力/メッシュ・版・励磁/運動/材料・換算・出力先、収束と比較の結果、未確認範囲を残す。

本skillの初期版は公開資料に基づく準備用。CAD・完成モデル・実解析結果は同梱せず、reader受理・収束・物理量の再現は本キットでは未検証。参照元の数値を本キットで検証したgolden値にしない。
