---
name: emsolution-solenoid-actuator
description: "EMSolutionのソレノイド・電磁アクチュエータで、固定位置の磁界・吸引力の設定を準備するときに使う。材料・巻線・節点力の積算対象・周囲空気・境界・力の符号と、実モデルの不足情報を確認する。"
license: "See references/licensing/LICENSE.md"
---

# ソレノイド・電磁アクチュエータの静止位置の力評価を準備する

1. [最小ケース](references/case-brief.md)を使い、既存input/mesh、製品ビルド、位置の基準・空隙・電流・評価対象を確認する。可動子を固定した静磁界を、運動応答の確認へ置き換えない。
2. 必要な[材料・励磁](references/solenoid-actuator-guide.md#material-excitation)、[力の評価法](references/solenoid-actuator-guide.md#force-method)、[空気層・境界](references/solenoid-actuator-guide.md#air-boundary)、[座標と符号](references/solenoid-actuator-guide.md#force-results)を読む。
3. 磁性体の可動子の力と巻線のJ×Bを区別する。11章のFORCE_NODALは積算結果のオブジェクト、10.3章は分布保存の整数で、同じ値を転用しない。可動子の対象物性/領域、周囲空気層、表面節点がトータル領域に入ることを照合し、全装置のtotalを吸引力にしない。
4. [計画テンプレート](assets/study-request.json)はsolver inputではない。位置・材料・電流・ID・評価軸が未提供ならnullで保持する。規格化CURRENTと電源電流、対称処理と全体換算を二重計上しない。
5. [実モデルとの照合欄](references/case-brief.md#settings-checklist)に材料/B-H、励磁の参照IDと規格化、力の対象、境界の採用条件を残す。資料取得済みとモデル照合済みを分け、未確定欄を推測で完了にしない。reader受理、実解析・収束、物理比較も別に報告し、[manifest](assets/manifest.json)をログなしに検証済みへ変更しない。[未確定項目](references/case-brief.md#unresolved)を再開条件とする。

## MCPで必要な仕様を読む

[任意のDocs MCP](references/docs-mcp.md)が使えれば、版と言語を固定して検索・本文取得を行う。MCPがなければ[公開リンク](references/docs-links.md)を読む。他skillの導入は必須ではない。

~~~text
search_docs({"query":"force","docs_version":"2026.09","language":"ja","limit":5})
get_doc({"doc_id":"handbook/inputControl/11_Print_Output","docs_version":"2026.09","language":"ja","max_chars":30000})
get_doc({"doc_id":"handbook/inputControl/10_3_Post_Files","docs_version":"2026.09","language":"ja"})
get_doc({"doc_id":"handbook/inputControl/16_Material_Properties","docs_version":"2026.09","language":"ja"})
~~~

FORCE_NODALという検索が0件でも、同梱リンクと返されたsectionsから該当節を取得できる。節IDは実際の応答で確認し、長いコードはnext_offsetとcontent_sha256で続きをそろえる。機器タグの候補を全件必須とせず、Nextは明示的な参考として扱う。

この版は設定準備用。実行が依頼範囲に含まれるかは利用者の指示に従う。実解析が保留ならsolver/pyemsolを起動せず、実モデルの不足と再開条件をまとめる。
