# 変圧器・リアクトルの設定ガイド

対象Docsは2026.09。最初はギャップ付き鉄心リアクトルの静磁界・電流指定を準備する。変圧器の交流電圧励磁、突入、鉄損・温度は後の拡張で、静磁界だけでは評価しない。

[ギャップ付き鉄心リアクトルの最小ケース](../../case-studies/gapped-core-reactor/README.md)に、必要データと未確定項目をまとめる。既存モデルを受け取った場合はその形状・入力・単位・IDを保持し、このケースの構成へ置き換えない。

## 1. 解析目的とモデル

最初の問いを「指定した直流電流で、鉄心とギャップにどの方向・程度の磁束が生じるか」とする。最小構成は、鉄心の閉磁路、その途中の有限長の空隙、1組の巻線、周囲空気。複数ギャップや漏れ磁路を持つ実機は元の構成を記録する。

三次元・二次元平面・軸対称の選択は形状から決める。例えば通常の角形鉄心を便宜的に軸対称にしない。二次元平面では積厚と端部漏れの扱い、縮小モデルでは巻線・境界・倍率の整合を確認する。

<a id="materials-202609"></a>

## 2. 解析種別・材料・ギャップ

JSONの16_Material_Propertiesはオブジェクトで、その中の16_1_3D_Element_Propertiesは配列。各要素の正のMAT_IDを実メッシュへ結び、MagneticPropertyに磁気特性を記述する。省略可能な16_2_2D_Element_Propertiesも配列で、専用ギャップ要素などの面物性に使う。件数は配列長から決まり、テキストのNO_MAT_IDS・NO_SMAT_IDSをJSONの件数キーとして追加しない。

| 設定箇所 | 最小ケースでの選び方・注意 |
| --- | --- |
| 2_Analysis_Type | 静磁界はSTATIC=1、AC=0、TRANSIENT=0、STEADY_CURRENT=0。線形の準備段階はNON_LINEAR=0、B-Hによる飽和を見る段階はNON_LINEAR=1へ分ける。 |
| 16_Material_Properties / 16_1_3D_Element_Properties | メッシュのMAT_IDを対応付ける。JSONの各物性内MagneticPropertyにMUやBH_CURVE_IDを設定する。空気は相対透磁率1。鉄心の線形MUは材料資料から選び、架空の定数で確定しない。 |
| MagneticProperty.BH_CURVE_ID / 20_BH_Curve | 正の曲線IDを既存データへ結ぶ。B-Hを設定してもNON_LINEAR=0では非線形評価にならない。20_BH_Curveの各要素はBH_CURVE_IDとdataを持ち、dataのH/B同長配列またはH_Bの組を使う。 |
| MagneticProperty.PACKING | 積層材を均質化する場合だけ、PACKING_FACTOR・COORD_ID・PACKING_DIRECTIONを材料と座標に合わせる。占積率をギャップの等価置換に使わない。線形材料の異方性はMU_XYZ側で扱う。 |
| 通常の空気ギャップ | 本ケースの準備方針は有限厚さの空気領域をメッシュで表す方法。ギャップの総長・個数・断面・端部を確認する。gapという機器名だけで専用GAP_ELEMENTを追加しない。 |
| 専用GAP_ELEMENT | 既存モデルが採用している場合は16.2の面要素物性として別途照合する。THICKNESSはm、MUは相対値。通常の空気領域との自動変換や、両方への厚さの二重指定をしない。 |

B-HはH[A/m]・B[T]。通常の等方性曲線は原点から始まる2点以上とし、後続の正値、勾配や外挿域を元資料と照合する。電磁鋼板の型式・温度・方向が不明なら未確定とする。積層の平均Bと鉄部Bは区別して記録する。静磁界では渦電流・鉄損を評価できないため、これを理由に既存の導電率や損失データを削除しない。

根拠: [物性JSONの階層](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_Material_Properties.html)、[解析種別](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/2_Analysis_Type.html)、[体積物性](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_1_3D_Element_Properties.html)、[B-H](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/20_BH_Curve.html)、[面物性・専用ギャップ要素](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_2_2D_Element_Properties.html)。

<a id="excitation-202609"></a>

## 3. 巻線と電流を結ぶ

巻数N、電流I[A]、起磁力NI[A-turn]を別々に記録する。CURRENTという同じ名前でも、ソースの規格化値と電源電流を混同しない。

| 経路 | 設定方法と選択条件 |
| --- | --- |
| 外部電流磁場ソースCOIL | 有限要素メッシュと独立した巻線形状を定義する。コイル位置と変形ポテンシャル領域の整合が必要。COIL.POTENTIALと体積物性のPOTENTIALを照合し、既定の番号を実モデルの対応として採用しない。巻線形状のTYPE、寸法・方向は未提供なら未確定。 |
| メッシュ内のPHICOIL | 巻線領域のMAT_IDS、流入面の正のSMAT_ID、規格化CURRENT、SIGMAを照合する。流入面・領域の成立条件と断面内電流分布はCOILと異なり、名前だけ差し替えない。 |
| 電流指定CIRCUIT | 最小の接続候補は1系列・1電源。SERIES_IDSを元ソースのSERIES_IDへ結び、電源TYPE=0、TIME_IDを電流関数へ結ぶ。IN_CON=1は系列数と電源数が同数で各々独立接続の場合。既存の行列や他の電源定義を消さない。 |
| 定数の時間関数 | 正のTIME_IDを持つOPTION=0でC0に電流値を設定する方法を候補とする。JSONではC0とTEXPが必須。定数関数ではC1〜C6を0にし、TEXP・TCYCLEの条件も本文で確認する。INITIAL_CURRENTを静磁界の電流指定の代用にしない。 |

例えばソースの規格化CURRENTをNにし、接続した電流関数をI[A]とする規約なら起磁力はNIとなる。すでにソース側がNIを含む場合へNやIを再度掛けない。符号・巻き方向・電源接続と、どの値を変えて電流掃引するかを記録する。回路接続したCOILのTIME_IDは0とし、回路側で時間関数を指定する。直接時間関数を使う既存入力は、その規約を確認して保持する。

PHICOILの流入面はBn=0面または周期対称面に置く条件がある。SMAT_IDが正で定義済みでも、任意の切断面を流入面に選べるとは限らない。周期面を通じてつながる巻線のPART分けも本文で確認する。CAL_Je=0/1の意味と、ソースのSIGMAと渦電流用物性SIGMAの役割を分ける。静磁界の準備用として渦電流を評価済みとはしない。

### ソースとポテンシャル領域

物性のPOTENTIALは0がトータルポテンシャル領域、1以上が変形ポテンシャル領域を表す。鉄心・導体はトータル領域に置き、外部ソースCOILは変形領域内または計算領域外に置く条件を照合する。COIL.POTENTIALは対応する変形領域の番号へ結ぶため、鉄心・空気・コイルに一律の値を設定しない。これらの領域条件が成立するかは実メッシュで確認する。

第3章の全体のポテンシャル方式と、物性ごとの領域番号は区別する。磁性体を含む磁気スカラーポテンシャル方式（第3章のPOTENTIAL=1,3）ではEXTEND_TOTAL_for_COIL=1とする条件がある。節点力を求める場合にも領域拡張の条件があるが、本ケースでは方式・メッシュ・評価目的が未確定のため一律に採用しない。[物性の領域条件](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_1_3D_Element_Properties.html#potential)と[領域拡張](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_Material_Properties.html)を併せて読む。

CIRCUITの外部L/RとCOILの内部インダクタンスを重複計上しない。COILの自己・相互インダクタンスを必要とする場合はCALC_INDと積分要素の要否を確認する。解析領域の倍率REGION_FACTOR、回路並列数REGION_PARALLEL、電源と系列の出力範囲は別々に記録し、PMSM等のセクター倍率を流用しない。NETWORKは別の接続表現であり、CIRCUITの行列や既定値をそのまま移さない。

根拠: [COIL](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_1_COIL.html)、[PHICOIL](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_4_PHICOIL.html)、[CIRCUIT](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_8_CIRCUIT.html)、[時間関数18.1](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/18_Time_Function.html#id5)、[CALC_IND](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/4_Shape_Function_Order_Added_Features.html#calc-ind)。

<a id="boundaries-202609"></a>

## 4. 空間境界・メッシュ

外側の空気領域と遠方境界、対称面、ギャップ近傍の分割をセットで確認する。対称性は鉄心形状だけで決めず巻線電流の向きも含めて判断する。FAR_BOUNDARY_CONDITIONや対称面は、他のモデルの設定値をコピーして確定しない。JSONの13_Boundary_ConditionsではFAR_BOUNDARY_CONDITIONと正のDISTANCE_JUDGEが必要で、境界値2の場合は無限境界の追加設定も必要。

以下は静磁界での意味。遠方境界は外側境界、DIRICHLET_PLANE/NEUMANN_PLANEは指定する平面であり、用途を分けて選ぶ。電界解析の同名項目の説明を流用しない。

| 項目・値 | 磁界で課す条件 | 採用前の確認 |
| --- | --- | --- |
| FAR_BOUNDARY_CONDITION=0 | Bn=0（磁束が面に沿う） | 外側空気領域とポテンシャル領域に対して適切か |
| FAR_BOUNDARY_CONDITION=1 | Ht=0（磁場が面に垂直に入る） | 外側境界でこの条件を置く根拠があるか |
| FAR_BOUNDARY_CONDITION=2 | 無限境界要素 | INFINITE_BOUNDARY_CONDITIONのBE_CENTER等を実形状に合わせる |
| FAR_BOUNDARY_CONDITION=3 | 外部COILのHtを与える | COILがメッシュ外にあり、全領域がトータル領域という条件を満たすか |
| DIRICHLET_PLANE | Bn=0 | 指定面で形状と電流方向の対称性が成立するか |
| NEUMANN_PLANE | Ht=0 | 同上。形状が対称という理由だけでは選ばない |

Bnは磁束密度の法線成分、Htは磁場の接線成分。遠方境界の条件は、トータル領域では全磁場、変形領域では外部COIL磁場を除いた誘起磁場に作用する点にも注意する。最小ケースという理由で0や2を既定の採用値にしない。

ギャップ端部ではフリンジングが生じる。ギャップ幅方向の分割数を固定の万能値にせず、将来の検証計画に局所細分化と空気領域拡大の比較を置く。DISTANCE_JUDGEは正の値をm単位で指定し、最小節点間距離より小さくする。細いギャップの面を誤認する大きさにしない。判定距離の調整と、メッシュ自体の細分化は別の確認項目として扱う。

根拠: [境界条件](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/13_Boundary_Conditions.html)。

## 5. 保存量・評価定義

最初に鉄心・ギャップのBベクトル、磁束積分面とその向き、励磁電流を確認する。MAGNETIC=1はCOILの外部磁場を含む全B、-1はその寄与を除くため比較時に区別する。材料境界で平均された節点Bだけを飽和判定に使わず、要素値・領域・積層鉄部Bの定義をそろえる。

MAG_FLUXの面やループが測る磁束Φ[Wb]と、巻線鎖交数を含むλ[Wb-turn]を区別する。全巻線が同じΦを鎖交する近似ならλ=NΦ。漏れ・鎖交の差がある実モデルでは一つの断面磁束をそのまま全巻線のλにしない。非線形時の割線L=λ/Iと増分L=dλ/dIは異なり、I=0でλ/Iを計算しない。ここで定義したLと製品が出力するインダクタンスの計算法も照合する。

後の概算比較には、線形・一様断面で漏れとフリンジングを無視した磁気抵抗R≈l_core/(μ0 μr A_core)+Σg/(μ0 A_gap)、Φ≈NI/R、L≈N²/Rを使える。これは工学的な概算で、解析済みの基準値・合格許容差ではない。飽和を一定のμrで判定しない。磁気エネルギー出力はこの最小ケースの確認項目に含めない。

根拠: [磁束密度ファイル](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/10_3_Post_Files.html#magnetic)、[磁束積分・出力](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/11_Print_Output.html#mag-flux)。

## 6. 変圧器へ拡張するとき

巻線数・巻数比・極性・接続、負荷、電流/電圧指定、周波数、実効値/振幅、初期磁束・投入位相を追加で確定する。正弦波定常の複素表示と、飽和・突入を含む過渡解析を分ける。単なる静磁界の電流指定から、無負荷損・突入・温度上昇まで検証済みと拡張しない。

## 7. 資料を取得して引き渡す

MCPでは2026.09・jaを明示し、COIL、PHICOIL、BH、BOUNDARYを検索する。静磁界などの日本語やGAP_ELEMENT・MAG_FLUXが検索0件でも仕様の不存在とは限らない。リンク集から該当doc_idを選び、本文のsectionsで節IDを確認してget_docする。機器タグは広い候補で、電界用材料や磁石資料が混ざることもある。必要性は本文から選ぶ。

文書版・公開URL・取得日時・確認範囲を残し、長いページはhashを固定して続きも取得する。Nextの参考ガイドを使う場合は明示的に選ぶ。入力・メッシュの受理、収束、物理比較は別の確認段階として記録する。
