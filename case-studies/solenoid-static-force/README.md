# ソレノイド：静止位置の電磁力評価を準備する最小ケース

本キットで作成した設定準備用のケース。単一巻線・ヨーク/鉄心・可動子・有限空隙・周囲空気を最小構成とし、可動子を一つの位置に固定した直流励磁の静磁界を出発点にする。実機データや再現済みベンチマークではない。

寸法・位置・材料・電流・入力/メッシュ・IDは未提供。完成したsolver input、CAD、メッシュ、基準力は同梱しない。[機器ガイド](../../guides/devices/solenoid-actuator.md)と公開Docsで条件を整理する。

<a id="case-steps"></a>

## 設定準備の順序

1. 既存モデルと目的を確認し、可動子の固定位置・原点・正方向・空隙長を対応付ける。可動子という理由で運動連成や運動IDを追加しない。
2. 材料と励磁を整理し、N・I・規格化CURRENTとポテンシャル領域を確認する。
3. 可動子の節点力を評価する方法・対象を選ぶ。物性別、空気を含む領域積算、面結果、分布保存は別の設定として照合する。
4. 可動子表面の周囲空気層、領域境界、外側境界と対称性を確認する。FORCE_REGIONSの指定だけで空気層を補ったことにはしない。
5. 力の対象・単位・座標・符号を記録する。装置全体のtotalを可動子の吸引力と読み替えない。
6. 今回は資料検索・設定計画まで。製品readerによる入力受理・実解析・メッシュ比較は保留する。

| 確認するもの | 対応ガイド | 未確定として保持するもの |
| --- | --- | --- |
| 位置と装置構成 | [固定位置](../../guides/devices/solenoid-actuator.md#fixed-position) | 形状、次元、積厚、位置の基準・空隙長 |
| 材料・巻線・電源 | [材料と励磁](../../guides/devices/solenoid-actuator.md#material-excitation) | 材料/B-H、巻数・電流・極性、各参照ID |
| 力の算出・積算・保存 | [評価法](../../guides/devices/solenoid-actuator.md#force-method) | 可動子物性、空気を含む領域、面物性、TYPEと保存方式 |
| 空気層と境界 | [領域と境界](../../guides/devices/solenoid-actuator.md#air-boundary) | ポテンシャル方式、空気層、外側領域、対称面、メッシュ |
| 出力の解釈 | [座標・符号](../../guides/devices/solenoid-actuator.md#force-results) | 出力と対象の対応、評価軸、換算・比較条件 |

<a id="settings-checklist"></a>

## 実モデルとの照合欄

公開Docs 2026.09・jaで確認した条件を、実モデルへ採用するときの確認欄。資料を取得しただけではチェックせず、元入力・メッシュ・材料資料と対応が取れた項目にだけチェックする。現在は実モデル未提供のため、すべて未確認のままにする。

- [ ] **固定位置・解析種別**：位置の原点・正方向・有限空隙と既存形状を対応付ける。直流静磁界のSTATIC=1、AC/TRANSIENT/STEADY_CURRENT=0を候補とし、線形かB-H非線形かを決める。運動入力を自動追加しない。
- [ ] **材料の対応**：鉄心・可動子・巻線・空気のMAT_IDを特定する。空気の相対MU=1と実材料のMU/B-Hを区別し、B-Hを使う場合は曲線ID、H/Bの単位・先頭(0,0)・点数・非負の傾きとNON_LINEAR=1を照合する。
- [ ] **励磁の定義**：COIL/PHICOILを選び、巻数N・実電流I・規格化CURRENT・向きを記録する。PHICOILなら巻線MAT_IDSと正の流入面SMAT_IDを結び、Bn=0面または周期対称面であることを確認する。
- [ ] **電源への接続**：CIRCUITを使う場合、ソースSERIES_ID→SERIES_IDS→電源PS_ID/TYPE/TIME_ID→時間関数の参照をたどる。回路接続COILのTIME_ID=0、電流源TYPE=0、定数関数のC0/TEXPを確認し、INITIAL_CURRENTで静磁界電流を代用しない。
- [ ] **力の対象と保存**：実可動子の物性別・空気を含む領域別・面別のどれを採用するか決める。11章FORCE_NODALのTYPEと、必要時の10.3章の分布保存を別に記録する。FORCE_REGIONSの存在でTYPE=2になる条件、面物性の実在、NとN/m³を確認する。
- [ ] **表面節点と空気層**：対象周囲に一層以上の空気があり、対象表面の節点がトータルポテンシャル領域に入ることを確認する。必要なEXTEND_TOTAL_for_COILの条件を照合し、FORCE_REGIONSへのID追加だけで済ませない。
- [ ] **外側境界・対称面**：遠方境界とDIRICHLET/NEUMANNの条件を電流の向き・ポテンシャル領域と照合する。無限境界なら追加データを指定し、必須のDISTANCE_JUDGE[m]が正で最小節点間距離より小さいことを確認する。
- [ ] **結果の読み方**：可動子とpropertyNum/積算対象、出力座標と評価軸・正方向、対称処理と実機換算を記録する。全装置のtotalを可動子の吸引力とせず、TYPE=2の追加領域と実出力の対応は実行再開後に確認する。

詳しい入力条件と根拠リンクは[材料・励磁](../../guides/devices/solenoid-actuator.md#material-excitation)、[力出力](../../guides/devices/solenoid-actuator.md#force-method)、[空気層・境界](../../guides/devices/solenoid-actuator.md#air-boundary)を参照する。

計画JSONでは、材料出典はmaterials、N/Iと規格化はexcitation、対象・評価軸はforce_evaluation、空気層と境界はmesh_and_boundary、実IDはbindingsへ記録する。未提供の値/IDはnull、元入力はmodel_input=null、メッシュはmesh_files=[]のままとし、このチェックリストに合わせて数値を仮置きしない。

<a id="unresolved"></a>

## 未確定項目（再開時の重要順）

1. 製品ビルド、元入力/メッシュと単位、固定位置・形状・空隙・次元。
2. 材料・B-H・積層、巻数・電流・規格化・向きと各実ID。
3. 力の対象物性/領域/面、周囲空気層とポテンシャル領域、評価方法。
4. 境界・局所メッシュ、評価軸・符号・出力の対応、換算と基準値・許容差。

今回の準備のために一括回答する必要はない。入力作成・実行を再開するときに、必要な項目から確定する。仕様上のTYPE=1等と、未提供の物性番号・位置を区別し、不足をID=0や位置=0で埋めない。

## 計画資料と検証段階

[study-request.json](study-request.json)は計画用。nullと空配列は未提供・未確定で、ゼロや不存在を意味しない。EMSolution/pyemsolへsolver inputとして渡さない。[manifest.json](manifest.json)で確認段階を保持する。

文書取得と配布形式の検査を実施対象とし、製品reader受理・実解析・収束・物理比較は未実施。複数位置のF-x、運動方程式・ばね/摩擦、過渡の吸引応答や熱評価へ検証済みの範囲を広げない。
