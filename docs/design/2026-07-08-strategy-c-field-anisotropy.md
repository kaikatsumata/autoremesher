# 策C フィールドL1根治: 曲率異方性ベースのcertainty 設計ドキュメント

- 作成日: 2026-07-08
- 対象: `thirdparty/geogram/geogram-1.8.3/src/lib/geogram/mesh/mesh_frame_field.cpp`
- ステータス: **C-1（異方性）却下 → 第2レバー(a)頑健正規化を採用（計装測定で確定）**。レビュー: `docs/reviews/2026-07-08_strategy-c_review.md`

## 【更新 2026-07-08】承認条件1の計装測定結果 → 実装方針の確定

`mesh_frame_field.cpp` に certainty分布計装を追加し g01 で測定:

- **max_certainty の出所は全脚islandでクリース**（ratio |kmax|/|kmin| = 6〜465）。等方バンプでない。
- ゆえに **C-1（異方性 |kmax|-|kmin|）は無効**: クリースは異方性でも巨大（|kmin|≈0）で max を支配し続け、管certaintyは潰れたまま（0.02, 異方性版でも同等）。→ **reviewer重大1が実証され、C-1棄却**。
- **頑健正規化（max→p95）で管certaintyが約5〜6倍上昇**（0.02→0.12〜0.22、脚island複数で確認。承認条件1の「≥2倍」を満たす）。

### 採用する実装（差し替え）: 第2レバー(a) 頑健正規化
`create_from_surface_mesh`(`mesh_frame_field.cpp:742-751`)の正規化を **max → 95パーセンタイル正規化＋[0,1]クランプ** に変更:
```cpp
- double max_certainty = max over f of certainty[f];
- certainty[f] /= max_certainty;
+ double norm = 95パーセンタイル(certainty);   // 外れクリースに支配されない
+ certainty[f] = min(certainty[f]/norm, 1.0);
```
これにより外れクリース（上位5%）はクランプで certainty=1（従来同等）、管は ~0.02→~0.13 に上昇して曲率方向（周方向）へ実効的に拘束され螺旋が減る。異方性/サドル挙動は不変（reviewer重大3・サドル懸念を回避）。近等方の数値不安定も |kmax| 据え置きで回避。

以下 §2 の C-1 記述は棄却済み（記録として保持）。

## 【検証結果 2026-07-08】頑健正規化(p95)実装後の g01 before/after

| 区間 | before | after | 判定 |
|---|---|---|---|
| **右下腿(螺旋)** | +1.23 rings/rev | **+0.32（非有意）** | ✅ **74%減・螺旋消滅** |
| 左太もも(螺旋) | -1.09 rings/rev | -1.16 | ❌ 改善せず |
| 左下腿(対照) | +0.11 | +0.12 | ✅ 回帰なし |
| 歪み median | 21.75° | **21.46°** | ✅ 微改善（非悪化） |
| 歪み p95 | 82.41° | **82.12°** | ✅ 微改善 |
| 非quad率 | 22.0% | **21.6%** | ✅ 微改善 |

- **部分成功**: field適合の潰れが主因の螺旋（右下腿）を消し、歪み・非quad率も微改善、対照回帰なし。副作用ゼロの低リスク改善。
- **左太ももは残存**: 計装測定で左太もも island も certainty は p95正規化で同様に約5-6倍boostされる（0.12-0.35）にもかかわらず螺旋が消えない → 左太ももの螺旋は「field適合の潰れ」以外の原因（cut/annulus位相、または reviewer指摘のアンカーの弱さ・反復減衰 機構i/ii）による。
- **結論**: 頑健正規化は「クリースが管certaintyを潰す」型の螺旋に対する正しい部分修正。全螺旋の根治には第2の手（cut側L2改善 or global_fitting増強）が別途必要。単独でも純増の改善なのでコミット候補。

## 【第2レバー試行 2026-07-08】反復間アンカー固定 → 逆効果・撤回

reviewer機構(ii)（solve_PGP Step6で sincos_alpha が解に上書きされ曲率アンカーが初回のみで減衰）を確認し、曲率方向を固定目標にして全反復で引く改修（C2）を試行:

| 区間 | before | C1(頑健正規化) | C2(＋アンカー固定) |
|---|---|---|---|
| 右下腿 | +1.23 | +0.32 | +0.06 |
| **左太もも** | -1.09 | -1.16 | **-1.72（悪化）** |
| 左下腿(対照) | +0.11 | +0.12 | -0.57 |
| 歪み median | 21.75° | **21.46°** | 22.94°（悪化）|

- **C2は左太ももを悪化させ歪みも増やした → 撤回**。左太ももの螺旋は「アンカー減衰」が原因でない。
- **診断的含意**: 左太ももは field側の曲率適合を強めるほど螺旋が悪化する ⇒ **その領域の最大曲率方向が周方向でない（螺旋的）**か、**cut/annulus位相由来**。field側(L1)では直せず、むしろ悪化する。
- 左太ももの根治には cut側(L2, tree-cotree＋homology) が必要で、これは別スコープの高リスク作業。

## 確定した到達点

- **C1（頑健正規化 max→p95）を採用**: 「クリースが管certaintyを潰す」型の螺旋（右下腿）を消し、歪み・非quad率も微改善、回帰なし。純増の低リスク改善でコミット候補。
- 左太もも型（field適合で悪化する螺旋）は本アプローチの範囲外。cut側L2の別スコープ。

## 【第3レバー試行 2026-07-08】曲率コヒーレンス重み → 純負・撤回

certainty を「|kmax|の大きさ」から「曲率方向の近傍一貫性（コヒーレンス）」へ置換（COH）:

| 区間 | before | C1(採用) | COH |
|---|---|---|---|
| 右下腿 | +1.23 | **+0.32** | +0.67（C1より悪化）|
| 左太もも | -1.09 | -1.16 | -1.09（不変）|
| 左下腿(対照) | +0.11 | +0.12 | **-0.97（新規螺旋導入）** |

- COHは右下腿の修正を弱め、左太ももを直せず、良好だった対照に新規螺旋を導入 → **純負・撤回**。良好領域のコヒーレンスも下がり平滑化が支配して新螺旋を生む。

## 確定した到達点（field側を尽くした結論）

field側 certainty 重み付けの3アプローチを全て試行:
| 手法 | 右下腿 | 左太もも | 対照 | 歪み | 採否 |
|---|---|---|---|---|---|
| **C1 頑健正規化(max→p95)** | 消滅 | 不変 | 回帰なし | 微改善 | ✅ **採用** |
| C2 反復間アンカー固定 | 改善 | 悪化 | 微ずれ | 悪化 | ❌ |
| COH 曲率コヒーレンス | 悪化 | 不変 | 新螺旋 | ほぼ同 | ❌ |

- **C1 のみが正**。右下腿型（クリースが管certaintyを潰す螺旋）を副作用ゼロで消す。
- **左太もも型は field側の全手法に抵抗**。診断（`docs/research/2026-07-08-spiral-phase0-repro.md`）: 左太ももは位相ディスク（cut側L2も無効）で、曲率方向自体が螺旋的なため曲率誘導フィールドはどう重み付けしても直せない。**入力ジオメトリ由来の根源的限界**。
- **結論**: 本タスクの達成可能な成果は **AGL修正＋C1**。左太もも型は既知の限界として記録し、別種の研究（曲率場の前平滑化、螺旋曲率領域の検出と等方化等）が要る。

## 【コミット前の要整理】
- 実際の修正は `mesh_frame_field.cpp` の正規化 max→p95 のみ。
- 計装 fprintf（`[CERT-MEAS]`(mesh_frame_field.cpp)・`[ISLAND-TOPO]`(mesh_global_param.cpp)・`[MIQ-GATE]`(quad_cover.cpp)）は**調査用。コミット前に全削除**する。
- 前提: フェーズ0（`docs/research/2026-07-08-spiral-phase0-repro.md`）で確定した以下を根拠にする。
  - 螺旋は実メッシュ(g01)に内在（~1 ring/rev、2倍細分でも残存）。策A・策D は却下確定。
  - 螺旋islandの過半（57%）は位相ディスク（H1=0）で、holonomy は特異点配置＝**フィールド(L1)由来**。cut(L2)改善は無効。

## 1. 確定した根本原因

`estimate_max_curvature_direction`（`mesh_frame_field.cpp:510-564`）:
```cpp
magnitude[f] = fabs(NC.kmax());   // :562  ← 最大主曲率の「大きさ」
```
呼び出し側（`:740-758`）:
```cpp
estimate_max_curvature_direction(M,alpha_sincos,locked,certainty);
for(f) certainty[f] /= max_certainty;          // :747 大域最大で正規化
for(k<5) solve_PGP(M,alpha_sincos,locked,1.0,certainty);  // :758
```
`solve_PGP`（`:214-269`）は Step3=平滑化項（辺をまたぐ回転差の最小化・curl-free拘束なし）＋ Step4=データ適合項（重み `global_fitting * certainty[f]` で曲率方向 `alpha_sincos` へ引く）。

**機構**: certainty は「曲率の大きさ |kmax|」。管の周方向曲率 |kmax|=1/r は中程度だが、装甲エッジ等の高曲率が同一メッシュにあると `max_certainty` が巨大化し、正規化後の管の certainty≈0 → データ適合が消え平滑化が支配 → フィールドが自由回転して螺旋。ディスク管では holonomy=特異点配置なので、これは特異点が螺旋的に置かれることを意味する。

## 2. 提案（策C-1）: certainty を曲率大きさ → 曲率異方性へ

### 変更（1行・最小）
```cpp
// mesh_frame_field.cpp:562
- magnitude[f] = fabs(NC.kmax());
+ magnitude[f] = fabs(NC.kmax()) - fabs(NC.kmin());   // 異方性(directional confidence)
```
`NC.kmax()=eigen_value(0)`, `NC.kmin()=eigen_value(1)`（`:452,460`、確認済み）。

### 根拠（フェーズ0機構に直接対応）
- **管（kmax≫kmin≈0）**: 異方性大 → 正規化後も高certainty → 周方向へ強く拘束 → フィールドが螺旋回転できない → **螺旋消滅**。
- **球/平坦（kmax≈kmin）**: 異方性≈0 → 低certainty → 無拘束 → **ノイズ方向へのピン留めなし**（verifier策B懸念を回避）。
- kmax の「方向」(eigen_vector(0)) は従来どおり使い、重みだけを方向確信度に置換。方向確信度＝異方性は幾何的に正しい定義。

### 第2レバー（策C-1が不十分な場合のみ・条件付き）
異方性でも大域正規化で管が潰れるなら:
- (a) 頑健正規化: `max_certainty` を95パーセンタイル等に置換（外れ値の高曲率特徴に潰されない）。
- (b) certainty 下限: `certainty[f] = max(certainty[f], floor)`（floor は小さく、球で過拘束にならない値を実測で決定）。
まず (C-1) 単独を測り、不足時に (a)→(b) の順で追加（各々を個別 on/off で評価）。

## 3. 影響範囲・リスク

- 変更は estimate_max_curvature_direction の1行だが、**certainty は全メッシュのフィールド適合に効く**ため全入力に影響（回帰リスク）。
- vendored geogram の編集（`autoremesher.pro` に列挙済みファイル、追従は要注意だが1行なので低コスト）。
- 過度な曲率拘束は歪み増の可能性（"Better Edge Flow / Less Distortion" トレードオフ）→ 受け入れ基準の歪み非悪化で担保。

## 4. 受け入れ基準（着手前に凍結）

対象は合成円筒でなく実メッシュ g01（`/Users/s25705/retopo-bench/assets/prepared/g01_burnicewhite.obj`）。指標は `docs/design/spiral-experiments/spiral_rings.py`。

- **螺旋減**: g01 の螺旋区間（右下腿 +1.23 rings/rev、左太もも -1.09 rings/rev）で、|rings/rev| が before比 **≥30%減**、かつノイズ床以下または半減を目標。
- **歪み非悪化**: 角度歪み（各クアッド内角の90°偏差）中央値・95%tile が before比 **+10%以内**（`spiral_harness` に歪み計測を追加）。
- **回帰なし**: 対照（球・非螺旋区間の左下腿+0.11）で |rings/rev| がノイズ床を超えて増えない。歪み非悪化。非quad率が悪化しない（既定 g01: 22%）。
- **検証**: 完了主張前に独立verifier（codex spend cap のため独立Claude subagent）へ反証指向で検証。

## 5. 検証手順

1. C-1 実装 → 再ビルド。
2. g01 を既定設定でリメッシュ（before は現行バイナリの出力を保全済み: `scratchpad/.../g01.obj`）。
3. spiral_rings で before/after を螺旋区間・非螺旋区間・歪みで比較。
4. 対照（キャップ付き円筒・球）で回帰チェック。
5. 個別 on/off（C-1のみ / +第2レバー）で寄与を分離。
6. 独立verifier検証 → 合格なら smart-commit、不合格なら第2レバー or 再設計。

## 6. ロールバック
1行変更のため revert 容易。回帰が受け入れ基準を割ったら即戻す。
