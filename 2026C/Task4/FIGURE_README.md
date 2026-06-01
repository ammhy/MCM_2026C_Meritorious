# Task 4 图表说明文档

## 代码文件
- **task4_final_analysis.py** - 主分析脚本，生成所有图片和数据文件

## 运行方式
```bash
cd Task4
python task4_final_analysis.py
```

## 图片与代码对应关系

| 图片文件 | 生成函数 | 绘图方法 | 说明 |
|----------|----------|----------|------|
| fig01_weight_schedule.png | `plot_weight_schedule()` | matplotlib折线图+fill_between | DWPIS动态权重变化曲线 (70%→50%) |
| fig02_consistency_matrix.png | `plot_consistency_matrix()` | seaborn heatmap | 4种方法一致性矩阵热力图 |
| fig03_audience_consistency.png | `plot_audience_consistency()` | matplotlib barh | 各方法与纯观众投票一致率对比 |
| fig04_avi_comparison.png | `plot_avi_comparison()` | matplotlib折线图 | AVI按周变化曲线（4方法对比） |
| fig05_avi_overall.png | `plot_avi_overall()` | matplotlib bar | AVI总体均值柱状图 |
| fig06_controversy_improvement.png | `plot_controversy_improvement()` | matplotlib堆叠柱状图 | 争议改善分析 |
| fig07_fairness_radar.png | `plot_fairness_radar()` | matplotlib极坐标图 | 公平性雷达图（DWPIS vs 百分比法） |
| fig08_fairness_bars.png | `plot_fairness_bars()` | matplotlib分组柱状图 | 公平性得分柱状图 |
| fig09a_sensitivity_single.png | `plot_sensitivity_single_params()` | matplotlib多曲线折线图 | 单参数敏感性分析 |
| fig09b_sensitivity_2d.png | `plot_sensitivity_2d_heatmap()` | matplotlib imshow | 2D参数交互热力图 |
| fig09c_sensitivity_mc.png | `plot_sensitivity_monte_carlo()` | matplotlib hist | 蒙特卡洛模拟分布直方图 |
| fig09d_sensitivity_stats.png | `plot_sensitivity_robustness()` | matplotlib bar | 稳健性统计汇总柱状图 |
| fig12_advantage_summary.png | `plot_advantage_summary()` | matplotlib barh | DWPIS优势总结 |

## 数据文件（可用Origin绘图）

| 数据文件 | 生成函数 | 内容说明 |
|----------|----------|----------|
| sensitivity_single_param_init.csv | `save_sensitivity_data()` | 初始权重敏感性数据（权重 vs 一致率） |
| sensitivity_single_param_rate.csv | `save_sensitivity_data()` | 变化率敏感性数据（变化率 vs 一致率） |
| sensitivity_single_param_min.csv | `save_sensitivity_data()` | 最低权重敏感性数据（权重 vs 一致率） |
| sensitivity_2d_heatmap.csv | `save_sensitivity_data()` | 2D热力图矩阵（行=变化率，列=初始权重） |
| sensitivity_monte_carlo.csv | `save_sensitivity_data()` | 蒙特卡洛模拟原始数据（200组参数+结果） |

## 敏感性分析函数说明

### 核心函数

```python
# 1. 综合敏感性分析
def comprehensive_sensitivity_analysis(df):
    """
    执行三种敏感性分析：
    - 单参数敏感性（遍历每个参数）
    - 2D参数交互（初始权重×变化率网格）
    - 蒙特卡洛模拟（200次随机抽样）
    返回包含所有结果的字典
    """

# 2. 运行DWPIS模拟
def run_dwpis_simulation(df, init_weight, change_rate, min_weight):
    """
    给定参数，计算DWPIS与纯观众投票的一致率
    - init_weight: 初始观众权重 (0-1)
    - change_rate: 每周变化率 (0-1)
    - min_weight: 最低观众权重 (0-1)
    返回一致率 (%)
    """
```

### 绘图函数

```python
# 图9a: 单参数敏感性曲线
def plot_sensitivity_single_params(sens_data):
    # 三条曲线：初始权重、变化率、最低权重
    # X轴: 参数值(%), Y轴: 一致率(%)

# 图9b: 2D热力图
def plot_sensitivity_2d_heatmap(sens_data):
    # matplotlib imshow, RdYlGn colormap
    # 蓝星标记当前设置

# 图9c: 蒙特卡洛分布
def plot_sensitivity_monte_carlo(sens_data):
    # 直方图 + 均值/分位数/基准线

# 图9d: 稳健性统计
def plot_sensitivity_robustness(sens_data):
    # 5个统计指标柱状图
```

## 关键数据结果

| 指标 | 数值 |
|------|------|
| DWPIS与纯观众投票一致率 | **77.3%** |
| 百分比法与纯观众投票一致率 | 71.0% |
| 排名法与纯观众投票一致率 | 61.3% |
| DWPIS AVI (观众最爱排名) | **1.86** |
| 百分比法 AVI | 2.10 |
| 争议场景总数 | 97 |
| DWPIS改善数量 | 36 |
| 争议改善率 (CIR) | **37.1%** |

## 蒙特卡洛稳健性结果

| 统计指标 | 数值 |
|---------|------|
| 均值 | 77.47% |
| 标准差 | 2.49% |
| 最小值 | 72.54% |
| 最大值 | 82.99% |
| 95%置信区间 | 8.07% |

## 四种方法定义

1. **DWPIS** - 动态权重渐进激励系统
   - 初始观众权重: 70%
   - 最低观众权重: 50%
   - 变化率: 2%/周

2. **Percentage (百分比法)** - 50:50固定权重

3. **Ranking (排名法)** - 评委排名+观众排名

4. **Pure Audience (纯观众投票)** - 仅考虑观众投票

---
*生成时间: 2026年2月*
*数据源: Task1_result.csv*
