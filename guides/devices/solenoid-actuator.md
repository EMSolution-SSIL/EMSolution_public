# ソレノイド・電磁アクチュエータの設定ガイド

対象Docsは2026.09。最初は、可動子を一つの位置に固定した直流励磁の静磁界から、可動子に働く力を評価する準備を行う。[最小ケース](../../case-studies/solenoid-static-force/README.md)に手順と未確定項目をまとめる。既存装置を例の形状へ置き換えない。

<a id="fixed-position"></a>

## 1. 固定位置と評価対象を決める

最小構成は巻線、ヨーク・鉄心、可動子、有限長の空隙、周囲空気。可動子という機械上の呼び名だけで運動入力や運動IDを追加しない。今回の問いは「この形状・位置と電流で可動子にどの向きの力が働くか」であり、ストローク、投入時の吸引時間、ばね・摩擦、接触応答は後の課題とする。

位置[m]の原点、正方向、空隙長との関係を記録する。閉ギャップ方向を常に正とみなさない。軸対称は形状と励磁が回転対称な場合に検討し、非対称な窓・切欠き等を無視して採用しない。二次元平面なら積厚・端部の扱いも確認する。

<a id="material-excitation"></a>

## 2. 解析種別・材料・励磁

| 項目 | 設定準備と注意 |
| --- | --- |
| 解析種別 | 静磁界は2_Analysis_TypeのSTATIC=1、AC/TRANSIENT/STEADY_CURRENT=0。線形の準備と、NON_LINEAR=1でB-Hを使う飽和評価を分ける。 |
| 物性 | 16_Material_Properties内の体積物性配列を実メッシュのMAT_IDへ結ぶ。空気は相対MU=1。鉄心・可動子のMUまたはB-Hは材料資料から決める。B-HはH[A/m]・B[T]、曲線IDと非線形の有効化を併せて確認する。 |
| 積層 | 積層材ならPACKINGの占積率・座標・板面法線方向を確認。線形異方性とは区別し、積層を空隙長の代用にしない。 |
| COIL | 外部巻線形状で励磁する経路。ソース形状と変形ポテンシャル領域、物性側POTENTIALとの対応を確認する。 |
| PHICOIL | メッシュ内巻線の領域MAT_IDS、流入面SMAT_ID、CURRENT、SIGMAを確認。流入面にはBn=0面または周期対称面という条件がある。COILと名前だけを交換しない。 |
| 電源・時間関数 | CIRCUITを使うなら系列と電源を結び、電流指定のTYPE=0とTIME_IDを対応付ける。回路接続したCOIL側のTIME_IDは0。OPTION=0の定数関数はC0とTEXPがJSONで必須で、他の係数と非負の時間定数条件も確認する。 |

巻数N、実電流I[A]、ソースの規格化CURRENTを分ける。例えば規格化値をN、電流関数をIとする規約なら起磁力はNIとなる。既存のCURRENTが何を含むか不明なままNやIを掛けない。符号・巻き方向と回路の対応を記録し、INITIAL_CURRENTを静磁界の指定電流の代用にしない。CIRCUITとNETWORKの表現や既定値を混ぜない。

根拠: [解析種別](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/2_Analysis_Type.html)、[体積物性](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_1_3D_Element_Properties.html)、[B-H](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/20_BH_Curve.html)、[COIL](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_1_COIL.html)、[PHICOIL](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_4_PHICOIL.html)、[CIRCUIT](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/17_8_CIRCUIT.html)、[時間関数18.1](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/18_Time_Function.html#id5)。

<a id="force-method"></a>

## 3. 力の評価法・積算対象・分布保存を分ける

磁性体の可動子に働く力には節点力法を検討する。J×Bによる巻線・非磁性導体のローレンツ力を、そのまま可動子全体の吸引力としない。COIL形式のソース自身の力はCOIL_FORCE側の定義も確認する。

| 目的 | 設定 | 解釈 |
| --- | --- | --- |
| 物性別の節点力と合計を読む | 11_Print_Output.FORCE_NODALはオブジェクト。TYPE=1 | 可動子の実物性番号と結果を対応付ける。合計を可動子の力に読み替えない。 |
| 空気を含む指定領域で積算する | 同TYPE=2、FORCE_REGIONS | 正の物性番号の配列を領域ごとに並べる二次元配列。領域IDや座標のオブジェクトを挿入しない。 |
| 面物性で評価する | 同TYPE=3、SURFACE_FORCE | 正の面物性番号の配列を使う別経路。実際の面定義が必要。 |
| 節点力の分布を保存する | 10_3_Post_Files.FORCE_NODALは整数 | ±1は要素積分力[N]、±2は要素平均の力密度[N/m³]。11章のTYPEとは別の指定。 |

物性別結果を調べるための設定候補は次の断片。完成inputではなく、元入力の他の設定を保持して統合するもの。実モデルでの入力受理は未確認。

~~~json
{
  "11_Print_Output": {
    "FORCE_NODAL": {
      "TYPE": 1
    }
  }
}
~~~

TYPE=2を選ぶ場合、FORCE_REGIONSは「領域ごとの物性番号配列」である。対象可動子・周囲空気のどの物性を含めるかはメッシュで決める。このキーが存在するとTYPEの指定にかかわらず2として扱われるため、TYPE=3用の設定と一緒に残さない。運動方程式側の力積算設定と混同しない。

分布出力の正値は対称面上の節点力に両側分を含み、負値はその処理をしない。力[N]と力密度[N/m³]、物性別結果と領域積算、面結果は比較条件をそろえる。異なる出力経路や別の積算結果を重ねて加算しない。

根拠: [物性別・領域別の力](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/11_Print_Output.html#force-nodal)、[分布ファイルと単位](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/10_3_Post_Files.html#force-nodal)、[節点力の計算式](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/calculation_formula.html#id4)。

<a id="air-boundary"></a>

## 4. 空気層・ポテンシャル領域・境界

節点力では、磁性体や導体の表面を含む力を拾えるよう、周囲の一層以上の空気とポテンシャル領域の対応を確認する。COILの変形領域を使う場合は、16_Material_PropertiesのEXTEND_TOTAL_for_COIL=1による領域拡張の条件を確認する。物性のPOTENTIALは0がトータル領域、1以上が変形領域。鉄心・導体はトータル領域、外部COILは変形領域内または計算領域外という条件を照合する。

FORCE_REGIONSへ空気のIDを足すだけで、必要な空気層や領域境界が自動的に作られるわけではない。全体のポテンシャル方式と物性側の領域番号を区別し、未知の番号を既定値で補わない。通常の有限厚さの空気ギャップと専用ギャップ要素も区別する。本最小ケースは通常空気領域の準備を出発点とし、既存の専用要素を勝手に変換しない。

外側空気領域、遠方境界、対称面は励磁の向きも含めて選ぶ。磁界での遠方境界は0がBn=0、1がHt=0、2が無限境界で、2なら中心等の追加データが必要。DIRICHLET_PLANEとNEUMANN_PLANEもそれぞれBn=0とHt=0を課す面として使い分ける。JSONの境界オブジェクトではFAR_BOUNDARY_CONDITIONと正のDISTANCE_JUDGEが必要で、後者はm単位で最小節点間距離より小さくする。外側境界を根拠なく既定の採用値にしない。

将来の検証計画には、ギャップ近傍の局所分割と、外側空気領域・境界の影響の比較を別々に置く。今回はメッシュ生成・比較計算を行わない。

根拠: [空気層と領域拡張](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_Material_Properties.html)、[物性のPOTENTIAL](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/16_1_3D_Element_Properties.html#potential)、[境界条件](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/inputControl/13_Boundary_Conditions.html)。

<a id="force-results"></a>

## 5. 可動子の力・座標・符号を記録する

output.jsonのポストデータ内ではforceNodalとforceNodalData、propertyNum、forceX/forceY/forceZ等の定義を調べる。全体のtotalには固定側や他の領域が含まれ得るため、可動子の物性別または意図した積算領域の結果を選ぶ。TYPE=2の追加領域結果の保存位置や列と対象の対応は、実出力を得た段階で確認し、未確認のJSONキーを推測して固定しない。

出力のX/Y/Z軸と評価軸の関係、力[N]とモーメント[Nm]を区別する。同じ座標で評価方向の単位ベクトルeを定められれば、評価成分はF_axis=e・Fと記録できる。力の大きさだけで吸引・反発を判定せず、空隙が縮む向きとの関係を残す。

対称面の節点量、解析領域全体の積算値、全装置への換算を混ぜない。反射では力の成分によって加算・相殺が異なる。縮小・二次元・軸対称モデルの出力定義を確認し、単一の領域倍率や2πr、積厚を一律に二重適用しない。可動子だけを含む対象選択を記録し、固定側と合計して力を相殺させない。

根拠: [output.jsonのforceNodal](https://emsolution-ssil.github.io/EMSolutionDocs/2026.09/handbook/output_files/4_output.json.html#force-nodal)。

<a id="docs-workflow"></a>

## 6. 公開DocsをMCPで読む

2026.09・jaを明示してforce、COIL、BH、BOUNDARYを検索する。FORCE_NODALが検索0件でも、11_Print_Outputや10_3_Post_Filesの本文には仕様がある。索引の語検索は任意の全文検索ではないので、同梱リンクと返されたsectionsから節を選ぶ。

長いページのコードはtruncatedとnext_offsetを確認し、content_sha256を固定して続きを読む。Nextは明示的に選んだ参考資料とし、2026.09へ黙って適用しない。資料が取得できたことと、実モデルのreader受理・力の妥当性を分けて引き渡す。
