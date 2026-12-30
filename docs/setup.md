# セットアップ

一般のhelperはPython 3.10以降の標準ライブラリのみを使います。Docs用MCPはPython 3.11以降と公式MCP SDKを使う別パッケージです。いずれもEMSolution/pyemsolは不要です。

## skillを導入する

各skills/<name>フォルダーはSKILL.mdと必要なreferencesを含み、単独でコピーできます。使うagentのskill配置先を指定してください。

~~~powershell
python scripts/install_skills.py emsolution-docs emsolution-input-check --destination C:/work/skills --dry-run
python scripts/install_skills.py emsolution-docs emsolution-input-check --destination C:/work/skills
~~~

同名の導入済みskillがある場合は上書きせず終了します。更新する場合は既存内容を比較し、利用者が別名退避・置換先を決めてください。AGENTS.mdやMCP設定は変更しません。rootのAGENTSはこのrepoを開いたときに使い、解析workspace用はtemplates/AGENTS.analysis.mdを必要に応じて統合します。

## 公開資料を探す

~~~powershell
python scripts/catalog.py search "POTNODE" --version 2026.09 --lang ja
python scripts/catalog.py search "RMS" --version next --device pmsm
python scripts/catalog.py search "" --version 2026.09 --category materials --limit 20
~~~

検索は同梱のメタデータ索引を使い、本文の全文検索ではありません。結果の公開URLを通常のWeb読取りで開いてください。MCPがある環境では利用可能な読取りtoolを使っても構いませんが、[Docs用MCPの導入・登録・利用方法](../mcp_servers/emsolution/README.md)も利用できます。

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
