# PMSMの設定と結果確認

## 目的とモデルを決める

無負荷誘起電圧、コギング、電流–トルク、dq特性、損失では必要な励磁・運動・保存量が異なります。まず目的と、2D/3D・全周/セクター・回転/固定角のモデルを確認します。eMotorSolutionで既に用意された処理が適切ならその経路を使い、一般の既存メッシュを扱うEMSolution解析と混同しません。

## 公開仕様をMCPで調べる

emsolution_docsが使える場合は、版・言語を固定して目的ごとに調べます。例えば2026.09の磁化設定はget_related_guides(device=pmsm, goal=MAGNET, docs_version=2026.09, language=ja)からget_docで本文へ進みます。device=pmsmだけの候補一覧は広い分類であり、必要な設定の一覧ではありません。

2026.09のDモデル検索が0件でも、モデルが計算できないという意味ではありません。Dモデルの形状・巻線・参照条件はケースの公開出典、各入力キーは対象版Docs、採用値は利用者の既存モデルから確認します。外部のCADやGitHub資料はこのMCPの取得範囲外です。

Nextの部分モデル換算等を参考にするときはNextと明記し、対象製品へ自動適用しません。MCPがなければ同じ公開URLをWebで参照できます。

## 設定前にそろえる情報

| 分類 | 確認すること |
| --- | --- |
| 形状 | 極・スロット・相数、長さ単位、積厚、空隙、回転部/固定部、メッシュID |
| 巻線 | スロット割当、巻数/コイルと巻数/相、極性、直並列、Y/Δ、抵抗の定義 |
| 材料 | 鉄心B-H、積層、磁石の磁化方向と特性、導体の扱い、温度 |
| 励磁 | 相/線電流、実効値/振幅、波形、相順、進角の基準 |
| 運動と境界 | 機械角/電気角、回転数、周期/反周期、滑り境界、時間刻みの整合 |
| 換算 | セクター→全機、積厚、回路の直並列、既に製品が行う換算の有無 |

これらをサンプル値で埋めず、対象入力・公開仕様・設計資料から確定します。既存入力へJSON抜粋を統合するときは、他の電源、SERIES_IDS、行列、材料、参照IDを保持します。

<a id="settings-202609"></a>

## 2026.09の磁化・励磁・運動設定

以下は2026.09日本語Docsで確認した設定の対応です。対象製品/pyemsol版と元input/meshを別に確認し、同じ版の本文をMCPまたは公開URLで読みます。実モデルのID・相基準・初期角はこの表から決まりません。

### 磁化：MAGNETと一定値の時間関数

一様磁化を使う場合、17_Field_SourceのMAGNETでINPUT_TYPE=0とし、data内の正のMAT_ID、局所座標系COORD_ID、3成分のMXYZ[T]を対応付けます。各極の向きと極性を座標系・物性領域へ対応させてください。Brのスカラー値だけではMXYZは確定しません。要素ごとの磁化や減磁曲線を使う元モデルは、その入力方式を保持します。

MAGNET.TIME_IDはテキスト・JSONとも1以上が必須です。一定磁化でも倍率1を与える時間関数の正のIDを参照します。0は磁化なしになるため、無負荷電流0 Aの指定と混同しません。OPTION=0の一定関数はC0=1と変動項0で構成できます。JSONではC0とTEXPが必須で、TEXP等の条件も満たす必要があります。

出典：[MAGNETの一様磁化](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_7_MAGNET.html#id6)、[磁化TIME_ID](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_7_MAGNET.html#time-id)、[時間関数の解析式](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/18_Time_Function.html#id5)。

### 励磁：巻線系列・電源・時間関数を対応付ける

既存の巻線ソース表現、CIRCUIT/NETWORKの構成、他の電源・系列・行列を保持します。NETWORKを使う場合は対応moduleが必要です。

| 確認箇所 | 対応・注意 |
| --- | --- |
| FEM要素のSERIES_ID | 元の巻線ソース系列を参照する。要素IDや接続ノードとは区別 |
| ID / START / END | 元の回路接続を維持。電流・電圧の向きはSTART→END |
| CPS.TIME_ID | 電流[A]を返す時間関数を参照。電圧源経路ならVPS |
| COIL.TIME_ID | CIRCUIT/NETWORKへ接続するCOIL側は0。MAGNET.TIME_ID>0とは条件が異なる |
| COIL/PHICOILのCURRENT | 規格化電流。巻線では巻数として理解できるため、元の巻数・符号・電源電流の対応を確認 |
| REGION_FACTOR / REGION_PARALLEL | 部分モデルと全機、直列/並列の換算を確認。既に掛かっている倍率を重ねない |

正弦波の相電流に限り、片振幅Ipk=√2×Irmsです。OPTION=0の解析式ならC4のcos項に片振幅、TCYCLEに周期[s]、PHASE4に位相[deg]を与えられます。各相の相順・進角の定義と、ロータ/巻線に対する相基準は実モデルで確定します。PHASE4は省略時0として読まれるため、未確定の位相を省略によって0へ確定させないでください。

出典：[NETWORKの使用方法](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_9_NETWORK.html#id7)、[FEM系列](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_9_NETWORK.html#fem)、[CPS電流源](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_9_NETWORK.html#id24)、[COILのTIME_ID](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_1_COIL.html#time-id)、[COILの規格化電流](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_1_COIL.html#current)、[PHICOILの規格化電流](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_4_PHICOIL.html#current)、[回路換算](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_9_NETWORK.html#region-factor)。

### 運動：19_Motionと機械角の時間変化

回転スライド方式のモデルなら、19_Motion配列要素のtype=SLIDE_MOTIONを使用し、motion_data.MOTION_IDとPHI_TIME_IDを対応付けます。JSONは19_Motion.typeから運動種別を決めるため、テキスト版のMOTION値を2_Analysis_Typeへそのまま追加する形式ではありません。

回転角は全体座標系のz軸周り、x軸基準・右ねじ方向を正とする機械角[deg]です。機械速度n[rpm]を規定する場合はθm(t)=θm0+6nt（tはs）。OPTION=0の解析式ではC0が初期角、C1が6nに対応し、TEXPも必須です。電気角の時間関数をPHI_TIME_IDへ流用せず、初期角を元メッシュの配置・相基準と照合します。

可動部メッシュの順序/運動ID、スライド面、回転軸と原点、周期/反周期条件、時間刻みを確認します。SUBERIは交流定常スライド法のすべり条件です。一定速時間領域解析と区別し、誘導機の例の値をそのまま採用しません。OPTION=3で運動方程式を解く場合は、一定速規定とは別に慣性・負荷等の設定が必要です。

出典：[JSONの運動種別](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/2_Analysis_Type.html#motion)、[運動データと回転角](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/19_Motoin.html#motion-data)、[回転スライド](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/19_Motoin.html#rotor-mesh-2d)、[時間関数OPTION](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/18_Time_Function.html#option)。

## 基本的な計画上の計算

機械回転数n [rpm]、極数Pに対し、電気周波数はf=nP/120 [Hz]。電気1周期は機械角720/P [deg]です。正弦波の相電流に限り、振幅は実効値のsqrt(2)倍です。波形・電流定義が異なる場合に一律適用しません。

時間刻みを1/(fN)と要求しても、実際の回転境界・メッシュの許容刻みと一致するかは別途確認が必要です。変更時は元の数値条件を保存し、差分を記録します。

## 結果を採用する前に

- 無負荷誘起電圧：相/線間、基波/波形全体、実効値/片振幅、回転数を区別。
- トルク：電流・進角の定義、平均窓、定常化、セクター/全機の換算を記録。
- コギング：無負荷条件、機械角周期、保存点、空隙メッシュ依存を確認。
- dq：軸の基準、見かけ/微分インダクタンス、電流と飽和条件を明記。
- 損失：銅損・鉄損・磁石渦電流等の範囲、平均窓、時間/メッシュ依存、未計算の損失を分ける。

収束と保存量の確認に加え、必要なメッシュ/時間刻みの感度比較を行います。任意のモデルに共通の1%等の許容差を設定せず、比較する量・条件・基準に応じて決めます。

公開Docsの入力設定、目的別ガイド、Dモデルの具体的な出典は各skillのreferences/docs-links.mdとcase-studies/pmsm-dmodelを参照してください。
