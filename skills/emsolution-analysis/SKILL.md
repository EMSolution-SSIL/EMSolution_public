---
name: emsolution-analysis
description: "既存のEMSolution/pyemsolモデルで解析の前提・設定差分・実行手順・保存物を整理するときに使う。モデル作成を推測で完結させず、実行環境と適用版を確認する。"
license: "See references/licensing/LICENSE.md"
---

# 既存モデルの解析を計画・確認する

1. 対象機器、求める量、入力/メッシュと出典、製品/pyemsol版、使用できる実行経路を確認する。Dモデルを指定されていなければ、Dモデルの数値へ置き換えない。
2. [実行とAPIの公開資料](references/docs-links.md)、[計画項目](references/run-plan.md)を使い、励磁・材料・境界・時間/周波数・保存量を整理する。
3. 元入力と数値条件を保持し、変更する値と理由、外部参照、独立した出力先、期待する確認項目を実行前にまとめる。
4. 実行が依頼範囲に含まれる場合だけ、導入済みの通常のEMSolution/pyemsol環境を使う。この公開キット自体には実行サーバーやソルバーはない。
5. 実際の終了・出力・収束を確認し、入力の受理と物理量の比較を分けて記録する。

仕様を調べる際は[任意のDocs MCP](references/docs-mcp.md)を使える。pyemsolの手順はsearch_docs(query=pyemsol, category=execution, docs_version=対象版, language=ja)で探し、本文を読んで実環境と照合する。Docsの取得だけではpyemsolの導入・実行は行われない。

機器別の確認では巻線・磁化・電流/角度規約、積厚/セクター/回路倍率を確認する。PMSMのDモデルを明示した場合だけ対応case skillの手順を使う。

ログがない・途中で停止した・出力が古い場合は未確認/失敗として扱い、既存のoutput.jsonの存在だけで今回の成功としない。ソルバー設定や材料を一律にサンプルへ変更しない。
