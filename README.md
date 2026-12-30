# EMSolution Public Support Kit

EMSolution / pyemsolを使うための公開支援資材です。製品ソースとは独立して、Agent Skills、公開Docsの分類索引、機器別ガイドとケーススタディを管理します。

汎用4 skill、PMSM Dモデル用1 skill、変圧器・リアクトル用1 skill、ソレノイド・電磁アクチュエータ用1 skillと、公開Docsを検索・取得する読取り専用stdio MCPがあります。ソルバー・製品バイナリは含みません。製品未導入でも資料の検索・本文取得とケースの準備を利用できます。

| 入口 | 用途 |
| --- | --- |
| [公開Docs分類リンク集](docs/topic-map.md) | 版・分類から仕様や設定ガイドを探す |
| [Docs用MCP](mcp_servers/emsolution/README.md) | 公開版一覧・検索・本文取得・関連ガイド |
| [セットアップ](docs/setup.md) | skillの導入、検索、検証 |
| [skillsからDocs MCPを使う](docs/using-docs-mcp.md) | 接続確認・引数例・版/分割・取得範囲 |
| [対応範囲](docs/compatibility.md) | 文書版、静的確認、実行確認の区別 |
| [初期版の検証](docs/validation.md) | helper・skill・公開リンクの確認と未実施範囲 |
| [PMSMガイド](guides/devices/pmsm.md) | 巻線・電流・磁化・運動・結果評価の確認 |
| [変圧器・リアクトルガイド](guides/devices/transformer-reactor.md) | 鉄心・ギャップ・巻線・境界・磁束/Lの設定準備 |
| [ギャップ付き鉄心リアクトルcase](case-studies/gapped-core-reactor/README.md) | 最小ケースの手順と未確定項目 |
| [ソレノイド・アクチュエータガイド](guides/devices/solenoid-actuator.md) | 固定位置の力評価法・空気層・積算対象・境界・符号 |
| [静止位置の電磁力case](case-studies/solenoid-static-force/README.md) | 最小ケースの設定準備と未確定項目（[検証範囲](docs/solenoid-actuator-validation.md)） |
| [Dモデルcase](case-studies/pmsm-dmodel/README.md) | 公開資料に基づく設定・再現準備 |

## Skills

| Skill | 使う場面 |
| --- | --- |
| [emsolution-docs](skills/emsolution-docs/SKILL.md) | 公開Docsの版・言語・該当ページを調べる |
| [emsolution-input-check](skills/emsolution-input-check/SKILL.md) | 入力の単位・キー・参照・既存データ保持を確認する |
| [emsolution-analysis](skills/emsolution-analysis/SKILL.md) | 既存モデルの解析計画と導入済み製品の利用手順を作る |
| [emsolution-results](skills/emsolution-results/SKILL.md) | 保存結果の単位・評価窓・換算・未確認範囲を確認する |
| [emsolution-solenoid-actuator](skills/emsolution-solenoid-actuator/SKILL.md) | ソレノイドの静止位置の力評価に必要な設定を準備する |
| [emsolution-transformer-reactor](skills/emsolution-transformer-reactor/SKILL.md) | 変圧器・リアクトルの設定を整理し、最小リアクトルケースを準備する |
| [emsolution-case-pmsm-dmodel](skills/emsolution-case-pmsm-dmodel/SKILL.md) | 4極24スロットDモデルを明示した作業を進める |

~~~powershell
python scripts/catalog.py search "永久磁石" --version 2026.09 --lang ja
python scripts/catalog.py search "誘導機" --version next --lang ja
python scripts/install_skills.py emsolution-docs emsolution-case-pmsm-dmodel --destination C:/work/my-skills --dry-run
python scripts/pmsm_preflight.py
~~~

最後のコマンドは計画上の単位・周期を確認し、未確認項目があるため終了コード2を返します。製品の入力受理や実解析を行った結果ではありません。

## 公開資料の扱い

索引は既に公開されたDocsサイトのページ名・URL・分類だけを収録します。非公開リポジトリの原稿、editorのソース、製品コード、顧客データは含めません。公開Docsのリポジトリにアクセスする必要はありません。

DモデルのCADは同梱していません。提供元から別途取得し、[出典と利用上の区別](NOTICE.md)を確認してください。eMotorSolutionの公開結果は参照元の結果であり、本キットで再計算したものではありません。

[ライセンス](LICENSE.md)はSSILの公開支援資料向け条件です。製品と外部データにはそれぞれの条件が適用されます。
