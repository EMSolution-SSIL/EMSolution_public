# セットアップ

一般のhelperはPython 3.10以降の標準ライブラリのみを使います。Docs用MCPはPython 3.11以降と公式MCP SDKを使う別パッケージです。いずれもEMSolution/pyemsolは不要です。

## skillを導入する

各skills/<name>フォルダーはSKILL.mdと必要なreferencesを含み、単独でコピーできます。MCPを登録しただけではskillは導入されません。また、任意のフォルダーへコピーしただけではagentに自動検出されない場合があります。

Codexで解析workspaceをC:/work/caseとする例は、同workspaceの.agents/skillsへ配置します。ユーザー共通なら公式案内の$HOME/.agents/skillsを選べます。既存環境で別の配置先を使っている場合は現在のskill一覧と保存先を確認し、同名を重複導入しないでください。[公式のskill配置先と呼出し方](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)。他のagentではそのホストの配置先を指定します。

~~~powershell
python scripts/install_skills.py emsolution-docs emsolution-input-check emsolution-analysis emsolution-results --destination C:/work/case/.agents/skills --dry-run
python scripts/install_skills.py emsolution-docs emsolution-input-check emsolution-analysis emsolution-results --destination C:/work/case/.agents/skills
~~~

PMSM Dモデルを使う場合は同じ配置先へemsolution-case-pmsm-dmodelも追加します。まず--dry-runで対象を確認し、意図した場所であれば--dry-runを外してコピーします。

~~~powershell
python scripts/install_skills.py emsolution-case-pmsm-dmodel --destination C:/work/case/.agents/skills --dry-run
~~~

変圧器・リアクトルの設定準備にはemsolution-transformer-reactorを追加できます。ギャップ付き鉄心リアクトルの計画用JSONを含みますが、ソルバーへ渡す完成入力ではありません。

~~~powershell
python scripts/install_skills.py emsolution-transformer-reactor --destination C:/work/case/.agents/skills --dry-run
~~~

ソレノイド・電磁アクチュエータの静止位置での力評価を準備する場合はemsolution-solenoid-actuatorを追加できます。位置・材料・電流・IDは利用者のモデルへ対応付ける計画項目で、完成した解析モデルは含みません。

~~~powershell
python scripts/install_skills.py emsolution-solenoid-actuator --destination C:/work/case/.agents/skills --dry-run
~~~

Codex CLI/IDEでは$emsolution-docs等の名前を明示して依頼でき、デスクトップではskill一覧から選択できます。導入しても表示されなければホストを再起動し、配置先・有効状態・重複名を確認してください。

同名の導入済みskillがある場合は上書きせず終了します。更新する場合は既存内容を比較し、利用者が別名退避・置換先を決めてください。AGENTS.mdやMCP設定は変更しません。rootのAGENTSはこのrepoを開いたときに使い、解析workspace用はtemplates/AGENTS.analysis.mdを必要に応じて統合します。

## 公開資料を探す

~~~powershell
python scripts/catalog.py search "POTNODE" --version 2026.09 --lang ja
python scripts/catalog.py search "RMS" --version next --device pmsm
python scripts/catalog.py search "" --version 2026.09 --category materials --limit 20
~~~

このcatalog helperの検索は同梱のメタデータ索引を使い、本文の全文検索ではありません。結果の公開URLを通常のWeb読取りで開けます。

## MCPをskillと組み合わせる

[Docs用MCPの導入方法](../mcp_servers/emsolution/README.md)に従って専用venvへ導入した後、MCPを使うホストへ登録します。Codexの例です。パスは自分の導入先へ置き換え、既に同名接続がある場合は再登録せず現在値を確認してください。

~~~powershell
codex mcp add emsolution_docs -- C:/work/EMSolution_public/.venv/Scripts/python.exe -m emsolution_mcp.server
codex mcp get emsolution_docs --json
~~~

登録後は会話のtoolsにsearch_docs/get_doc等があるか確認します。設定が見えてもtoolsに出ない場合は、ホストのMCP接続またはアプリを再起動してください。[公式MCP設定案内](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)。

[共通の引数例・版/節/分割・失敗時の扱い](using-docs-mcp.md)は各skillのreferences/docs-mcp.mdにも同梱します。skillをコピーするhelperはMCPの導入や設定変更をしません。MCPがなくても同梱公開リンクをWebで参照できます。

利用例：

| skill | 依頼例 |
| --- | --- |
| emsolution-docs | 2026.09日本語のPOTNODEを検索し、本文とJSON書式の出典を示す |
| emsolution-input-check | 既存POTNODE入力を保持して、対象版の型・条件・参照IDを確認する |
| emsolution-analysis | 既存モデル用のpyemsol実行手順を対象版Docsで調べ、実行前の計画にまとめる |
| emsolution-results | output.jsonの定義を調べ、手元の保存結果と評価窓・倍率を照合する |
| emsolution-solenoid-actuator | 2026.09のforce検索から節点力・空気層・出力の本文を取得し、固定位置の力評価の設定と不足を整理する |
| emsolution-transformer-reactor | 2026.09のギャップ付き鉄心リアクトルについてCOIL・B-H・境界の本文を取得し、設定と未確定項目を整理する |
| emsolution-case-pmsm-dmodel | Dモデルを指定し、既存入力の磁化設定をMAGNET本文とケースの出典から確認する |

MCPは公開Docsの読取りだけです。ローカルinput/outputの検査、pyemsol実行、外部CADの取得は各skillが別の手段で扱います。対象データがなければ準備・未確認として報告します。

## 索引を更新する

~~~powershell
python scripts/catalog.py refresh
python scripts/catalog.py render
python scripts/validate_kit.py --check-live --report local-validation.json
~~~

refreshは公開versions.jsonと公開Sphinx検索索引のみを取得し、JavaScriptを実行しません。生成日時・索引SHA256をcatalogへ保存します。ローカルのキャッシュ時点と現在の公開内容が異なる可能性を、回答時に区別してください。

## PMSMケースの準備

~~~powershell
python scripts/pmsm_preflight.py
python scripts/pmsm_preflight.py --cad C:/work/Dmodel_CAD.dxf
~~~

前者は電気周波数・周期・要求時間刻み・正弦波の電流振幅を確認します。後者もCADのハッシュを追加するだけで、幾何形状・単位やメッシュを検証しません。モデル・reader・物理量に未確認があるため終了コードは2です。

## 開発用の確認

~~~powershell
python -m unittest discover -s tests -v
python scripts/validate_kit.py
~~~

validate_kitはJSON、相対参照、skillの参照と公開リンクを検査します。製品を起動する検査ではありません。
