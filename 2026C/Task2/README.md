# Task2 鏁版嵁涓庡浘琛ㄨ鏄?

## 鏍稿績鍙傛暟

### 浜夎鎸囨暟(CI)鍏紡鍙傛暟
```
CI = (L^伪 脳 P^尾 脳 e^(纬S)) / (1 + 未V)
```

| 鍙傛暟 | 鍊?| 鍚箟 |
|------|-----|------|
| 伪 (alpha) | 0.3 | 浣庡垎鍛ㄦ寚鏁?|
| 尾 (beta) | 0.6 | 鍚嶆鍙嶅樊鎸囨暟 |
| 纬 (gamma) | 0.1 | 瀛樻椿绯绘暟 |
| 未 (delta) | 0.2 | 娉㈠姩鎯╃綒绯绘暟 |
| Placement Boost | {1: 1.5, 2: 1.8, 3: 1.8, 5: 2.5} | 鍚嶆鎻愬崌鍥犲瓙 |
| Designated Boost | 2.0 | 鎸囧畾閫夋墜鍔犳垚 |

### 鍥涗綅鎸囧畾閫夋墜缁撴灉
| 閫夋墜 | 璧涘 | 鎺掑悕 | CI鍊?|
|------|------|------|------|
| Bobby Bones | S27 | #1 | 18.54 |
| Jerry Rice | S2 | #2 | 13.75 |
| Bristol Palin | S11 | #3 | 13.65 |
| Billy Ray Cyrus | S4 | #9 | 9.53 |

**鎺掑悕鎬诲拰 = 15**

---

## 鍥捐〃鏂囦欢鏉ユ簮

| 鍥捐〃鏂囦欢 | 鐢熸垚鑴氭湰 | 璇存槑 |
|----------|----------|------|
| `sensitivity_analysis.png` | `create_sensitivity_analysis.py` | CI鍙傛暟鏁忔劅鎬у垎鏋愶紙4瀛愬浘锛?|
| `ci_comparison.png` | `create_all_charts.py` | 鍥涗綅鎸囧畾閫夋墜CI瀵规瘮鏌辩姸鍥?|
| `ci_top10.png` | `create_all_charts.py` | Top 10浜夎閫夋墜姘村钩鏉″舰鍥?|
| `controversy_timeline.png` | `create_all_charts.py` | 34璧涘瑙勫垯婕斿彉鏃堕棿绾?|
| `ci_radar_chart.png` | `create_all_charts.py` | CI鍥犲瓙璐＄尞闆疯揪鍥?|
| `survival_comparison.png` | `create_all_charts.py` | 瀛樻椿鍛ㄦ暟瀵规瘮鍥?|
| `vote_vs_score_scatter.png` | `create_all_charts.py` | CI vs 鎶曠エ鐧惧垎姣旀暎鐐瑰浘 |
| `controversy_heatmap.png` | `create_all_charts.py` | 璧涘浜夎绋嬪害鐑姏鍥?|
| `method_consistency.png` | `create_consistency_charts.py` | 鏂规硶涓€鑷存€х幆褰㈠姣斿浘 |
| `method_consistency_matrix.png` | `create_consistency_charts.py` | 涓夌鏂规硶涓€鑷存€х煩闃电儹鍔涘浘 |

---

## 鏁版嵁鏂囦欢

| 鏂囦欢 | 鐢熸垚鑴氭湰 | 璇存槑 |
|------|----------|------|
| `../Task1_result.csv` | Task1 | 涓绘暟鎹簮锛堣礉鍙舵柉浼扮畻鎶曠エ锛?|
| `controversy_index_all.csv` | `find_optimal_ci_params.py` | 鍏ㄩ€夋墜CI璁＄畻缁撴灉 |
| `controversy_index_designated.csv` | `find_optimal_ci_params.py` | 鍥涗綅鎸囧畾閫夋墜璇︾粏鏁版嵁 |
| `ci_optimal_params.txt` | `find_optimal_ci_params.py` | 鏈€浼樺弬鏁拌褰?|

---

## 鑴氭湰璇存槑

### `find_optimal_ci_params.py`
- **鍔熻兘**: 缃戞牸鎼滅储瀵绘壘鏈€浼楥I鍙傛暟
- **鐩爣**: 鍥涗綅鎸囧畾閫夋墜鍏ㄩ儴杩涘叆Top 10锛屾帓鍚嶆€诲拰鍦╗15, 20]
- **杈撳嚭**: `controversy_index_all.csv`, `ci_optimal_params.txt`

### `create_sensitivity_analysis.py`
- **鍔熻兘**: 鐢熸垚CI鍙傛暟鏁忔劅鎬у垎鏋愬浘
- **鍙傛暟鑼冨洿**: 伪, 尾 鈭?[0.1, 1.5], 纬 鈭?[0.05, 0.8], 未 鈭?[0.01, 0.5]
- **杈撳嚭**: `sensitivity_analysis.png`

### `create_all_charts.py`
- **鍔熻兘**: 鐢熸垚Task2鎵€鏈変富瑕佸浘琛?
- **鏁版嵁婧?*: 璇诲彇 `controversy_index_all.csv`
- **杈撳嚭**: 7寮犲浘琛?

### `create_consistency_charts.py`
- **鍔熻兘**: 璁＄畻涓夌鏂规硶锛堟帓鍚嶆硶銆佺櫨鍒嗘瘮娉曘€佺函鎶曠エ锛変竴鑷存€?
- **杈撳嚭**: `method_consistency.png`, `method_consistency_matrix.png`

---

## 涓€鑷存€у垎鏋愮粨鏋?

| 姣旇緝 | 涓€鑷寸巼 |
|------|--------|
| 鎺掑悕娉?vs 绾姇绁?| 60.8% |
| 鐧惧垎姣旀硶 vs 绾姇绁?| 50.7% |
| 鎺掑悕娉?vs 鐧惧垎姣旀硶 | 71.3% |
| 鏂规硶鍒嗘鍛ㄦ暟 | 82鍛?(28.7%) |

---

## 杩愯椤哄簭

```bash
# 1. 婵€娲荤幆澧?
conda activate newgpu

# 2. 鍙傛暟鎼滅储
python find_optimal_ci_params.py

# 3. 涓€鑷存€у垎鏋?
python create_consistency_charts.py

# 4. 鏁忔劅鎬у垎鏋?
python create_sensitivity_analysis.py

# 5. 鐢熸垚鎵€鏈夊浘琛?
python create_all_charts.py
```

---

## 鏂囨。

涓诲垎鏋愭枃妗? `Task2_Analysis_Full.md`

